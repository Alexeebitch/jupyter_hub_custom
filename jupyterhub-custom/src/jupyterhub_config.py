import os
from nativeauthenticator import NativeAuthenticator
from dockerspawner import DockerSpawner

# ──────────────────────────────────────────────
# Форма запуска сервера (только для админов)
# ──────────────────────────────────────────────

_SPAWN_FORM_HTML = (
    '<style>'
    '.jh-field{margin-bottom:1rem}'
    '.jh-label{display:block;margin-bottom:.4rem;font-weight:600;font-size:.85rem;color:#ccc}'
    '.jh-input{width:100%;padding:.5rem .75rem;background:#1e1e1e;border:1px solid #444;border-radius:6px;color:#fff;font-size:.95rem}'
    '.jh-input:focus{outline:none;border-color:#4f98a3}'
    '.jh-toggle-wrap{display:flex;align-items:center;gap:.6rem;cursor:pointer;user-select:none}'
    '.jh-toggle-wrap input[type=checkbox]{width:16px;height:16px;cursor:pointer;accent-color:#4f98a3}'
    '#gpu-id-field{margin-top:.75rem;display:none}'
    '</style>'
    '<div class="jh-field">'
    '<label class="jh-label">CPU (ядра)</label>'
    '<input class="jh-input" type="number" name="cpu" min="0.5" max="200" step="0.5" value="1">'
    '</div>'
    '<div class="jh-field">'
    '<label class="jh-label">RAM (GB)</label>'
    '<input class="jh-input" type="number" name="mem_gb" min="0.5" max="2048" step="0.5" value="2">'
    '</div>'
    '<div class="jh-field">'
    '<label class="jh-toggle-wrap">'
    '<input type="checkbox" name="gpu_enabled" id="gpu-toggle" value="1"'
    ' onchange="document.getElementById(\'gpu-id-field\').style.display=this.checked?\'block\':\'none\'">'
    '<span class="jh-label" style="margin:0">Выделить GPU</span>'
    '</label>'
    '<div id="gpu-id-field">'
    '<label class="jh-label" style="margin-top:.5rem">ID видеокарты (0, 1, 2...)</label>'
    '<input class="jh-input" type="number" name="gpu_id" min="0" step="1" value="0">'
    '</div>'
    '</div>'
)


async def options_form_hook(spawner) -> str:
    """Показывает форму с ресурсами только если запрос делает администратор."""
    handler = spawner.handler
    if handler is not None:
        current_user = await handler.get_current_user()
        if current_user and current_user.admin:
            return _SPAWN_FORM_HTML
    return ""


def options_from_form(formdata: dict) -> dict:
    """Парсит данные формы и возвращает user_options для spawner'а."""
    cpu = float(formdata.get('cpu', [os.environ.get('DEFAULT_CPU_LIMIT', 2)])[0])
    mem_gb = float(formdata.get('mem_gb', [os.environ.get('DEFAULT_RAM_LIMIT', 4)])[0])
    mem = f"{int(mem_gb * 1024)}m" if mem_gb < 1 else f"{int(mem_gb)}G"

    gpu_enabled = '1' in formdata.get('gpu_enabled', [])
    if gpu_enabled:
        try:
            gpu_id = str(int(formdata.get('gpu_id', ['0'])[0]))
        except (ValueError, IndexError):
            gpu_id = '0'
    else:
        gpu_id = None

    return {'cpu_limit': cpu, 'mem_limit': mem, 'gpu_id': gpu_id}


def pre_spawn_hook(spawner) -> None:
    """Применяет ресурсные ограничения к Docker-контейнеру перед запуском."""
    cpu    = spawner.user_options.get('cpu_limit', 1.0)
    mem    = spawner.user_options.get('mem_limit', '2G')
    gpu_id = spawner.user_options.get('gpu_id', None)

    spawner.extra_host_config = {
        'cpu_period': 100_000,
        'cpu_quota':  int(float(cpu) * 100_000),
        'mem_limit':  mem,
    }

    if gpu_id is not None and str(gpu_id).isdigit():
        spawner.extra_host_config['runtime'] = 'nvidia'
        spawner.extra_host_config['device_requests'] = [
            {
                'Driver':      'nvidia',
                'Count':       0,
                'DeviceIDs':   [str(gpu_id)],
                'Capabilities': [['gpu']],
            }
        ]
        spawner.environment['NVIDIA_VISIBLE_DEVICES'] = str(gpu_id)
        spawner.environment['CUDA_VISIBLE_DEVICES']   = '0'
    else:
        spawner.environment['NVIDIA_VISIBLE_DEVICES'] = 'none'
        spawner.environment['CUDA_VISIBLE_DEVICES']   = 'NoDevFiles'

# ──────────────────────────────────────────────
# Аутентификация
# ──────────────────────────────────────────────

c.JupyterHub.authenticator_class = NativeAuthenticator
c.Authenticator.admin_users = {os.environ.get('ADMIN_USER_NAME', 'root')}
c.NativeAuthenticator.open_signup = False
c.Authenticator.allow_all = True

# ──────────────────────────────────────────────
# Щифрование
# ──────────────────────────────────────────────

#c.JupyterHub.ssl_key = '/etc/jupyterhub/secrets/ssl.key'
#c.JupyterHub.ssl_cert = '/etc/jupyterhub/secrets/ssl.crt'

# ──────────────────────────────────────────────
# Spawner
# ──────────────────────────────────────────────

c.JupyterHub.spawner_class = DockerSpawner
c.DockerSpawner.image = "jupyterlab-custom-image"
c.DockerSpawner.network_name = os.environ.get('DOCKER_NETWORK_NAME', 'jupyter-network')
c.DockerSpawner.use_internal_ip = True
c.DockerSpawner.remove = False
c.Spawner.notebook_dir = "/home/jovyan"
c.Spawner.start_timeout = 120
c.Spawner.http_timeout = 60
c.DockerSpawner.name_template = "jupyter-{username}{servername}"
c.JupyterHub.cleanup_servers = False  # не убивать серверы при рестарте Hub
c.JupyterHub.cleanup_proxy = False
c.Spawner.options_form     = options_form_hook
c.Spawner.options_from_form = options_from_form
c.Spawner.pre_spawn_hook   = pre_spawn_hook
c.DockerSpawner.pull_policy = "never"

# ──────────────────────────────────────────────
# Сеть и доступность Hub
# ──────────────────────────────────────────────

c.JupyterHub.hub_ip = '0.0.0.0'


# ──────────────────────────────────────────────
# Внешний вид
# ──────────────────────────────────────────────

c.JupyterHub.logo_file = '/etc/jupyterhub/avsv.svg'
c.JupyterHub.default_url = '/hub/home'
c.JupyterHub.redirect_to_server = False


# ──────────────────────────────────────────────
# Персистентность данных
# ──────────────────────────────────────────────

c.JupyterHub.db_url = "sqlite:////srv/jupyterhub/data/jupyterhub.sqlite"
c.JupyterHub.cookie_secret_file = "/srv/jupyterhub/data/jupyterhub_cookie_secret"


# ──────────────────────────────────────────────
# Логирование
# ──────────────────────────────────────────────

c.JupyterHub.log_level = 'DEBUG'

# ──────────────────────────────────────────────
# Сервисы
# ──────────────────────────────────────────────

c.JupyterHub.services = [
    {
        "name": "collab-admin-service",
        "url": "http://127.0.0.1:9000",
        "command": [
            "python3", "-m", "uvicorn", "collab_admin.app:app",
            "--host", "127.0.0.1", "--port", "9000",
        ],
        "environment": {"PYTHONPATH": "/srv/jupyterhub"},
        "oauth_no_confirm": True,
        
    }
]


# ──────────────────────────────────────────────
# Роли и права доступа
# ──────────────────────────────────────────────

c.JupyterHub.load_roles = [
    {
        "name": "collab-admin-service-role",
        "scopes": ["list:users", "read:users", "read:servers", "shares", "read:shares"],
        "services": ["collab-admin-service"],
    },
    {
        "name": "user",
        "scopes": [
            "self",
            # Свои серверы
            "access:servers!user",
            "servers!user",
            "read:servers!user",
            "delete:servers!user",
            # Доступ к серверам через share
            "access:servers!server",
            # Управление shares своих серверов
            "shares!user",
            "users:shares!user",
            "groups:shares!user",
            "read:shares!user",
            "read:groups:shares!user",
            # Активность и базовая информация
            "users:activity!user",
            "read:users:activity!user",
            "read:users!user",
            "read:users:name",
            "read:users:groups!user",
            "read:groups:name",
            # Токены
            "tokens!user",
            "read:tokens!user",
            "access:services!service=collab-admin-service",
        ],
    },
]
