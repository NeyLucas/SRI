"""
Utilitários gerais do SRI.
Funções de formatação de moeda, datas, meses, etc.
"""

from datetime import datetime
import locale
import os

# Mapeamento de número do mês para nome em português
MESES_PT = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",
}


def formatar_moeda(valor):
    """Formata um valor numérico como moeda brasileira (R$).
    
    Exemplo: 1234.56 → 'R$ 1.234,56'
    """
    if valor is None:
        return "R$ 0,00"
    # Formata com 2 casas decimais
    formatado = f"{valor:,.2f}"
    # Converte para formato brasileiro (troca , e .)
    formatado = formatado.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatado}"


def formatar_moeda_simples(valor):
    """Formata valor sem o prefixo R$.
    
    Exemplo: 1234.56 → '1.234,56'
    """
    if valor is None:
        return "0,00"
    formatado = f"{valor:,.2f}"
    formatado = formatado.replace(",", "X").replace(".", ",").replace("X", ".")
    return formatado


def mes_ano_atual():
    """Retorna o mês/ano atual no formato 'YYYY-MM'."""
    return datetime.now().strftime("%Y-%m")


def mes_ano_para_extenso(mes_ano):
    """Converte 'YYYY-MM' para 'Mês/Ano' por extenso.
    
    Exemplo: '2026-05' → 'Maio/2026'
    """
    try:
        ano, mes = mes_ano.split("-")
        nome_mes = MESES_PT.get(int(mes), "?")
        return f"{nome_mes}/{ano}"
    except (ValueError, AttributeError):
        return mes_ano


def mes_ano_para_label(mes_ano):
    """Converte 'YYYY-MM' para 'Mês / Ano' com espaçamento.
    
    Exemplo: '2026-05' → 'Maio / 2026'
    """
    try:
        ano, mes = mes_ano.split("-")
        nome_mes = MESES_PT.get(int(mes), "?")
        return f"{nome_mes} / {ano}"
    except (ValueError, AttributeError):
        return mes_ano


def gerar_lista_meses(quantidade=12):
    """Gera uma lista dos últimos N meses no formato 'YYYY-MM', incluindo o mês atual."""
    agora = datetime.now()
    meses = []
    for i in range(quantidade):
        mes = agora.month - i
        ano = agora.year
        while mes <= 0:
            mes += 12
            ano -= 1
        meses.append(f"{ano:04d}-{mes:02d}")
    return meses


def validar_leitura(valor_str):
    """Valida se o valor informado é um número inteiro positivo.
    
    Retorna (True, valor_int) ou (False, mensagem_erro).
    """
    try:
        valor = int(valor_str.strip())
        if valor < 0:
            return False, "A leitura deve ser um número positivo."
        return True, valor
    except (ValueError, AttributeError):
        return False, "Informe um número inteiro válido."


def validar_valor_monetario(valor_str):
    """Valida e converte um valor monetário (aceita vírgula ou ponto).
    
    Retorna (True, valor_float) ou (False, mensagem_erro).
    """
    try:
        # Aceita tanto vírgula quanto ponto como separador decimal
        valor_str = valor_str.strip().replace(",", ".")
        valor = float(valor_str)
        if valor < 0:
            return False, "O valor deve ser positivo."
        return True, valor
    except (ValueError, AttributeError):
        return False, "Informe um valor numérico válido."


def get_assets_path():
    """Retorna o caminho da pasta de assets."""
    import sys
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, "assets")


def get_icone_path():
    """Retorna o caminho do logotipo do SRI."""
    return os.path.join(get_assets_path(), "logo-sri.png")


def load_app_env():
    """Carrega o arquivo .env com prioridade: ao lado do .exe, embutido no PyInstaller ou raiz do projeto."""
    import sys
    from dotenv import load_dotenv

    paths_to_check = []
    # 1. Ao lado do executável (.exe)
    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(sys.executable)
        paths_to_check.append(os.path.join(exe_dir, '.env'))
        if hasattr(sys, '_MEIPASS'):
            paths_to_check.append(os.path.join(sys._MEIPASS, '.env'))

    # 2. Na raiz do projeto
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    paths_to_check.append(os.path.join(root_dir, '.env'))

    for p in paths_to_check:
        if os.path.exists(p):
            load_dotenv(dotenv_path=p, override=True)
            return p

    load_dotenv()
    return None
