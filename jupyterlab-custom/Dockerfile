# Базовый образ (можно выбрать другой, например, jupyter/scipy-notebook)
#FROM jupyter/base-notebook:latest

#COPY jupyter_lab_config.py /etc/jupyter/jupyter_lab_config.py

#RUN pip install --upgrade pip

#RUN pip install --upgrade \
    #jupyterlab notebook jupyterthemes

#RUN pip install --no-cache-dir \
    #numpy pandas matplotlib

#RUN pip install --no-cache-dir \
#    jupyterlab-drawio jupyterlab_execute_time jupyterlab-spreadsheet-editor jlab-enhanced-cell-toolbar jupyterlab-play-cell-button

#RUN jupyter labextension install @jupyter-widgets/jupyterlab-manager

#RUN jupyter lab build

#ENV JUPYTER_ENABLE_LAB=yes
FROM jupyter/base-notebook:latest

RUN pip install --upgrade \
    jupyterlab==4.1.6 \
    jupyterlab-code-formatter \
    jupyterlab-execute-time \
    jupyter-resource-usage \
    jupyterlab-materialdarker \
    python-lsp-server[all] \
    ipympl \
    plotly \
    matplotlib \
    seaborn \
    sympy \
    pandas \
    jupyterlab-latex \
    jupyterlab-lsp==5.1.0 \
    jlab-enhanced-cell-toolbar \
    codeium-jupyter
    #jupyterlab_play_cell_button
    #jupyterlab-cell-toolbar
    #jupyterlab-drawio

# Включаем расширения
RUN jupyter labextension install \
    @jupyter-widgets/jupyterlab-manager \
    @jupyterlab/toc \
    @ryantam626/jupyterlab_code_formatter \
    @jupyterlab/server-proxy \
    @jupyterlab/execute-time \
    @jupyterlab/debugger \
    @jupyterlab/git \
    @jupyterlab/cell-toolbar-extension

RUN jupyter labextension enable \
    jupyterlab-cell-toolbar

# Настройка темы и интерфейса
COPY jupyter_lab_config.py /etc/jupyter/

# Фикс прав
USER root
RUN chown -R jovyan:users /home/jovyan
USER jovyan

RUN jupyter lab build

# Дополнительные пакеты
#RUN conda install -y -c conda-forge \
#    matplotlib \
#    seaborn \
#    plotly \
#    sympy \
#    latexmk 
    #jupyterlab-lsp