#!/usr/bin/env python3
"""
Script para testar a conexão com o banco Oracle
"""

import oracledb
import sys
from config import Config

def test_oracle_connection():
    """Testa a conexão com o banco Oracle"""
    
    print("=" * 60)
    print("🔍 TESTE DE CONEXÃO ORACLE")
    print("=" * 60)
    
    # Configurações
    config = Config()
    db_config = config.DB_CONFIG
    instant_client_path = config.ORACLE_INSTANT_CLIENT_PATH
    
    print(f"📁 Caminho Instant Client: {instant_client_path}")
    print(f"🌐 Host: {db_config['host']}")
    print(f"🔌 Porta: {db_config['port']}")
    print(f"🗄️  Service: {db_config['service']}")
    print(f"👤 Usuário: {db_config['user']}")
    print("=" * 60)
    
    try:
        # Inicializar Oracle Client
        print("🔧 Inicializando Oracle Client...")
        oracledb.init_oracle_client(lib_dir=instant_client_path)
        print("✅ Oracle Client inicializado com sucesso!")
        
        # Criar string de conexão
        dsn = f"{db_config['user']}/{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['service']}"
        print(f"🔗 String de conexão: {db_config['user']}/***@{db_config['host']}:{db_config['port']}/{db_config['service']}")
        
        # Testar conexão
        print("🔌 Testando conexão...")
        connection = oracledb.connect(dsn)
        print("✅ Conexão estabelecida com sucesso!")
        
        # Testar query simples
        print("📊 Testando query simples...")
        cursor = connection.cursor()
        cursor.execute("SELECT SYSDATE FROM DUAL")
        result = cursor.fetchone()
        print(f"✅ Query executada com sucesso! Data atual: {result[0]}")
        
        # Testar query de vendedores
        print("👥 Testando query de vendedores...")
        cursor.execute("SELECT COUNT(*) FROM PCUSUARI")
        result = cursor.fetchone()
        print(f"✅ Tabela PCUSUARI acessível! Total de vendedores: {result[0]}")
        
        # Fechar conexão
        cursor.close()
        connection.close()
        print("✅ Conexão fechada com sucesso!")
        
        print("=" * 60)
        print("🎉 TESTE CONCLUÍDO COM SUCESSO!")
        print("✅ O dashboard pode conectar ao banco Oracle")
        print("=" * 60)
        
        return True
        
    except oracledb.Error as e:
        print(f"❌ Erro Oracle: {e}")
        return False
        
    except Exception as e:
        print(f"❌ Erro geral: {e}")
        print("\n💡 Possíveis soluções:")
        print("1. Verifique se o Oracle Instant Client está instalado em:", instant_client_path)
        print("2. Verifique se o banco Oracle está rodando")
        print("3. Verifique as credenciais de acesso")
        print("4. Verifique a conectividade de rede")
        return False

def test_demo_data():
    """Testa os dados de demonstração"""
    
    print("\n" + "=" * 60)
    print("🎭 TESTE DE DADOS DE DEMONSTRAÇÃO")
    print("=" * 60)
    
    try:
        from demo_data import get_demo_dashboard_data, generate_demo_data
        
        print("📊 Gerando dados de demonstração...")
        demo_data = generate_demo_data()
        
        print(f"✅ Vendedores: {len(demo_data['vendedores'])}")
        print(f"✅ Produtos: {len(demo_data['produtos'])}")
        print(f"✅ Fornecedores: {len(demo_data['fornecedores'])}")
        print(f"✅ Supervisores: {len(demo_data['supervisores'])}")
        
        print("📈 Testando dados do dashboard...")
        dashboard_data = get_demo_dashboard_data()
        
        print(f"✅ KPIs gerados: {len(dashboard_data['kpis'])}")
        print(f"✅ Produtos no dashboard: {len(dashboard_data['produtos'])}")
        print(f"✅ Fornecedores no dashboard: {len(dashboard_data['fornecedores'])}")
        print(f"✅ Vendedores no dashboard: {len(dashboard_data['vendedores'])}")
        
        print("=" * 60)
        print("🎉 DADOS DE DEMONSTRAÇÃO FUNCIONANDO!")
        print("✅ O dashboard pode usar dados de fallback")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ Erro nos dados de demonstração: {e}")
        return False

if __name__ == '__main__':
    print("🚀 INICIANDO TESTES DO DASHBOARD PAG")
    print("=" * 60)
    
    # Testar conexão Oracle
    oracle_ok = test_oracle_connection()
    
    # Testar dados de demonstração
    demo_ok = test_demo_data()
    
    print("\n" + "=" * 60)
    print("📋 RESUMO DOS TESTES")
    print("=" * 60)
    print(f"🗄️  Conexão Oracle: {'✅ OK' if oracle_ok else '❌ FALHOU'}")
    print(f"🎭 Dados Demo: {'✅ OK' if demo_ok else '❌ FALHOU'}")
    
    if oracle_ok:
        print("\n🎉 PERFEITO! O dashboard pode conectar ao banco Oracle.")
        print("💡 Execute: python run.py")
    elif demo_ok:
        print("\n⚠️  O dashboard usará dados de demonstração.")
        print("💡 Execute: python run.py")
    else:
        print("\n❌ PROBLEMAS ENCONTRADOS!")
        print("💡 Verifique a instalação e configuração.")
    
    print("=" * 60)
