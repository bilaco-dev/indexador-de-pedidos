# Visão Geral da Arquitetura

## Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              INTERFACE                                  │
│                              (PyQt6)                                    │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────────────────┐ │
│  │   Painel     │  │   Painel     │  │         Área Central           │ │
│  │  Indexações  │  │  Pesquisas   │  │  ┌─────────────────────────┐   │ │
│  │              │  │              │  │  │  Critérios de Busca     │   │ │
│  │  [+] Nova    │  │  [▶] Exec    │  │  └─────────────────────────┘   │ │
│  │  [↻] Resync  │  │  [✕] Del     │  │  ┌───────────┬─────────────┐   │ │
│  │  [✕] Del     │  │              │  │  │ Relatório │  Arquivos   │   │ │
│  │              │  │              │  │  └───────────┴─────────────┘   │ │
│  └──────────────┘  └──────────────┘  └────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────────────┤
│                         CAMADA DE APLICAÇÃO                             │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    Orquestradores de Fluxo                       │   │
│  │   IndexacaoService │ PesquisaService │ RelatorioService          │   │
│  └──────────────────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────────────────┤
│                          CAMADA DE DOMÍNIO                              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐           │
│  │  Indexer   │ │   Search   │ │     AI     │ │   Report   │           │
│  │            │ │            │ │            │ │            │           │
│  │ Scanner    │ │ Simple     │ │ Analyzer   │ │ Generator  │           │
│  │ Extractors │ │ Deep       │ │ Prompts    │ │ WordExport │           │
│  │ HashCache  │ │ Parser     │ │ Schemas    │ │            │           │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘           │
├─────────────────────────────────────────────────────────────────────────┤
│                       CAMADA DE INFRAESTRUTURA                          │
│  ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐        │
│  │     SQLite       │ │      FTS5        │ │   API Anthropic  │        │
│  │   (SQLAlchemy)   │ │  (Full-Text)     │ │    (Claude)      │        │
│  └──────────────────┘ └──────────────────┘ └──────────────────┘        │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Módulos Principais

### 1. Indexer (src/indexer/)

Responsável por ler arquivos e extrair conteúdo.

| Componente | Responsabilidade |
|------------|------------------|
| `indexer.py` | Orquestra processo de indexação |
| `file_scanner.py` | Varre diretórios recursivamente |
| `hash_cache.py` | Cache de conteúdo por SHA256 |
| `extractors/` | Extratores por tipo de arquivo |

### 2. Search (src/search/)

Responsável por executar buscas no índice.

| Componente | Responsabilidade |
|------------|------------------|
| `query_parser.py` | Converte critérios em query FTS5 |
| `simple_search.py` | Busca apenas arquivos com termos |
| `deep_search.py` | Busca + expansão por pastas |

### 3. AI (src/ai/)

Responsável por análise com Inteligência Artificial.

| Componente | Responsabilidade |
|------------|------------------|
| `analyzer.py` | Envia dados para API, recebe resposta |
| `prompts.py` | Templates de prompt |
| `schemas.py` | Estruturas de dados esperadas |

### 4. Report (src/report/)

Responsável por gerar relatórios.

| Componente | Responsabilidade |
|------------|------------------|
| `generator.py` | Monta relatório visual |
| `word_exporter.py` | Exporta para .docx |

### 5. Database (src/database/)

Responsável por persistência.

| Componente | Responsabilidade |
|------------|------------------|
| `models.py` | Modelos SQLAlchemy |
| `fts_search.py` | Queries FTS5 |
| `repository.py` | CRUD de entidades |

### 6. UI (src/ui/)

Responsável pela interface gráfica.

| Componente | Responsabilidade |
|------------|------------------|
| `main_window.py` | Janela principal |
| `widgets/` | Componentes reutilizáveis |
| `tabs/` | Abas de resultado |
| `dialogs/` | Diálogos modais |

---

## Fluxo de Dados

```
┌─────────────┐
│  Filesystem │
└──────┬──────┘
       │ leitura
       ▼
┌─────────────┐     ┌─────────────┐
│   Indexer   │────>│  HashCache  │
└──────┬──────┘     └─────────────┘
       │ 
       ▼
┌─────────────┐     ┌─────────────┐
│   SQLite    │◄───>│    FTS5     │
└──────┬──────┘     └─────────────┘
       │
       ▼
┌─────────────┐
│   Search    │
└──────┬──────┘
       │ resultados
       ▼
┌─────────────┐
│     AI      │────> API Claude
└──────┬──────┘
       │ dados estruturados
       ▼
┌─────────────┐
│   Report    │────> Word, UI
└─────────────┘
```

---

## Decisões de Design

### Por que SQLite + FTS5?

- **Local-first**: Não requer servidor
- **FTS5**: Busca full-text extremamente rápida (< 100ms)
- **Portável**: Banco é um único arquivo

### Por que separar Busca Simples e Profunda?

- **Simples**: Precisão - só o que você pediu
- **Profunda**: Contexto - pedido completo com todos arquivos relacionados

### Por que IA só no final?

- IA é lenta e cara (API)
- Busca FTS5 filtra primeiro → IA recebe conjunto reduzido
- Resultado: menos tokens, mais rápido, mais barato

### Por que cache de hash?

- PDFs grandes demoram para processar
- Duplicatas são comuns (backup, cópias)
- Cache evita reprocessamento: O(1) lookup vs O(n) extração

---

## Dependências Externas

| Dependência | Uso |
|-------------|-----|
| SQLAlchemy | ORM para SQLite |
| pdfplumber | Extração de PDF |
| openpyxl | Extração de Excel |
| python-docx | Extração/criação de Word |
| anthropic | API Claude |
| PyQt6 | Interface gráfica |

---

Versão 2.0 - Janeiro 2025
