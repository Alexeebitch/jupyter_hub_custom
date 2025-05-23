FROM jupyterhub/jupyterhub:5

RUN pip install --no-cache poetry

COPY pyproject.toml poetry.lock poetry.toml /

COPY GazpromLogo.png /etc/jupyterhub/GazpromLogo.png

RUN poetry install