# Fluxo de Trabalho

## Visão Geral dos Estágios

O sistema opera em 4 estágios principais:

```
1. Indexação  →  2. Busca  →  3. Análise  →  4. Consolidação
   (Atual)      (Atual)     (Futuro)      (Futuro)
```

## Estágio 1: Indexação

### Objetivo

Varrer recursivamente uma pasta e criar um índice completo de todos os arquivos e seus conteúdos.

### Processo Detalhado

```
┌──────────────────────────────────────────────────┐
│  1. Iniciar Indexação                            │
│     - Validar pasta existe                       │
│     - Criar registro de indexação                │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  2. Varredura de Arquivos (File Scanner)        │
│     - Caminhar recursivamente na árvore          │
│     - Para cada arquivo encontrado:              │
│       * Capturar caminho completo                │
│       * Capturar hierarquia de pastas            │
│       * Calcular hash SHA256                     │
│       * Coletar metadados do filesystem          │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  3. Extração de Conteúdo (Extractors)           │
│     - Identificar tipo do arquivo                │
│     - Selecionar extractor apropriado:           │
│       * PDF → PDFExtractor                       │
│       * Excel → XLSXExtractor                    │
│       * TXT → TXTExtractor                       │
│     - Extrair texto completo                     │
│     - Tratar erros graciosamente                 │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  4. Armazenamento no Banco                       │
│     - Salvar no SQLite:                          │
│       * Tabela 'arquivos' (metadados)            │
│       * Tabela 'conteudo_fts' (full-text)        │
│     - Criar índices FTS5                         │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  5. Finalização                                  │
│     - Atualizar totais                           │
│     - Marcar status como 'concluida'             │
│     - Retornar ID da indexação                   │
└──────────────────────────────────────────────────┘
```

### Exemplo Prático

```bash
# Comando
$ python cli.py indexar /documentos/pedidos_2024

# O que acontece internamente:
1. FileScanner("/documentos/pedidos_2024")
   ├─ Encontra: /documentos/pedidos_2024/Jan/orcamento.pdf
   ├─ Extrai hierarquia: ['Jan']
   └─ Coleta metadados

2. ExtractorFactory.extrair("orcamento.pdf")
   ├─ Detecta: tipo = PDF
   ├─ Usa: PDFExtractor
   └─ Extrai: "ORÇAMENTO\nLONA PRETA 8x10\n..."

3. Database.salvar()
   ├─ INSERT INTO arquivos (...)
   └─ INSERT INTO conteudo_fts (...)

4. Progresso mostrado no terminal:
   [████████████████████] 100% - 1,234 arquivos indexados
```

### Tratamento de Erros

**Arquivo com permissão negada:**
```python
try:
    extrair_conteudo(arquivo)
except PermissionError:
    registrar_erro("Sem permissão")
    continuar_para_proximo_arquivo()
```

**Arquivo corrompido:**
```python
try:
    extrair_pdf(arquivo)
except PDFReadError:
    marcar_como_erro()
    conteudo_texto = ""  # Vazio mas não falha tudo
```

**Arquivo muito grande:**
```python
if tamanho > 100MB:
    pular_extracao()
    catalogar_apenas()
```

## Estágio 2: Busca

### Objetivo

Encontrar rapidamente arquivos que contenham termos ou padrões específicos.

### Processo Detalhado

```
┌──────────────────────────────────────────────────┐
│  1. Receber Query do Usuário                     │
│     - Termo ou expressão de busca                │
│     - Operadores opcionais (AND, OR, NOT)        │
│     - Filtros (indexação, tipo de arquivo)       │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  2. Construir Query FTS5                         │
│     - Converter sintaxe para FTS5                │
│     - Aplicar filtros                            │
│     - Definir limite de resultados               │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  3. Executar Busca no Banco                      │
│     - Query no índice FTS5                       │
│     - Calcular ranking (relevância)              │
│     - Gerar snippets (trechos com destaque)      │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  4. Enriquecer Resultados                        │
│     - Adicionar metadados completos              │
│     - Incluir hierarquia de pastas               │
│     - Ordenar por relevância                     │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  5. Retornar ao Usuário                          │
│     - Lista de arquivos encontrados              │
│     - Snippets com termos destacados             │
│     - Caminhos completos                         │
└──────────────────────────────────────────────────┘
```

### Exemplo Prático

```bash
# Busca simples
$ python cli.py buscar "LONA PRETA"

# O que acontece:
1. Parser: "LONA PRETA" → FTS5 query: '"LONA PRETA"'

2. SQL gerado:
   SELECT arquivo_id, snippet(...)
   FROM conteudo_fts
   WHERE conteudo_fts MATCH '"LONA PRETA"'
   ORDER BY rank
   LIMIT 50

3. Resultados:
   ┌──────────────────────────────────────────────┐
   │ 1. orcamento_janeiro.pdf                     │
   │    /docs/2024/Jan/Fornecedor_A/              │
   │    ...Item 3: LONA PRETA 8x10 - R$ 450...    │
   ├──────────────────────────────────────────────┤
   │ 2. cotacao_rural_makro.xlsx                  │
   │    /docs/2024/Jan/Clientes/Rural_Makro/      │
   │    ...LONA PRETA - Quantidade: 50...         │
   └──────────────────────────────────────────────┘
```

### Tipos de Busca

**1. Busca Simples:**
```python
buscar("LONA PRETA")
# Encontra exatamente a frase
```

**2. Busca com Operadores:**
```python
buscar("LONA AND PRETA")     # Ambos os termos
buscar("LONA OR TARPAULIN")  # Qualquer um
buscar("LONA NOT ORÇAMENTO") # Excluir orçamentos
```

**3. Busca em Campo Específico:**
```python
buscar_em_campo("nome_arquivo", "orcamento")
buscar_em_campo("pasta_pai", "Fornecedor_A")
buscar_em_campo("hierarquia", "2024")
```

**4. Busca Múltiplos Termos:**
```python
termos = ["LONA", "TARPAULIN", "GEOMEMBRANA"]
buscar_multiplos_termos(termos, operador="OR")
```

## Estágio 3: Análise (Futuro - com IA)

### Objetivo

Usar IA (Claude API) para analisar evidências e gerar insights estruturados.

### Processo Planejado

```
┌──────────────────────────────────────────────────┐
│  1. Coletar Evidências da Busca                  │
│     - Resultados de busca do estágio 2           │
│     - Arquivos relevantes encontrados            │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  2. Preparar Contexto para IA                    │
│     - Selecionar evidências mais relevantes      │
│     - Limitar por context window da API          │
│     - Incluir hierarquia e metadados             │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  3. Construir Prompt Estruturado                 │
│     - Template de análise                        │
│     - Critérios específicos (produto, data, etc) │
│     - Formato de saída esperado (JSON)           │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  4. Enviar para Claude API                       │
│     - Anthropic API call                         │
│     - Aguardar resposta                          │
│     - Tratar rate limits e erros                 │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  5. Parsear Resposta da IA                       │
│     - Extrair JSON estruturado                   │
│     - Validar campos obrigatórios                │
│     - Calcular confiança geral                   │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  6. Salvar Relatório no Banco                    │
│     - Tabela 'relatorios'                        │
│     - Vincular a pesquisa e indexação            │
│     - Gerar versão HTML renderizada              │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  7. Apresentar ao Usuário                        │
│     - Tabela estruturada de cotações             │
│     - Links para arquivos originais              │
│     - Insights e observações da IA               │
└──────────────────────────────────────────────────┘
```

### Exemplo Futuro

```python
# Buscar evidências
resultados = buscar("LONA PRETA", limit=50)

# Analisar com IA
relatorio = analisar_com_ia(
    resultados=resultados,
    tipo_analise="cotacoes_produto",
    produto="LONA PRETA 8X10"
)

# Resultado estruturado
{
    'resumo': 'Encontradas 12 cotações para LONA PRETA 8X10',
    'cotacoes': [
        {
            'fornecedor': 'Fornecedor A',
            'data': '2024-01-15',
            'valor': 'R$ 450,00',
            'quantidade': 50,
            'arquivo': 'orcamento.pdf',
            'caminho': '/docs/2024/Jan/Fornecedor_A/',
            'confianca': 0.95
        },
        # ... mais cotações
    ],
    'insights': [
        'Melhor preço: Fornecedor B em 18/01/2024',
        'Média de preço: R$ 485,00',
        'Tendência: preços estáveis em Janeiro'
    ]
}
```

## Estágio 4: Consolidação (Futuro)

### Objetivo

Transformar hipóteses validadas em pedidos consolidados finais.

### Processo Planejado

```
┌──────────────────────────────────────────────────┐
│  1. Selecionar Hipóteses para Consolidar         │
│     - Filtrar por confiança alta (> 0.8)         │
│     - Ou seleção manual do usuário               │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  2. Resolver Conflitos                           │
│     - Evidências contraditórias                  │
│     - Duplicatas                                 │
│     - Permitir intervenção manual                │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  3. Gerar Pedido Consolidado                     │
│     - Selecionar melhor evidência para cada campo│
│     - Criar registro final                       │
│     - Vincular todos arquivos fonte              │
└────────────────┬─────────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────────┐
│  4. Exportar (Opcional)                          │
│     - Gerar planilha Excel                       │
│     - Criar estrutura de pastas                  │
│     - Copiar arquivos originais                  │
│     - Gerar relatório PDF                        │
└──────────────────────────────────────────────────┘
```

## Fluxo Completo - Exemplo do Mundo Real

### Cenário

Empresa precisa encontrar todas as cotações de LONA PRETA nos últimos 3 meses.

### Passo 1: Indexar Documentos

```bash
$ python cli.py indexar /empresa/documentos/2024

Indexando...
[████████████████████] 100%

✓ Indexação concluída!
ID da indexação: 5
Total de arquivos: 3.456
```

### Passo 2: Busca Exploratória

```bash
$ python cli.py buscar "LONA PRETA"

Encontrados 47 resultados:

1. orcamento_fornecedor_a.pdf
   Caminho: /2024/Jan/Fornecedor_A/
   ...LONA PRETA 8X10 - R$ 450,00...

2. cotacao_rural_makro.xlsx
   Caminho: /2024/Jan/Clientes/Rural_Makro/
   ...LONA PRETA - Qtd: 50...

[... mais 45 resultados]
```

### Passo 3: Refinar Busca

```bash
# Muito genérico, refinar
$ python cli.py buscar "LONA PRETA 8X10"

Encontrados 23 resultados

# Melhor! Agora excluir orçamentos não aprovados
$ python cli.py buscar "LONA PRETA 8X10 NOT orçamento"

Encontrados 12 resultados
```

### Passo 4: Analisar com IA (Futuro)

```python
# Via API Python
from src.ai.analyzer import AnalisadorIA

resultados = fts.buscar("LONA PRETA 8X10 NOT orçamento")

relatorio = AnalisadorIA().gerar_relatorio_cotacoes(
    resultados=resultados,
    produto="LONA PRETA 8X10"
)

# Salvar relatório
relatorio.exportar_excel("relatorio_lona_preta.xlsx")
relatorio.exportar_pdf("relatorio_lona_preta.pdf")
```

### Passo 5: Validar e Consolidar (Futuro)

```python
# Revisar hipóteses geradas
hipoteses = relatorio.obter_hipoteses()

for h in hipoteses:
    if h.confianca > 0.9:
        h.aprovar()  # Aprovação automática
    else:
        h.revisar_manual()  # Requer revisão humana

# Consolidar pedidos aprovados
pedidos = consolidar_hipoteses(hipoteses.aprovadas)

# Gerar estrutura final
gerar_estrutura_pastas(pedidos)
gerar_planilha_controle(pedidos)
```

## Ciclo Iterativo

O sistema suporta refinamento contínuo:

```
Indexar → Buscar → Analisar → Não satisfeito?
   ↑                              ↓
   └──────── Reindexar ←──────────┘

Buscar → Muitos resultados? → Refinar critérios → Buscar novamente
```

## Próximos Passos

- [Visão Geral da Arquitetura](../arquitetura/01-visao-geral.md)
- [Guia de Instalação](../guias/01-instalacao.md)
- [Primeiros Passos](../guias/02-primeiros-passos.md)
