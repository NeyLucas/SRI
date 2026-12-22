"""
Repositório de acesso a dados do SRI.
Contém todas as operações CRUD para impressoras, lançamentos e configurações.
"""

from sri.database.connection import get_connection


# ============================================================
# IMPRESSORAS
# ============================================================

def listar_impressoras(apenas_ativas=True):
    """Retorna lista de impressoras cadastradas."""
    conn = get_connection()
    if apenas_ativas:
        rows = conn.execute(
            "SELECT * FROM impressoras WHERE ativa = 1 ORDER BY nome"
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM impressoras ORDER BY nome"
        ).fetchall()
    return [dict(row) for row in rows]


def buscar_impressora(impressora_id):
    """Busca uma impressora pelo ID."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM impressoras WHERE id = ?", (impressora_id,)
    ).fetchone()
    return dict(row) if row else None


def adicionar_impressora(nome, codigo_serie, setor):
    """Adiciona uma nova impressora."""
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO impressoras (nome, codigo_serie, setor) VALUES (?, ?, ?)",
        (nome, codigo_serie, setor),
    )
    conn.commit()
    return cursor.lastrowid


def atualizar_impressora(impressora_id, nome, codigo_serie, setor):
    """Atualiza os dados de uma impressora existente."""
    conn = get_connection()
    conn.execute(
        "UPDATE impressoras SET nome = ?, codigo_serie = ?, setor = ? WHERE id = ?",
        (nome, codigo_serie, setor, impressora_id),
    )
    conn.commit()


def excluir_impressora(impressora_id):
    """Exclui (soft delete) uma impressora."""
    conn = get_connection()
    conn.execute(
        "UPDATE impressoras SET ativa = 0 WHERE id = ?", (impressora_id,)
    )
    conn.commit()


# ============================================================
# LANÇAMENTOS
# ============================================================

def adicionar_lancamento(tipo, mes_ano, setor, valor, impressora_id=None,
                         nome_comanda=None, tipo_consumo=None,
                         leitura_anterior=None, leitura_atual=None,
                         diferenca_paginas=None, valor_pagina=None):
    """Adiciona um novo lançamento (consumo ou comanda)."""
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO lancamentos 
           (tipo, mes_ano, impressora_id, nome_comanda, tipo_consumo, setor,
            leitura_anterior, leitura_atual, diferenca_paginas, valor_pagina, valor)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (tipo, mes_ano, impressora_id, nome_comanda, tipo_consumo, setor,
         leitura_anterior, leitura_atual, diferenca_paginas, valor_pagina, valor),
    )
    conn.commit()
    return cursor.lastrowid


def listar_lancamentos_mes(mes_ano, apenas_finalizados=False):
    """Retorna todos os lançamentos de um mês específico."""
    conn = get_connection()
    if apenas_finalizados:
        rows = conn.execute(
            """SELECT l.*, i.nome as impressora_nome, i.codigo_serie, i.setor as impressora_setor
               FROM lancamentos l
               LEFT JOIN impressoras i ON l.impressora_id = i.id
               WHERE l.mes_ano = ? AND l.finalizado = 1
               ORDER BY l.tipo, l.id""",
            (mes_ano,),
        ).fetchall()
    else:
        rows = conn.execute(
            """SELECT l.*, i.nome as impressora_nome, i.codigo_serie, i.setor as impressora_setor
               FROM lancamentos l
               LEFT JOIN impressoras i ON l.impressora_id = i.id
               WHERE l.mes_ano = ?
               ORDER BY l.tipo, l.id""",
            (mes_ano,),
        ).fetchall()
    return [dict(row) for row in rows]


def listar_lancamentos_nao_finalizados(mes_ano):
    """Retorna lançamentos ainda não finalizados de um mês."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT l.*, i.nome as impressora_nome, i.codigo_serie, i.setor as impressora_setor
           FROM lancamentos l
           LEFT JOIN impressoras i ON l.impressora_id = i.id
           WHERE l.mes_ano = ? AND l.finalizado = 0
           ORDER BY l.tipo, l.id""",
        (mes_ano,),
    ).fetchall()
    return [dict(row) for row in rows]

def obter_leitura_mes_anterior(mes_ano, impressora_id):
    y, m = map(int, mes_ano.split('-'))
    m -= 1
    if m == 0:
        m = 12
        y -= 1
    prev_mes_ano = f"{y:04d}-{m:02d}"
    
    conn = get_connection()
    row = conn.execute(
        "SELECT leitura_atual FROM lancamentos WHERE mes_ano = ? AND impressora_id = ? AND tipo = 'consumo'",
        (prev_mes_ano, impressora_id)
    ).fetchone()
    
    return row['leitura_atual'] if row else None


def atualizar_lancamento(lancamento_id, **kwargs):
    """Atualiza campos de um lançamento existente."""
    conn = get_connection()
    campos_validos = [
        'tipo', 'mes_ano', 'impressora_id', 'nome_comanda', 'tipo_consumo',
        'setor', 'leitura_anterior', 'leitura_atual', 'diferenca_paginas',
        'valor_pagina', 'valor', 'finalizado'
    ]
    campos = []
    valores = []
    for campo, valor in kwargs.items():
        if campo in campos_validos:
            campos.append(f"{campo} = ?")
            valores.append(valor)

    if not campos:
        return

    valores.append(lancamento_id)
    sql = f"UPDATE lancamentos SET {', '.join(campos)} WHERE id = ?"
    conn.execute(sql, valores)
    conn.commit()


def excluir_lancamento(lancamento_id):
    """Exclui um lançamento pelo ID."""
    conn = get_connection()
    conn.execute("DELETE FROM lancamentos WHERE id = ?", (lancamento_id,))
    conn.commit()


def finalizar_lancamentos_mes(mes_ano):
    """Marca todos os lançamentos de um mês como finalizados (histórico)."""
    conn = get_connection()
    conn.execute(
        "UPDATE lancamentos SET finalizado = 1 WHERE mes_ano = ? AND finalizado = 0",
        (mes_ano,),
    )
    conn.commit()


def apagar_lancamentos_mes(mes_ano):
    """Apaga todos os lançamentos de um mês (finalizados ou não)."""
    conn = get_connection()
    conn.execute("DELETE FROM lancamentos WHERE mes_ano = ?", (mes_ano,))
    conn.commit()

def apagar_lancamentos_nao_finalizados(mes_ano):
    """Apaga apenas os lançamentos não finalizados de um mês."""
    conn = get_connection()
    conn.execute("DELETE FROM lancamentos WHERE mes_ano = ? AND finalizado = 0", (mes_ano,))
    conn.commit()

def restaurar_lancamentos(lancamentos_lista):
    """Restaura lançamentos previamente apagados (undo)."""
    conn = get_connection()
    for l in lancamentos_lista:
        # Usa REPLACE ou INSERT, mas como os IDs podem conflitar ou não importar,
        # vamos inserir um novo registro com os mesmos dados, ignorando o id antigo
        # ou forçando a inserção com o id antigo se quisermos (vamos inserir novo pra evitar erro de chave primária,
        # a menos que precisemos do mesmo id, mas como foram deletados, o ID antigo deve estar livre)
        conn.execute('''
            INSERT INTO lancamentos (
                id, tipo, mes_ano, impressora_id, nome_comanda, tipo_consumo,
                setor, leitura_anterior, leitura_atual, diferenca_paginas,
                valor_pagina, valor, finalizado, data_criacao
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            l.get('id'), l.get('tipo'), l.get('mes_ano'), l.get('impressora_id'),
            l.get('nome_comanda'), l.get('tipo_consumo'), l.get('setor'),
            l.get('leitura_anterior'), l.get('leitura_atual'), l.get('diferenca_paginas'),
            l.get('valor_pagina'), l.get('valor'), l.get('finalizado', 0), l.get('data_criacao')
        ))
    conn.commit()


def mes_ja_finalizado(mes_ano):
    """Verifica se um mês já possui lançamentos finalizados."""
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*) FROM lancamentos WHERE mes_ano = ? AND finalizado = 1",
        (mes_ano,),
    ).fetchone()
    return row[0] > 0


def listar_meses_com_historico():
    """Retorna lista de meses que possuem lançamentos finalizados."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT DISTINCT mes_ano FROM lancamentos 
           WHERE finalizado = 1 
           ORDER BY mes_ano DESC"""
    ).fetchall()
    return [row['mes_ano'] for row in rows]


def obter_resumo_mes(mes_ano):
    """Retorna resumo financeiro de um mês."""
    conn = get_connection()

    # Total impressoras
    row = conn.execute(
        """SELECT COALESCE(SUM(valor), 0) as total 
           FROM lancamentos WHERE mes_ano = ? AND tipo = 'consumo' AND finalizado = 1""",
        (mes_ano,),
    ).fetchone()
    total_impressoras = row['total']

    # Total comandas
    row = conn.execute(
        """SELECT COALESCE(SUM(valor), 0) as total 
           FROM lancamentos WHERE mes_ano = ? AND tipo = 'comanda' AND finalizado = 1""",
        (mes_ano,),
    ).fetchone()
    total_comandas = row['total']

    # Total páginas
    row = conn.execute(
        """SELECT COALESCE(SUM(diferenca_paginas), 0) as total 
           FROM lancamentos WHERE mes_ano = ? AND tipo = 'consumo' AND finalizado = 1""",
        (mes_ano,),
    ).fetchone()
    total_paginas = row['total']

    total_geral = total_impressoras + total_comandas

    return {
        'total_impressoras': total_impressoras,
        'total_comandas': total_comandas,
        'total_paginas': total_paginas,
        'total_geral': total_geral,
    }


# ============================================================
# CONFIGURAÇÕES
# ============================================================

def obter_valor_por_pagina():
    """Retorna o valor por página configurado."""
    conn = get_connection()
    row = conn.execute(
        "SELECT valor_por_pagina FROM configuracoes WHERE id = 1"
    ).fetchone()
    return row['valor_por_pagina'] if row else 0.03


def atualizar_valor_por_pagina(valor):
    """Atualiza o valor por página nas configurações."""
    conn = get_connection()
    conn.execute(
        "UPDATE configuracoes SET valor_por_pagina = ? WHERE id = 1",
        (valor,),
    )
    conn.commit()


# ============================================================
# LIMPEZA
# ============================================================

def limpar_banco_completo():
    """Remove apenas os lançamentos do banco, mantendo impressoras e configurações."""
    conn = get_connection()
    conn.execute("DELETE FROM lancamentos")
    conn.commit()
