# 📊 DOCUMENTAÇÃO COMPLETA - RELATÓRIOS SQL PADRONIZADOS PAG

## 🏢 SISTEMA CENTRAL DE RELATÓRIOS PAG

Este documento contém toda a documentação técnica dos relatórios SQL padronizados da empresa PAG, baseado na análise completa do sistema unificado localizado em `main.py`.

---

## 📋 ÍNDICE

1. [**ESTRUTURA DO SISTEMA**](#estrutura-do-sistema)
2. [**TABELAS ORACLE PRINCIPAIS**](#tabelas-oracle-principais)
3. [**CONCEITO DE DEPARTAMENTOS**](#conceito-de-departamentos-no-winthor)
4. [**CÁLCULOS FUNDAMENTAIS**](#calculos-fundamentais)
5. [**RELATÓRIOS DISPONÍVEIS**](#relatorios-disponiveis)
6. [**FILTROS E CONDIÇÕES**](#filtros-e-condicoes)
7. [**MÉTRICAS E INDICADORES**](#metricas-e-indicadores)
8. [**VIEWS CUSTOMIZADAS**](#views-customizadas)
9. [**FORMATAÇÃO E APRESENTAÇÃO**](#formatacao-e-apresentacao-de-dados)
10. [**EXEMPLOS PRÁTICOS - SELL OUT**](#exemplos-praticos)
11. [**EXEMPLOS PRÁTICOS - SELL IN**](#exemplos-praticos---sell-in-compras)
12. [**DASHBOARD SELL IN (COMPRAS)**](#dashboard-sell-in---sistema-de-compras)
13. [**DASHBOARD SELL OUT (VENDAS)**](#dashboard-sell-out---funcionalidades-especificas)

---

## 🏗️ ESTRUTURA DO SISTEMA

### **Sistema Unificado (main.py)**
O sistema principal é composto por **7 abas principais**:

1. **📦 Produtos Sem Venda** - `produtos_semvenda_interface.py`
2. **🔍 Falta de Produtos** - `falta_produtos_interface.py`
3. **📊 Relatório ABC** - `relatorio_abc_oracle.py`
4. **⚖️ Venda x Compra** - `vendaxcompra_interface.py`
5. **🎯 Campanha BRF** - `campanha_brf_interface.py`
6. **👥 Análise Vendedores** - `analise_vendedores_interface.py`
7. **📅 Comparação Mensal** - `comparacao_mensal_interface.py`

### **Configuração Oracle**
```python
DB_CONFIG = {
    'host': '10.0.0.10',
    'port': 1521,
    'service': 'WINT',
    'user': 'dicon',
    'password': 'wdicon01'
}
```

---

## 🗄️ TABELAS ORACLE PRINCIPAIS

### **📋 TABELAS DE PEDIDOS (SELL-OUT)**

#### **PCPEDC** - Cabeçalho dos Pedidos
```sql
CAMPOS PRINCIPAIS:
- NUMPED: Número do pedido
- CODUSUR: Código do vendedor (RCA)
- CODCLI: Código do cliente
- DATA: Data do pedido
- POSICAO: Posição do pedido ('F' = Faturado)
- DTCANCEL: Data de cancelamento (NULL = não cancelado)
- CONDVENDA: Condição de venda
- CODFILIAL: Código da filial ('1', '98')
```

#### **PCPEDI** - Itens dos Pedidos
```sql
CAMPOS PRINCIPAIS:
- NUMPED: Número do pedido (FK PCPEDC)
- CODPROD: Código do produto
- QT: Quantidade vendida
- PVENDA: Preço de venda unitário
- VLCUSTOFIN: Valor do custo financeiro unitário
- BONIFIC: Indica se é bonificação ('S'/'N')
- VLSUBTOTITEM: Valor subtotal do item
- VLOUTRASDESP: Valor outras despesas
- VLFRETE: Valor do frete
```

### **📦 TABELAS DE PRODUTOS**

#### **PCPRODUT** - Cadastro de Produtos
```sql
CAMPOS PRINCIPAIS:
- CODPROD: Código do produto
- DESCRICAO: Descrição do produto
- CODEPTO: Código do departamento
- PESOBRUTO: Peso bruto unitário (kg)
- PESOLIQ: Peso líquido unitário (kg)
- QTUNITCX: Quantidade de unidades por caixa
- EMBALAGEM: Tipo de embalagem
- DTEXCLUSAO: Data de exclusão (NULL = ativo)
- OBS2: Observações ('FL' = fora de linha)
- REVENDA: Produto para revenda ('S'/'N')
```

#### **PCDEPTO** - Departamentos
```sql
CAMPOS PRINCIPAIS:
- CODEPTO: Código do departamento
- DESCRICAO: Descrição do departamento

DEPARTAMENTOS PRINCIPAIS (AGRUPAMENTO POR FORNECEDOR):
- EXEMPLO: Departamento X = BEM BRASIL (Agrupa todos os CNPJs da Bem Brasil)
- EXEMPLO: Departamento Y = BEM BRASIL (Outros produtos Bem Brasil)
- EXEMPLO: Departamento Z = BRF (Agrupa todos os CNPJs da BRF)

CONCEITO: Os departamentos no Winthor representam o agrupamento 
de produtos por fornecedor principal, unificando múltiplos CNPJs 
da mesma empresa em um único departamento para facilitar análises.

Exemplo: A BRF possui mais de 5 CNPJs diferentes, mas todos os 
produtos ficam agrupados no departamento 103 para análise unificada.
```

### **👥 TABELAS DE USUÁRIOS**

#### **PCUSUARI** - Vendedores (RCAs)
```sql
CAMPOS PRINCIPAIS:
- CODUSUR: Código do usuário/vendedor
- NOME: Nome do vendedor
- CODSUPERVISOR: Código do supervisor

OBSERVAÇÃO: Campos como EMAIL e TELEFONE não existem na tabela 
PCUSUARI do sistema Winthor da empresa.
```

#### **PCSUPERV** - Supervisores
```sql
CAMPOS PRINCIPAIS:
- CODSUPERVISOR: Código do supervisor
- NOME: Nome do supervisor
```

### **🏪 TABELAS DE CLIENTES**

#### **PCCLIENT** - Cadastro de Clientes
```sql
CAMPOS PRINCIPAIS:
- CODCLI: Código do cliente
- CLIENTE: Nome/Razão social do cliente
- CODUSUR: Código do vendedor responsável
```

### **📦 TABELAS DE ESTOQUE**

#### **PCEST** - Estoque por Filial
```sql
CAMPOS PRINCIPAIS:
- CODPROD: Código do produto
- CODFILIAL: Código da filial
- QTESTGER: Quantidade estoque geral
- QTRESERV: Quantidade reservada
- QTBLOQUEADA: Quantidade bloqueada
- CUSTOFIN: Custo financeiro unitário
```

### **📥 TABELAS DE COMPRAS (SELL-IN)**

#### **PCNFENT** - Notas Fiscais de Entrada
```sql
CAMPOS PRINCIPAIS:
- NUMTRANSENT: Número da transação de entrada
- DTENT: Data de entrada
- TOTPESO: Peso total da nota fiscal (JÁ CALCULADO)
- VLTOTAL: Valor total da nota fiscal
```

#### **PCMOV** - Movimentações de Estoque
```sql
CAMPOS PRINCIPAIS:
- NUMTRANSENT: Número da transação (FK PCNFENT)
- CODPROD: Código do produto
- CODOPER: Código da operação ('E' = Entrada)
- CODEPTO: Código do departamento
- QT: Quantidade movimentada
- PUNIT: Preço unitário
```

---

## 🏢 CONCEITO DE DEPARTAMENTOS NO WINTHOR

### **📋 AGRUPAMENTO POR FORNECEDOR**

**IMPORTANTE:** Os departamentos no sistema Winthor da empresa **NÃO** representam categorias de produtos, mas sim **agrupamentos por fornecedor principal**.

#### **🔄 Como Funciona:**

1. **Múltiplos CNPJs = Um Departamento**
   - Uma empresa como BRF possui mais de 5 CNPJs diferentes
   - Todos os produtos de todos os CNPJs da BRF ficam em UM departamento específico
   - Facilita análises consolidadas por marca/fornecedor

2. **Exemplo Prático - Conceito:**
   ```sql
   -- EXEMPLO: Se a BRF estiver no departamento X (pode ser qualquer número):
   -- CNPJ: 01.234.567/0001-89 (BRF S.A. - Matriz)
   -- CNPJ: 01.234.567/0002-70 (BRF S.A. - Filial 1)
   -- CNPJ: 01.234.567/0003-51 (BRF S.A. - Filial 2)
   -- CNPJ: 01.234.567/0004-32 (BRF S.A. - Filial 3)
   -- E assim por diante...
   
   -- Resultado: TODOS ficam agrupados no MESMO CODEPTO
   -- O número do departamento varia conforme configuração da empresa
   ```

3. **Exemplo Prático - Bem Brasil:**
   ```sql
   -- EXEMPLO: Múltiplos CNPJs da Bem Brasil podem ficar em departamentos Y e Z:
   -- Departamento Y: Produtos principais Bem Brasil
   -- Departamento Z: Outros produtos Bem Brasil
   -- Os números Y e Z são específicos da configuração da empresa
   ```

#### **🎯 Vantagens desta Estrutura:**

- **Análise Consolidada:** Ver performance total por fornecedor
- **Campanhas Unificadas:** Agrupar todos os produtos da mesma marca
- **Relatórios Simplificados:** Não precisa filtrar por múltiplos CNPJs
- **Gestão Comercial:** Negociação e metas por fornecedor principal

#### **💡 Uso nos Relatórios:**

```sql
-- Para analisar TODA a BRF (todos os CNPJs):
WHERE P.CODEPTO = [numero_do_departamento_brf]

-- Para analisar TODA a Bem Brasil:
WHERE P.CODEPTO IN ([depto_bem_brasil_1], [depto_bem_brasil_2])

-- IMPORTANTE: Os números dos departamentos são específicos 
-- da configuração da sua empresa no Winthor
-- Não precisa se preocupar com CNPJs individuais!
```

---

## 🧮 CÁLCULOS FUNDAMENTAIS

### **💰 FATURAMENTO BRUTO**
```sql
-- Fórmula padrão usada em todos os relatórios
FATURAMENTO_BRUTO = 
    SUM(
        CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN
            DECODE(C.CONDVENDA, 
                5, 0,    -- Condição 5: Excluída
                6, 0,    -- Condição 6: Excluída  
                11, 0,   -- Condição 11: Excluída
                12, 0,   -- Condição 12: Excluída
                ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)
            )
        ELSE 0 
        END
    )

-- Explicação:
-- 1. Ignora bonificações (BONIFIC = 'N')
-- 2. Exclui condições de venda específicas (5,6,11,12)
-- 3. Multiplica quantidade × preço de venda
-- 4. Arredonda para 2 casas decimais
```

### **💸 DEVOLUÇÕES**
```sql
-- Usando VIEW customizada da empresa
SELECT 
    CODUSUR,
    SUM(NVL(VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO,
    SUM(NVL(VLCUSTOFIN, 0)) AS CUSTO_DEVOLVIDO
FROM VIEW_DEVOL_RESUMO_FATURAMENTO
WHERE DTENT BETWEEN [data_inicio] AND [data_fim]
GROUP BY CODUSUR

-- Campos da VIEW:
-- VLDEVOLUCAO: Valor da devolução
-- VLCUSTOFIN: Custo financeiro da devolução
-- DTENT: Data da devolução
-- CODUSUR: Código do vendedor
-- CODPROD: Código do produto
```

### **💵 FATURAMENTO LÍQUIDO**
```sql
FATURAMENTO_LIQUIDO = FATURAMENTO_BRUTO - VALOR_DEVOLVIDO

-- Fórmula aplicada:
(NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS FATURAMENTO_LIQUIDO
```

### **💲 CUSTO TOTAL**
```sql
-- Custo das vendas
CUSTO_BRUTO = 
    SUM(
        CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN
            DECODE(C.CONDVENDA, 
                5, 0, 6, 0, 11, 0, 12, 0,
                NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)
            )
        ELSE 0 
        END
    )

-- Custo líquido (descontando devoluções)
CUSTO_LIQUIDO = CUSTO_BRUTO - CUSTO_DEVOLVIDO
```

### **📊 MARGEM DE LUCRO**
```sql
-- Margem absoluta (R$)
MARGEM_TOTAL = FATURAMENTO_LIQUIDO - CUSTO_LIQUIDO

-- Margem percentual (%)
MARGEM_PERCENTUAL = 
    CASE WHEN FATURAMENTO_LIQUIDO > 0 THEN
        ((FATURAMENTO_LIQUIDO - CUSTO_LIQUIDO) / FATURAMENTO_LIQUIDO) * 100
    ELSE 0 
    END
```

### **👥 POSITIVAÇÃO**
```sql
-- Número de clientes únicos atendidos
POSITIVACAO = COUNT(DISTINCT C.CODCLI)

-- Usado para medir alcance do vendedor
-- Quanto maior, melhor a cobertura de mercado
```

### **🛍️ MIX DE PRODUTOS**
```sql
-- Número de produtos únicos vendidos
MIX_PRODUTOS = COUNT(DISTINCT I.CODPROD)

-- Indica variedade de produtos vendidos
-- Mix maior = portfólio mais diversificado
```

### **📦 CÁLCULO DE CAIXAS**

#### **🛒 CAIXAS VENDIDAS (Sell Out)**
```sql
-- Conversão de unidades vendidas para caixas
CAIXAS_VENDIDAS = 
    ROUND(SUM(
        CASE WHEN NVL(I.BONIFIC, 'N') = 'N' AND P.QTUNITCX > 0 THEN
            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0,
                NVL(I.QT, 0) / P.QTUNITCX
            )
        ELSE 0 
        END
    ), 2)

-- Explicação:
-- Divide quantidade vendida pela quantidade por caixa
-- Arredonda para 2 casas decimais
-- Só calcula se QTUNITCX > 0 (evita divisão por zero)
```

#### **📦 CAIXAS EM ESTOQUE (Baseado no catalogo_mestre.py)**
```sql
-- Conversão de estoque disponível para caixas (FÓRMULA OFICIAL)
ESTOQUE_CAIXAS = 
    ROUND(COALESCE(
        (E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA) / NULLIF(P.QTUNITCX, 1), 
        (E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA)
    ), 2)

-- CONDIÇÕES OBRIGATÓRIAS:
-- 1. APENAS FILIAL 1: E.CODFILIAL = '1'
-- 2. ESTOQUE DISPONÍVEL: (QTESTGER - QTRESERV - QTBLOQUEADA)
-- 3. FILTROS DE PRODUTO:
--    - P.DTEXCLUSAO IS NULL (não excluído)
--    - (P.OBS2 <> 'FL' OR P.OBS2 IS NULL) (não fora de linha)
--    - P.REVENDA = 'S' (produto para revenda)
--    - NVL((E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA), 0) > 0 (tem estoque)

-- Explicação:
-- Se QTUNITCX > 1: divide estoque disponível por QTUNITCX
-- Se QTUNITCX = 1 ou NULL: retorna estoque em unidades
-- NULLIF(P.QTUNITCX, 1) evita divisão desnecessária por 1
-- COALESCE garante que sempre retorne um valor válido
```

#### **⚠️ OBSERVAÇÕES CRÍTICAS SOBRE CAIXAS**

**🎯 CAMPO CORRETO:**
- **✅ USAR:** `P.QTUNITCX` (Quantidade de unidades por caixa)
- **❌ NÃO USAR:** `P.QTUNIT` (campo que não existe no sistema)

**🏢 FILIAL PARA ESTOQUE:**
- **✅ SEMPRE:** Filial 1 (`E.CODFILIAL = '1'`)
- **❌ NUNCA:** Somar múltiplas filiais para caixas

**📦 ESTOQUE DISPONÍVEL:**
- **✅ FÓRMULA:** `(E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA)`
- **❌ ERRO:** Usar apenas `E.QTESTGER` (inclui bloqueado/reservado)

**🔢 CONVERSÃO INTELIGENTE:**
- Se `QTUNITCX = 1`: produto vendido por unidade → retorna unidades
- Se `QTUNITCX > 1`: produto vendido por caixa → retorna caixas
- Se `QTUNITCX = NULL`: trata como unidade → retorna unidades

**📋 EXEMPLO PRÁTICO:**
```sql
-- Produto A: QTUNITCX = 12 (vendido por caixa)
-- Estoque: 120 unidades → 120 ÷ 12 = 10 caixas

-- Produto B: QTUNITCX = 1 (vendido por unidade) 
-- Estoque: 50 unidades → 50 ÷ 1 = 50 unidades (não converte)

-- Produto C: QTUNITCX = NULL (sem definição)
-- Estoque: 30 unidades → 30 unidades (NULLIF evita divisão)
```

### **⚖️ PESO TOTAL**
```sql
-- Peso total vendido em KG
PESO_TOTAL = SUM(I.QT * P.PESOBRUTO)

-- Multiplica quantidade vendida × peso bruto unitário
-- Resultado em quilogramas

-- OBSERVAÇÃO IMPORTANTE:
-- Usa PESOBRUTO (não PESOLIQ) conforme padrão do sistema
-- PESOBRUTO: Peso bruto do produto (com embalagem)
-- PESOLIQ: Peso líquido do produto (sem embalagem)
```

### **🎯 TICKET MÉDIO**
```sql
-- Valor médio por pedido
TICKET_MEDIO = 
    CASE WHEN TOTAL_PEDIDOS > 0 THEN
        FATURAMENTO_LIQUIDO / TOTAL_PEDIDOS
    ELSE 0 
    END
```

---

## 📊 RELATÓRIOS DISPONÍVEIS

### **1. 👥 ANÁLISE DE VENDEDORES**

#### **Objetivo:** Análise completa da performance individual dos vendedores

#### **Métricas Calculadas:**
- Faturamento total e líquido
- Margem absoluta e percentual  
- Peso total vendido (kg)
- Caixas totais vendidas
- Número de pedidos
- Positivação (clientes únicos)
- Mix de produtos
- Ticket médio por pedido
- Ranking por faturamento
- Performance vs meta

#### **Filtros Disponíveis:**
- Período (data início/fim)
- Departamento específico
- Produtos específicos (múltiplos códigos)
- Vendedores específicos (RCAs)
- Supervisores (múltipla seleção)

#### **Query Principal:**
```sql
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
        SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' AND P.QTUNITCX > 0 THEN 
            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                NVL(I.QT, 0) / P.QTUNITCX) 
            ELSE 0 END) AS CAIXAS_TOTAL
    FROM PCPEDC C 
    JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
    JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
    WHERE C.DATA BETWEEN TO_DATE('01/01/2025', 'DD/MM/YYYY') 
                     AND TO_DATE('31/12/2025', 'DD/MM/YYYY')
      AND C.CODFILIAL IN ('1', '98') 
      AND C.POSICAO = 'F' 
      AND C.DTCANCEL IS NULL 
      AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
    GROUP BY C.CODUSUR
), 
DEVOLUCOES AS (
    SELECT 
        CODUSUR, 
        SUM(NVL(VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO, 
        SUM(NVL(VLCUSTOFIN, 0)) AS CUSTO_DEVOLVIDO
    FROM VIEW_DEVOL_RESUMO_FATURAMENTO
    WHERE DTENT BETWEEN TO_DATE('01/01/2025', 'DD/MM/YYYY') 
                    AND TO_DATE('31/12/2025', 'DD/MM/YYYY')
    GROUP BY CODUSUR
)
SELECT 
    U.CODUSUR, 
    U.NOME AS NOME_VENDEDOR, 
    NVL(V.QTD_PEDIDOS, 0) AS TOTAL_PEDIDOS, 
    NVL(V.POSITIVACAO, 0) AS POSITIVACAO, 
    NVL(V.MIX_PRODUTOS, 0) AS MIX_PRODUTOS,
    (NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS FATURAMENTO_TOTAL,
    (NVL(V.CUSTO_BRUTO, 0) - NVL(D.CUSTO_DEVOLVIDO, 0)) AS CUSTO_TOTAL,
    NVL(V.PESO_TOTAL, 0) AS PESO_TOTAL_VENDIDO,
    NVL(V.CAIXAS_TOTAL, 0) AS CAIXAS_TOTAL_VENDIDAS
FROM PCUSUARI U 
LEFT JOIN VENDAS_VALIDAS V ON U.CODUSUR = V.CODUSUR 
LEFT JOIN DEVOLUCOES D ON U.CODUSUR = D.CODUSUR
ORDER BY FATURAMENTO_TOTAL DESC;
```

### **2. 📅 COMPARAÇÃO MENSAL**

#### **Objetivo:** Comparar performance dos vendedores mês a mês

#### **Características:**
- Análise mensal detalhada
- Comparação entre meses do mesmo ano
- Ranking mensal de vendedores
- Evolução temporal da performance

#### **Query Base:**
```sql
WITH VENDAS_VALIDAS AS (
    SELECT 
        C.CODUSUR, 
        EXTRACT(MONTH FROM C.DATA) AS MES,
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
        SUM(I.QT * P.PESOBRUTO) AS PESO_TOTAL
    FROM PCPEDC C 
    JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
    JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
    WHERE EXTRACT(YEAR FROM C.DATA) = 2025
      AND C.CODFILIAL IN ('1', '98') 
      AND C.POSICAO = 'F' 
      AND C.DTCANCEL IS NULL 
      AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
    GROUP BY C.CODUSUR, EXTRACT(MONTH FROM C.DATA)
)
-- [Continua com DEVOLUCOES e SELECT final...]
```

### **3. 📊 RELATÓRIO ABC**

#### **Objetivo:** Análise ABC de produtos com estoque, vendas e compras

#### **Características:**
- Classificação ABC por faturamento
- Análise de giro de estoque
- Comparação venda vs compra vs estoque
- Identificação de produtos estratégicos

#### **Estrutura da Query:**
```sql
WITH ESTOQUE_BASE AS (
    SELECT 
        P.CODPROD,
        P.DESCRICAO,
        P.EMBALAGEM,
        D.DESCRICAO AS DEPARTAMENTO,
        P.QTUNITCX,
        COALESCE((E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA), 0) AS ESTOQUE_UNIDADES,
        E.CUSTOFIN
    FROM PCPRODUT P
    LEFT JOIN PCDEPTO D ON P.CODEPTO = D.CODEPTO
    LEFT JOIN PCEST E ON P.CODPROD = E.CODPROD AND E.CODFILIAL = '1'
    WHERE P.DTEXCLUSAO IS NULL 
      AND (P.OBS2 <> 'FL' OR P.OBS2 IS NULL) 
      AND P.REVENDA = 'S'
),
VENDAS AS (
    -- Query de vendas similar às outras
),
COMPRAS AS (
    SELECT 
        M.CODPROD,
        SUM(M.QT) AS QT_COMPRADA,
        SUM(M.QT * M.PUNIT) AS VALOR_COMPRADO
    FROM PCNFENT N 
    JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
    WHERE N.DTENT BETWEEN [periodo]
      AND N.VLTOTAL > 0
    GROUP BY M.CODPROD
)
-- [SELECT final combinando todas as CTEs...]
```

### **4. ⚖️ VENDA X COMPRA**

#### **Objetivo:** Comparar vendas vs compras por produto

#### **Análises:**
- Produtos com venda sem compra (possível ruptura)
- Produtos com compra sem venda (estoque parado)
- Giro de estoque
- Eficiência de compras

### **5. 🎯 CAMPANHA BRF**

#### **Objetivo:** Análise específica de campanhas de vendas BRF

#### **Características:**
- Foco no departamento 103 (BRF)
- Análise por peso vendido
- Produtos específicos de campanha
- Metas de vendedores

#### **Query Específica:**
```sql
SELECT
    U.NOME AS "NOME DO VENDEDOR",
    SUM(I.QT * P.PESOLIQ) AS "QUANTIDADE EM PESO VENDIDO"
FROM PCPEDC C
JOIN PCPEDI I ON C.NUMPED = I.NUMPED
JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
JOIN PCUSUARI U ON C.CODUSUR = U.CODUSUR
WHERE C.POSICAO = 'F'
  AND C.DATA BETWEEN [periodo]
  AND P.CODEPTO = 103 -- DEPARTAMENTO BRF
  AND P.CODPROD IN ([produtos_campanha])
GROUP BY U.NOME
ORDER BY "QUANTIDADE EM PESO VENDIDO" DESC;
```

### **6. 📦 PRODUTOS SEM VENDA**

#### **Objetivo:** Identificar produtos com estoque mas sem vendas

#### **Análises:**
- Produtos parados no estoque
- Valor imobilizado
- Sugestões de ação (promoção, desconto, etc.)

### **7. 🔍 FALTA DE PRODUTOS**

#### **Objetivo:** Identificar produtos com vendas mas sem estoque

#### **Análises:**
- Produtos em ruptura
- Perda de vendas potencial
- Necessidade de reposição

---

## 🔧 FILTROS E CONDIÇÕES

### **🚫 CONDIÇÕES DE VENDA EXCLUÍDAS**

```sql
-- Condições sempre excluídas dos relatórios
C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)

-- Motivos da exclusão:
-- 4: Vendas específicas não contabilizadas
-- 8: Operações especiais
-- 10: Transferências internas
-- 13: Devoluções
-- 20: Bonificações
-- 98: Testes/Simulações
-- 99: Operações canceladas
```

### **📍 FILIAIS CONSIDERADAS**

```sql
-- Filiais padrão do sistema
C.CODFILIAL IN ('1', '98')

-- '1': Filial principal
-- '98': Filial secundária/depósito
```

### **✅ STATUS DOS PEDIDOS**

```sql
-- Apenas pedidos válidos
C.POSICAO = 'F'        -- Faturados
C.DTCANCEL IS NULL     -- Não cancelados
NVL(I.BONIFIC, 'N') = 'N'  -- Não bonificações
```

### **🏢 DEPARTAMENTOS PRINCIPAIS**

```sql
-- Departamentos mais utilizados (AGRUPAMENTO POR FORNECEDOR)
-- ATENÇÃO: Os números são EXEMPLOS, variam conforme configuração da empresa

EXEMPLO_DEPTO_A: BEM BRASIL (Agrupa todos os CNPJs da Bem Brasil)
EXEMPLO_DEPTO_B: BEM BRASIL (Outros produtos Bem Brasil)  
EXEMPLO_DEPTO_C: BRF (Agrupa todos os CNPJs da BRF)

-- CONCEITO IMPORTANTE:
-- Os departamentos no Winthor unificam múltiplos CNPJs do mesmo fornecedor
-- Exemplo: BRF tem +5 CNPJs diferentes, mas todos ficam no MESMO departamento
-- Os números dos departamentos são específicos de cada empresa
-- Facilita análises consolidadas por marca/fornecedor principal
```

### **👥 VENDEDORES ATIVOS**

```sql
-- Lista padrão de vendedores ativos
VENDEDORES_ATIVOS = [33, 66, 6, 41, 63, 15, 31, 111, 86, 130, 
                     108, 9, 40, 91, 118, 23, 1, 2, 12, 51]
```

---

## 📈 MÉTRICAS E INDICADORES

### **🎯 METAS CONFIGURADAS**

```python
# Configurações de metas (analise_vendedores_interface.py)
META_MARGEM_MINIMA = 15.0      # 15% margem mínima
META_FATURAMENTO_MENSAL = 50000.0  # R$ 50.000 por mês
```

### **📊 CLASSIFICAÇÃO ABC**

```python
# Percentuais de classificação ABC
CLASSE_A = 80%  # 80% do faturamento
CLASSE_B = 15%  # 15% do faturamento  
CLASSE_C = 5%   # 5% do faturamento
```

### **⭐ CLASSIFICAÇÃO DE MARGEM**

```python
MARGEM_EXCELENTE = 20%   # Acima de 20%
MARGEM_BOA = 15-20%      # Entre 15% e 20%
MARGEM_REGULAR = 10-15%  # Entre 10% e 15%
MARGEM_RUIM = 0-10%      # Abaixo de 10%
```

### **🏆 CLASSIFICAÇÃO DE FATURAMENTO**

```python
FATURAMENTO_EXCELENTE = Meta × 1.2  # 120% da meta
FATURAMENTO_BOM = Meta × 1.0        # 100% da meta
FATURAMENTO_REGULAR = Meta × 0.7    # 70% da meta
FATURAMENTO_RUIM = Meta × 0.0       # Abaixo de 70%
```

---

## 🔍 VIEWS CUSTOMIZADAS

### **VIEW_DEVOL_RESUMO_FATURAMENTO**

**Objetivo:** Centralizar dados de devoluções com cálculos padronizados

```sql
-- Campos disponíveis na VIEW:
CODUSUR: Código do vendedor
CODPROD: Código do produto
DTENT: Data da devolução
VLDEVOLUCAO: Valor da devolução (já calculado)
VLCUSTOFIN: Custo financeiro da devolução
```

**Uso nos Relatórios:**
```sql
-- Padrão de uso em todos os relatórios
SELECT 
    CODUSUR,
    SUM(NVL(VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO,
    SUM(NVL(VLCUSTOFIN, 0)) AS CUSTO_DEVOLVIDO
FROM VIEW_DEVOL_RESUMO_FATURAMENTO
WHERE DTENT BETWEEN [periodo]
GROUP BY CODUSUR
```

---

## 🎨 FORMATAÇÃO E APRESENTAÇÃO DE DADOS

### **💱 FUNÇÕES DE FORMATAÇÃO PADRÃO**

O sistema utiliza funções específicas para formatação dos dados nos relatórios:

#### **💰 Formatação de Moeda**
```python
def format_currency(value):
    if pd.isna(value): return "R$ 0,00"
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

# Exemplo: 1234.56 → "R$ 1.234,56"
```

#### **🔢 Formatação de Números**
```python
def format_number(value):
    if pd.isna(value): return "0"
    return f"{int(value):,}".replace(",", ".")

# Exemplo: 1234 → "1.234"
```

#### **⚖️ Formatação de Peso**
```python
def format_weight(value):
    if pd.isna(value): return "0,0 KG"
    return f"{value:,.1f} KG".replace(",", "X").replace(".", ",").replace("X", ".")

# Exemplo: 1234.5 → "1.234,5 KG"
```

#### **📊 Formatação de Percentual**
```python
def format_percentage(value):
    if pd.isna(value) or value==0: return "0,00%"
    return f"{value:.2f}%".replace(".", ",")

# Exemplo: 15.75 → "15,75%"
```

### **📈 CÁLCULO DE VARIAÇÃO ENTRE PERÍODOS**

#### **🔄 Delta com Setas**
```python
def display_delta_arrow(atual, anterior):
    if pd.isna(anterior) or anterior==0:
        return "—"
    delta = (atual - anterior) / anterior * 100
    if delta > 0.01:
        return f"🔼 {delta:.2f}%"
    elif delta < -0.01:
        return f"🔻 {abs(delta):.2f}%"
    else:
        return "—"

# Usado para mostrar variação com indicadores visuais
```

#### **📊 Variação Percentual Simples**
```python
def value_delta(atual, anterior):
    if pd.isna(anterior) or anterior==0:
        return 0
    return (atual - anterior)/anterior*100

# Usado nos cards de métricas do dashboard
```

### **📅 ANÁLISE MENSAL AVANÇADA**

#### **🗓️ Truncamento de Datas por Mês**
```sql
-- Agrupa dados por mês completo
TRUNC(C.DATA, 'MM') AS MES_ANO

-- Resultado: '2025-01-01' para qualquer dia de janeiro/2025
-- Facilita agrupamento mensal
```

#### **📊 Formatação Milhões**
```python
# Conversão para milhões com formatação brasileira
df['FATURAMENTO_TEXT'] = (df['FATURAMENTO_LIQUIDO'] / 1_000_000).map(
    '{:,.1f} Mi'.format).str.replace(',', 'X').str.replace('.', ',').replace('X', '.')

# Exemplo: 1234567.89 → "1,2 Mi"
```

### **🎯 SUPERVISORES ATIVOS**

#### **👥 Lista de Supervisores Padrão**
```sql
-- Supervisores considerados ativos no sistema
SELECT CODSUPERVISOR, NOME 
FROM PCSUPERV 
WHERE CODSUPERVISOR IN (1, 2, 3, 4, 5, 7) 
ORDER BY NOME
```

### **📊 MÉTRICAS DE DASHBOARD**

#### **🏆 Indicadores Principais**
```sql
-- Métricas exibidas nos cards principais:
1. FATURAMENTO_LIQUIDO: Vendas - Devoluções
2. QTD_PEDIDOS: Total de pedidos no período
3. POSITIVACAO: Clientes únicos atendidos (COUNT DISTINCT CODCLI)
4. VENDEDORES_ATIVOS: Vendedores com faturamento > 0
5. MIX_MEDIO: Média de produtos por vendedor
6. PESO_TOTAL: Peso total vendido em KG
7. MARGEM_PERCENTUAL: (Faturamento - Custo) / Faturamento * 100
8. CUSTO_LIQUIDO: Custo das vendas - Custo das devoluções
```

#### **📈 Fórmula de Margem no Dashboard**
```python
# Cálculo da margem percentual
margem_atual = ((total_faturamento_atual - total_custo_atual) / 
                total_faturamento_atual) * 100 if total_faturamento_atual > 0 else 0
```

### **🔍 FILTROS AVANÇADOS**

#### **👨‍💼 Filtro por Supervisor**
```sql
-- Aplicado tanto em vendas quanto devoluções
filtro_supervisor_vendas_sql = f"AND C.CODUSUR IN (
    SELECT CODUSUR FROM PCUSUARI 
    WHERE CODSUPERVISOR IN ({codigos_str})
)"

filtro_supervisor_devolucao_sql = f"AND D.CODUSUR IN (
    SELECT CODUSUR FROM PCUSUARI 
    WHERE CODSUPERVISOR IN ({codigos_str})
)"
```

---

## 💡 EXEMPLOS PRÁTICOS

### **📊 Exemplo 1: Faturamento de um Vendedor**

```sql
-- Obter faturamento líquido do vendedor 33 em julho/2025
WITH VENDAS AS (
    SELECT 
        SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0,
                ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
            ELSE 0 END) AS VALOR_BRUTO
    FROM PCPEDC C
    JOIN PCPEDI I ON C.NUMPED = I.NUMPED
    WHERE C.CODUSUR = 33
      AND C.DATA BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                     AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
      AND C.CODFILIAL IN ('1', '98')
      AND C.POSICAO = 'F'
      AND C.DTCANCEL IS NULL
      AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
),
DEVOLUCOES AS (
    SELECT SUM(NVL(VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO
    FROM VIEW_DEVOL_RESUMO_FATURAMENTO
    WHERE CODUSUR = 33
      AND DTENT BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                    AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
)
SELECT 
    (V.VALOR_BRUTO - D.VALOR_DEVOLVIDO) AS FATURAMENTO_LIQUIDO
FROM VENDAS V, DEVOLUCOES D;
```

### **🎯 Exemplo 2: Top 5 Produtos BRF por Faturamento**

```sql
-- Top 5 produtos do departamento BRF (103)
SELECT 
    P.CODPROD,
    P.DESCRICAO,
    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
        DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0,
            ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
        ELSE 0 END) AS FATURAMENTO_BRUTO
FROM PCPEDC C
JOIN PCPEDI I ON C.NUMPED = I.NUMPED
JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
WHERE C.DATA BETWEEN TO_DATE('01/01/2025', 'DD/MM/YYYY') 
                 AND TO_DATE('31/12/2025', 'DD/MM/YYYY')
  AND P.CODEPTO = [DEPTO_BRF]  -- Departamento da BRF (número varia por empresa)
  AND C.CODFILIAL IN ('1', '98')
  AND C.POSICAO = 'F'
  AND C.DTCANCEL IS NULL
  AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
GROUP BY P.CODPROD, P.DESCRICAO
ORDER BY FATURAMENTO_BRUTO DESC
FETCH FIRST 5 ROWS ONLY;
```

### **👥 Exemplo 3: Positivação por Vendedor**

```sql
-- Número de clientes únicos por vendedor
SELECT 
    U.CODUSUR,
    U.NOME,
    COUNT(DISTINCT C.CODCLI) AS POSITIVACAO,
    COUNT(DISTINCT C.NUMPED) AS TOTAL_PEDIDOS,
    ROUND(COUNT(DISTINCT C.CODCLI) / COUNT(DISTINCT C.NUMPED), 2) AS CLIENTES_POR_PEDIDO
FROM PCPEDC C
JOIN PCUSUARI U ON C.CODUSUR = U.CODUSUR
WHERE C.DATA BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                 AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
  AND C.CODFILIAL IN ('1', '98')
  AND C.POSICAO = 'F'
  AND C.DTCANCEL IS NULL
  AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
GROUP BY U.CODUSUR, U.NOME
ORDER BY POSITIVACAO DESC;
```

### **📦 Exemplo 4: Conversão para Caixas**

```sql
-- Vendas em caixas por produto (COMPLETA com todas as validações)
SELECT 
    P.CODPROD,
    P.DESCRICAO,
    P.QTUNITCX AS UNIDADES_POR_CAIXA,
    SUM(I.QT) AS UNIDADES_VENDIDAS,
    CASE WHEN P.QTUNITCX > 0 THEN 
        ROUND(SUM(I.QT) / P.QTUNITCX, 2) 
        ELSE 0 
    END AS CAIXAS_VENDIDAS,
    -- Cálculo igual ao usado nos relatórios principais
    SUM(
        CASE WHEN NVL(I.BONIFIC, 'N') = 'N' AND P.QTUNITCX > 0 THEN
            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0,
                NVL(I.QT, 0) / P.QTUNITCX
            )
        ELSE 0 
        END
    ) AS CAIXAS_VENDIDAS_PADRAO
FROM PCPEDC C
JOIN PCPEDI I ON C.NUMPED = I.NUMPED
JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
WHERE C.DATA BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                 AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
  AND C.CODFILIAL IN ('1', '98')
  AND C.POSICAO = 'F'
  AND C.DTCANCEL IS NULL
  AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
  AND P.CODEPTO = [DEPTO_BRF]  -- Departamento da BRF (número varia por empresa)
GROUP BY P.CODPROD, P.DESCRICAO, P.QTUNITCX
ORDER BY CAIXAS_VENDIDAS DESC;

-- EXPLICAÇÃO DA CONVERSÃO:
-- QTUNITCX = Quantidade de unidades por caixa (cadastro do produto)
-- Exemplo: Se QTUNITCX = 12, significa que 1 caixa = 12 unidades
-- Se vendi 120 unidades: 120 ÷ 12 = 10 caixas
-- IMPORTANTE: Sempre validar se QTUNITCX > 0 para evitar divisão por zero
```

### **⚖️ Exemplo 5: Peso Total Vendido**

```sql
-- Peso total vendido por vendedor
SELECT 
    U.CODUSUR,
    U.NOME,
    ROUND(SUM(I.QT * P.PESOBRUTO), 2) AS PESO_TOTAL_KG,
    ROUND(SUM(I.QT * P.PESOBRUTO) / 1000, 2) AS PESO_TOTAL_TONELADAS
FROM PCPEDC C
JOIN PCPEDI I ON C.NUMPED = I.NUMPED
JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
JOIN PCUSUARI U ON C.CODUSUR = U.CODUSUR
WHERE C.DATA BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                 AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
  AND C.CODFILIAL IN ('1', '98')
  AND C.POSICAO = 'F'
  AND C.DTCANCEL IS NULL
  AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
GROUP BY U.CODUSUR, U.NOME
ORDER BY PESO_TOTAL_KG DESC;
```

---

## 🚚 EXEMPLOS PRÁTICOS - SELL IN (COMPRAS)

### **📊 Exemplo 6: Compras por Fornecedor**

```sql
-- Top fornecedores por valor comprado no período
SELECT
    F.FORNECEDOR,
    D.DESCRICAO AS DEPARTAMENTO,
    COUNT(DISTINCT N.NUMTRANSENT) AS QTD_NOTAS,
    SUM(M.QT * M.PUNIT) AS VALOR_TOTAL_COMPRADO,
    SUM(M.QT * P.PESOBRUTO) AS PESO_TOTAL_COMPRADO
FROM PCNFENT N
JOIN PCFORNEC F ON N.CODFORNEC = F.CODFORNEC
JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
JOIN PCPRODUT P ON M.CODPROD = P.CODPROD
JOIN PCDEPTO D ON P.CODEPTO = D.CODEPTO
WHERE N.DTENT BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                  AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
  AND N.VLTOTAL > 0
GROUP BY F.FORNECEDOR, D.DESCRICAO
ORDER BY VALOR_TOTAL_COMPRADO DESC;
```

### **🏢 Exemplo 7: Análise por Departamento (Compras)**

```sql
-- Compras consolidadas por departamento (agrupamento de fornecedores)
SELECT
    D.DESCRICAO AS DEPARTAMENTO,
    COUNT(DISTINCT F.CODFORNEC) AS QTD_CNPJS_DIFERENTES,
    COUNT(DISTINCT N.NUMTRANSENT) AS QTD_NOTAS_FISCAIS,
    SUM(M.QT * M.PUNIT) AS VALOR_TOTAL_DEPARTAMENTO,
    ROUND(SUM(M.QT * P.PESOBRUTO), 2) AS PESO_TOTAL_KG
FROM PCNFENT N
JOIN PCFORNEC F ON N.CODFORNEC = F.CODFORNEC
JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
JOIN PCPRODUT P ON M.CODPROD = P.CODPROD
JOIN PCDEPTO D ON P.CODEPTO = D.CODEPTO
WHERE N.DTENT BETWEEN TO_DATE('01/01/2025', 'DD/MM/YYYY') 
                  AND TO_DATE('31/12/2025', 'DD/MM/YYYY')
  AND N.VLTOTAL > 0
  AND D.CODEPTO IN ([DEPTO_A], [DEPTO_B], [DEPTO_C]) -- Principais departamentos (números variam)
GROUP BY D.DESCRICAO
ORDER BY VALOR_TOTAL_DEPARTAMENTO DESC;
```

### **📈 Exemplo 8: Evolução Semanal de Compras**

```sql
-- Compras por semana (baseado no Dashboard Sell In)
SELECT
    TO_CHAR(TRUNC(N.DTENT, 'IW'), 'DD/MM') AS INICIO_SEMANA,
    EXTRACT(WEEK FROM N.DTENT) AS NUMERO_SEMANA,
    COUNT(DISTINCT N.NUMTRANSENT) AS QTD_NOTAS,
    SUM(M.QT * M.PUNIT) AS VALOR_SEMANAL,
    ROUND(SUM(M.QT * P.PESOBRUTO), 2) AS PESO_SEMANAL_KG
FROM PCNFENT N
JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
JOIN PCPRODUT P ON M.CODPROD = P.CODPROD
WHERE N.DTENT BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                  AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
  AND N.VLTOTAL > 0
GROUP BY TRUNC(N.DTENT, 'IW'), EXTRACT(WEEK FROM N.DTENT)
ORDER BY TRUNC(N.DTENT, 'IW');
```

### **🎯 Exemplo 9: Top Produtos Comprados por Departamento**

```sql
-- Produtos mais comprados da BRF (departamento varia por empresa)
SELECT
    P.CODPROD,
    P.DESCRICAO AS PRODUTO,
    COUNT(DISTINCT F.CODFORNEC) AS QTD_FORNECEDORES_DIFERENTES,
    SUM(M.QT) AS QTD_TOTAL_COMPRADA,
    SUM(M.QT * M.PUNIT) AS VALOR_TOTAL_PRODUTO,
    ROUND(AVG(M.PUNIT), 2) AS PRECO_MEDIO_COMPRA,
    ROUND(SUM(M.QT * P.PESOBRUTO), 2) AS PESO_TOTAL_KG
FROM PCNFENT N
JOIN PCFORNEC F ON N.CODFORNEC = F.CODFORNEC
JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
JOIN PCPRODUT P ON M.CODPROD = P.CODPROD
WHERE N.DTENT BETWEEN TO_DATE('01/01/2025', 'DD/MM/YYYY') 
                  AND TO_DATE('31/12/2025', 'DD/MM/YYYY')
  AND N.VLTOTAL > 0
  AND P.CODEPTO = [DEPTO_BRF]  -- Departamento da BRF (número varia por empresa)
GROUP BY P.CODPROD, P.DESCRICAO
ORDER BY VALOR_TOTAL_PRODUTO DESC
FETCH FIRST 10 ROWS ONLY;
```

### **🔄 Exemplo 10: Comparação Sell In vs Sell Out**

```sql
-- Análise completa: Compras vs Vendas por produto
WITH COMPRAS AS (
    SELECT
        P.CODPROD,
        P.DESCRICAO,
        SUM(M.QT) AS QTD_COMPRADA,
        SUM(M.QT * M.PUNIT) AS VALOR_COMPRADO,
        ROUND(AVG(M.PUNIT), 2) AS PRECO_MEDIO_COMPRA
    FROM PCNFENT N
    JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
    JOIN PCPRODUT P ON M.CODPROD = P.CODPROD
    WHERE N.DTENT BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                      AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
      AND N.VLTOTAL > 0
    GROUP BY P.CODPROD, P.DESCRICAO
),
VENDAS AS (
    SELECT
        P.CODPROD,
        SUM(CASE WHEN C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99) THEN I.QT ELSE 0 END) AS QTD_VENDIDA,
        SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
            DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
            ELSE 0 END) AS VALOR_VENDIDO,
        ROUND(AVG(I.PVENDA), 2) AS PRECO_MEDIO_VENDA
    FROM PCPEDC C
    JOIN PCPEDI I ON C.NUMPED = I.NUMPED
    JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
    WHERE C.DATA BETWEEN TO_DATE('01/07/2025', 'DD/MM/YYYY') 
                     AND TO_DATE('31/07/2025', 'DD/MM/YYYY')
      AND C.CODFILIAL IN ('1', '98')
      AND C.POSICAO = 'F'
      AND C.DTCANCEL IS NULL
    GROUP BY P.CODPROD
)
SELECT
    C.CODPROD,
    C.DESCRICAO,
    NVL(C.QTD_COMPRADA, 0) AS QTD_COMPRADA,
    NVL(V.QTD_VENDIDA, 0) AS QTD_VENDIDA,
    (NVL(C.QTD_COMPRADA, 0) - NVL(V.QTD_VENDIDA, 0)) AS SALDO_ESTOQUE,
    C.PRECO_MEDIO_COMPRA,
    V.PRECO_MEDIO_VENDA,
    CASE WHEN C.PRECO_MEDIO_COMPRA > 0 THEN
        ROUND(((V.PRECO_MEDIO_VENDA - C.PRECO_MEDIO_COMPRA) / C.PRECO_MEDIO_COMPRA) * 100, 2)
        ELSE 0
    END AS MARGEM_PERCENTUAL
FROM COMPRAS C
LEFT JOIN VENDAS V ON C.CODPROD = V.CODPROD
WHERE (NVL(C.QTD_COMPRADA, 0) > 0 OR NVL(V.QTD_VENDIDA, 0) > 0)
ORDER BY C.VALOR_COMPRADO DESC;
```

---

## 🔧 DICAS DE OTIMIZAÇÃO

### **📊 Performance das Queries**

1. **Sempre usar índices nas datas:**
   ```sql
   WHERE C.DATA BETWEEN TO_DATE('01/01/2025', 'DD/MM/YYYY') 
                    AND TO_DATE('31/12/2025', 'DD/MM/YYYY')
   ```

2. **Filtrar por filial logo no início:**
   ```sql
   AND C.CODFILIAL IN ('1', '98')
   ```

3. **Usar EXISTS para filtros complexos:**
   ```sql
   WHERE EXISTS (
       SELECT 1 FROM PCUSUARI U 
       WHERE U.CODUSUR = C.CODUSUR 
       AND U.CODSUPERVISOR IN (1,2,3)
   )
   ```

4. **Agrupar filtros relacionados:**
   ```sql
   AND C.POSICAO = 'F' 
   AND C.DTCANCEL IS NULL 
   AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
   ```

### **🛡️ Tratamento de Erros**

1. **Sempre usar NVL para campos que podem ser NULL:**
   ```sql
   NVL(I.QT, 0) * NVL(I.PVENDA, 0)
   ```

2. **Evitar divisão por zero:**
   ```sql
   CASE WHEN P.QTUNITCX > 0 THEN 
       I.QT / P.QTUNITCX 
       ELSE 0 
   END
   ```

3. **Validar datas:**
   ```sql
   WHERE C.DATA IS NOT NULL
   AND C.DATA >= TO_DATE('01/01/2020', 'DD/MM/YYYY')
   ```

---

## 📝 OBSERVAÇÕES IMPORTANTES

### **⚠️ CUIDADOS ESPECIAIS**

1. **Bonificações:** Sempre excluir com `NVL(I.BONIFIC, 'N') = 'N'`

2. **Condições de Venda:** Lista de exclusão pode variar por empresa

3. **Filiais:** Verificar quais filiais são relevantes para cada análise

4. **Períodos:** Cuidado com análises que cruzam anos fiscais

5. **Produtos Inativos:** Filtrar produtos excluídos com `P.DTEXCLUSAO IS NULL`

### **🔄 MANUTENÇÃO**

1. **Vendedores Ativos:** Lista deve ser atualizada periodicamente

2. **Departamentos:** Códigos podem mudar com reestruturações

3. **Condições de Venda:** Novas condições podem ser criadas

4. **Views:** `VIEW_DEVOL_RESUMO_FATURAMENTO` pode ser atualizada

---

## 📞 SUPORTE TÉCNICO

### **🗄️ Configuração do Banco**
- **Host:** 10.0.0.10
- **Porta:** 1521  
- **Service:** WINT
- **Schema:** dicon

### **📁 Localização dos Arquivos**
- **Sistema Principal:** `paginados_winthor/main.py`
- **Configurações:** `paginados_winthor/config_*.py`
- **Interfaces:** `paginados_winthor/*_interface.py`

### **🔧 Oracle Instant Client**
- **Localização:** `C:\oracle\instantclient_23_9`
- **Versão:** 23.9

---

## 📋 CHANGELOG

**Versão 1.0** (Janeiro 2025)
- Documentação inicial completa
- Mapeamento de todos os relatórios
- Explicação detalhada dos cálculos
- Exemplos práticos implementados

---

## 🚚 DASHBOARD SELL IN - SISTEMA DE COMPRAS

### **🎯 Dashboard de Compras (1_Dashboard_Sell_In.py)**

O Dashboard Sell In é focado na análise de **compras e entradas de mercadorias**, complementando o Sell Out (vendas).

#### **📋 TABELAS ESPECÍFICAS DE COMPRAS**

##### **PCNFENT** - Notas Fiscais de Entrada (Detalhada)
```sql
CAMPOS PRINCIPAIS:
- NUMTRANSENT: Número da transação de entrada (PK)
- DTENT: Data de entrada da nota fiscal
- CODFORNEC: Código do fornecedor (FK PCFORNEC)
- VLTOTAL: Valor total da nota fiscal
- TOTPESO: Peso total da nota (já calculado)
```

##### **PCFORNEC** - Cadastro de Fornecedores
```sql
CAMPOS PRINCIPAIS:
- CODFORNEC: Código do fornecedor
- FORNECEDOR: Nome/Razão social do fornecedor
- CNPJ: CNPJ do fornecedor

CONCEITO IMPORTANTE:
- Cada CNPJ é um fornecedor diferente
- Múltiplos CNPJs da mesma empresa = múltiplos fornecedores
- Agrupamento por departamento unifica análises por marca
```

##### **PCMOV** - Movimentações de Entrada (Detalhada)
```sql
CAMPOS PRINCIPAIS:
- NUMTRANSENT: Número da transação (FK PCNFENT)
- CODPROD: Código do produto
- CODOPER: Código da operação ('E' = Entrada)
- QT: Quantidade comprada
- PUNIT: Preço unitário de compra
- VALOR_ITEM: QT × PUNIT (valor total do item)
```

#### **🧮 CÁLCULOS DE COMPRAS**

##### **💰 Valor Total Comprado**
```sql
-- Cálculo do valor por item
VALOR_ITEM = M.QT * M.PUNIT

-- Valor total do período
VALOR_TOTAL = SUM(M.QT * M.PUNIT)
FROM PCNFENT N
JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
WHERE N.DTENT BETWEEN [data_inicio] AND [data_fim]
  AND N.VLTOTAL > 0
```

##### **⚖️ Peso Total Comprado**
```sql
-- Peso por item (usa PESOBRUTO como no Sell Out)
PESO_ITEM = M.QT * P.PESOBRUTO

-- Peso total do período
PESO_TOTAL = SUM(M.QT * P.PESOBRUTO)
FROM PCNFENT N
JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
JOIN PCPRODUT P ON M.CODPROD = P.CODPROD
WHERE N.DTENT BETWEEN [data_inicio] AND [data_fim]
```

#### **📊 QUERY PRINCIPAL DO SELL IN**

```sql
-- Query completa do Dashboard de Compras
SELECT
    N.NUMTRANSENT,
    N.DTENT,
    F.FORNECEDOR,
    D.DESCRICAO AS DEPARTAMENTO,
    P.CODPROD,
    P.DESCRICAO AS PRODUTO,
    (M.QT * M.PUNIT) AS VALOR_ITEM,
    (M.QT * P.PESOBRUTO) AS PESO_ITEM
FROM PCNFENT N
JOIN PCFORNEC F ON N.CODFORNEC = F.CODFORNEC
JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
JOIN PCPRODUT P ON M.CODPROD = P.CODPROD
JOIN PCDEPTO D ON P.CODEPTO = D.CODEPTO
WHERE N.DTENT BETWEEN TO_DATE('01/01/2025','DD/MM/YYYY') 
                   AND TO_DATE('31/12/2025','DD/MM/YYYY')
  AND N.VLTOTAL > 0
```

#### **📈 MÉTRICAS DO DASHBOARD DE COMPRAS**

##### **🏆 KPIs Principais**
1. **💰 Valor Total Comprado** - Soma de todos os itens
2. **⚖️ Peso Total Comprado** - Peso total em KG
3. **📄 Notas Fiscais** - Quantidade de NFs de entrada
4. **🏢 Fornecedores Diferentes** - CNPJs únicos

##### **📊 Análises Disponíveis**
- **📊 Visão Geral:** Top produtos e evolução semanal
- **🏢 Por Departamento:** Agrupamento por fornecedor (BRF, Bem Brasil, etc.)
- **🚚 Por Fornecedor:** Análise específica por CNPJ
- **📄 Detalhes:** Todas as entradas do período

#### **🎨 FUNCIONALIDADES VISUAIS**

##### **📈 Gráficos Interativos**
```python
# Top 10 Produtos por Valor
top_produtos = df.groupby('PRODUTO')['VALOR_ITEM'].sum().nlargest(10)

# Evolução Semanal
df_semanal = df.resample('W-Mon', on='DTENT')['VALOR_ITEM'].sum()

# Pizza por Fornecedor (dentro do departamento)
df_fornec = df.groupby('FORNECEDOR')['VALOR_ITEM'].sum().nlargest(10)
```

##### **📅 Análise Temporal**
```python
# Agrupamento por semana (segunda-feira)
df.resample('W-Mon', label='left', closed='left')['VALOR_ITEM'].sum()

# Formatação de data brasileira
df['SEMANA'] = df['DTENT'].dt.strftime('%d/%m')
```

#### **🔍 FILTROS AVANÇADOS**

##### **🏢 Filtro por Departamento**
- Agrupa todos os CNPJs da mesma marca
- Exemplo: Todos os CNPJs da BRF ficam no mesmo departamento
- Facilita análise consolidada por fornecedor principal

##### **🚚 Filtro por Fornecedor Específico**
- Análise individual por CNPJ
- Permite ver compras de filiais específicas
- Combinável com filtro de departamento

#### **📊 TABELAS DETALHADAS**

##### **📋 Por Grupo (Departamento)**
```python
# Produtos por departamento com fornecedor
df.groupby(['PRODUTO', 'FORNECEDOR']).sum().sort_values('VALOR_ITEM', ascending=False)
```

##### **🚚 Por Fornecedor**
```python
# Histórico de compras por fornecedor
df[['DTENT', 'CODPROD', 'PRODUTO', 'VALOR_ITEM']].sort_values('DTENT', ascending=False)
```

##### **📄 Detalhes Completos**
```python
# Todas as entradas do período
df[['DTENT', 'FORNECEDOR', 'DEPARTAMENTO', 'PRODUTO', 'VALOR_ITEM', 'PESO_ITEM']]
```

### **🔄 DIFERENÇAS SELL IN vs SELL OUT**

| **Aspecto** | **SELL OUT (Vendas)** | **SELL IN (Compras)** |
|-------------|------------------------|------------------------|
| **Tabela Principal** | PCPEDC (Pedidos) | PCNFENT (Notas Entrada) |
| **Detalhes** | PCPEDI (Itens Pedido) | PCMOV (Movimentações) |
| **Operação** | Venda para clientes | Compra de fornecedores |
| **Campo Valor** | I.QT × I.PVENDA | M.QT × M.PUNIT |
| **Filtro Operação** | C.POSICAO = 'F' | M.CODOPER = 'E' |
| **Data** | C.DATA | N.DTENT |
| **Terceiro** | Cliente (PCCLIENT) | Fornecedor (PCFORNEC) |
| **Devoluções** | VIEW_DEVOL_RESUMO | Não aplicável |
| **Condições** | Exclui condições específicas | Apenas VLTOTAL > 0 |

### **💡 CASOS DE USO DO SELL IN**

#### **📊 Análise de Fornecedores**
- Identificar principais fornecedores por valor
- Comparar CNPJs da mesma empresa
- Avaliar concentração de compras

#### **📈 Gestão de Compras**
- Acompanhar evolução temporal das compras
- Identificar sazonalidades
- Controlar volume por departamento

#### **🎯 Estratégia Comercial**
- Negociação com fornecedores
- Planejamento de estoque
- Análise de mix de produtos comprados

## 📊 DASHBOARD SELL OUT - FUNCIONALIDADES ESPECÍFICAS

### **🎯 Dashboard Principal (2_Dashboard_Sell_Out.py)**

#### **📈 Métricas em Cards**
O dashboard exibe **8 cards principais** com comparação ao período anterior:

1. **💰 Faturamento Líquido** - Vendas menos devoluções
2. **📋 Pedidos** - Quantidade total de pedidos
3. **👥 Positivação** - Clientes únicos atendidos
4. **🧑‍💼 Vendedores Ativos** - Vendedores com faturamento > 0
5. **🛍️ Mix Médio** - Média de produtos por vendedor
6. **⚖️ Peso Vendido** - Peso total em KG
7. **📊 Margem (%)** - Percentual de margem
8. **💲 Custo** - Custo total das vendas

#### **📅 Gráfico Mensal Interativo**
- Faturamento mensal do ano corrente
- Valores em milhões com formatação brasileira
- Margem percentual exibida na base das barras
- Indicador 🏆 no melhor mês
- Atualização automática com cache de 5 minutos

#### **📊 Tabelas Dinâmicas**
1. **Vendedores:** Ranking com variação período anterior
2. **Produtos:** Performance de produtos com variação

#### **🔧 Filtros Disponíveis**
- **Supervisores:** Múltipla seleção (códigos 1,2,3,4,5,7)
- **Período:** Data início e fim personalizáveis
- **Top Vendedores:** 5, 10, 15 ou 20 para gráficos

### **⚡ CACHE E PERFORMANCE**

#### **🚀 Configuração de Cache**
```python
@st.cache_data(ttl=300)  # 5 minutos para dados principais
@st.cache_data(ttl=3600) # 1 hora para supervisores
```

#### **🔄 Comparação Automática**
- Compara automaticamente com período anterior (mês anterior)
- Calcula variação percentual com setas visuais
- Identifica melhor/pior performance

### **🎨 FORMATAÇÃO VISUAL**

#### **📊 Padrão Brasileiro**
- Moeda: R$ 1.234,56
- Números: 1.234
- Percentual: 15,75%
- Peso: 1.234,5 KG

#### **🔄 Indicadores Visuais**
- 🔼 Verde: Crescimento
- 🔻 Vermelho: Queda
- — Cinza: Sem variação significativa
- 🏆 Ouro: Melhor performance

### **📝 OBSERVAÇÕES DO SELL OUT**

1. **🔍 Filtro de Supervisor:** Aplicado tanto em vendas quanto devoluções
2. **📊 Mix Médio:** Calculado como média de produtos por vendedor
3. **⚖️ Peso:** Sempre usa PESOBRUTO (com embalagem)
4. **💰 Formatação:** Milhões exibidos como "1,2 Mi"
5. **🎯 Cache:** Dados atualizados a cada 5 minutos
6. **📈 Variação:** Compara automaticamente com mês anterior
7. **🏆 Destaque:** Melhor mês do ano recebe emoji de troféu

---

**📊 Esta documentação foi gerada automaticamente baseada na análise completa do sistema de relatórios PAG, incluindo:**

- **🏢 Sistema Principal:** 7 relatórios do main.py
- **📊 Dashboard Sell Out:** Análise de vendas (2_Dashboard_Sell_Out.py)
- **🚚 Dashboard Sell In:** Análise de compras (1_Dashboard_Sell_In.py)
- **🗄️ Estrutura Oracle:** Tabelas, views e relacionamentos
- **🧮 Cálculos Padronizados:** Fórmulas exatas de todos os indicadores
- **💡 Exemplos Práticos:** Queries prontas para usar

**Mantenha-a atualizada conforme mudanças no sistema.**
