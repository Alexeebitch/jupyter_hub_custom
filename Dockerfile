FROM jupyterhub/jupyterhub:5

RUN pip install --no-cache poetry

COPY pyproject.toml poetry.lock poetry.toml /

RUN poetry install

#COPY jupyterhub_config.py /srv/jupyterhub/jupyterhub_config.py
