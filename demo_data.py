"""
Dados de demonstração para o Dashboard de Vendas PAG
Usado quando não é possível conectar ao banco Oracle
"""

import random
from datetime import datetime, timedelta

def generate_demo_data():
    """Gera dados de demonstração para o dashboard"""
    
    # Dados de vendedores
    vendedores = [
        {"CODUSUR": 33, "NOME_VENDEDOR": "LEONARDO MARINHO VALLADAO", "FATURAMENTO_LIQUIDO": 6032341.23, "CUSTO_LIQUIDO": 5429107.11, "TOTAL_PEDIDOS": 145, "POSITIVACAO": 28, "MIX_PRODUTOS": 89},
        {"CODUSUR": 66, "NOME_VENDEDOR": "LEANDRO FIALHO TRINDADE", "FATURAMENTO_LIQUIDO": 4560905.65, "CUSTO_LIQUIDO": 4211234.12, "TOTAL_PEDIDOS": 112, "POSITIVACAO": 24, "MIX_PRODUTOS": 76},
        {"CODUSUR": 6, "NOME_VENDEDOR": "ODINALDO SILVA DE ANDRADE", "FATURAMENTO_LIQUIDO": 1525598.23, "CUSTO_LIQUIDO": 1357274.98, "TOTAL_PEDIDOS": 67, "POSITIVACAO": 18, "MIX_PRODUTOS": 54},
        {"CODUSUR": 41, "NOME_VENDEDOR": "CARLOS EDUARDO SANTOS", "FATURAMENTO_LIQUIDO": 1287654.32, "CUSTO_LIQUIDO": 1158888.89, "TOTAL_PEDIDOS": 89, "POSITIVACAO": 22, "MIX_PRODUTOS": 61},
        {"CODUSUR": 63, "NOME_VENDEDOR": "MARIA FERNANDA OLIVEIRA", "FATURAMENTO_LIQUIDO": 987654.21, "CUSTO_LIQUIDO": 888888.79, "TOTAL_PEDIDOS": 56, "POSITIVACAO": 16, "MIX_PRODUTOS": 43},
        {"CODUSUR": 15, "NOME_VENDEDOR": "JOAO PEDRO SILVA", "FATURAMENTO_LIQUIDO": 876543.21, "CUSTO_LIQUIDO": 789888.89, "TOTAL_PEDIDOS": 45, "POSITIVACAO": 14, "MIX_PRODUTOS": 38},
        {"CODUSUR": 31, "NOME_VENDEDOR": "ANA CAROLINA COSTA", "FATURAMENTO_LIQUIDO": 765432.10, "CUSTO_LIQUIDO": 688888.89, "TOTAL_PEDIDOS": 38, "POSITIVACAO": 12, "MIX_PRODUTOS": 35},
        {"CODUSUR": 111, "NOME_VENDEDOR": "ROBERTO CARLOS LIMA", "FATURAMENTO_LIQUIDO": 654321.09, "CUSTO_LIQUIDO": 588888.98, "TOTAL_PEDIDOS": 34, "POSITIVACAO": 11, "MIX_PRODUTOS": 32},
        {"CODUSUR": 86, "NOME_VENDEDOR": "PATRICIA SANTOS", "FATURAMENTO_LIQUIDO": 543210.98, "CUSTO_LIQUIDO": 488888.88, "TOTAL_PEDIDOS": 29, "POSITIVACAO": 9, "MIX_PRODUTOS": 28},
        {"CODUSUR": 130, "NOME_VENDEDOR": "FERNANDO ALVES", "FATURAMENTO_LIQUIDO": 432109.87, "CUSTO_LIQUIDO": 388888.88, "TOTAL_PEDIDOS": 25, "POSITIVACAO": 8, "MIX_PRODUTOS": 25}
    ]
    
    # Dados de produtos
    produtos = [
        {"CODPROD": 1001, "PRODUTO": "HAMB MISTO ITFL GRA FILE 2,688KG", "FATURAMENTO_BRUTO": 1927838.71, "CUSTO_BRUTO": 1799876.54, "MARGEM_PERCENTUAL": 6.67},
        {"CODPROD": 1002, "PRODUTO": "BAT CONG 9MM UAI 7X2KG", "FATURAMENTO_BRUTO": 1701333.45, "CUSTO_BRUTO": 1511888.89, "MARGEM_PERCENTUAL": 11.15},
        {"CODPROD": 1003, "PRODUTO": "LING CALAB PERDIGAO 2,5KG", "FATURAMENTO_BRUTO": 1677061.23, "CUSTO_BRUTO": 1608888.89, "MARGEM_PERCENTUAL": 4.17},
        {"CODPROD": 1004, "PRODUTO": "BAT CONG 9MM MAIS BATATA 7X2KG", "FATURAMENTO_BRUTO": 1223668.05, "CUSTO_BRUTO": 1081888.89, "MARGEM_PERCENTUAL": 11.52},
        {"CODPROD": 1005, "PRODUTO": "LEITE CONDENSADO ITALAC 395G", "FATURAMENTO_BRUTO": 846481.30, "CUSTO_BRUTO": 764188.89, "MARGEM_PERCENTUAL": 9.70},
        {"CODPROD": 1006, "PRODUTO": "SALSICHA PERDIGAO 500G", "FATURAMENTO_BRUTO": 723456.78, "CUSTO_BRUTO": 651111.11, "MARGEM_PERCENTUAL": 10.00},
        {"CODPROD": 1007, "PRODUTO": "FRANGO CONGELADO BRF 1KG", "FATURAMENTO_BRUTO": 654321.09, "CUSTO_BRUTO": 588888.88, "MARGEM_PERCENTUAL": 10.00},
        {"CODPROD": 1008, "PRODUTO": "BATATA CONGELADA 2KG", "FATURAMENTO_BRUTO": 543210.98, "CUSTO_BRUTO": 488888.88, "MARGEM_PERCENTUAL": 10.00},
        {"CODPROD": 1009, "PRODUTO": "HAMBURGUER BEM BRASIL 500G", "FATURAMENTO_BRUTO": 432109.87, "CUSTO_BRUTO": 388888.88, "MARGEM_PERCENTUAL": 10.00},
        {"CODPROD": 1010, "PRODUTO": "SALAME ITALIANO 300G", "FATURAMENTO_BRUTO": 321098.76, "CUSTO_BRUTO": 288888.88, "MARGEM_PERCENTUAL": 10.00}
    ]
    
    # Dados de fornecedores (departamentos)
    fornecedores = [
        {"CODEPTO": 103, "FORNECEDOR": "BRF", "FATURAMENTO_BRUTO": 6207517.59, "CUSTO_BRUTO": 5586765.83, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 105, "FORNECEDOR": "BEM BRASIL", "FATURAMENTO_BRUTO": 5383854.70, "CUSTO_BRUTO": 4845469.23, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 107, "FORNECEDOR": "GRA FILE", "FATURAMENTO_BRUTO": 2222632.16, "CUSTO_BRUTO": 2000368.94, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 109, "FORNECEDOR": "PREDILECTA", "FATURAMENTO_BRUTO": 1895186.21, "CUSTO_BRUTO": 1705667.59, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 111, "FORNECEDOR": "AURORA", "FATURAMENTO_BRUTO": 1626463.22, "CUSTO_BRUTO": 1463816.90, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 113, "FORNECEDOR": "PERDIGAO", "FATURAMENTO_BRUTO": 1456789.12, "CUSTO_BRUTO": 1311110.21, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 115, "FORNECEDOR": "ITALAC", "FATURAMENTO_BRUTO": 1234567.89, "CUSTO_BRUTO": 1111111.10, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 117, "FORNECEDOR": "SADIA", "FATURAMENTO_BRUTO": 987654.32, "CUSTO_BRUTO": 888888.89, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 119, "FORNECEDOR": "SEARA", "FATURAMENTO_BRUTO": 876543.21, "CUSTO_BRUTO": 788888.89, "MARGEM_PERCENTUAL": 10.00},
        {"CODEPTO": 121, "FORNECEDOR": "FRIGORIFICO", "FATURAMENTO_BRUTO": 765432.10, "CUSTO_BRUTO": 688888.89, "MARGEM_PERCENTUAL": 10.00}
    ]
    
    # Dados de supervisores
    supervisores = [
        {"CODSUPERVISOR": 1, "NOME": "SUPERVISOR REGIONAL 1"},
        {"CODSUPERVISOR": 2, "NOME": "SUPERVISOR REGIONAL 2"},
        {"CODSUPERVISOR": 3, "NOME": "SUPERVISOR REGIONAL 3"},
        {"CODSUPERVISOR": 4, "NOME": "SUPERVISOR REGIONAL 4"},
        {"CODSUPERVISOR": 5, "NOME": "SUPERVISOR REGIONAL 5"},
        {"CODSUPERVISOR": 7, "NOME": "SUPERVISOR REGIONAL 7"}
    ]
    
    # Dados de departamentos
    departamentos = [
        {"CODEPTO": 103, "DESCRICAO": "BRF"},
        {"CODEPTO": 105, "DESCRICAO": "BEM BRASIL"},
        {"CODEPTO": 107, "DESCRICAO": "GRA FILE"},
        {"CODEPTO": 109, "DESCRICAO": "PREDILECTA"},
        {"CODEPTO": 111, "DESCRICAO": "AURORA"},
        {"CODEPTO": 113, "DESCRICAO": "PERDIGAO"},
        {"CODEPTO": 115, "DESCRICAO": "ITALAC"},
        {"CODEPTO": 117, "DESCRICAO": "SADIA"},
        {"CODEPTO": 119, "DESCRICAO": "SEARA"},
        {"CODEPTO": 121, "DESCRICAO": "FRIGORIFICO"}
    ]
    
    return {
        'vendedores': vendedores,
        'produtos': produtos,
        'fornecedores': fornecedores,
        'supervisores': supervisores,
        'departamentos': departamentos
    }

def get_demo_dashboard_data():
    """Retorna dados de demonstração formatados para o dashboard"""
    data = generate_demo_data()
    
    # Calcular KPIs
    total_faturamento = sum(v['FATURAMENTO_LIQUIDO'] for v in data['vendedores'])
    total_custo = sum(v['CUSTO_LIQUIDO'] for v in data['vendedores'])
    margem_percentual = ((total_faturamento - total_custo) / total_faturamento * 100) if total_faturamento > 0 else 0
    total_pedidos = sum(v['TOTAL_PEDIDOS'] for v in data['vendedores'])
    mix_produtos = len(data['produtos'])
    maior_vendedor = data['vendedores'][0]['NOME_VENDEDOR']
    
    # Calcular ticket médio
    ticket_medio = total_faturamento / total_pedidos if total_pedidos > 0 else 0
    
    return {
        'kpis': {
            'total_vendido': f"{total_faturamento / 1_000_000:,.1f} Mi".replace(',', 'X').replace('.', ',').replace('X', '.'),
            'ticket_medio': f"R$ {ticket_medio:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            'mix_produtos': f"{mix_produtos:,}".replace(',', '.'),
            'maior_vendedor': maior_vendedor,
            'margem_geral': f"{margem_percentual:.2f}%".replace('.', ',')
        },
        'produtos': data['produtos'][:10],
        'fornecedores': data['fornecedores'][:10],
        'vendedores': data['vendedores'][:10],
        'totais': {
            'faturamento_total': f"R$ {total_faturamento:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            'margem_total': f"{margem_percentual:.2f}%".replace('.', ',')
        }
    }
