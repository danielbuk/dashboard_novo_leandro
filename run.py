#!/usr/bin/env python3
"""
Script de execução do Dashboard de Vendas PAG
"""

import os
import sys
from app import app

def main():
    """Função principal para executar a aplicação"""
    
    # Configurações padrão
    host = os.environ.get('FLASK_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    print("=" * 60)
    print("🚀 DASHBOARD DE VENDAS PAG")
    print("=" * 60)
    print(f"📊 Iniciando servidor...")
    print(f"🌐 URL: http://{host}:{port}")
    print(f"🔧 Debug: {'Ativado' if debug else 'Desativado'}")
    print(f"🗄️  Banco: {app.config.get('DB_CONFIG', {}).get('host', 'N/A')}")
    print(f"📁 Oracle Client: {app.config.get('ORACLE_INSTANT_CLIENT_PATH', 'N/A')}")
    print("=" * 60)
    print("💡 Pressione Ctrl+C para parar o servidor")
    print("=" * 60)
    
    try:
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n🛑 Servidor interrompido pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erro ao iniciar servidor: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
