# 🪟 Instalação no Windows - Dashboard de Vendas PAG

Este guia detalha como instalar e executar o Dashboard de Vendas PAG no Windows.

## 📋 Pré-requisitos

### 1. Python 3.8+
- Baixe em: https://www.python.org/downloads/
- **IMPORTANTE**: Marque "Add Python to PATH" durante a instalação
- Verifique a instalação: `python --version`

### 2. Oracle Instant Client
- Baixe o Oracle Instant Client Basic (versão 23.9 conforme documentação)
- URL: https://www.oracle.com/database/technologies/instant-client/winx64-64-downloads.html
- Extraia para: `C:\oracle\instantclient_23_9` (conforme documentação)
- Configure as variáveis de ambiente:
  ```
  ORACLE_HOME=C:\oracle\instantclient_23_9
  PATH=%PATH%;%ORACLE_HOME%
  ```

### 3. Microsoft Visual C++ Redistributable
- Necessário para o oracledb funcionar
- Baixe: https://aka.ms/vs/17/release/vc_redist.x64.exe

## 🚀 Instalação Passo a Passo

### Passo 1: Preparar o Ambiente
```cmd
# Abra o Prompt de Comando como Administrador
# Navegue até a pasta do projeto
cd "C:\Users\danie\relatorio Leandro"
```

### Passo 2: Criar Ambiente Virtual (Recomendado)
```cmd
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
venv\Scripts\activate

# Verificar se está ativo (deve mostrar (venv) no prompt)
```

### Passo 3: Instalar Dependências
```cmd
# Atualizar pip
python -m pip install --upgrade pip

# Instalar dependências
pip install -r requirements.txt
```

### Passo 4: Verificar Instalação
```cmd
# Testar importação do cx_Oracle
python -c "import cx_Oracle; print('cx_Oracle instalado com sucesso!')"

# Se der erro, verifique o Oracle Instant Client
```

## 🎯 Execução

### Opção 1: Script Automático
```cmd
# Execute o arquivo .bat
start_dashboard.bat
```

### Opção 2: Manual
```cmd
# Ativar ambiente virtual (se usando)
venv\Scripts\activate

# Executar o dashboard
python run.py
```

### Opção 3: Flask Direto
```cmd
# Ativar ambiente virtual (se usando)
venv\Scripts\activate

# Executar
python app.py
```

## 🌐 Acesso

Após executar, acesse:
- **URL**: http://localhost:5000
- **URL Local**: http://127.0.0.1:5000

## 🔧 Configuração do Banco

### Conexão Padrão
O dashboard está configurado para conectar automaticamente ao banco Oracle da empresa:
- **Host**: 10.0.0.10
- **Porta**: 1521
- **Service**: WINT
- **Usuário**: dicon
- **Senha**: wdicon01

### Modo Demonstração
Se não conseguir conectar ao banco Oracle, o dashboard automaticamente usará dados de demonstração.

## 🐛 Solução de Problemas

### Erro: "oracledb module not found"
```cmd
# Reinstalar oracledb
pip uninstall oracledb
pip install oracledb
```

### Erro: "ORA-12541: TNS:no listener"
- Verifique se o Oracle está rodando
- Teste a conectividade: `telnet 10.0.0.10 1521`
- Verifique se o Oracle Instant Client está configurado

### Erro: "ORA-00942: table or view does not exist"
- Verifique se o usuário 'dicon' tem permissão
- Teste a conexão com SQL Developer ou similar

### Erro: "Python not found"
- Reinstale o Python marcando "Add to PATH"
- Ou adicione manualmente ao PATH do sistema

### Erro: "Permission denied"
- Execute o Prompt de Comando como Administrador
- Verifique permissões da pasta do projeto

## 📊 Dados de Demonstração

Se não conseguir conectar ao banco Oracle, o dashboard mostrará dados de demonstração incluindo:
- 10 vendedores com performance realista
- 10 produtos mais vendidos
- 10 fornecedores principais
- KPIs calculados automaticamente

## 🔄 Atualizações

Para atualizar o dashboard:
```cmd
# Parar o servidor (Ctrl+C)
# Atualizar código
git pull  # se usando Git

# Reinstalar dependências (se necessário)
pip install -r requirements.txt --upgrade

# Reiniciar
python run.py
```

## 📞 Suporte

### Logs de Erro
Os erros são exibidos no console. Para logs detalhados:
```cmd
# Executar com debug
set FLASK_DEBUG=True
python app.py
```

### Verificação de Conectividade
```cmd
# Testar conexão Oracle
python -c "
import oracledb
try:
    oracledb.init_oracle_client(lib_dir=r'C:\oracle\instantclient_23_9')
    dsn = 'dicon/wdicon01@10.0.0.10:1521/WINT'
    conn = oracledb.connect(dsn)
    print('Conexão Oracle OK!')
    conn.close()
except Exception as e:
    print(f'Erro: {e}')
"
```

## 🎨 Personalização

### Alterar Porta
```cmd
set FLASK_PORT=8080
python run.py
```

### Modo Debug
```cmd
set FLASK_DEBUG=True
python run.py
```

### Configurações Personalizadas
Edite o arquivo `config.py` para ajustar configurações específicas.

---

**✅ Instalação Concluída!**

Se tudo estiver funcionando, você verá:
- Console mostrando "Running on http://0.0.0.0:5000"
- Dashboard carregando em http://localhost:5000
- Dados sendo exibidos (reais ou demonstração)

**🎉 Parabéns! Seu Dashboard de Vendas PAG está funcionando!**
