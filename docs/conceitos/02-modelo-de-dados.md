# Modelo de Dados Conceitual

## Visão Geral

O sistema trabalha com 4 conceitos principais que se relacionam de forma hierárquica:

```
Indexação → Arquivo → Evidência → Hipótese de Pedido
```

## 1. Indexação

### O Que É?

Uma **indexação** é um snapshot (foto) de uma pasta em um momento específico no tempo.

### Características

- **Independente**: Cada indexação é isolada das outras
- **Histórica**: Mantém data/hora de criação
- **Reindexável**: Mesma pasta pode ter múltiplas indexações
- **Comparável**: Pode comparar estado em momentos diferentes

### Estrutura

```python
Indexacao {
    id: int                    # Identificador único
    pasta_raiz: str           # Caminho da pasta indexada
    data_criacao: datetime    # Quando foi criada
    total_arquivos: int       # Quantos arquivos foram indexados
    total_pastas: int         # Quantas pastas foram varridas
    status: str               # em_andamento, concluida, erro
}
```

### Exemplo de Uso

```python
# Primeira indexação em 01/01/2024
indexacao_1 = Indexacao(
    id=1,
    pasta_raiz="/documentos/pedidos",
    data_criacao="2024-01-01 10:00:00",
    total_arquivos=1500,
    status="concluida"
)

# Reindexação em 15/01/2024 (novos arquivos adicionados)
indexacao_2 = Indexacao(
    id=2,
    pasta_raiz="/documentos/pedidos",  # MESMA pasta
    data_criacao="2024-01-15 14:30:00",
    total_arquivos=1650,  # 150 arquivos a mais
    status="concluida"
)

# Ambas coexistem! Pode comparar evolução.
```

### Casos de Uso

**Comparação Temporal:**
```python
# Quais arquivos novos apareceram?
novos = arquivos_indexacao_2 - arquivos_indexacao_1

# Quais arquivos foram removidos?
removidos = arquivos_indexacao_1 - arquivos_indexacao_2
```

**Múltiplas Fontes:**
```python
# Indexar diferentes pastas
indexacao_fornecedor_a = indexar("/fornecedores/A")
indexacao_fornecedor_b = indexar("/fornecedores/B")

# Buscar em ambas
buscar("LONA", indexacao=[fornecedor_a, fornecedor_b])
```

## 2. Arquivo

### O Que É?

Um **arquivo** representa um arquivo físico encontrado durante a indexação, com todos os seus metadados e conteúdo extraído.

### Informações Capturadas

**Do Sistema de Arquivos:**
```python
{
    'caminho_completo': '/docs/2024/Jan/Fornecedor_A/orcamento.pdf',
    'nome_arquivo': 'orcamento.pdf',
    'pasta_pai': '/docs/2024/Jan/Fornecedor_A',
    'hierarquia_pastas': ['2024', 'Jan', 'Fornecedor_A'],
    'tamanho_bytes': 245760,
    'data_modificacao': '2024-01-15 10:30:00',
    'hash_conteudo': 'a1b2c3d4...',  # SHA256
}
```

**Do Conteúdo:**
```python
{
    'tipo_arquivo': 'pdf',
    'eh_imagem': False,
    'conteudo_texto': 'ORÇAMENTO\nLONA PRETA 8x10\nValor: R$ 450,00...',
    'extracao_sucesso': True,
    'erro_extracao': None
}
```

### Hierarquia de Pastas

**Conceito Importante:** O sistema captura TODA a hierarquia, não apenas a pasta pai.

```
Caminho: /documentos/2024/Janeiro/Fornecedor_ABC/Cotacoes/lona.pdf

Hierarquia capturada:
[
    'documentos',
    '2024',
    'Janeiro',
    'Fornecedor_ABC',
    'Cotacoes'
]
```

**Por quê isso importa?**

```python
# Pode buscar por qualquer nível da hierarquia
buscar_em_hierarquia(['2024'])           # Tudo de 2024
buscar_em_hierarquia(['Janeiro'])        # Tudo de Janeiro (qualquer ano)
buscar_em_hierarquia(['Fornecedor_ABC']) # Tudo desse fornecedor
buscar_em_hierarquia(['2024', 'Janeiro', 'Fornecedor_ABC'])  # Específico
```

### Tipos de Arquivo Suportados

| Tipo | Extensões | Extração | Status |
|------|-----------|----------|--------|
| PDF | .pdf | Texto completo | ✅ Implementado |
| Excel | .xlsx, .xls, .xlsm | Todas planilhas e células | ✅ Implementado |
| Texto | .txt, .csv, .log, .md | Texto completo | ✅ Implementado |
| Estruturado | .json, .xml, .html | Parseado | ✅ Implementado |
| Imagem | .jpg, .png, .gif, etc | Catalogação apenas | ✅ Implementado |
| Word | .docx, .doc | Texto completo | 🔄 Planejado |
| OCR | PDFs escaneados | Texto via OCR | 🔄 Planejado |

## 3. Evidência (Conceito Lógico)

### O Que É?

Uma **evidência** é uma informação específica extraída de um arquivo que aponta para a existência de um pedido.

### Diferença: Arquivo vs Evidência

```
Arquivo = Recipiente físico
Evidência = Informação específica dentro do recipiente
```

**Exemplo:**

```
Arquivo: "cotacoes_janeiro_2024.xlsx"

Pode conter múltiplas evidências:

Evidência 1:
- Linha 5 da planilha
- Produto: LONA PRETA 8X10
- Cliente: Rural Makro
- Valor: R$ 450,00
- Data: 15/01/2024

Evidência 2:
- Linha 12 da planilha
- Produto: TARPAULIN BLACK
- Cliente: ABC Comercial
- Valor: USD 120
- Data: 18/01/2024

Evidência 3:
- Linha 25 da planilha
- Produto: LONA PRETA 10X12
- Cliente: Rural Makro
- Valor: R$ 680,00
- Data: 20/01/2024
```

### Estrutura Conceitual

```python
Evidencia {
    arquivo_id: int              # De qual arquivo veio
    tipo: str                    # 'produto', 'valor', 'data', 'cliente'
    valor: str                   # Valor extraído
    contexto: str                # Trecho onde foi encontrado
    localizacao: dict            # Linha, página, célula, etc
    confianca: float             # 0.0 a 1.0 (quão confiante na extração)
    hierarquia_origem: list      # Contexto da pasta
}
```

### Exemplo Completo

```python
evidencia = {
    'arquivo_id': 123,
    'arquivo_nome': 'cotacao_2024_01_15.pdf',
    'tipo': 'produto',
    'valor': 'LONA PRETA 8X10',
    'contexto': '...Item 3: LONA PRETA 8X10 - Quantidade: 50 unidades...',
    'localizacao': {
        'pagina': 2,
        'posicao_texto': 450
    },
    'confianca': 0.95,
    'hierarquia_origem': ['2024', 'Janeiro', 'Fornecedor_A'],
    'data_encontrada': '15/01/2024'
}
```

### Agrupamento de Evidências

Múltiplas evidências podem ser agrupadas para formar uma **Hipótese de Pedido**:

```python
pedido_hipotese = {
    'evidencias': [
        evidencia_produto,
        evidencia_valor,
        evidencia_data,
        evidencia_cliente
    ],
    'confianca_geral': 0.87,  # Média das confianças
    'arquivos_origem': [123, 124, 125],  # Múltiplos arquivos
    'status': 'hipotese'  # Ainda não confirmado
}
```

## 4. Hipótese de Pedido (Futuro)

### O Que É?

Uma **hipótese de pedido** é um agrupamento lógico de evidências que sugerem a existência de um pedido comercial.

### Características

- **Probabilística**: Tem um score de confiança
- **Multi-fonte**: Pode combinar evidências de vários arquivos
- **Refinável**: Pode adicionar/remover evidências
- **Não-destrutiva**: Não altera arquivos originais

### Exemplo Conceitual

```python
HipotesePedido {
    id: int,
    codigo_pedido: str,          # "PED-2024-001" (inferido ou extraído)
    produto: str,                # "LONA PRETA 8X10"
    cliente: str,                # "RURAL MAKRO"
    valor_total: float,          # 22500.00
    data_provavel: date,         # 2024-01-15
    quantidade: int,             # 50

    evidencias: [
        {
            'tipo': 'codigo_pedido',
            'valor': 'PED-2024-001',
            'arquivo': 'nota_fiscal.pdf',
            'confianca': 0.99
        },
        {
            'tipo': 'produto',
            'valor': 'LONA PRETA 8X10',
            'arquivo': 'orcamento.pdf',
            'confianca': 0.95
        },
        {
            'tipo': 'valor',
            'valor': '22500.00',
            'arquivo': 'nota_fiscal.pdf',
            'confianca': 0.98
        }
    ],

    confianca_geral: 0.97,
    status: 'alta_confianca'
}
```

### Estados de uma Hipótese

```
baixa_confianca (< 0.5)
  ↓
media_confianca (0.5 - 0.8)
  ↓
alta_confianca (0.8 - 0.95)
  ↓
confirmado (> 0.95 ou manualmente validado)
  ↓
consolidado (pedido final gerado)
```

## 5. Metadados Extraídos

### Tipos de Metadados

O sistema pode extrair automaticamente:

**Datas:**
```python
padroes = [
    '15/01/2024',
    '2024-01-15',
    '15 de Janeiro de 2024',
    'Jan 15, 2024'
]
```

**Valores Monetários:**
```python
padroes = [
    'R$ 1.500,00',
    'USD 1,500.00',
    'EUR 1.500,00',
    'R$ 1500'
]
```

**Códigos de Pedido:**
```python
padroes = [
    'PED-2024-001',
    'PEDIDO 12345',
    'NF 999999',
    '#PED001'
]
```

**Produtos:**
```python
# Lista conhecida ou padrões
produtos = [
    'LONA PRETA',
    'TARPAULIN',
    'GEOMEMBRANA',
    # ...
]
```

### Estrutura de Metadado

```python
Metadado {
    arquivo_id: int,
    tipo_metadado: str,    # 'data', 'valor', 'codigo_pedido', etc
    valor: str,            # Valor extraído
    confianca: float,      # 0.0 a 1.0
    metodo_extracao: str   # 'regex', 'ia', 'manual'
}
```

## Relações entre Entidades

### Diagrama Conceitual

```
┌─────────────┐
│ Indexação   │ (1 indexação tem N arquivos)
└──────┬──────┘
       │ 1:N
       ↓
┌─────────────┐
│  Arquivo    │ (1 arquivo pode ter N evidências)
└──────┬──────┘
       │ 1:N
       ↓
┌─────────────┐
│  Evidência  │ (N evidências podem formar 1 hipótese)
└──────┬──────┘
       │ N:1
       ↓
┌─────────────┐
│  Hipótese   │ (1 hipótese pode virar 1 pedido consolidado)
│  de Pedido  │
└──────┬──────┘
       │ 1:1
       ↓
┌─────────────┐
│   Pedido    │
│Consolidado  │
└─────────────┘
```

### Exemplo de Relacionamento Completo

```python
# 1 Indexação
indexacao = Indexacao(id=1, pasta_raiz="/docs/pedidos")

# 3 Arquivos encontrados
arquivo_1 = Arquivo(id=10, nome="orcamento.pdf")
arquivo_2 = Arquivo(id=11, nome="nota_fiscal.pdf")
arquivo_3 = Arquivo(id=12, nome="comprovante.pdf")

# 7 Evidências extraídas
evidencias = [
    Evidencia(arquivo_id=10, tipo='produto', valor='LONA PRETA'),
    Evidencia(arquivo_id=10, tipo='valor', valor='450.00'),
    Evidencia(arquivo_id=11, tipo='codigo', valor='PED-001'),
    Evidencia(arquivo_id=11, tipo='cliente', valor='Rural Makro'),
    Evidencia(arquivo_id=11, tipo='data', valor='15/01/2024'),
    Evidencia(arquivo_id=12, tipo='valor', valor='450.00'),
    Evidencia(arquivo_id=12, tipo='data', valor='15/01/2024'),
]

# 1 Hipótese de Pedido (agrupa as evidências)
hipotese = HipotesePedido(
    id=1,
    codigo='PED-001',
    evidencias=[todas as 7 evidências acima],
    confianca=0.92
)

# 1 Pedido Consolidado (validado e finalizado)
pedido = PedidoConsolidado(
    id=1,
    hipotese_id=1,
    codigo='PED-001',
    produto='LONA PRETA 8X10',
    cliente='Rural Makro',
    valor=450.00,
    data='2024-01-15',
    status='confirmado'
)
```

## Próximos Passos

- [Fluxo de Trabalho](03-fluxo-de-trabalho.md) - Como tudo se conecta na prática
- [Visão Geral da Arquitetura](../arquitetura/01-visao-geral.md) - Implementação técnica
