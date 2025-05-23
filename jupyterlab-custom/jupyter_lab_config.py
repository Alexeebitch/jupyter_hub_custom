c.JupyterLabApp.collaborative = True
c.JupyterLabApp.theme = "JupyterLab Material Darker"
c.ContentsManager.allow_hidden = True
c.ServerApp.root_dir = '/home/jovyan/work'

# Включение кнопок выполнения для каждой ячейки
c.NotebookApp.iopub_msg_rate_limit = 10000000
c.ExecuteTime.show_time = True

# Размер шрифта редактора кода (px)
c.JupyterLabApp.font_size = 14

# Шрифт интерфейса (используйте стандартные CSS-семейства)
c.JupyterLabApp.font_family = "'Fira Code', monospace"

# Масштабирование интерфейса (1.0 = 100%)
c.JupyterLabApp.display_scale = 1.2

# Включить кнопки выполнения для каждой ячейки
from jupyterlab.coreconfig import NotebookConfig
c.NotebookConfig.cell_toolbar = ["run-control", "tags"]

# Показывать время выполнения ячеек
c.ExecuteTime.show_time = True
c.ExecuteTime.position = "right"
