FROM jupyterhub/jupyterhub:5

# Создаем общую папку с корректными правами НЕ РАБОТАЕТ
RUN mkdir -p /mnt/shared && chmod 777 /mnt/shared

# Устанавливаем poetry (фиксированная версия для стабильности)
RUN pip install --no-cache "poetry==2.1.1"

# Копируем только файлы зависимостей
COPY pyproject.toml poetry.lock ./

# Устанавливаем зависимости без виртуального окружения (оптимизация для контейнера)
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

# Копируем остальные файлы (разделено для кэширования слоев)
COPY ./data/avsv.svg /etc/jupyterhub/avsv.svg
COPY secrets/ /etc/jupyterhub/secrets/
COPY ./src/jupyterhub_config.py /srv/jupyterhub/jupyterhub_config.py

# Очистка кэша для уменьшения размера образа
RUN rm -rf /root/.cache/pip