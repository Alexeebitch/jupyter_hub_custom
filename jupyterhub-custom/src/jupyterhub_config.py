import os
import sys
import uuid
import docker
from nativeauthenticator import NativeAuthenticator
from dockerspawner import DockerSpawner

client = docker.from_env()
info = client.info()

DEFAULT_RAM = os.environ.get('DEFAULT_RAM_LIMIT', '4')
DEFAULT_CPU = os.environ.get('DEFAULT_CPU_LIMIT', '2')
TOTAL_CPU = info['NCPU']
TOTAL_RAM = int(info['MemTotal'] / 1024 ** 3)

c = get_config()  # noqa


# ──────────────────────────────────────────────
# UUID spawner — уникальные имена контейнеров
# ──────────────────────────────────────────────

class UUIDDockerSpawner(DockerSpawner):
    def template_namespace(self):
        ns = super().template_namespace()
        ns['uuid'] = uuid.uuid4().hex[:8]
        return ns


# ──────────────────────────────────────────────
# Форма запуска (только для админов)
# ──────────────────────────────────────────────

_SPAWN_FORM_HTML = (
    '<style>'
    '.jh-field{margin-bottom:1rem}'
    '.jh-label{display:block;margin-bottom:.4rem;font-weight:600;font-size:.85rem;color:#ccc}'
    '.jh-input{width:100%;padding:.5rem .75rem;background:#1e1e1e;border:1px solid #444;'
    'border-radius:6px;color:#fff;font-size:.95rem}'
    '.jh-input:focus{outline:none;border-color:#4f98a3}'
    '.jh-toggle-wrap{display:flex;align-items:center;gap:.6rem;cursor:pointer;user-select:none}'
    '.jh-toggle-wrap input[type=checkbox]{width:16px;height:16px;cursor:pointer;accent-color:#4f98a3}'
    '#gpu-id-field{margin-top:.75rem;display:none}'
    '</style>'

    '<div class="jh-field">'
    '<label class="jh-label">CPU (ядра)</label>'
    f'<input class="jh-input" type="number" name="cpu" min="0.5" max="{TOTAL_CPU}" step="0.5" value="{DEFAULT_CPU}">'
    '</div>'

    '<div class="jh-field">'
    '<label class="jh-label">RAM (GB)</label>'
    f'<input class="jh-input" type="number" name="mem_gb" min="0.5" max="{TOTAL_RAM}" step="0.5" value="{DEFAULT_RAM}">'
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

def _mem_str_to_bytes(mem_str: str) -> int:
    """Конвертирует '4g' / '512m' в байты для spawner.mem_limit."""
    mem_str = mem_str.lower().strip()
    if mem_str.endswith('g'):
        return int(float(mem_str[:-1]) * 1024 ** 3)
    elif mem_str.endswith('m'):
        return int(float(mem_str[:-1]) * 1024 ** 2)
    return int(mem_str)


async def options_form_hook(spawner) -> str:
    """Показывает форму с ресурсами только администраторам."""
    handler = spawner.handler
    if handler is not None:
        current_user = await handler.get_current_user()
        if current_user and current_user.admin:
            return _SPAWN_FORM_HTML
    return ""


def options_from_form(formdata: dict) -> dict:
    """Парсит форму → user_options для spawner'а."""
    cpu = float(formdata.get('cpu', [DEFAULT_CPU])[0])

    mem_gb = float(formdata.get('mem_gb', [DEFAULT_RAM])[0])
    # Для дробных значений < 1 GB используем мегабайты
    mem = f"{int(mem_gb * 1024)}m" if mem_gb < 1 else f"{int(mem_gb)}g"

    gpu_enabled = '1' in formdata.get('gpu_enabled', [])
    if gpu_enabled:
        try:
            gpu_id = str(int(formdata.get('gpu_id', ['0'])[0]))
        except (ValueError, IndexError):
            gpu_id = '0'
    else:
        gpu_id = None

    return {
        'cpu_limit': cpu,
        'mem_limit': mem,
        'gpu_id': gpu_id,
    }


def pre_spawn_hook(spawner) -> None:
    cpu    = float(spawner.user_options.get('cpu_limit', float(os.environ.get('DEFAULT_CPU_LIMIT', 2))))
    mem    = spawner.user_options.get('mem_limit', f"{os.environ.get('DEFAULT_RAM_LIMIT', '4')}g")
    gpu_id = spawner.user_options.get('gpu_id', None)

    use_gpu = gpu_id is not None and str(gpu_id).isdigit()

    if use_gpu:
        spawner.image = os.environ.get('GPU_IMAGE', 'jupyterlab-custom-gpu:latest')
    else:
        spawner.image = os.environ.get('CPU_IMAGE', 'jupyterlab-custom-cpu:latest')

    spawner.log.info(
        f"[PRE-SPAWN] user={spawner.user.name} | "
        f"cpu={cpu} | mem={mem} | gpu_id={gpu_id} | image={spawner.image}"
    )

    # ── CPU через нативный параметр spawner'а, НЕ через extra_host_config ──
    spawner.cpu_limit = cpu
    spawner.mem_limit = _mem_str_to_bytes(mem)  # DockerSpawner сам передаст mem_limit в контейнер

    # ── extra_host_config только для того, чего нет в нативных параметрах ──
    spawner.extra_host_config = {
        'memswap_limit': mem,
        'shm_size':      _calc_shm(mem, use_gpu),
    }
    
    spawner.environment['MLFLOW_TRACKING_URI'] = os.environ.get('MLFLOW_TRACKING_URI', 'http://mlflow:5000')
    
    if use_gpu:
        spawner.extra_host_config['device_requests'] = [
            docker.types.DeviceRequest(
                device_ids=[str(gpu_id)],
                capabilities=[['gpu']],
            )
        ]
        spawner.extra_host_config['ipc_mode'] = 'host'
        spawner.environment['NVIDIA_VISIBLE_DEVICES']     = str(gpu_id)
        spawner.environment['NVIDIA_DRIVER_CAPABILITIES'] = 'compute,utility'
        spawner.environment['CUDA_VISIBLE_DEVICES']       = '0'
    else:
        spawner.environment['NVIDIA_VISIBLE_DEVICES'] = 'none'
        spawner.environment['CUDA_VISIBLE_DEVICES']   = 'NoDevFiles'



def _calc_shm(mem_str: str, use_gpu: bool) -> int:
    """
    Автоматически вычисляет shm_size = 25% от mem_limit.
    Минимум 512MB, максимум 24GB для GPU / 8GB для CPU.
    """
    try:
        if mem_str.endswith('g'):
            mem_gb = int(mem_str[:-1])
        elif mem_str.endswith('m'):
            mem_gb = int(mem_str[:-1]) / 1024
        else:
            mem_gb = 4
    except ValueError:
        mem_gb = 4

    shm_gb   = max(0.5, mem_gb * 0.25)
    max_shm  = 24 if use_gpu else 8
    shm_gb   = min(shm_gb, max_shm)
    return int(shm_gb * 1024 ** 3)


# ──────────────────────────────────────────────
# Spawner
# ──────────────────────────────────────────────

c.JupyterHub.spawner_class = UUIDDockerSpawner

# Образ по умолчанию (переопределяется в pre_spawn_hook)
c.DockerSpawner.image         = os.environ.get('CPU_IMAGE', 'jupyterlab-custom-cpu:latest')
c.DockerSpawner.network_name  = os.environ.get('DOCKER_NETWORK_NAME', 'jupyter-network')
c.DockerSpawner.use_internal_ip = True
c.DockerSpawner.remove        = True   # контейнер удаляется при стопе, данные — в volume
c.DockerSpawner.pull_policy   = 'never'
c.DockerSpawner.name_template = 'jupyter-{username}-{uuid}'

c.Spawner.notebook_dir   = '/home/jovyan/work'
c.Spawner.start_timeout  = 120
c.Spawner.http_timeout   = 60

# ── Персистентные тома ────────────────────────────────────
c.DockerSpawner.volumes = {
    # Персональные данные пользователя — named volume, не теряется при remove=True
    'jupyterhub-user-{username}': '/home/jovyan/work',
}

c.Spawner.options_form      = options_form_hook
c.Spawner.options_from_form = options_from_form
c.Spawner.pre_spawn_hook    = pre_spawn_hook


# ──────────────────────────────────────────────
# Аутентификация
# ──────────────────────────────────────────────

c.JupyterHub.authenticator_class = NativeAuthenticator
c.Authenticator.admin_users      = {os.environ.get('ADMIN_USER_NAME', 'root')}
c.NativeAuthenticator.open_signup = False
c.Authenticator.allow_all         = True


# ──────────────────────────────────────────────
# Hub
# ──────────────────────────────────────────────

c.JupyterHub.hub_connect_ip = 'jupyterhub'
c.JupyterHub.hub_ip              = '0.0.0.0'
c.JupyterHub.cleanup_servers     = False
c.JupyterHub.cleanup_proxy       = False
c.JupyterHub.redirect_to_server  = False
c.JupyterHub.default_url         = '/hub/home'
c.JupyterHub.active_server_limit = 20
c.JupyterHub.concurrent_spawn_limit = 12


# ──────────────────────────────────────────────
# Персистентность
# ──────────────────────────────────────────────

c.JupyterHub.db_url             = 'sqlite:////srv/jupyterhub/data/jupyterhub.sqlite'
c.JupyterHub.cookie_secret_file = '/srv/jupyterhub/data/jupyterhub_cookie_secret'
c.JupyterHub.logo_file          = '/etc/jupyterhub/avsv.svg'


# ──────────────────────────────────────────────
# Сервисы
# ──────────────────────────────────────────────

c.JupyterHub.services = [
    # Idle culler — убивает серверы после 1h простоя
    {
        'name': 'idle-culler',
        'command': [
            sys.executable, '-m', 'jupyterhub_idle_culler',
            '--timeout=3600',
            '--cull-every=300',
        ],
    },
    # Твой collab-admin сервис
    {
        'name': 'collab-admin-service',
        'url': 'http://127.0.0.1:9000',
        'command': [
            'python3', '-m', 'uvicorn', 'collab_admin.app:app',
            '--host', '127.0.0.1', '--port', '9000',
        ],
        'environment': {'PYTHONPATH': '/srv/jupyterhub'},
        'oauth_no_confirm': True,
    },
]


# ──────────────────────────────────────────────
# Роли
# ──────────────────────────────────────────────

c.JupyterHub.load_roles = [
    {
        'name': 'idle-culler',
        'scopes': [
            'list:users',
            'read:users:activity',
            'read:servers',
            'delete:servers',
        ],
        'services': ['idle-culler'],
    },
    {
        'name': 'collab-admin-service-role',
        'scopes': ['list:users', 'read:users', 'read:servers', 'shares', 'read:shares'],
        'services': ['collab-admin-service'],
    },
    {
        'name': 'user',
        'scopes': [
            'self',
            'access:servers!user',
            'servers!user',
            'read:servers!user',
            'delete:servers!user',
            'access:servers!server',
            'shares!user',
            'users:shares!user',
            'groups:shares!user',
            'read:shares!user',
            'read:groups:shares!user',
            'users:activity!user',
            'read:users:activity!user',
            'read:users!user',
            'read:users:name',
            'read:users:groups!user',
            'read:groups:name',
            'tokens!user',
            'read:tokens!user',
            'access:services!service=collab-admin-service',
        ],
    },
]


# ──────────────────────────────────────────────
# Логирование
# ──────────────────────────────────────────────

c.JupyterHub.log_level = 'DEBUG'