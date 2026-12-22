"""
Serviço de cálculo de consumo de impressoras do SRI.
"""


def calcular_consumo(leitura_anterior, leitura_atual, valor_por_pagina):
    """Calcula o valor de consumo de uma impressora.
    
    Fórmula: (leitura_atual - leitura_anterior) × valor_por_pagina
    
    Args:
        leitura_anterior: Leitura do contador no mês anterior
        leitura_atual: Leitura do contador no mês atual
        valor_por_pagina: Valor cobrado por página impressa
        
    Returns:
        tuple: (diferenca_paginas, valor_consumo)
        
    Raises:
        ValueError: Se a leitura atual for menor que a anterior
    """
    if leitura_atual < leitura_anterior:
        raise ValueError(
            "A leitura atual não pode ser menor que a leitura anterior."
        )

    diferenca = leitura_atual - leitura_anterior
    valor = round(diferenca * valor_por_pagina, 2)

    return diferenca, valor
