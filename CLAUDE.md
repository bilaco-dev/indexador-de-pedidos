# CLAUDE.md

Este arquivo fornece orientação ao Claude Code (claude.ai/code) ao trabalhar com código neste repositório.

## Visão Geral

Sistema de **indexação inteligente e análise de pedidos comerciais** que permite localizar, analisar e gerar relatórios estruturados a partir de documentos não-organizados (PDFs, Excel, Word, TXT, XML).

**Filosofia Central:**
- **Indexador não-destrutivo**: Nunca move ou altera arquivos originais durante indexação
- **Busca inteligente**: Termos positivos (DEVE conter) e negativos (NÃO DEVE conter)
- **IA como parser**: Transforma texto não-estruturado em dados estruturados de pedidos
- **Cache de duplicatas**: Evita reprocessamento de arquivos idênticos via hash
- **Gestão pós-busca**: Permite ações em arquivos (abrir, zipar, excluir) após análise

## Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                         INTERFACE (PyQt6)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ Indexações  │  │  Pesquisas  │  │   Resultados (Abas)     │  │
│  │  - Criar    │  │  - Criar    │  │  - Relatório IA         │  │
│  │  - Resync   │  │  - Executar │  │  - Estrutura Arquivos   │  │
│  │  - Excluir  │  │  - Excluir  │  │  - Exportar Word        │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│                      CAMADA DE BUSCA                            │
│  ┌─────────────────────────┐  ┌───────────────────────────────┐ │
│  │     Busca Simples       │  │       Busca Profunda          │ │
│  │ (arquivos com termos)   │  │ (simples + mesmas pastas)     │ │
│  └─────────────────────────┘  └───────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                      CAMADA DE IA                               │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │  API Claude/Anthropic → Extração estruturada de pedidos    ││
│  │  (número, data, cliente, fornecedor, itens, valores, etc)  ││
│  └─────────────────────────────────────────────────────────────┘│
├─────────────────────────────────────────────────────────────────┤
│                   CAMADA DE INDEXAÇÃO                           │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────────┐ │
│  │  Extractors  │  │ Cache Hash   │  │   Resync Incremental   │ │
│  │  PDF/XLS/DOC │  │ (duplicatas) │  │   (add/update/remove)  │ │
│  └──────────────┘  └──────────────┘  └────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                   CAMADA DE DADOS (SQLite + FTS5)               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │  Indexações  │  │   Arquivos   │  │  Pesquisas   │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

## Estrutura de Diretórios

```
indexador-de-pedidos/
├── src/
│   ├── indexer/              # Indexação e extração
│   │   ├── extractors/       # Extratores por tipo de arquivo
│   │   │   ├── base_extractor.py
│   │   │   ├── pdf_extractor.py
│   │   │   ├── xlsx_extractor.py
│   │   │   ├── docx_extractor.py
│   │   │   ├── txt_extractor.py
│   │   │   └── extractor_factory.py
│   │   ├── file_scanner.py   # Varredura de diretórios
│   │   ├── indexer.py        # Orquestrador de indexação
│   │   └── hash_cache.py     # Cache de duplicatas por hash
│   ├── database/             # Persistência
│   │   ├── models.py         # Modelos SQLAlchemy
│   │   ├── fts_search.py     # Busca full-text FTS5
│   │   └── repository.py     # CRUD de entidades
│   ├── search/               # Motor de busca
│   │   ├── query_parser.py   # Parser de termos +/-
│   │   ├── simple_search.py  # Busca simples
│   │   └── deep_search.py    # Busca profunda (expansão)
│   ├── ai/                   # Integração com IA
│   │   ├── analyzer.py       # Análise de conjunto de dados
│   │   ├── extractor.py      # Extração estruturada
│   │   └── prompts.py        # Templates de prompts
│   ├── report/               # Geração de relatórios
│   │   ├── generator.py      # Montagem do relatório
│   │   ├── word_exporter.py  # Exportação .docx
│   │   └── templates/        # Templates de relatório
│   └── ui/                   # Interface PyQt6
│       ├── main_window.py    # Janela principal
│       ├── widgets/          # Componentes reutilizáveis
│       ├── dialogs/          # Diálogos modais
│       └── tabs/             # Abas de resultado
├── data/
│   └── indexador.db          # Banco SQLite
├── docs/                     # Documentação
├── gui.py                    # Entry point GUI
└── requirements.txt
```

## Fluxo Principal

### 1. Indexação

```python
# Criar nova indexação
indexador.criar_indexacao('/caminho/pasta')

# Resincronização incremental (checkbox + botão)
indexador.resync_indexacao(indexacao_id)
# - Arquivo existe + hash igual → mantém
# - Arquivo existe + hash diferente → reprocessa
# - Arquivo novo → indexa
# - Arquivo removido → exclui da base
```

### 2. Pesquisa

```python
# Definir critérios
criterios = {
    'termos_positivos': ['LONA', 'TARPAULIN', '20RUR001'],  # DEVE conter
    'termos_negativos': ['ORÇAMENTO', 'CANCELADO'],         # NÃO DEVE conter
}

# Busca Simples: apenas arquivos que contêm os termos
resultados_simples = search.busca_simples(criterios)

# Busca Profunda: simples + todos arquivos nas mesmas pastas/subpastas
resultados_profunda = search.busca_profunda(criterios)
```

### 3. Análise com IA

```python
# Enviar conjunto para IA
dados_extraidos = ai_analyzer.analisar(resultados)

# Retorna estrutura de pedidos:
# {
#     'pedidos': [
#         {
#             'numero': '20RUR001',
#             'data': '2020-02-10',
#             'cliente': 'RURAL MAKRO',
#             'fornecedor': 'SUPPLIER X',
#             'itens': [
#                 {
#                     'descricao': 'LONA PRETA 8X10',
#                     'codigo': 'LP810',
#                     'quantidade': 100,
#                     'valor_unitario': 15.00,
#                     'valor_total': 1500.00,
#                     'match_busca': True,  # Foi termo buscado
#                     'imagem': '/path/to/foto.jpg'
#                 },
#                 ...
#             ],
#             'valor_total': 15000.00
#         },
#         ...
#     ]
# }
```

### 4. Relatório

```python
# Gerar relatório visual
relatorio = report_generator.gerar(dados_extraidos, criterios)

# Exportar para Word
word_exporter.exportar(relatorio, 'relatorio.docx')
```

## Modelo de Dados

### Indexacao
```python
class Indexacao:
    id: int
    pasta_raiz: str
    data_criacao: datetime
    data_ultima_sync: datetime
    total_arquivos: int
    status: str  # 'ativa', 'sincronizando', 'erro'
```

### Arquivo
```python
class Arquivo:
    id: int
    indexacao_id: int
    caminho_completo: str
    nome_arquivo: str
    pasta_pai: str
    hash_conteudo: str      # SHA256 para cache
    tamanho_bytes: int
    data_modificacao: datetime
    tipo_arquivo: str       # pdf, xlsx, docx, txt, xml
    conteudo_texto: str     # Texto extraído (FTS5)
    data_indexacao: datetime
```

### Pesquisa
```python
class Pesquisa:
    id: int
    nome: str
    termos_positivos: List[str]
    termos_negativos: List[str]
    tipo_busca: str         # 'simples' ou 'profunda'
    indexacoes_ids: List[int]  # Escopo da busca
    data_criacao: datetime
    ultima_execucao: datetime
```

### Relatorio
```python
class Relatorio:
    id: int
    pesquisa_id: int
    dados_json: dict        # Dados extraídos pela IA
    data_geracao: datetime
    modelo_ia: str
```

## Interface - Layout Principal

```
┌─────────────────────────────────────────────────────────────────────────┐
│  Arquivo   Editar   Ver   Ajuda                                         │
├────────────────┬────────────────────────────────────────────────────────┤
│                │                                                        │
│  INDEXAÇÕES    │   ┌─────────────────────────────────────────────────┐  │
│  ☑ Pasta A     │   │  [Campo de busca: termos positivos]             │  │
│  ☐ Pasta B     │   │  [Campo de busca: termos negativos]             │  │
│  ☑ Pasta C     │   │  ○ Busca Simples  ● Busca Profunda              │  │
│                │   │  [Buscar]  [Salvar Pesquisa]                    │  │
│  [+ Nova]      │   └─────────────────────────────────────────────────┘  │
│  [Reindexar]   │                                                        │
│  [Excluir]     │   ┌──────────────────┬─────────────────────────────┐   │
│                │   │ 📋 Relatório     │ 📁 Arquivos                 │   │
│ ───────────────│   ├──────────────────┴─────────────────────────────┤   │
│                │   │                                                │   │
│  PESQUISAS     │   │  [Conteúdo da aba selecionada]                 │   │
│  > Pesquisa 1  │   │                                                │   │
│  > Pesquisa 2  │   │                                                │   │
│                │   │                                                │   │
│  [Executar]    │   │                                                │   │
│  [Excluir]     │   │                                                │   │
│                │   └────────────────────────────────────────────────┘   │
│                │   [Exportar Word]  [Zipar Selecionados]  [Excluir]     │
├────────────────┴────────────────────────────────────────────────────────┤
│  Status: 3 indexações | 1.247 arquivos | Última busca: 0.12s            │
└─────────────────────────────────────────────────────────────────────────┘
```

## Comandos de Desenvolvimento

```bash
# Setup
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Executar GUI
python gui.py

# Executar com banco específico
python gui.py --db caminho/banco.db
```

## Tipos de Arquivo Suportados

| Extensão | Extrator | Observações |
|----------|----------|-------------|
| .pdf | pdfplumber + PyPDF2 | Fallback automático |
| .xlsx, .xls | openpyxl + pandas | Todas as células |
| .docx | python-docx | Parágrafos e tabelas |
| .txt, .log, .csv | Nativo | Múltiplos encodings |
| .xml, .html | lxml | Texto extraído |

## Princípios de Implementação

1. **Indexação é read-only**: Nunca modificar arquivos originais durante indexação
2. **Cache agressivo**: Hash SHA256 para evitar reprocessamento
3. **Resync incremental**: Apenas processar diferenças
4. **IA sob demanda**: Chamada apenas quando usuário executa busca
5. **Gestão pós-busca**: Ações destrutivas (excluir/zipar) são features separadas, após análise
6. **Falha graceful**: Erros em arquivos individuais não interrompem processamento
7. **Feedback visual**: Progress bars e status em todas operações longas

## Informações do Aplicativo

- **Desenvolvedor**: Eduardo Pinheiro
- **Contato**: https://meubio.site/eduardopinheiro
- **Versão**: 2.0

---
Documento atualizado em: Janeiro 2025
