import os
from nativeauthenticator import NativeAuthenticator
from dockerspawner import DockerSpawner


# Настройки аутентификатора
c.JupyterHub.authenticator_class = NativeAuthenticator
c.Authenticator.admin_users = {'root'}
c.NativeAuthenticator.open_signup = False
c.Authenticator.allow_all = True


# Настрройки spawner
network_name = os.environ.get('DOCKER_NETWORK_NAME', 'jupyter-network')
c.DockerSpawner.network_name = network_name
c.Spawner.notebook_dir = "/home/jovyan"
c.Spawner.start_timeout = 120 
c.JupyterHub.spawner_class = DockerSpawner
c.JupyterHub.spawner = DockerSpawner
c.DockerSpawner.remove = False
c.DockerSpawner.image = "jupyterlab-custom-image"


# Дебаг
c.JupyterHub.log_level = 'DEBUG'


# Разобраться, без этого не работает jupyterlab ВАЖНО!
c.JupyterHub.hub_ip = '0.0.0.0'


# Шифрование
#c.JupyterHub.ssl_key = '/etc/jupyterhub/secrets/ssl.key'
#c.JupyterHub.ssl_cert = '/etc/jupyterhub/secrets/ssl.crt'


# Файл для логотипа
c.JupyterHub.logo_file = '/etc/jupyterhub/avsv.svg'


c.JupyterHub.default_url = '/hub/home'
c.JupyterHub.redirect_to_server = False


# Сервис для создания общих серверов (доступен только админам)
#c.JupyterHub.services = [
#    {
#        "name": "collab-admin-service",
#        "url": "http://collab-admin-service:9000",
#        "oauth_no_confirm": True,
#    }
#]

c.JupyterHub.services = [
    {
        "name": "collab-admin-service",
        "url": "http://127.0.0.1:9000",          # ← добавить это
        "command": ["python3", "-m", "uvicorn", "collab_admin.app:app",
                    "--host", "127.0.0.1", "--port", "9000"],
        "environment": {"PYTHONPATH": "/srv/jupyterhub"},  # ← и путь исправить
        "oauth_no_confirm": True,
    }
]

# Роли для пользователей и админа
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

            # свои сервера
            "access:servers!user",
            "servers!user",
            "read:servers!user",
            "delete:servers!user",

            # КРИТИЧНО: доступ к серверам, на которые выдан share
            "access:servers!server",

            # работа с shares для своих серверов
            "shares!user",
            "users:shares!user",
            "groups:shares!user",
            "read:shares!user",
            "read:groups:shares!user",

            # активность и базовая инфа
            "users:activity!user",
            "read:users:activity!user",
            "read:users!user",
            "read:users:name",
            "read:users:groups!user",
            "read:groups:name",

            # токены
            "tokens!user",
            "read:tokens!user",
        ],
    },
]

