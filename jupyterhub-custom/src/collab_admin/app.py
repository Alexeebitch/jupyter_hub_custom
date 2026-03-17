import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
import httpx
from jupyterhub.services.auth import HubOAuth


HUB_API_URL    = os.environ.get("JUPYTERHUB_API_URL",   "")
HUB_API_TOKEN  = os.environ.get("JUPYTERHUB_API_TOKEN", "")
SERVICE_PREFIX = os.environ.get("JUPYTERHUB_SERVICE_PREFIX", "/services/collab-admin-service/").rstrip("/")

auth = HubOAuth(api_token=HUB_API_TOKEN, cache_max_age=60)
hub_client: httpx.AsyncClient = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global hub_client
    hub_client = httpx.AsyncClient(
        base_url=HUB_API_URL,
        headers={"Authorization": f"token {HUB_API_TOKEN}"},
        timeout=15.0,
    )
    yield
    await hub_client.aclose()


app = FastAPI(lifespan=lifespan, root_path=SERVICE_PREFIX)
HTML_PATH = os.path.join(os.path.dirname(__file__), "index.html")


# ──────────────────────────────────────────────
# Auth helpers
# ──────────────────────────────────────────────

def _extract_token(request: Request) -> str | None:
    return (
        request.cookies.get(auth.cookie_name)
        or request.headers.get("Authorization", "")
            .removeprefix("Bearer ")
            .removeprefix("token ")
            .strip()
        or None
    )


async def require_user(request: Request) -> dict:
    """Любой авторизованный пользователь."""
    token = _extract_token(request)
    if not token:
        raise HTTPException(status_code=302, headers={"Location": auth.login_url})
    user_model = auth.user_for_token(token)
    if not user_model:
        raise HTTPException(status_code=302, headers={"Location": auth.login_url})
    username = user_model.get("name")
    r = await hub_client.get(f"/users/{username}")
    if r.status_code != 200:
        raise HTTPException(status_code=403, detail="Cannot verify user")
    return r.json()


async def require_admin(request: Request) -> dict:
    """Только администраторы."""
    full_user = await require_user(request)
    if not full_user.get("admin", False):
        raise HTTPException(status_code=403, detail="Admins only")
    return full_user


# ──────────────────────────────────────────────
# OAuth callback
# ──────────────────────────────────────────────

@app.get("/oauth_callback")
async def oauth_callback(request: Request):
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Missing code")
    token = auth.token_for_code(code)
    from fastapi.responses import RedirectResponse
    response = RedirectResponse(SERVICE_PREFIX + "/")
    response.set_cookie(auth.cookie_name, token, httponly=True)
    return response


# ──────────────────────────────────────────────
# Pages
# ──────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
@app.get("", response_class=HTMLResponse)
async def index(_=Depends(require_user)):
    with open(HTML_PATH, encoding="utf-8") as f:
        return f.read()


# ──────────────────────────────────────────────
# User API
# ──────────────────────────────────────────────

@app.get("/api/me")
async def get_me(user=Depends(require_user)):
    """Возвращает текущего пользователя с флагом admin."""
    return {"name": user["name"], "admin": user.get("admin", False)}


@app.get("/api/my-shares")
async def get_my_shares(user=Depends(require_user)):
    """Возвращает серверы к которым у текущего пользователя есть доступ через share."""
    username = user["name"]

    # Получаем всех пользователей и ищем shares вручную
    r = await hub_client.get("/users", params={"include_stopped_servers": "1"})
    if not r.is_success:
        return {"items": []}

    result = []
    for u in r.json():
        for sn, srv in (u.get("servers") or {}).items():
            rs = await hub_client.get(f"/shares/{u['name']}/{sn}")
            if rs.is_success:
                for item in rs.json().get("items", []):
                    if item.get("user", {}).get("name") == username:
                        result.append({
                            "owner":       u["name"],
                            "server_name": sn,
                            "server_url":  f"/user/{u['name']}/{sn}/" if sn else f"/user/{u['name']}/",
                            "ready":       srv.get("ready", False),
                        })
    return {"items": result}


# ──────────────────────────────────────────────
# Admin API
# ──────────────────────────────────────────────

@app.get("/api/users")
async def list_users(_=Depends(require_admin)):
    r = await hub_client.get("/users", params={"include_stopped_servers": "1"})
    r.raise_for_status()
    return r.json()


@app.get("/api/shares/{owner}/{server_name:path}")
async def get_shares(owner: str, server_name: str, _=Depends(require_admin)):
    r = await hub_client.get(f"/shares/{owner}/{server_name}")
    if r.status_code == 404:
        return {"items": []}
    r.raise_for_status()
    return r.json()


@app.post("/api/shares/{owner}/{server_name:path}")
async def grant_share(owner: str, server_name: str, request: Request, _=Depends(require_admin)):
    body = await request.json()
    r = await hub_client.post(f"/shares/{owner}/{server_name}", json=body)
    if not r.is_success:
        raise HTTPException(status_code=r.status_code, detail=r.text)
    return r.json()


@app.delete("/api/shares/{owner}/{server_name:path}")
async def revoke_share(owner: str, server_name: str, request: Request, _=Depends(require_admin)):
    body = await request.json()
    r = await hub_client.request("DELETE", f"/shares/{owner}/{server_name}", json=body)
    if not r.is_success:
        raise HTTPException(status_code=r.status_code, detail=r.text)
    return JSONResponse(status_code=200, content={"ok": True})