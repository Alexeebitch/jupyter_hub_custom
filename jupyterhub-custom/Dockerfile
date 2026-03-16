FROM jupyterhub/jupyterhub:latest

RUN pip install --no-cache "poetry==2.1.1"

COPY pyproject.toml poetry.lock ./

RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

COPY ./data/avsv.svg /etc/jupyterhub/avsv.svg
#COPY secrets/ /etc/jupyterhub/secrets/ # секреты для HTTPS
COPY ./src/ /srv/jupyterhub/

RUN rm -rf /root/.cache/pip