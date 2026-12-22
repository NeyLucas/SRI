"""
Script de build do SRI — Gera executável Windows com PyInstaller.
"""

import subprocess
import sys
import os


def build():
    """Gera o executável do SRI usando PyInstaller."""
    # Caminho base do projeto
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # Caminhos de assets
    logo_path = os.path.join(base_dir, "assets", "logo-sri.png")

    # Comando PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        #"--onedir",
        "--onefile",
        "--windowed",
        "--name", "SRI",
        # Adicionar assets e pasta web
        "--add-data", f"{logo_path};assets",
        "--add-data", f"{os.path.join(base_dir, 'web')};web",
        # Ícone do executável (se existir .ico)
        "--icon", "assets/app-icon.ico",
        # Imports ocultos necessários
        "--hidden-import", "eel",
        "--hidden-import", "reportlab",
        "--hidden-import", "openpyxl",
        # Coletar pacotes completos
        "--collect-all", "eel",
        # Entrada
        os.path.join(base_dir, "main.py"),
    ]

    print("=" * 60)
    print("SRI — Gerando executável...")
    print("=" * 60)
    print(f"Comando: {' '.join(cmd)}")
    print()

    result = subprocess.run(cmd, cwd=base_dir)

    if result.returncode == 0:
        print()
        print("=" * 60)
        print("Executável gerado com sucesso!")
        print(f"   Localização: {os.path.join(base_dir, 'dist', 'SRI.exe')}")
        print("=" * 60)
    else:
        print()
        print("=" * 60)
        print("❌ Erro ao gerar o executável.")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    build()
