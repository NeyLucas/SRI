"""
Geração de relatório PDF do SRI.
Segue o layout de referência: logo SRI, título, cards de resumo,
tabela de lançamentos, assinatura do Supervisor de TI.
"""

import os
from datetime import datetime

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, Image as RLImage
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

from sri.database import repository as repo
from sri.utils.helpers import (
    formatar_moeda, mes_ano_para_extenso, get_icone_path
)


# Cores do layout
AZUL_ESCURO = HexColor("#1B2A6B")
AMARELO = HexColor("#FFD700")
CINZA_HEADER = HexColor("#2D3436")
CINZA_CLARO = HexColor("#F5F5F5")
CINZA_BORDA = HexColor("#E0E0E0")
BRANCO = HexColor("#FFFFFF")
VERMELHO_DESTAQUE = HexColor("#E53935")


def gerar_pdf(mes_ano, filepath):
    """Gera o relatório PDF de um mês.
    
    Args:
        mes_ano: Mês no formato 'YYYY-MM'
        filepath: Caminho completo do arquivo PDF de saída
    """
    # Dados
    lancamentos = repo.listar_lancamentos_mes(mes_ano, apenas_finalizados=True)
    resumo = repo.obter_resumo_mes(mes_ano)
    mes_extenso = mes_ano_para_extenso(mes_ano)

    # Criar documento
    doc = SimpleDocTemplate(
        filepath,
        pagesize=landscape(A4),
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=15 * mm,
        bottomMargin=20 * mm,
    )

    # Estilos
    styles = getSampleStyleSheet()

    style_titulo = ParagraphStyle(
        'TituloPDF',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        textColor=CINZA_HEADER,
        alignment=TA_RIGHT,
        spaceAfter=2 * mm,
    )

    style_periodo = ParagraphStyle(
        'PeriodoPDF',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=CINZA_HEADER,
        alignment=TA_RIGHT,
        spaceAfter=5 * mm,
    )

    style_card_label = ParagraphStyle(
        'CardLabel',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        textColor=HexColor("#757575"),
    )

    style_card_valor = ParagraphStyle(
        'CardValor',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=CINZA_HEADER,
    )

    style_card_valor_destaque = ParagraphStyle(
        'CardValorDestaque',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=VERMELHO_DESTAQUE,
    )

    elements = []

    # =============================================
    # HEADER: Logo + Título
    # =============================================
    icone_path = get_icone_path()

    # Tabela para header: logo à esquerda, título à direita
    header_data = []

    if os.path.exists(icone_path):
        logo = RLImage(icone_path, width=50 * mm, height=20 * mm)
        titulo_p = Paragraph("Gestão de Custos de Impressão", style_titulo)
        periodo_p = Paragraph(f"Período: {mes_extenso}", style_periodo)

        from reportlab.platypus import KeepTogether
        header_data = [[logo, [titulo_p, periodo_p]]]
    else:
        titulo_p = Paragraph("Gestão de Custos de Impressão", style_titulo)
        periodo_p = Paragraph(f"Período: {mes_extenso}", style_periodo)
        header_data = [["", [titulo_p, periodo_p]]]

    header_table = Table(header_data, colWidths=[60 * mm, 197 * mm])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
    ]))
    elements.append(header_table)

    # Linha separadora amarela
    sep_data = [["" for _ in range(1)]]
    sep_table = Table(sep_data, colWidths=[257 * mm], rowHeights=[3])
    sep_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), AMARELO),
        ('LINEBELOW', (0, 0), (-1, -1), 0, AMARELO),
    ]))
    elements.append(sep_table)
    elements.append(Spacer(1, 10 * mm))

    # =============================================
    # ASSINATURA & CARDS DE RESUMO
    # =============================================
    style_assinatura_linha = ParagraphStyle(
        'AssinaturaLinha',
        fontName='Helvetica',
        fontSize=10,
        textColor=CINZA_HEADER,
        alignment=TA_CENTER,
    )

    style_assinatura_nome = ParagraphStyle(
        'AssinaturaNome',
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=CINZA_HEADER,
        alignment=TA_CENTER,
    )

    assinatura_data = [
        [""],
        [Paragraph("Supervisor de TI", style_assinatura_nome)],
    ]

    assinatura_table = Table(assinatura_data, colWidths=[65 * mm], rowHeights=[7 * mm, 6 * mm])
    assinatura_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('LINEBELOW', (0, 0), (0, 0), 1, CINZA_HEADER),
        ('TOPPADDING', (0, 1), (0, 1), 4),
        ('BOTTOMPADDING', (0, 1), (0, 1), 0),
    ]))

    cards_col_widths = [45 * mm, 45 * mm, 35 * mm, 45 * mm, 12 * mm, 75 * mm]
    cards_data = [
        [
            [Paragraph("IMPRESSORAS", style_card_label),
             Paragraph(formatar_moeda(resumo['total_impressoras']), style_card_valor)],
            [Paragraph("COMANDAS", style_card_label),
             Paragraph(formatar_moeda(resumo['total_comandas']), style_card_valor)],
            [Paragraph("TOTAL PÁGINAS", style_card_label),
             Paragraph(str(int(resumo['total_paginas'])), style_card_valor)],
            [Paragraph("CUSTO TOTAL DO MÊS", style_card_label),
             Paragraph(formatar_moeda(resumo['total_geral']), style_card_valor_destaque)],
            "",
            assinatura_table
        ]
    ]

    cards_table = Table(cards_data, colWidths=cards_col_widths)
    cards_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (3, 0), 'TOP'),
        ('VALIGN', (5, 0), (5, 0), 'BOTTOM'),
        ('BOX', (0, 0), (0, 0), 0.5, CINZA_BORDA),
        ('BOX', (1, 0), (1, 0), 0.5, CINZA_BORDA),
        ('BOX', (2, 0), (2, 0), 0.5, CINZA_BORDA),
        ('BOX', (3, 0), (3, 0), 0.5, VERMELHO_DESTAQUE),
        ('LEFTPADDING', (0, 0), (3, 0), 8),
        ('RIGHTPADDING', (0, 0), (3, 0), 8),
        ('TOPPADDING', (0, 0), (3, 0), 6),
        ('BOTTOMPADDING', (0, 0), (3, 0), 8),
    ]))
    elements.append(cards_table)
    elements.append(Spacer(1, 15 * mm))

    # =============================================
    # TABELA DE LANÇAMENTOS
    # =============================================
    style_header_cell = ParagraphStyle(
        'HeaderCell',
        fontName='Helvetica-Bold',
        fontSize=7.5,
        textColor=HexColor("#636E72"),
        spaceAfter=0,
    )

    style_cell = ParagraphStyle(
        'Cell',
        fontName='Helvetica',
        fontSize=8,
        textColor=CINZA_HEADER,
        spaceAfter=0,
    )

    # Cabeçalho
    headers = [
        Paragraph("TIPO", style_header_cell),
        Paragraph("DESCRIÇÃO / MODELO", style_header_cell),
        Paragraph("TIPO CONSUMO", style_header_cell),
        Paragraph("SETOR", style_header_cell),
        Paragraph("SÉRIE", style_header_cell),
        Paragraph("L. ANTERIOR", style_header_cell),
        Paragraph("L. ATUAL", style_header_cell),
        Paragraph("CONSUMO", style_header_cell),
        Paragraph("CUSTO (R$)", style_header_cell),
    ]

    table_data = [headers]

    for lanc in lancamentos:
        if lanc['tipo'] == 'consumo':
            tipo = "Consumo"
            descricao = lanc.get('impressora_nome', '-')
            tipo_consumo = "-"
            setor = lanc.get('setor', '-')
            serie = lanc.get('codigo_serie', '-')
            l_anterior = str(lanc.get('leitura_anterior', '-'))
            l_atual = str(lanc.get('leitura_atual', '-'))
            consumo = str(lanc.get('diferenca_paginas', '-'))
        else:
            tipo = "Comanda"
            descricao = lanc.get('nome_comanda', '-')
            tipo_consumo = lanc.get('tipo_consumo', '-')
            setor = lanc.get('setor', '-')
            serie = "-"
            l_anterior = "-"
            l_atual = "-"
            consumo = "-"

        custo = formatar_moeda(lanc['valor'])

        row = [
            Paragraph(tipo, style_cell),
            Paragraph(descricao, style_cell),
            Paragraph(tipo_consumo, style_cell),
            Paragraph(setor, style_cell),
            Paragraph(serie, style_cell),
            Paragraph(l_anterior, style_cell),
            Paragraph(l_atual, style_cell),
            Paragraph(consumo, style_cell),
            Paragraph(custo, style_cell),
        ]
        table_data.append(row)

    col_widths = [25 * mm, 60 * mm, 35 * mm, 35 * mm, 25 * mm,
                  20 * mm, 20 * mm, 17 * mm, 20 * mm]

    data_table = Table(table_data, colWidths=col_widths, repeatRows=1)

    table_style = [
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), BRANCO),
        ('TEXTCOLOR', (0, 0), (-1, 0), HexColor("#636E72")),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 7.5),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),

        # Linhas separadoras
        ('LINEBELOW', (0, 0), (-1, 0), 1, CINZA_BORDA),

        # Células de dados
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]

    # Linhas separadoras entre cada registro
    for i in range(1, len(table_data)):
        table_style.append(('LINEBELOW', (0, i), (-1, i), 0.5, CINZA_BORDA))

    # Alternância de cor (zebra)
    for i in range(1, len(table_data)):
        if i % 2 == 0:
            table_style.append(('BACKGROUND', (0, i), (-1, i), CINZA_CLARO))

    data_table.setStyle(TableStyle(table_style))
    elements.append(data_table)

    # =============================================
    # GERAR PDF
    # =============================================
    def add_page_info(canvas, doc):
        """Adiciona informações de página no rodapé."""
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(HexColor("#999999"))

        # Data de geração
        data_geracao = datetime.now().strftime("%d/%m/%Y, %H:%M")
        canvas.drawString(20 * mm, 10 * mm, data_geracao)

        # Título no topo central
        canvas.drawCentredString(
            landscape(A4)[0] / 2, landscape(A4)[1] - 10 * mm,
            f"Relatório de Impressoras (SRI) - {mes_extenso}"
        )

        # Número da página
        canvas.drawRightString(
            landscape(A4)[0] - 20 * mm, 10 * mm,
            f"{doc.page}/{doc.page}"
        )
        canvas.restoreState()

    doc.build(elements, onFirstPage=add_page_info, onLaterPages=add_page_info)
