from nativeauthenticator import NativeAuthenticator
from dockerspawner import DockerSpawner

c.JupyterHub.authenticator_class = NativeAuthenticator
c.JupyterHub.spawner_class = DockerSpawner
c.JupyterHub.log_level = 'DEBUG'
c.JupyterHub.hub_ip = '0.0.0.0'
c.JupyterHub.spawner = DockerSpawner


c.DockerSpawner.network_name = 'jupyter-network'
c.DockerSpawner.remove = True

c.Spawner.notebook_dir = "/home/jovyan"
c.DockerSpawner.image = "jupyterlab-custom-image"

c.GenericOAuthenticator.enable_auth_state = True

c.Authenticator.admin_users = {'root'}

c.NativeAuthenticator.open_signup = True
c.Authenticator.allow_all = True
c.Spawner.start_timeout = 120 

c.JupyterHub.logo_file = '/etc/jupyterhub/GazpromLogo.png'

#c.DockerSpawner.volumes = {
#    '/jupyterhub_shared_data': {  # Путь на хосте
#        'bind': '/home/jovyan/work/shared',  # Путь внутри контейнера
#        'mode': 'rw'  # Режим доступа (чтение/запись)
#    }
    # Другие тома (если есть)
#}

c.DockerSpawner.volumes = {
    '/mnt/shared': {'bind': '/home/jovyan/shared', 'mode': 'rw'}
}

