from nativeauthenticator import NativeAuthenticator
from dockerspawner import DockerSpawner

c.JupyterHub.authenticator_class = NativeAuthenticator
c.JupyterHub.spawner_class = DockerSpawner
c.JupyterHub.log_level = 'DEBUG'
c.JupyterHub.hub_ip = '0.0.0.0'
c.JupyterHub.spawner = DockerSpawner


c.DockerSpawner.network_name = 'jupyter-network'
c.DockerSpawner.remove = True
c.DockerSpawner.volumes = {
    "jupyterhub-user-{username}": "/home/jovyan/work",
    "/shared": {
        "bind": "/home/jovyan/work/shared",
        "mode": "rw"  # чтение и запись
        }
    }
c.Spawner.notebook_dir = "/home/jovyan/work"
c.DockerSpawner.image = "jupyterlab-custom-image"

c.GenericOAuthenticator.enable_auth_state = True

c.Authenticator.admin_users = {'root'}

c.NativeAuthenticator.open_signup = True
c.Authenticator.allow_all = True
c.Spawner.start_timeout = 120 

c.JupyterHub.logo_file = '/etc/jupyterhub/GazpromLogo.png'