from nativeauthenticator import NativeAuthenticator
from dockerspawner import DockerSpawner

# Настройки аутентификатора
c.JupyterHub.authenticator_class = NativeAuthenticator
c.GenericOAuthenticator.enable_auth_state = True
c.Authenticator.admin_users = {'root'}
c.NativeAuthenticator.open_signup = True
c.Authenticator.allow_all = True

# Настрройки spawner
c.Spawner.notebook_dir = "/home/jovyan"
c.Spawner.start_timeout = 120 
c.JupyterHub.spawner_class = DockerSpawner
c.JupyterHub.spawner = DockerSpawner
c.DockerSpawner.network_name = 'jupyter-network'
c.DockerSpawner.remove = True
c.DockerSpawner.image = "jupyterlab-custom-image"
c.DockerSpawner.volumes = {
    '/mnt/shared': {
        'bind': '/home/jovyan/shared', 'mode': 'rw'
        }
}

# Дебаг
c.JupyterHub.log_level = 'DEBUG'

# Разобраться, без этого не работает jupyterlab ВАЖНО!
c.JupyterHub.hub_ip = '0.0.0.0'

# Шифрование
c.JupyterHub.ssl_key = '/etc/jupyterhub/secrets/ssl.key'
c.JupyterHub.ssl_cert = '/etc/jupyterhub/secrets/ssl.crt'

# Файл для логотипа
c.JupyterHub.logo_file = '/etc/jupyterhub/avsv.svg'