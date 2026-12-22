"""
Gerenciamento de conexão SQLite para o SRI.
Implementa padrão singleton para garantir uma única conexão ativa e suporte a rede compartilhada.
"""

import sqlite3
import os
import sys
import shutil
from sri.utils.helpers import load_app_env

DB_NAME = "sri.db"
DEFAULT_NETWORK_DIR = ""
_connection = None
_actual_db_path = None


def get_base_path():
    """Retorna o caminho base do aplicativo, compatível com PyInstaller."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def resolve_db_path():
    """Determina o caminho do arquivo do banco de dados (rede compartilhada ou fallback local)."""
    global _actual_db_path
    if _actual_db_path is not None:
        return _actual_db_path

    load_app_env()

    # Verifica se há diretório configurado via variável de ambiente ou usa o padrão da rede
    configured_dir = os.environ.get("SRI_DB_DIR", DEFAULT_NETWORK_DIR).strip()

    # Tenta usar a pasta da rede
    if configured_dir:
        try:
            if not os.path.exists(configured_dir):
                os.makedirs(configured_dir, exist_ok=True)

            network_db_file = os.path.join(configured_dir, DB_NAME)

            # Se o banco não existir na rede ainda, tenta copiar do banco local padrão
            if not os.path.exists(network_db_file):
                local_fallback = os.path.join(get_base_path(), "data", DB_NAME)
                if os.path.exists(local_fallback):
                    shutil.copy2(local_fallback, network_db_file)

            _actual_db_path = network_db_file
            print(f"[SRI] Banco de dados conectado na rede: {_actual_db_path}")
            return _actual_db_path
        except Exception as e:
            print(f"[SRI] Aviso: Não foi possível acessar a pasta de rede '{configured_dir}': {e}")
            print("[SRI] Usando fallback local para a pasta data/...")

    # Fallback local
    local_dir = os.path.join(get_base_path(), "data")
    if not os.path.exists(local_dir):
        os.makedirs(local_dir, exist_ok=True)

    _actual_db_path = os.path.join(local_dir, DB_NAME)
    print(f"[SRI] Banco de dados conectado localmente: {_actual_db_path}")
    return _actual_db_path


def get_connection():
    """Retorna a conexão singleton com o banco de dados SQLite."""
    global _connection
    if _connection is None:
        db_path = resolve_db_path()

        # Conexão com timeout para aguardar concorrência multi-usuário em rede
        _connection = sqlite3.connect(db_path, timeout=30.0)
        _connection.row_factory = sqlite3.Row

        # Configurações essenciais para rede (SMB):
        # 1. busy_timeout aguarda até 30 segundos antes de retornar 'database is locked'
        _connection.execute("PRAGMA busy_timeout = 30000")

        # 2. journal_mode DELETE é seguro para rede (ao contrário do WAL, que falha no SMB)
        _connection.execute("PRAGMA journal_mode = DELETE")

        # 3. Habilita chaves estrangeiras
        _connection.execute("PRAGMA foreign_keys = ON")

    return _connection


def close_connection():
    """Fecha a conexão com o banco de dados."""
    global _connection, _actual_db_path
    if _connection is not None:
        try:
            _connection.close()
        except Exception:
            pass
        _connection = None


def get_db_path():
    """Retorna o caminho completo do arquivo do banco de dados atualmente em uso."""
    return resolve_db_path()

