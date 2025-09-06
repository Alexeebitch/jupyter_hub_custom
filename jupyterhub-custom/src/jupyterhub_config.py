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
c.JupyterHub.ssl_key = '/etc/jupyterhub/secrets/ssl.key'
c.JupyterHub.ssl_cert = '/etc/jupyterhub/secrets/ssl.crt'

# Файл для логотипа
c.JupyterHub.logo_file = '/etc/jupyterhub/avsv.svg'

# Разрешение пошарить ноутбуки другим пользователям
c.JupyterHub.load_roles = [
    {
        'name': 'user',
        'scopes': ['self', 'access:servers'],
    }
]