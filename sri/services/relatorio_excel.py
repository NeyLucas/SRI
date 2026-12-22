"""
Geração de relatório Excel do SRI.
Segue o layout de referência: seções de Impressoras e Comandas com subtotais.
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter

from sri.database import repository as repo
from sri.utils.helpers import formatar_moeda_simples, mes_ano_para_extenso


# Estilos
FONT_TITULO = Font(name='Calibri', size=14, bold=True, color='1B2A6B')
FONT_SUBTITULO = Font(name='Calibri', size=11, bold=False, color='333333')
FONT_SECAO = Font(name='Calibri', size=11, bold=True, color='1B2A6B')
FONT_HEADER = Font(name='Calibri', size=10, bold=True, color='333333')
FONT_DADOS = Font(name='Calibri', size=10, color='333333')
FONT_SUBTOTAL = Font(name='Calibri', size=10, bold=True, color='1B2A6B')
FONT_TOTAL = Font(name='Calibri', size=12, bold=True, color='E53935')

FILL_HEADER = PatternFill(start_color='F5F5F5', end_color='F5F5F5', fill_type='solid')
FILL_TOTAL = PatternFill(start_color='FFF9C4', end_color='FFF9C4', fill_type='solid')

BORDER_THIN = Border(
    left=Side(style='thin', color='D0D0D0'),
    right=Side(style='thin', color='D0D0D0'),
    top=Side(style='thin', color='D0D0D0'),
    bottom=Side(style='thin', color='D0D0D0'),
)

ALIGN_LEFT = Alignment(horizontal='left', vertical='center')
ALIGN_RIGHT = Alignment(horizontal='right', vertical='center')
ALIGN_CENTER = Alignment(horizontal='center', vertical='center')


def gerar_excel(mes_ano, filepath):
    """Gera o relatório Excel de um mês.
    
    Args:
        mes_ano: Mês no formato 'YYYY-MM'
        filepath: Caminho completo do arquivo Excel de saída
    """
    # Dados
    lancamentos = repo.listar_lancamentos_mes(mes_ano, apenas_finalizados=True)
    resumo = repo.obter_resumo_mes(mes_ano)

    # Separar por tipo
    impressoras = [l for l in lancamentos if l['tipo'] == 'consumo']
    comandas = [l for l in lancamentos if l['tipo'] == 'comanda']

    wb = Workbook()
    ws = wb.active
    ws.title = "Relatório de Impressoras"

    # Larguras das colunas
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 20
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 12
    ws.column_dimensions['E'].width = 12
    ws.column_dimensions['F'].width = 12
    ws.column_dimensions['G'].width = 14

    row = 1

    # =============================================
    # HEADER
    # =============================================
    ws.merge_cells(f'A{row}:G{row}')
    cell = ws.cell(row=row, column=1, value="RELATÓRIO DE IMPRESSORAS - SRI")
    cell.font = FONT_TITULO
    row += 1

    ws.merge_cells(f'A{row}:G{row}')
    cell = ws.cell(row=row, column=1, value=f"Mês: {mes_ano}")
    cell.font = FONT_SUBTITULO
    row += 2

    # =============================================
    # SEÇÃO: IMPRESSORAS
    # =============================================
    ws.merge_cells(f'A{row}:G{row}')
    cell = ws.cell(row=row, column=1, value="CONSUMO")
    cell.font = FONT_SECAO
    row += 1

    # Header da tabela de impressoras
    headers_imp = ["Nome", "Série", "Setor", "Anterior", "Atual", "Diferença", "Custo (R$)"]
    for col, header in enumerate(headers_imp, 1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.border = BORDER_THIN
        cell.alignment = ALIGN_LEFT if col <= 3 else ALIGN_RIGHT
    row += 1

    # Dados das impressoras
    subtotal_impressoras = 0
    for imp in impressoras:
        nome = imp.get('impressora_nome', '-')
        serie = imp.get('codigo_serie', '-')
        setor = imp.get('setor', '-')
        anterior = imp.get('leitura_anterior', 0)
        atual = imp.get('leitura_atual', 0)
        diferenca = imp.get('diferenca_paginas', 0)
        custo = imp.get('valor', 0)
        subtotal_impressoras += custo

        dados = [nome, serie, setor, anterior, atual, diferenca, custo]
        for col, valor in enumerate(dados, 1):
            cell = ws.cell(row=row, column=col, value=valor)
            cell.font = FONT_DADOS
            cell.border = BORDER_THIN
            if col <= 3:
                cell.alignment = ALIGN_LEFT
            else:
                cell.alignment = ALIGN_RIGHT
            # Formatar valores monetários
            if col == 7:
                cell.number_format = '#,##0.00'
        row += 1

    # Subtotal impressoras
    cell_label = ws.cell(row=row, column=6, value="Subtotal:")
    cell_label.font = FONT_SUBTOTAL
    cell_label.alignment = ALIGN_RIGHT
    cell_valor = ws.cell(row=row, column=7, value=subtotal_impressoras)
    cell_valor.font = FONT_SUBTOTAL
    cell_valor.alignment = ALIGN_RIGHT
    cell_valor.number_format = '#,##0.00'
    row += 2

    # =============================================
    # SEÇÃO: COMANDAS
    # =============================================
    ws.merge_cells(f'A{row}:G{row}')
    cell = ws.cell(row=row, column=1, value="COMANDAS")
    cell.font = FONT_SECAO
    row += 1

    # Header da tabela de comandas
    headers_cmd = ["Nome", "Tipo Consumo", "Setor", "Valor (R$)"]
    for col, header in enumerate(headers_cmd, 1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.border = BORDER_THIN
        cell.alignment = ALIGN_LEFT if col <= 3 else ALIGN_RIGHT
    row += 1

    # Dados das comandas
    subtotal_comandas = 0
    for cmd in comandas:
        nome = cmd.get('nome_comanda', '-')
        tipo_consumo = cmd.get('tipo_consumo', '-')
        setor = cmd.get('setor', '-')
        valor = cmd.get('valor', 0)
        subtotal_comandas += valor

        dados = [nome, tipo_consumo, setor, valor]
        for col, val in enumerate(dados, 1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.font = FONT_DADOS
            cell.border = BORDER_THIN
            if col <= 3:
                cell.alignment = ALIGN_LEFT
            else:
                cell.alignment = ALIGN_RIGHT
            if col == 4:
                cell.number_format = '#,##0.00'
        row += 1

    # Subtotal comandas
    cell_label = ws.cell(row=row, column=3, value="Subtotal:")
    cell_label.font = FONT_SUBTOTAL
    cell_label.alignment = ALIGN_RIGHT
    cell_valor = ws.cell(row=row, column=4, value=subtotal_comandas)
    cell_valor.font = FONT_SUBTOTAL
    cell_valor.alignment = ALIGN_RIGHT
    cell_valor.number_format = '#,##0.00'
    row += 2

    # =============================================
    # TOTAL GERAL
    # =============================================
    ws.merge_cells(f'A{row}:C{row}')
    cell_label = ws.cell(row=row, column=1, value="TOTAL GERAL:")
    cell_label.font = FONT_TOTAL
    cell_label.alignment = ALIGN_LEFT

    total_geral = subtotal_impressoras + subtotal_comandas

    ws.merge_cells(f'D{row}:G{row}')
    cell_valor = ws.cell(row=row, column=4, value=f"R$ {total_geral:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    cell_valor.font = FONT_TOTAL
    cell_valor.alignment = ALIGN_LEFT

    # Fundo destacado no total
    for col in range(1, 8):
        ws.cell(row=row, column=col).fill = FILL_TOTAL

    # Salvar
    wb.save(filepath)
