# Указываем базовый образ
FROM jupyterhub/jupyterhub:5

# Создаем общую папку - НЕ РАБОТАЕТ
RUN mkdir -m 777 RUN /mnt/shared

# Устанавливаем poetry
RUN pip install --no-cache poetry

# Монтируем залоченные зависимости через poetry
COPY pyproject.toml poetry.lock poetry.toml /

# Копируем картинку
COPY avsv.svg /etc/jupyterhub/avsv.svg

# Копируем сертификат и ключ SSL
COPY secrets/ /etc/jupyterhub/secrets/
#COPY secrets/ssl.crt /etc/jupyterhub/secrets/ssl.key

# Устанавливаем зависимости через poetry
RUN poetry install 