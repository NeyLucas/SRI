"""
SRI — Sistema de Relatórios de Impressoras
Entry point da aplicação (Eel version).
"""

import os
import sys
import eel
from sri.database.models import inicializar_banco

# Importar o api.py é necessário para registrar os @eel.expose
import sri.api


def resource_path(relative_path):
    """Obtém o caminho absoluto do recurso, compatível com PyInstaller."""
    try:
        # PyInstaller cria uma pasta temporária e guarda o caminho em _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


def main():
    # Garantir que o ícone na barra de tarefas seja o correto no Windows
    try:
        import ctypes
        myappid = 'sri.app.1'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except Exception:
        pass

    from sri.utils.helpers import load_app_env
    load_app_env()

    # 1. Inicializar banco de dados SQLite
    inicializar_banco()

    # 2. Inicializar o Eel com o caminho para a pasta 'web'
    web_dir = resource_path('web')
    eel.init(web_dir)

    # 3. Iniciar a interface gráfica (usa o Chrome ou Edge em modo janela de aplicativo)
    print("Iniciando SRI - Interface Web...")
    modos = ['chrome', 'edge', 'default']

    for modo in modos:
        try:
            print(f"Tentando iniciar interface com modo: '{modo}'...")
            if modo == 'default':
                eel.start('index.html', mode='default', port=0)
            else:
                eel.start(
                    'index.html',
                    size=(1024, 768),
                    mode=modo,
                    port=0, # auto-selecionar porta
                    cmdline_args=['--start-maximized']
                )
            break
        except Exception as e:
            print(f"Aviso: Modo '{modo}' indisponível ({e}). Tentando próximo modo...")


if __name__ == "__main__":
    main()
