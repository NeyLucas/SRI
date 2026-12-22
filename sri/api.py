import eel
import os
import sys
import json
from datetime import datetime
from sri.utils.helpers import (
    load_app_env,
    validar_leitura,
    validar_valor_monetario,
    mes_ano_para_extenso
)

load_app_env()

from sri.database import repository as repo
from sri.database.models import inicializar_banco
from sri.services.calculo import calcular_consumo
from sri.services.relatorio_pdf import gerar_pdf
from sri.services.relatorio_excel import gerar_excel


@eel.expose
def get_meses_disponiveis():
    """Retorna os meses de formatação YYYY-MM para carregar no UI."""
    agora = datetime.now()
    ano_atual = agora.year
    mes_atual = agora.month
    
    meses = []
    # 12 meses futuros e 12 passados (exemplo) ou apenas dinâmico
    for i in range(-12, 12):
        m = mes_atual + i
        a = ano_atual
        while m > 12:
            m -= 12
            a += 1
        while m < 1:
            m += 12
            a -= 1
        valor = f"{a:04d}-{m:02d}"
        label = mes_ano_para_extenso(valor)
        meses.append({"valor": valor, "label": label})
    
    # Ordenar decrescente
    meses.sort(key=lambda x: x["valor"], reverse=True)
    return meses


@eel.expose
def get_impressoras():
    return repo.listar_impressoras()


@eel.expose
def verificar_mes_finalizado(mes_ano):
    return repo.mes_ja_finalizado(mes_ano)

@eel.expose
def calcular_consumo_rascunho(imp_id, leitura_ant_str, leitura_atual_str):
    try:
        imp = repo.buscar_impressora(imp_id)
        if not imp:
            return {"sucesso": False, "erro": "Impressora não encontrada."}

        val_ant = int(leitura_ant_str) if leitura_ant_str else 0
        val_atual = int(leitura_atual_str) if leitura_atual_str else 0

        if val_atual < val_ant:
            return {"sucesso": False, "erro": "Leitura atual não pode ser menor que a anterior."}

        diferenca = val_atual - val_ant
        
        valor_pagina = repo.obter_valor_por_pagina()
        if not valor_pagina:
            valor_pagina = 0.0
            
        return {
            "sucesso": True,
            "dados": {
                "impressora_nome": imp['nome'],
                "codigo_serie": imp['codigo_serie'],
                "setor": imp['setor'],
                "diferenca_paginas": diferenca,
                "valor_pagina": valor_pagina,
                "valor": diferenca * valor_pagina
            }
        }
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}

@eel.expose
def salvar_relatorio_lote(mes_ano, lancamentos_lista):
    try:
        if repo.mes_ja_finalizado(mes_ano):
            return {"sucesso": False, "erro": "Este mês já possui um relatório finalizado no histórico."}
        
        for l in lancamentos_lista:
            if l.get('tipo') == 'consumo':
                repo.adicionar_lancamento(
                    tipo='consumo',
                    mes_ano=mes_ano,
                    impressora_id=l.get('impressora_id'),
                    setor=l.get('setor'),
                    valor=l.get('valor'),
                    leitura_anterior=l.get('leitura_anterior'),
                    leitura_atual=l.get('leitura_atual'),
                    diferenca_paginas=l.get('diferenca_paginas'),
                    valor_pagina=l.get('valor_pagina')
                )
            else:
                repo.adicionar_lancamento(
                    tipo='comanda',
                    mes_ano=mes_ano,
                    setor=l.get('setor'),
                    valor=l.get('valor'),
                    nome_comanda=l.get('nome_comanda'),
                    tipo_consumo=l.get('tipo_consumo')
                )
        
        # Após inserir todos os rascunhos, finaliza o mês (sem gerar o PDF diretamente, conforme solicitado)
        repo.finalizar_lancamentos_mes(mes_ano)
        
        return {"sucesso": True}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}


@eel.expose
def carregar_lancamentos(mes_ano):
    lancamentos = repo.listar_lancamentos_mes(mes_ano)
    return lancamentos


@eel.expose
def excluir_lancamento(lancamento_id):
    repo.excluir_lancamento(lancamento_id)
    return {"sucesso": True}


@eel.expose
def finalizar_mes(mes_ano):
    repo.finalizar_lancamentos_mes(mes_ano)
    return {"sucesso": True}


@eel.expose
def apagar_mes(mes_ano):
    # Usado apenas pelo administrador no Histórico
    repo.apagar_lancamentos_mes(mes_ano)
    return {"sucesso": True}

@eel.expose
def apagar_lancamentos_nao_finalizados(mes_ano):
    try:
        repo.apagar_lancamentos_nao_finalizados(mes_ano)
        return {"sucesso": True}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}

@eel.expose
def restaurar_lancamentos(lancamentos):
    try:
        repo.restaurar_lancamentos(lancamentos)
        return {"sucesso": True}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}

@eel.expose
def get_leitura_mes_anterior(mes_ano, impressora_id):
    return repo.obter_leitura_mes_anterior(mes_ano, impressora_id)

@eel.expose
def excluir_historico_mes(mes_ano):
    # A autorização agora é tratada pelo Modo Admin no frontend
    try:
        repo.apagar_lancamentos_mes(mes_ano)
        return {"sucesso": True}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}


# ==========================================
# HISTÓRICO
# ==========================================

@eel.expose
def get_meses_historico():
    meses = repo.listar_meses_com_historico()
    retorno = []
    for m in meses:
        retorno.append({"valor": m, "label": mes_ano_para_extenso(m)})
    return retorno


@eel.expose
def get_resumo_mes(mes_ano):
    return repo.obter_resumo_mes(mes_ano)


@eel.expose
def carregar_historico_mes(mes_ano):
    return repo.listar_lancamentos_mes(mes_ano, apenas_finalizados=True)





@eel.expose
def exportar_pdf(mes_ano, filepath):
    try:
        gerar_pdf(mes_ano, filepath)
        return {"sucesso": True}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}

@eel.expose
def imprimir_relatorio(mes_ano):
    import os
    import tempfile
    try:
        # Gera o PDF em um diretório temporário do SO
        temp_dir = tempfile.gettempdir()
        filename = f"relatorio_{mes_ano}.pdf"
        filepath = os.path.join(temp_dir, filename)
        
        gerar_pdf(mes_ano, filepath)
        
        # Abre o arquivo com o visualizador padrão (Chrome, Edge, Adobe, etc.)
        os.startfile(filepath)
        
        return {"sucesso": True}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}


@eel.expose
def exportar_excel(mes_ano, filepath):
    try:
        gerar_excel(mes_ano, filepath)
        return {"sucesso": True}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}

@eel.expose
def pedir_caminho_salvar(extensao, nome_arquivo):
    """Abre diálogo do sistema para salvar arquivo e retorna o caminho."""
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    filetypes = [("PDF files", "*.pdf")] if extensao == ".pdf" else [("Excel files", "*.xlsx")]
    filepath = filedialog.asksaveasfilename(
        defaultextension=extensao,
        filetypes=filetypes,
        initialfile=nome_arquivo
    )
    root.destroy()
    return filepath


# ==========================================
# CONFIGURAÇÕES
# ==========================================

@eel.expose
def salvar_impressora(nome, codigo, setor, imp_id=None):
    if not nome or not codigo or not setor:
        return {"sucesso": False, "erro": "Preencha todos os campos."}
    
    if imp_id:
        repo.atualizar_impressora(imp_id, nome, codigo, setor.upper())
    else:
        repo.adicionar_impressora(nome, codigo, setor.upper())
    
    return {"sucesso": True}


@eel.expose
def excluir_impressora(imp_id):
    repo.excluir_impressora(imp_id)
    return {"sucesso": True}


@eel.expose
def get_valor_pagina():
    return repo.obter_valor_por_pagina()


@eel.expose
def salvar_valor_pagina(valor_str):
    ok_val, val = validar_valor_monetario(valor_str)
    if not ok_val or val <= 0:
        return {"sucesso": False, "erro": "Valor inválido."}
    repo.atualizar_valor_por_pagina(val)
    return {"sucesso": True}


@eel.expose
def verificar_senha(senha):
    load_app_env()
    SENHA_ADMIN = os.environ.get("SENHA_ADMIN", "admin") # fallback para admin
    return {"sucesso": True, "valido": senha == SENHA_ADMIN}

@eel.expose
def limpar_banco(confirmacao):
    if confirmacao != "EXCLUIR":
        return {"sucesso": False, "erro": "Confirmação incorreta!"}
    
    repo.limpar_banco_completo()
    inicializar_banco()
    return {"sucesso": True}
