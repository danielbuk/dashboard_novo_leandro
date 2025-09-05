#!/usr/bin/env python3
"""
Script para debugar o cálculo do período anterior
"""

from datetime import datetime
import calendar

def debug_calculo_periodo():
    """Debug do cálculo do período anterior"""
    
    print("=== DEBUG CÁLCULO PERÍODO ANTERIOR ===\n")
    
    # Simular o cálculo para agosto 2025
    data_inicio = '01/08/2025'
    data_fim = '31/08/2025'
    
    print(f"Período atual: {data_inicio} a {data_fim}")
    
    # Converter datas para datetime
    data_inicio_dt = datetime.strptime(data_inicio, '%d/%m/%Y')
    data_fim_dt = datetime.strptime(data_fim, '%d/%m/%Y')
    
    print(f"Data início datetime: {data_inicio_dt}")
    print(f"Data fim datetime: {data_fim_dt}")
    
    # Calcular mês anterior
    if data_inicio_dt.month == 1:
        mes_anterior = 12
        ano_anterior = data_inicio_dt.year - 1
    else:
        mes_anterior = data_inicio_dt.month - 1
        ano_anterior = data_inicio_dt.year
    
    print(f"Mês anterior: {mes_anterior}/{ano_anterior}")
    
    # Calcular primeiro e último dia do mês anterior
    data_inicio_anterior = datetime(ano_anterior, mes_anterior, 1)
    ultimo_dia_mes = calendar.monthrange(ano_anterior, mes_anterior)[1]
    data_fim_anterior = datetime(ano_anterior, mes_anterior, ultimo_dia_mes)
    
    print(f"Início anterior: {data_inicio_anterior}")
    print(f"Fim anterior: {data_fim_anterior}")
    
    # Converter para string
    data_inicio_anterior_str = data_inicio_anterior.strftime('%d/%m/%Y')
    data_fim_anterior_str = data_fim_anterior.strftime('%d/%m/%Y')
    
    print(f"String início: {data_inicio_anterior_str}")
    print(f"String fim: {data_fim_anterior_str}")
    
    print(f"\nPeríodo anterior correto: {data_inicio_anterior_str} a {data_fim_anterior_str}")

if __name__ == '__main__':
    debug_calculo_periodo()
