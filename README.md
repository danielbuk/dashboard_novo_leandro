# 📊 Dashboard de Vendas PAG

Dashboard moderno e interativo para análise de vendas, baseado na documentação SQL da empresa PAG.

## 🚀 Características

- **Design Moderno**: Interface elegante com tema escuro e elementos visuais sofisticados
- **Dados em Tempo Real**: Conexão direta com banco Oracle usando as queries documentadas
- **Filtros Interativos**: Filtros por período, supervisor, fornecedor e filial
- **KPIs Principais**: Cards com métricas essenciais (Total Vendido, Ticket Médio, Mix Produtos, Maior Vendedor)
- **Análises Detalhadas**: Três colunas com rankings de produtos, fornecedores e vendedores
- **Responsivo**: Adaptável a diferentes tamanhos de tela
- **Performance**: Sistema de cache para otimizar consultas

## 🏗️ Estrutura do Projeto

```
dashboard-vendas/
├── app.py                 # Aplicação Flask principal
├── config.py             # Configurações da aplicação
├── requirements.txt      # Dependências Python
├── README.md            # Documentação
├── templates/
│   └── index.html       # Template principal
└── static/
    ├── css/
    │   └── style.css    # Estilos CSS
    ├── js/
    │   └── dashboard.js # JavaScript interativo
    └── images/          # Imagens e ícones
```

## 📋 Pré-requisitos

- Python 3.8+
- Oracle Instant Client (versão 23.9)
- Acesso ao banco Oracle da empresa (10.0.0.10:1521/WINT)

## 🛠️ Instalação

1. **Clone o repositório:**
   ```bash
   git clone <repository-url>
   cd dashboard-vendas
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure o Oracle Instant Client:**
   - Baixe o Oracle Instant Client
   - Configure a variável de ambiente `ORACLE_HOME`
   - Adicione o diretório `bin` ao `PATH`

4. **Configure as variáveis de ambiente (opcional):**
   ```bash
   export DB_HOST=10.0.0.10
   export DB_PORT=1521
   export DB_SERVICE=WINT
   export DB_USER=dicon
   export DB_PASSWORD=wdicon01
   export FLASK_DEBUG=True
   ```

## 🚀 Execução

1. **Modo Desenvolvimento:**
   ```bash
   python app.py
   ```

2. **Modo Produção:**
   ```bash
   export FLASK_ENV=production
   python app.py
   ```

3. **Acesse o dashboard:**
   ```
   http://localhost:5000
   ```

## 📊 Funcionalidades

### 🎯 KPIs Principais
- **Total Vendido**: Faturamento líquido do período
- **Ticket Médio**: Valor médio por pedido
- **Mix Produtos**: Quantidade de produtos diferentes vendidos
- **Maior Vendedor**: Vendedor com melhor performance

### 🔍 Filtros Disponíveis
- **Período**: Data início e fim
- **Supervisor**: Seleção múltipla de supervisores
- **Fornecedor**: Filtro por departamento (agrupamento de fornecedores)
- **Filial**: Filtro por filial (1 ou 98)

### 📈 Análises Detalhadas
- **Produtos Mais Vendidos**: Ranking por faturamento com margem
- **Maiores Fornecedores**: Ranking por departamento com margem
- **Maiores Vendedores**: Ranking por performance com margem

## 🗄️ Estrutura do Banco

O dashboard utiliza as seguintes tabelas Oracle:

- **PCPEDC**: Cabeçalho dos pedidos
- **PCPEDI**: Itens dos pedidos
- **PCPRODUT**: Cadastro de produtos
- **PCDEPTO**: Departamentos (agrupamento por fornecedor)
- **PCUSUARI**: Vendedores (RCAs)
- **PCSUPERV**: Supervisores
- **PCCLIENT**: Clientes
- **VIEW_DEVOL_RESUMO_FATURAMENTO**: View de devoluções

## 🧮 Cálculos Implementados

### 💰 Faturamento Líquido
```sql
FATURAMENTO_LIQUIDO = FATURAMENTO_BRUTO - DEVOLUÇÕES
```

### 📊 Margem de Lucro
```sql
MARGEM_PERCENTUAL = ((FATURAMENTO_LIQUIDO - CUSTO_LIQUIDO) / FATURAMENTO_LIQUIDO) * 100
```

### 🎯 Ticket Médio
```sql
TICKET_MEDIO = FATURAMENTO_LIQUIDO / TOTAL_PEDIDOS
```

## 🎨 Design

### 🎨 Paleta de Cores
- **Fundo Principal**: Gradiente azul marinho (#1e3c72 → #2a5298)
- **Cards**: Fundo translúcido com blur
- **Acentos**: Verde (#4ade80) para elementos positivos
- **Texto**: Branco com diferentes opacidades

### 📱 Responsividade
- **Desktop**: Layout em grid com 3 colunas
- **Tablet**: Layout adaptativo com 2 colunas
- **Mobile**: Layout em coluna única

### ✨ Efeitos Visuais
- **Glassmorphism**: Efeito de vidro nos cards
- **Animações**: Transições suaves e hover effects
- **Loading**: Overlay com spinner durante carregamento

## ⚡ Performance

- **Cache**: Sistema de cache de 5 minutos para consultas
- **Lazy Loading**: Carregamento sob demanda dos dados
- **Otimização**: Queries otimizadas com índices apropriados
- **Compressão**: Assets minificados para produção

## 🔧 Configuração Avançada

### 📝 Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|---------|
| `DB_HOST` | Host do banco Oracle | `10.0.0.10` |
| `DB_PORT` | Porta do banco | `1521` |
| `DB_SERVICE` | Nome do serviço | `WINT` |
| `DB_USER` | Usuário do banco | `dicon` |
| `DB_PASSWORD` | Senha do banco | `wdicon01` |
| `CACHE_DURATION` | Duração do cache (segundos) | `300` |
| `FLASK_DEBUG` | Modo debug | `False` |

### 🎛️ Personalização

1. **Cores**: Edite `static/css/style.css`
2. **Layout**: Modifique `templates/index.html`
3. **Funcionalidades**: Ajuste `static/js/dashboard.js`
4. **Queries**: Personalize em `app.py`

## 🐛 Solução de Problemas

### ❌ Erro de Conexão Oracle
```
Erro: ORA-12541: TNS:no listener
```
**Solução**: Verifique se o Oracle está rodando e acessível

### ❌ Erro de Dependências
```
ModuleNotFoundError: No module named 'cx_Oracle'
```
**Solução**: Instale o Oracle Instant Client e reinstale as dependências

### ❌ Erro de Permissão
```
ORA-00942: table or view does not exist
```
**Solução**: Verifique se o usuário tem permissão para acessar as tabelas

## 📞 Suporte

Para suporte técnico ou dúvidas sobre o dashboard:

1. Verifique a documentação SQL em `DOCUMENTACAO_SQL_RELATORIOS_PAG.md`
2. Consulte os logs da aplicação
3. Entre em contato com a equipe de TI

## 📄 Licença

Este projeto é propriedade da empresa PAG e destinado ao uso interno.

---

**Desenvolvido com ❤️ para a equipe PAG**
