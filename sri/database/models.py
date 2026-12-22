"""
Definição de tabelas e seed de dados iniciais do SRI.
"""

from sri.database.connection import get_connection


# DDL - Definição das tabelas
SQL_CREATE_IMPRESSORAS = """
CREATE TABLE IF NOT EXISTS impressoras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    codigo_serie TEXT NOT NULL,
    setor TEXT NOT NULL,
    ativa INTEGER DEFAULT 1
);
"""

SQL_CREATE_CONFIGURACOES = """
CREATE TABLE IF NOT EXISTS configuracoes (
    id INTEGER PRIMARY KEY,
    valor_por_pagina REAL NOT NULL DEFAULT 0.03
);
"""

SQL_CREATE_LANCAMENTOS = """
CREATE TABLE IF NOT EXISTS lancamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL CHECK(tipo IN ('consumo', 'comanda')),
    mes_ano TEXT NOT NULL,
    impressora_id INTEGER,
    nome_comanda TEXT,
    tipo_consumo TEXT,
    setor TEXT NOT NULL,
    leitura_anterior INTEGER,
    leitura_atual INTEGER,
    diferenca_paginas INTEGER,
    valor_pagina REAL,
    valor REAL NOT NULL,
    finalizado INTEGER DEFAULT 0,
    data_criacao TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (impressora_id) REFERENCES impressoras(id)
);
"""

# Impressoras iniciais de demonstração
IMPRESSORAS_INICIAIS = [
    ("Impressora Faturamento", "SN-DEMO-0001", "FATURAMENTO"),
    ("Impressora Recepção", "SN-DEMO-0002", "RECEPCAO"),
    ("Impressora Financeiro", "SN-DEMO-0003", "FINANCEIRO"),
    ("Impressora Compras", "SN-DEMO-0004", "COMPRAS"),
    ("Impressora Contabilidade", "SN-DEMO-0005", "CONTABILIDADE"),
]


def inicializar_banco():
    """Cria as tabelas e insere dados iniciais se necessário."""
    conn = get_connection()
    cursor = conn.cursor()

    # Criar tabelas
    cursor.execute(SQL_CREATE_IMPRESSORAS)
    cursor.execute(SQL_CREATE_CONFIGURACOES)
    cursor.execute(SQL_CREATE_LANCAMENTOS)

    # Seed: Configuração padrão (valor por página = 0.03)
    cursor.execute("SELECT COUNT(*) FROM configuracoes")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO configuracoes (id, valor_por_pagina) VALUES (1, 0.03)"
        )

    # Seed: Impressoras iniciais
    cursor.execute("SELECT COUNT(*) FROM impressoras")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO impressoras (nome, codigo_serie, setor) VALUES (?, ?, ?)",
            IMPRESSORAS_INICIAIS,
        )

    conn.commit()
