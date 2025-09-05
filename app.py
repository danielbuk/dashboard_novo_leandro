from flask import Flask, render_template, request, jsonify
import oracledb
import pandas as pd
from datetime import datetime, timedelta
import json
import os
from functools import wraps
import time
from demo_data import get_demo_dashboard_data, generate_demo_data
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Configuração do banco Oracle baseada na documentação
DB_CONFIG = app.config['DB_CONFIG']
ORACLE_INSTANT_CLIENT_PATH = app.config['ORACLE_INSTANT_CLIENT_PATH']

# Cache simples para melhorar performance
cache = {}
CACHE_DURATION = 300  # 5 minutos

def clear_cache():
    """Limpa o cache"""
    global cache
    cache.clear()

def get_db_connection():
    """Cria conexão com o banco Oracle"""
    try:
        # Configurar o caminho do Oracle Instant Client conforme documentação
        oracledb.init_oracle_client(lib_dir=ORACLE_INSTANT_CLIENT_PATH)
        
        # Criar string de conexão
        dsn = f"{DB_CONFIG['user']}/{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['service']}"
        connection = oracledb.connect(dsn)
        return connection
    except Exception as e:
        print(f"Erro na conexão: {e}")
        print("Usando dados de demonstração...")
        return None

def cache_result(func):
    """Decorator para cache de resultados"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        cache_key = f"{func.__name__}_{hash(str(args) + str(kwargs))}"
        current_time = time.time()
        
        if cache_key in cache and (current_time - cache[cache_key]['timestamp']) < CACHE_DURATION:
            return cache[cache_key]['data']
        
        result = func(*args, **kwargs)
        cache[cache_key] = {
            'data': result,
            'timestamp': current_time
        }
        return result
    return wrapper

def format_currency(value):
    """Formata valores monetários no padrão brasileiro"""
    if pd.isna(value) or value == 0:
        return "R$ 0,00"
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def format_number(value):
    """Formata números no padrão brasileiro"""
    if pd.isna(value) or value == 0:
        return "0"
    return f"{int(value):,}".replace(",", ".")

def format_percentage(value):
    """Formata percentuais no padrão brasileiro"""
    if pd.isna(value) or value == 0:
        return "0,00%"
    return f"{value:.2f}%".replace(".", ",")

def format_millions(value):
    """Formata valores em milhões"""
    if pd.isna(value) or value == 0:
        return "0,0 Mi"
    millions = value / 1_000_000
    return f"{millions:,.1f} Mi".replace(",", "X").replace(".", ",").replace("X", ".")

def format_caixas(value):
    """Formata quantidade de caixas"""
    if pd.isna(value) or value == 0:
        return "0 caixas"
    if value < 1000:
        return f"{value:,.1f} caixas".replace(",", "X").replace(".", ",").replace("X", ".")
    else:
        # Para valores grandes, usar formato em milhares
        milhares = value / 1000
        return f"{milhares:,.1f}k caixas".replace(",", "X").replace(".", ",").replace("X", ".")

@cache_result
def get_dashboard_data(data_inicio, data_fim, supervisor_ids=None, departamento_id=None):
    """Busca dados principais do dashboard"""
    connection = get_db_connection()
    if not connection:
        # Usar dados de demonstração se não conseguir conectar
        return get_demo_dashboard_data()
    
    try:
        # Filtros SQL
        filtro_supervisor = ""
        if supervisor_ids:
            codigos_str = ",".join(map(str, supervisor_ids))
            filtro_supervisor = f"AND C.CODUSUR IN (SELECT CODUSUR FROM PCUSUARI WHERE CODSUPERVISOR IN ({codigos_str}))"
        
        filtro_departamento = ""
        if departamento_id:
            filtro_departamento = f"AND P.CODEPTO = {departamento_id}"
        
        # Query principal de vendas
        query_vendas = f"""
        WITH VENDAS_VALIDAS AS (
            SELECT 
                C.CODUSUR, 
                COUNT(DISTINCT C.NUMPED) AS QTD_PEDIDOS, 
                COUNT(DISTINCT C.CODCLI) AS POSITIVACAO, 
                COUNT(DISTINCT I.CODPROD) AS MIX_PRODUTOS,
                SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                    DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                        ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                    ELSE 0 END) AS VALOR_BRUTO,
                SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                    DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                        NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) 
                    ELSE 0 END) AS CUSTO_BRUTO,
                SUM(I.QT * P.PESOBRUTO) AS PESO_TOTAL,
                ROUND(SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' AND P.QTUNITCX > 0 THEN 
                    DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                        NVL(I.QT, 0) / P.QTUNITCX) 
                    ELSE 0 END), 2) AS CAIXAS_TOTAL
            FROM PCPEDC C 
            JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
            JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
            WHERE TRUNC(C.DATA) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                     AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
              AND C.CODFILIAL IN ('1', '98') 
              AND C.POSICAO = 'F' 
              AND C.DTCANCEL IS NULL 
              AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
              {filtro_supervisor}
              {filtro_departamento}
            GROUP BY C.CODUSUR
        ), 
        DEVOLUCOES AS (
            SELECT 
                CODUSUR, 
                SUM(NVL(VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO, 
                SUM(NVL(VLCUSTOFIN, 0)) AS CUSTO_DEVOLVIDO
            FROM VIEW_DEVOL_RESUMO_FATURAMENTO
            WHERE TRUNC(DTENT) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                   AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
            GROUP BY CODUSUR
        )
        SELECT 
            U.CODUSUR, 
            U.NOME AS NOME_VENDEDOR, 
            NVL(V.QTD_PEDIDOS, 0) AS TOTAL_PEDIDOS, 
            NVL(V.POSITIVACAO, 0) AS POSITIVACAO, 
            NVL(V.MIX_PRODUTOS, 0) AS MIX_PRODUTOS,
            (NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS FATURAMENTO_LIQUIDO,
            (NVL(V.CUSTO_BRUTO, 0) - NVL(D.CUSTO_DEVOLVIDO, 0)) AS CUSTO_LIQUIDO,
            NVL(V.PESO_TOTAL, 0) AS PESO_TOTAL_VENDIDO,
            NVL(V.CAIXAS_TOTAL, 0) AS CAIXAS_TOTAL_VENDIDAS
        FROM PCUSUARI U 
        LEFT JOIN VENDAS_VALIDAS V ON U.CODUSUR = V.CODUSUR 
        LEFT JOIN DEVOLUCOES D ON U.CODUSUR = D.CODUSUR
        WHERE (NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) > 0
        ORDER BY FATURAMENTO_LIQUIDO DESC
        """
        
        df_vendedores = pd.read_sql(query_vendas, connection)
        
        # Query para produtos mais vendidos
        query_produtos = f"""
        SELECT 
            P.CODPROD,
            P.DESCRICAO AS PRODUTO,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                    ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                ELSE 0 END) AS FATURAMENTO_BRUTO,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                    NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) 
                ELSE 0 END) AS CUSTO_BRUTO
        FROM PCPEDC C 
        JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
        JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
        WHERE TRUNC(C.DATA) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                               AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
          AND C.CODFILIAL IN ('1', '98') 
          AND C.POSICAO = 'F' 
          AND C.DTCANCEL IS NULL 
          AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
          {filtro_supervisor}
          {filtro_departamento}
        GROUP BY P.CODPROD, P.DESCRICAO
        HAVING SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
            ELSE 0 END) > 0
        ORDER BY FATURAMENTO_BRUTO DESC
        """
        
        df_produtos = pd.read_sql(query_produtos, connection)
        
        # Query para fornecedores (departamentos)
        query_fornecedores = f"""
        SELECT 
            D.CODEPTO,
            D.DESCRICAO AS FORNECEDOR,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                    ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                ELSE 0 END) AS FATURAMENTO_BRUTO,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                    NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) 
                ELSE 0 END) AS CUSTO_BRUTO
        FROM PCPEDC C 
        JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
        JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
        JOIN PCDEPTO D ON P.CODEPTO = D.CODEPTO
        WHERE TRUNC(C.DATA) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                               AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
          AND C.CODFILIAL IN ('1', '98') 
          AND C.POSICAO = 'F' 
          AND C.DTCANCEL IS NULL 
          AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
          {filtro_supervisor}
        GROUP BY D.CODEPTO, D.DESCRICAO
        HAVING SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
            ELSE 0 END) > 0
        ORDER BY FATURAMENTO_BRUTO DESC
        """
        
        df_fornecedores = pd.read_sql(query_fornecedores, connection)
        
        connection.close()
        
        return {
            'vendedores': df_vendedores,
            'produtos': df_produtos,
            'fornecedores': df_fornecedores
        }
        
    except Exception as e:
        print(f"Erro na consulta: {e}")
        if connection:
            connection.close()
        return None

@cache_result
def get_supervisores():
    """Busca lista de supervisores"""
    connection = get_db_connection()
    if not connection:
        # Usar dados de demonstração
        demo_data = generate_demo_data()
        return demo_data['supervisores']
    
    try:
        query = """
        SELECT CODSUPERVISOR, NOME 
        FROM PCSUPERV 
        WHERE CODSUPERVISOR IN (1, 2, 3, 4, 5, 7) 
        ORDER BY NOME
        """
        df = pd.read_sql(query, connection)
        connection.close()
        return df.to_dict('records')
    except Exception as e:
        print(f"Erro ao buscar supervisores: {e}")
        if connection:
            connection.close()
        return []

@cache_result
def get_departamentos():
    """Busca lista de departamentos (fornecedores)"""
    connection = get_db_connection()
    if not connection:
        # Usar dados de demonstração
        demo_data = generate_demo_data()
        return demo_data['departamentos']
    
    try:
        query = """
        SELECT DISTINCT D.CODEPTO, D.DESCRICAO
        FROM PCDEPTO D
        JOIN PCPRODUT P ON D.CODEPTO = P.CODEPTO
        WHERE P.DTEXCLUSAO IS NULL 
          AND (P.OBS2 <> 'FL' OR P.OBS2 IS NULL) 
          AND P.REVENDA = 'S'
        ORDER BY D.DESCRICAO
        """
        df = pd.read_sql(query, connection)
        connection.close()
        return df.to_dict('records')
    except Exception as e:
        print(f"Erro ao buscar departamentos: {e}")
        if connection:
            connection.close()
        return []

@app.route('/')
def index():
    """Página principal do dashboard"""
    # Data padrão: mês atual
    hoje = datetime.now()
    data_inicio = hoje.replace(day=1).strftime('%d/%m/%Y')
    data_fim = hoje.strftime('%d/%m/%Y')
    
    return render_template('index.html', 
                         data_inicio=data_inicio, 
                         data_fim=data_fim)

@app.route('/api/dashboard')
def api_dashboard():
    """API para dados do dashboard"""
    data_inicio = request.args.get('data_inicio', '01/01/2025')
    data_fim = request.args.get('data_fim', '31/12/2025')
    supervisor_ids = request.args.getlist('supervisor_ids', type=int)
    departamento_id = request.args.get('departamento_id', type=int)
    
    if not supervisor_ids:
        supervisor_ids = None
    if not departamento_id:
        departamento_id = None
    
    data = get_dashboard_data(data_inicio, data_fim, supervisor_ids, departamento_id)
    
    if not data:
        return jsonify({'error': 'Erro ao buscar dados'}), 500
    
    # Processar dados para o frontend
    vendedores = data['vendedores']
    produtos = data['produtos']
    fornecedores = data['fornecedores']
    
    # Calcular KPIs
    total_faturamento = vendedores['FATURAMENTO_LIQUIDO'].sum()
    total_custo = vendedores['CUSTO_LIQUIDO'].sum()
    margem_percentual = ((total_faturamento - total_custo) / total_faturamento * 100) if total_faturamento > 0 else 0
    total_pedidos = vendedores['TOTAL_PEDIDOS'].sum()
    total_positivacao = vendedores['POSITIVACAO'].sum()
    total_caixas = vendedores['CAIXAS_TOTAL_VENDIDAS'].sum()
    mix_produtos = produtos['PRODUTO'].nunique()
    maior_vendedor = vendedores.iloc[0]['NOME_VENDEDOR'] if len(vendedores) > 0 else "N/A"
    
    # Calcular ticket médio
    ticket_medio = total_faturamento / total_pedidos if total_pedidos > 0 else 0
    
    # Processar dados para as colunas (todos os dados, sem limitação)
    top_produtos = produtos.to_dict('records')
    top_fornecedores = fornecedores.to_dict('records')
    top_vendedores = vendedores.to_dict('records')
    
    # Adicionar margem percentual aos produtos e fornecedores
    for produto in top_produtos:
        if produto['FATURAMENTO_BRUTO'] > 0:
            produto['MARGEM_PERCENTUAL'] = ((produto['FATURAMENTO_BRUTO'] - produto['CUSTO_BRUTO']) / produto['FATURAMENTO_BRUTO'] * 100)
        else:
            produto['MARGEM_PERCENTUAL'] = 0
    
    for fornecedor in top_fornecedores:
        if fornecedor['FATURAMENTO_BRUTO'] > 0:
            fornecedor['MARGEM_PERCENTUAL'] = ((fornecedor['FATURAMENTO_BRUTO'] - fornecedor['CUSTO_BRUTO']) / fornecedor['FATURAMENTO_BRUTO'] * 100)
        else:
            fornecedor['MARGEM_PERCENTUAL'] = 0
    
    for vendedor in top_vendedores:
        if vendedor['FATURAMENTO_LIQUIDO'] > 0:
            vendedor['MARGEM_PERCENTUAL'] = ((vendedor['FATURAMENTO_LIQUIDO'] - vendedor['CUSTO_LIQUIDO']) / vendedor['FATURAMENTO_LIQUIDO'] * 100)
        else:
            vendedor['MARGEM_PERCENTUAL'] = 0
    
    # Buscar dados de comparação do mês anterior
    try:
        # Calcular período do mês anterior (ajuste para mês atual)
        from datetime import datetime, timedelta
        import calendar
        
        # Converter datas para datetime
        data_inicio_dt = datetime.strptime(data_inicio, '%d/%m/%Y')
        data_fim_dt = datetime.strptime(data_fim, '%d/%m/%Y')
        hoje_dt = datetime.now()
        
        # Calcular mês anterior
        if data_inicio_dt.month == 1:
            mes_anterior = 12
            ano_anterior = data_inicio_dt.year - 1
        else:
            mes_anterior = data_inicio_dt.month - 1
            ano_anterior = data_inicio_dt.year
        
        # Definir período anterior
        data_inicio_anterior = datetime(ano_anterior, mes_anterior, 1)
        ultimo_dia_anterior_num = calendar.monthrange(ano_anterior, mes_anterior)[1]
        ultimo_dia_anterior = datetime(ano_anterior, mes_anterior, ultimo_dia_anterior_num)
        
        # Se o mês selecionado for o mês atual, comparar até o mesmo dia do mês anterior
        if data_inicio_dt.year == hoje_dt.year and data_inicio_dt.month == hoje_dt.month:
            dia_alvo = min(hoje_dt.day, ultimo_dia_anterior_num)
            data_fim_anterior = datetime(ano_anterior, mes_anterior, dia_alvo)
        else:
            # Meses históricos: usar mês anterior completo
            data_fim_anterior = ultimo_dia_anterior
        
        # Converter para string
        data_inicio_anterior_str = data_inicio_anterior.strftime('%d/%m/%Y')
        data_fim_anterior_str = data_fim_anterior.strftime('%d/%m/%Y')
        
        # Buscar dados do mês anterior
        data_anterior = get_dashboard_data(data_inicio_anterior_str, data_fim_anterior_str, supervisor_ids, departamento_id)
        
        if data_anterior:
            vendedores_anterior = data_anterior['vendedores']
            produtos_anterior = data_anterior['produtos']
            
            total_faturamento_anterior = vendedores_anterior['FATURAMENTO_LIQUIDO'].sum()
            total_custo_anterior = vendedores_anterior['CUSTO_LIQUIDO'].sum()
            margem_percentual_anterior = ((total_faturamento_anterior - total_custo_anterior) / total_faturamento_anterior * 100) if total_faturamento_anterior > 0 else 0
            total_pedidos_anterior = vendedores_anterior['TOTAL_PEDIDOS'].sum()
            mix_produtos_anterior = produtos_anterior['PRODUTO'].nunique()
            
            # Calcular ticket médio anterior
            ticket_medio_anterior = total_faturamento_anterior / total_pedidos_anterior if total_pedidos_anterior > 0 else 0
            
            # Calcular variações percentuais
            variacao_total_vendido = ((total_faturamento - total_faturamento_anterior) / total_faturamento_anterior * 100) if total_faturamento_anterior > 0 else 0
            variacao_ticket_medio = ((ticket_medio - ticket_medio_anterior) / ticket_medio_anterior * 100) if ticket_medio_anterior > 0 else 0
            variacao_mix_produtos = ((mix_produtos - mix_produtos_anterior) / mix_produtos_anterior * 100) if mix_produtos_anterior > 0 else 0
            variacao_margem_geral = ((margem_percentual - margem_percentual_anterior) / margem_percentual_anterior * 100) if margem_percentual_anterior > 0 else 0
            
            comparacao = {
                'total_vendido': {
                    'atual': total_faturamento,
                    'anterior': total_faturamento_anterior,
                    'variacao': variacao_total_vendido
                },
                'ticket_medio': {
                    'atual': ticket_medio,
                    'anterior': ticket_medio_anterior,
                    'variacao': variacao_ticket_medio
                },
                'mix_produtos': {
                    'atual': mix_produtos,
                    'anterior': mix_produtos_anterior,
                    'variacao': variacao_mix_produtos
                },
                'margem_geral': {
                    'atual': margem_percentual,
                    'anterior': margem_percentual_anterior,
                    'variacao': variacao_margem_geral
                },
                'periodo_anterior': {
                    'inicio': data_inicio_anterior_str,
                    'fim': data_fim_anterior_str
                }
            }
        else:
            comparacao = None
    except Exception as e:
        print(f"Erro ao calcular comparação: {e}")
        comparacao = None

    return jsonify({
        'kpis': {
            'total_vendido': format_millions(total_faturamento),
            'ticket_medio': format_currency(ticket_medio),
            'mix_produtos': format_number(mix_produtos),
            'total_caixas': format_caixas(total_caixas),
            'maior_vendedor': maior_vendedor,
            'margem_geral': format_percentage(margem_percentual)
        },
        'produtos': top_produtos,
        'fornecedores': top_fornecedores,
        'vendedores': top_vendedores,
        'totais': {
            'faturamento_total': format_currency(total_faturamento),
            'margem_total': format_percentage(margem_percentual),
            'caixas_total': format_caixas(total_caixas)
        },
        'comparacao': comparacao
    })

@app.route('/api/supervisores')
def api_supervisores():
    """API para lista de supervisores"""
    supervisores = get_supervisores()
    return jsonify(supervisores)

@app.route('/api/departamentos')
def api_departamentos():
    """API para lista de departamentos"""
    departamentos = get_departamentos()
    return jsonify(departamentos)

@app.route('/api/teste')
def api_teste():
    """Rota de teste simples"""
    return jsonify({'status': 'ok', 'message': 'API funcionando'})

@app.route('/api/clear-cache')
def api_clear_cache():
    """Rota para limpar o cache"""
    clear_cache()
    return jsonify({'status': 'ok', 'message': 'Cache limpo'})

@app.route('/api/test-periodo')
def api_test_periodo():
    """Rota para testar o cálculo do período anterior"""
    from datetime import datetime
    import calendar
    
    # Simular o cálculo para agosto 2025
    data_inicio = '01/08/2025'
    data_inicio_dt = datetime.strptime(data_inicio, '%d/%m/%Y')
    
    # Calcular mês anterior
    if data_inicio_dt.month == 1:
        mes_anterior = 12
        ano_anterior = data_inicio_dt.year - 1
    else:
        mes_anterior = data_inicio_dt.month - 1
        ano_anterior = data_inicio_dt.year
    
    # Calcular período anterior
    data_inicio_anterior = datetime(ano_anterior, mes_anterior, 1)
    ultimo_dia_anterior = datetime(ano_anterior, mes_anterior, calendar.monthrange(ano_anterior, mes_anterior)[1])
    data_fim_anterior = ultimo_dia_anterior
    
    # Converter para string
    data_inicio_anterior_str = data_inicio_anterior.strftime('%d/%m/%Y')
    data_fim_anterior_str = data_fim_anterior.strftime('%d/%m/%Y')
    
    return jsonify({
        'mes_atual': f"{data_inicio_dt.month}/{data_inicio_dt.year}",
        'mes_anterior': f"{mes_anterior}/{ano_anterior}",
        'periodo_anterior': {
            'inicio': data_inicio_anterior_str,
            'fim': data_fim_anterior_str
        }
    })

@app.route('/api/comparacao-mes-anterior')
def api_comparacao_mes_anterior():
    """API para buscar dados do mês anterior para comparação"""
    data_inicio = request.args.get('data_inicio', '01/09/2025')
    data_fim = request.args.get('data_fim', '30/09/2025')
    supervisor_ids = request.args.getlist('supervisor_ids', type=int)
    departamento_id = request.args.get('departamento_id', type=int)
    
    if not supervisor_ids:
        supervisor_ids = None
    if not departamento_id:
        departamento_id = None
    
    # Calcular período do mês anterior (ajuste para mês atual)
    from datetime import datetime, timedelta
    import calendar
    
    # Converter datas para datetime
    data_inicio_dt = datetime.strptime(data_inicio, '%d/%m/%Y')
    data_fim_dt = datetime.strptime(data_fim, '%d/%m/%Y')
    
    # Calcular mês anterior
    if data_inicio_dt.month == 1:
        mes_anterior = 12
        ano_anterior = data_inicio_dt.year - 1
    else:
        mes_anterior = data_inicio_dt.month - 1
        ano_anterior = data_inicio_dt.year
    
    # Definir período anterior
    data_inicio_anterior = datetime(ano_anterior, mes_anterior, 1)
    ultimo_dia_anterior_num = calendar.monthrange(ano_anterior, mes_anterior)[1]
    ultimo_dia_anterior = datetime(ano_anterior, mes_anterior, ultimo_dia_anterior_num)
    
    # Se o mês selecionado for o mês atual, comparar até o mesmo dia do mês anterior
    hoje_dt = datetime.now()
    if data_inicio_dt.year == hoje_dt.year and data_inicio_dt.month == hoje_dt.month:
        dia_alvo = min(hoje_dt.day, ultimo_dia_anterior_num)
        data_fim_anterior = datetime(ano_anterior, mes_anterior, dia_alvo)
    else:
        # Meses históricos: usar mês anterior completo
        data_fim_anterior = ultimo_dia_anterior
    
    # Converter para string
    data_inicio_anterior_str = data_inicio_anterior.strftime('%d/%m/%Y')
    data_fim_anterior_str = data_fim_anterior.strftime('%d/%m/%Y')
    
    # Buscar dados do mês anterior
    data_anterior = get_dashboard_data(data_inicio_anterior_str, data_fim_anterior_str, supervisor_ids, departamento_id)
    
    if not data_anterior:
        return jsonify({'error': 'Erro ao buscar dados do mês anterior'}), 500
    
    # Calcular KPIs do mês anterior
    vendedores_anterior = data_anterior['vendedores']
    produtos_anterior = data_anterior['produtos']
    
    total_faturamento_anterior = vendedores_anterior['FATURAMENTO_LIQUIDO'].sum()
    total_custo_anterior = vendedores_anterior['CUSTO_LIQUIDO'].sum()
    margem_percentual_anterior = ((total_faturamento_anterior - total_custo_anterior) / total_faturamento_anterior * 100) if total_faturamento_anterior > 0 else 0
    total_pedidos_anterior = vendedores_anterior['TOTAL_PEDIDOS'].sum()
    mix_produtos_anterior = produtos_anterior['PRODUTO'].nunique()
    
    # Calcular ticket médio anterior
    ticket_medio_anterior = total_faturamento_anterior / total_pedidos_anterior if total_pedidos_anterior > 0 else 0
    
    return jsonify({
        'total_vendido_anterior': total_faturamento_anterior,
        'ticket_medio_anterior': ticket_medio_anterior,
        'mix_produtos_anterior': mix_produtos_anterior,
        'margem_geral_anterior': margem_percentual_anterior,
        'periodo_anterior': {
            'inicio': data_inicio_anterior_str,
            'fim': data_fim_anterior_str
        }
    })

@app.route('/api/produtos-vendedor/<int:codusur>')
def api_produtos_vendedor(codusur):
    """API para buscar produtos vendidos por um vendedor no período atual"""
    # Pegar parâmetros de data da sessão ou usar padrões
    from flask import request, session
    
    # Usar os mesmos parâmetros de data do dashboard
    data_inicio = request.args.get('data_inicio', '01/09/2025')
    data_fim = request.args.get('data_fim', '30/09/2025')
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Erro na conexão com banco'}), 500
    
    try:
        query = f"""
        WITH VENDAS_PRODUTO AS (
            SELECT 
                P.CODPROD,
                P.DESCRICAO AS PRODUTO,
                SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                    DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                        ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                    ELSE 0 END) AS FATURAMENTO_BRUTO,
                SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                    DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                        NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) 
                    ELSE 0 END) AS CUSTO_BRUTO
            FROM PCPEDC C 
            JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
            JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
            WHERE C.CODUSUR = {codusur}
              AND TRUNC(C.DATA) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                     AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
              AND C.CODFILIAL IN ('1', '98') 
              AND C.POSICAO = 'F' 
              AND C.DTCANCEL IS NULL 
              AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
            GROUP BY P.CODPROD, P.DESCRICAO
            HAVING SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                    ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                ELSE 0 END) > 0
        ),
        DEVOLUCOES_PRODUTO AS (
            SELECT 
                CODPROD,
                SUM(NVL(VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO,
                SUM(NVL(VLCUSTOFIN, 0)) AS CUSTO_DEVOLVIDO
            FROM VIEW_DEVOL_RESUMO_FATURAMENTO
            WHERE CODUSUR = {codusur}
              AND TRUNC(DTENT) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                   AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
            GROUP BY CODPROD
        )
        SELECT 
            V.CODPROD,
            V.PRODUTO,
            NVL(V.FATURAMENTO_BRUTO, 0) AS FATURAMENTO_BRUTO,
            NVL(V.CUSTO_BRUTO, 0) AS CUSTO_BRUTO,
            NVL(D.VALOR_DEVOLVIDO, 0) AS VALOR_DEVOLVIDO,
            NVL(D.CUSTO_DEVOLVIDO, 0) AS CUSTO_DEVOLVIDO,
            (NVL(V.FATURAMENTO_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS FATURAMENTO_LIQUIDO,
            (NVL(V.CUSTO_BRUTO, 0) - NVL(D.CUSTO_DEVOLVIDO, 0)) AS CUSTO_LIQUIDO,
            CASE 
                WHEN (NVL(V.FATURAMENTO_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) > 0 THEN 
                    ROUND(((NVL(V.FATURAMENTO_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0) - NVL(V.CUSTO_BRUTO, 0) + NVL(D.CUSTO_DEVOLVIDO, 0)) / (NVL(V.FATURAMENTO_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0))) * 100, 2)
                ELSE 0 
            END AS MARGEM_PERCENTUAL
        FROM VENDAS_PRODUTO V
        LEFT JOIN DEVOLUCOES_PRODUTO D ON V.CODPROD = D.CODPROD
        ORDER BY FATURAMENTO_LIQUIDO DESC
        """
        
        df = pd.read_sql(query, connection)
        connection.close()
        
        # Converter para lista de dicionários
        produtos = df.to_dict('records')
        
        return jsonify({'produtos': produtos})
        
    except Exception as e:
        print(f"Erro ao buscar produtos do vendedor: {e}")
        if connection:
            connection.close()
        return jsonify({'error': str(e)}), 500

@app.route('/api/historico/<string:tipo>/<int:codigo>')
def api_historico(tipo, codigo):
    """API para buscar histórico real de vendas"""
    print(f"DEBUG: Buscando histórico para tipo={tipo}, codigo={codigo}")
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Erro na conexão com banco'}), 500
    
    try:
        from datetime import datetime
        import calendar
        
        hoje = datetime.now()
        historico = []
        meses = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
                'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
        
        for i in range(12):  # 12 meses
            # Calcular mês e ano
            mes_atual = hoje.month - i
            ano_atual = hoje.year
            
            if mes_atual <= 0:
                mes_atual += 12
                ano_atual -= 1
            
            # Primeiro e último dia do mês
            primeiro_dia = datetime(ano_atual, mes_atual, 1)
            ultimo_dia = datetime(ano_atual, mes_atual, calendar.monthrange(ano_atual, mes_atual)[1])
            
            data_inicio = primeiro_dia.strftime('%d/%m/%Y')
            data_fim = ultimo_dia.strftime('%d/%m/%Y')
            
            # Query baseada no tipo
            if tipo == 'vendedor':
                query = f"""
                WITH VENDAS_MES AS (
                    SELECT 
                        SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                                ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                            ELSE 0 END) AS VALOR_BRUTO,
                        SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                                NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) 
                            ELSE 0 END) AS CUSTO_BRUTO
                    FROM PCPEDC C 
                    JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
                    WHERE C.CODUSUR = {codigo}
                      AND TRUNC(C.DATA) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                         AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
                      AND C.CODFILIAL IN ('1', '98') 
                      AND C.POSICAO = 'F' 
                      AND C.DTCANCEL IS NULL 
                      AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
                ),
                DEVOLUCOES_MES AS (
                    SELECT SUM(NVL(VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO
                    FROM VIEW_DEVOL_RESUMO_FATURAMENTO
                    WHERE CODUSUR = {codigo}
                      AND TRUNC(DTENT) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                         AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
                )
                SELECT 
                    (NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS FATURAMENTO_LIQUIDO,
                    NVL(V.CUSTO_BRUTO, 0) AS CUSTO_BRUTO
                FROM VENDAS_MES V, DEVOLUCOES_MES D
                """
                
            elif tipo == 'produto':
                query = f"""
                SELECT 
                    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                        DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                            ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                        ELSE 0 END) AS FATURAMENTO_BRUTO,
                    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                        DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                            NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) 
                        ELSE 0 END) AS CUSTO_BRUTO
                FROM PCPEDC C 
                JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
                WHERE I.CODPROD = {codigo}
                  AND TRUNC(C.DATA) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                         AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
                  AND C.CODFILIAL IN ('1', '98') 
                  AND C.POSICAO = 'F' 
                  AND C.DTCANCEL IS NULL 
                  AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
                """
                
            elif tipo == 'fornecedor':
                query = f"""
                SELECT 
                    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                        DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                            ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                        ELSE 0 END) AS FATURAMENTO_BRUTO,
                    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                        DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                            NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) 
                        ELSE 0 END) AS CUSTO_BRUTO
                FROM PCPEDC C 
                JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
                JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
                WHERE P.CODEPTO = {codigo}
                  AND TRUNC(C.DATA) BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                         AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
                  AND C.CODFILIAL IN ('1', '98') 
                  AND C.POSICAO = 'F' 
                  AND C.DTCANCEL IS NULL 
                  AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
                """
            else:
                connection.close()
                return jsonify({'error': 'Tipo inválido'}), 400
            
            # Executar query
            df = pd.read_sql(query, connection)
            
            if len(df) > 0:
                row = df.iloc[0]
                if tipo == 'vendedor':
                    faturamento = row['FATURAMENTO_LIQUIDO'] or 0
                    custo = row['CUSTO_BRUTO'] or 0
                else:
                    faturamento = row['FATURAMENTO_BRUTO'] or 0
                    custo = row['CUSTO_BRUTO'] or 0
                
                # Calcular margem
                margem = ((faturamento - custo) / faturamento * 100) if faturamento > 0 else 0
            else:
                faturamento = 0
                margem = 0
            
            # Nome do mês em português
            nome_mes = f"{meses[mes_atual-1]} {ano_atual}"
            
            historico.append({
                'periodo': nome_mes,
                'faturamento': float(faturamento),
                'margem': float(margem)
            })
        
        connection.close()
        print(f"DEBUG: Retornando {len(historico)} registros reais")
        return jsonify({'historico': historico})
        
    except Exception as e:
        print(f"ERRO na API histórico: {e}")
        if connection:
            connection.close()
        return jsonify({'error': str(e)}), 500

@app.route('/api/estoque/<int:codprod>')
def api_estoque_produto(codprod):
    """API para buscar estoque atual de um produto"""
    connection = get_db_connection()
    if not connection:
        # Dados mockados para demonstração
        return jsonify({
            'estoque_atual': 1250,
            'estoque_caixas': 125,
            'unidade_por_caixa': 10,
            'ultima_entrada': '15/01/2025',
            'ultima_saida': '20/01/2025'
        })
    
    try:
        # Query para buscar estoque atual do produto (exatamente como catalogo_mestre.py)
        query = f"""
        SELECT 
            P.CODPROD,
            P.DESCRICAO,
            (E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA) AS ESTOQUE_TOTAL,
            P.QTUNITCX AS UNIDADE_POR_CAIXA,
            ROUND(COALESCE(
                (E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA) / NULLIF(P.QTUNITCX, 1), 
                (E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA)
            ), 2) AS ESTOQUE_CAIXAS
        FROM PCPRODUT P
        LEFT JOIN PCEST E ON P.CODPROD = E.CODPROD AND E.CODFILIAL = '1'
        WHERE P.CODPROD = {codprod}
          AND P.DTEXCLUSAO IS NULL 
          AND (P.OBS2 <> 'FL' OR P.OBS2 IS NULL) 
          AND P.REVENDA = 'S'
          AND NVL((E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA), 0) > 0
        """
        
        df = pd.read_sql(query, connection)
        connection.close()
        
        if len(df) > 0:
            row = df.iloc[0]
            return jsonify({
                'estoque_atual': int(row['ESTOQUE_TOTAL']),
                'estoque_caixas': int(row['ESTOQUE_CAIXAS']),
                'unidade_por_caixa': int(row['UNIDADE_POR_CAIXA']),
                'ultima_entrada': '15/01/2025',  # Mockado por enquanto
                'ultima_saida': '20/01/2025'     # Mockado por enquanto
            })
        else:
            return jsonify({
                'estoque_atual': 0,
                'estoque_caixas': 0,
                'unidade_por_caixa': 1,
                'ultima_entrada': 'N/A',
                'ultima_saida': 'N/A'
            })
            
    except Exception as e:
        print(f"Erro ao buscar estoque: {e}")
        if connection:
            connection.close()
        return jsonify({
            'estoque_atual': 0,
            'estoque_caixas': 0,
            'unidade_por_caixa': 1,
            'ultima_entrada': 'N/A',
            'ultima_saida': 'N/A'
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
