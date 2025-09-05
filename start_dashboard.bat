@echo off
echo ========================================
echo    DASHBOARD DE VENDAS PAG
echo ========================================
echo.
echo Iniciando o dashboard...
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    echo Por favor, instale o Python 3.8+ e tente novamente.
    pause
    exit /b 1
)

REM Verificar se as dependências estão instaladas
echo Verificando dependencias...
pip show Flask >nul 2>&1
if errorlevel 1 (
    echo Instalando dependencias...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERRO: Falha ao instalar dependencias!
        pause
        exit /b 1
    )
)

REM Verificar se o Oracle Instant Client está configurado
echo Verificando Oracle Instant Client...
if not defined ORACLE_HOME (
    echo AVISO: ORACLE_HOME nao configurado!
    echo Certifique-se de que o Oracle Instant Client esta instalado.
    echo.
)

REM Iniciar o dashboard
echo Iniciando servidor...
echo.
echo URL: http://localhost:5000
echo Pressione Ctrl+C para parar o servidor
echo.
python run.py

pause
