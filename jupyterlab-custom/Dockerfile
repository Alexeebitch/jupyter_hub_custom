FROM quay.io/jupyter/minimal-notebook:latest

USER root

# Устанавливаем системные зависимости
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

USER jovyan

# Копируем файл с зависимостями
COPY ./src/requirements.txt* ./

# Установка расширений и зависимостей
RUN pip install --no-cache-dir --upgrade pip && \
if [ -f requirements.txt ]; then pip install --no-cache-dir -r requirements.txt; fi

# Копирование файла конфигурации
COPY ./src/jupyter_lab_config.py /etc/jupyter/

# Копирование файла настроек по умолчанию
COPY ./src/overrides.json /opt/conda/share/jupyter/lab/settings/overrides.json

# удаляем файл с зависимостями
RUN rm -f requirements.txt