import os
from datetime import datetime

class Config:
    """Configurações da aplicação"""
    
    # Configurações do Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Configurações do Banco Oracle
    DB_CONFIG = {
        'host': os.environ.get('DB_HOST', '10.0.0.10'),
        'port': int(os.environ.get('DB_PORT', 1521)),
        'service': os.environ.get('DB_SERVICE', 'WINT'),
        'user': os.environ.get('DB_USER', 'dicon'),
        'password': os.environ.get('DB_PASSWORD', 'wdicon01')
    }
    
    # Configurações do Oracle Instant Client
    ORACLE_INSTANT_CLIENT_PATH = os.environ.get('ORACLE_INSTANT_CLIENT_PATH', r'C:\oracle\instantclient_23_9')
    
    # Configurações de Cache
    CACHE_DURATION = int(os.environ.get('CACHE_DURATION', 300))  # 5 minutos
    
    # Configurações de Performance
    MAX_ROWS_PER_QUERY = int(os.environ.get('MAX_ROWS_PER_QUERY', 1000))
    
    # Configurações de Log
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'dashboard.log')
    
    # Configurações de Filtros
    DEFAULT_DATE_RANGE_DAYS = int(os.environ.get('DEFAULT_DATE_RANGE_DAYS', 30))
    
    # Configurações de Formatação
    CURRENCY_LOCALE = 'pt_BR'
    DATE_FORMAT = '%d/%m/%Y'
    DATETIME_FORMAT = '%d/%m/%Y %H:%M:%S'
    
    # Configurações de Segurança
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Configurações de Timeout
    DB_CONNECTION_TIMEOUT = int(os.environ.get('DB_CONNECTION_TIMEOUT', 30))
    QUERY_TIMEOUT = int(os.environ.get('QUERY_TIMEOUT', 60))

class DevelopmentConfig(Config):
    """Configurações para desenvolvimento"""
    DEBUG = True
    CACHE_DURATION = 60  # 1 minuto em desenvolvimento

class ProductionConfig(Config):
    """Configurações para produção"""
    DEBUG = False
    CACHE_DURATION = 300  # 5 minutos em produção
    SESSION_COOKIE_SECURE = True

class TestingConfig(Config):
    """Configurações para testes"""
    TESTING = True
    CACHE_DURATION = 0  # Sem cache em testes

# Configuração baseada no ambiente
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
