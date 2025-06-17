FROM jupyterhub/jupyterhub:5

RUN mkdir -m 777 RUN /mnt/shared

RUN pip install --no-cache poetry

COPY pyproject.toml poetry.lock poetry.toml /

COPY GazpromLogo.png /etc/jupyterhub/GazpromLogo.png

RUN poetry install