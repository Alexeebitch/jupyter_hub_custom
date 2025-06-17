FROM jupyter/base-notebook:x86_64-ubuntu-22.04

USER root
# Устанавливаем системные зависимости
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

USER jovyan

# Создаём общую директорию
RUN mkdir -p /home/jovyan/shared

# Изменяем владельца директории
RUN chown -R 1000:100 /home/jovyan/shared

# Устанавливаем права доступа
RUN chmod -R 777 /home/jovyan/shared

# Обновление версии pip
RUN pip install --upgrade pip

# Установка расширений и зависимостей
RUN pip install --no-cache-dir \
# Установка русского языкового пакета
jupyterlab-language-pack-ru-RU \
# Установка пакета для просмотра переменных
lckr_jupyterlab_variableinspector \
#  Установка formmatter + библиотеки для форматирования
black \
isort \
jupyterlab-code-formatter \
# Установка расширения для времени выполнения
jupyterlab-execute-time \
# Установка расширения git
jupyterlab-git \
# Латех
jupyterlab-latex \
#Установка тем
catppuccin-jupyterlab jupyterthemes \
# Расширение для просмотра Excel/CSV
jupyterlab-spreadsheet \
# Расширение для работы с S3
#jupyterlab-s3-browser \
#jupydrive-s3 \
# Расширерие для более удобного отображения папок
jupyterlab-unfold

# Копирование файла конфигурации
COPY jupyter_lab_config.py /etc/jupyter/

# Копирование файла настроек по умолчанию
COPY overrides.json /opt/conda/share/jupyter/lab/settings/overrides.json

#RUN jupyter lab build