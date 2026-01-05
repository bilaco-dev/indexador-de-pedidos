# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a **non-destructive, evidence-oriented indexing system** for commercial documents (PDFs, Excel, text files). The system never modifies source files - it creates searchable snapshots in SQLite with full-text search (FTS5).

**Current Status: MVP Complete**
- Desktop GUI with PyQt6 (fully implemented)
- Saved searches with visual query builder
- CSV export functionality
- Standalone Windows executable

**Core Philosophy:**
- Files are evidence, not truth - multiple files can relate to the same order
- Exploratory, not automated - user controls all decisions
- Reversible - all operations can be undone
- Local-first - 100% local, no external dependencies (except future AI)

## Project Structure

```
indexador-de-pedidos/
├── src/
│   ├── indexer/              # Layer 1: Indexing & extraction
│   │   ├── extractors/       # Modular file extractors (Factory + Strategy pattern)
│   │   │   ├── base_extractor.py
│   │   │   ├── extractor_factory.py
│   │   │   ├── pdf_extractor.py
│   │   │   ├── xlsx_extractor.py
│   │   │   └── txt_extractor.py
│   │   ├── file_scanner.py   # Recursive directory scanning
│   │   └── indexer.py        # Main orchestrator
│   ├── database/             # Layer 1: Data persistence
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── fts_search.py     # FTS5 full-text search
│   │   └── pesquisa_repository.py  # Saved searches CRUD
│   ├── search/               # Layer 2: Advanced search
│   │   └── query_parser.py   # Text <-> JSON query conversion
│   ├── ai/                   # Layer 3: AI integration (future)
│   └── ui/                   # Layer 4: GUI (PyQt6)
│       ├── __init__.py
│       ├── main_window.py    # Main application window
│       ├── widgets/          # Reusable UI components
│       │   ├── indexacao_panel.py   # Left panel (indexations + searches)
│       │   ├── busca_widget.py      # Search bar + buttons
│       │   └── resultados_list.py   # Results display + CSV export
│       └── dialogs/          # Modal dialogs
│           ├── nova_indexacao_dialog.py    # New indexation wizard
│           ├── salvar_pesquisa_dialog.py   # Save search dialog
│           ├── query_builder_dialog.py     # Visual query builder
│           └── detalhes_arquivo_dialog.py  # File details view
├── data/
│   └── indexador.db          # SQLite database (all indexed data)
├── dist/
│   └── IndexadorPedidos.exe  # Standalone Windows executable
├── docs/                     # Documentation
├── cli.py                    # CLI entry point
├── gui.py                    # GUI entry point (PyInstaller compatible)
├── IndexadorPedidos.spec     # PyInstaller specification
└── requirements.txt
```

## Running the Application

### GUI (Recommended)

```bash
# From source
python gui.py

# Or use the standalone executable
dist/IndexadorPedidos.exe
```

### CLI

```bash
# Index a folder
python cli.py indexar <folder_path> [--db <db_path>]

# List all indexations
python cli.py listar [--db <db_path>]

# Search indexed content
python cli.py buscar <term> [--indexacao <id>] [--limite <n>] [--db <db_path>]

# Show statistics
python cli.py estatisticas [--db <db_path>]

# Delete an indexation
python cli.py deletar <indexacao_id> [--db <db_path>]
```

### Search Query Syntax

```bash
# Multiple terms with OR
python cli.py buscar "LONA OR TARPAULIN"

# All terms required (AND)
python cli.py buscar "LONA AND PRETA"

# Exact phrase
python cli.py buscar '"LONA PRETA 8X10"'

# Exclude terms
python cli.py buscar "LONA NOT ORCAMENTO"

# Grouped conditions
python cli.py buscar "(LONA OR TARP) AND RURAL"
```

## Architecture

### Layered Design

```
Layer 4: Interface (GUI PyQt6 + CLI)
    ↓
Layer 3: Analysis & Intelligence (AI - future, using Anthropic Claude)
    ↓
Layer 2: Search & Query (SQLite FTS5 + QueryParser)
    ↓
Layer 1: Indexing & Storage (File scanning, extraction, SQLite)
```

### GUI Components

```
MainWindow (main_window.py)
├── IndexacaoPanel (widgets/indexacao_panel.py)
│   ├── Indexation list with context menu
│   └── Saved searches list with execution counter
├── BuscaWidget (widgets/busca_widget.py)
│   ├── Search text field
│   ├── Search/Builder/Save buttons
│   └── Filter indicator
└── ResultadosList (widgets/resultados_list.py)
    ├── ResultadoItem cards
    ├── Open/Details buttons
    └── CSV export functionality
```

### Dialog Components

- **NovaIndexacaoDialog**: Folder selection + progress bar with QThread
- **SalvarPesquisaDialog**: Name + description for saving searches
- **QueryBuilderDialog**: Visual AND/OR/NOT query construction
- **DetalhesArquivoDialog**: Full file info + Open File/Folder buttons

### Key Design Patterns

1. **Factory Pattern** (`ExtractorFactory`)
   - Routes files to appropriate extractor based on extension
   - Located in `src/indexer/extractors/extractor_factory.py`

2. **Strategy Pattern** (`BaseExtractor` + implementations)
   - Different extraction strategies per file type
   - PDF, XLSX, TXT extractors

3. **Repository Pattern** (`PesquisaRepository`)
   - CRUD operations for saved searches
   - Located in `src/database/pesquisa_repository.py`

4. **Signal/Slot Pattern** (PyQt6)
   - Inter-component communication in GUI
   - Example: `busca_executada` signal from BuscaWidget

### Data Flow

**Indexing:**
```
Filesystem → FileScanner → Indexador → ExtractorFactory → Extractor
    ↓
Database Models (Arquivo, Indexacao) → SQLite
    ↓
FullTextSearch → FTS5 Index
```

**Searching (GUI):**
```
User Input → BuscaWidget → FullTextSearch.buscar()
    ↓
FTS5 Query → Results with snippets
    ↓
ResultadosList.exibir_resultados() → ResultadoItem cards
```

**Query Builder:**
```
Visual UI → QueryBuilderDialog → criterios dict
    ↓
QueryParser.to_text() → FTS5 query string
    ↓
BuscaWidget.campo_busca → Execute search
```

### Database Models

Located in `src/database/models.py`:

- **Indexacao**: Snapshot of an indexation session
  - id, pasta_raiz, data_criacao, total_arquivos, status

- **Arquivo**: File metadata and extracted content
  - caminho_completo, nome_arquivo, hierarquia_pastas, conteudo_texto, hash_conteudo

- **Pesquisa**: Saved searches (implemented)
  - id, nome, descricao, criterios_json, query_texto
  - indexacao_id (optional filter), vezes_executada, ultima_execucao

- **Metadado**: Structured metadata for future AI extraction
- **Relatorio**: AI-generated reports (future)

### Supported File Types

**Full text extraction:**
- PDF: `.pdf` (pdfplumber with PyPDF2 fallback)
- Excel: `.xlsx`, `.xlsm`, `.xls` (openpyxl/pandas)
- Text: `.txt`, `.log`, `.csv`, `.tsv`, `.md`
- Structured: `.json`, `.xml`, `.html`

**Cataloging only (no text extraction):**
- Images: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.webp`, `.svg`

## Key Implementation Details

### GUI Entry Point (gui.py)

The `gui.py` file is PyInstaller-compatible:
- Uses `sys.frozen` to detect executable mode
- Resolves database path relative to executable location
- Creates `data/` directory automatically

```python
def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))
```

### Query Parser (src/search/query_parser.py)

Bidirectional conversion between text and JSON:

```python
parser = QueryParser()

# Text to JSON
criterios = parser.parse("LONA AND PRETA NOT ORCAMENTO")
# {'type': 'AND', 'children': [...]}

# JSON to Text
text = parser.to_text(criterios)
# "LONA AND PRETA NOT ORCAMENTO"
```

Supports:
- AND, OR, NOT operators (also Portuguese: E, OU, NAO)
- Parentheses grouping
- Quoted phrases
- Nested conditions

### Saved Searches (src/database/pesquisa_repository.py)

```python
repo = PesquisaRepository('data/indexador.db')

# Save
repo.salvar(nome='Lonas', query_texto='LONA AND PRETA', criterios_json={...})

# List all
pesquisas = repo.listar()

# Execute and track usage
repo.registrar_execucao(pesquisa_id)
```

### CSV Export (ResultadosList.exportar_csv)

Exports current results with:
- Columns: Nome, Caminho, Pasta, Tipo, Snippet, Rank
- UTF-8 BOM encoding for Excel compatibility
- Semicolon delimiter (Brazilian Excel default)
- Footer with query and export timestamp

### Keyboard Shortcuts (MainWindow._setup_shortcuts)

| Shortcut | Action |
|----------|--------|
| Ctrl+N | New indexation |
| Ctrl+F / F3 | Focus search |
| F5 | Re-execute search |
| Escape | Clear search |
| Ctrl+S | Save search |
| Ctrl+B | Query builder |
| Ctrl+E | Export CSV |
| Ctrl+Q | Quit |

## Building the Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Build standalone executable
pyinstaller --onefile --windowed --name "IndexadorPedidos" gui.py

# Output: dist/IndexadorPedidos.exe (~43MB)
```

The executable:
- Is fully standalone (no Python required)
- Creates `data/` folder in same directory
- Works from any location

## Technology Stack

**GUI:**
- PyQt6 6.4+ (desktop framework)

**Core:**
- Python 3.8+
- SQLAlchemy 2.0+ (ORM)
- SQLite 3.x with FTS5 (database + full-text search)

**Extractors:**
- pdfplumber, PyPDF2 (PDF)
- openpyxl, pandas (Excel)
- lxml (XML/HTML)

**CLI:**
- click (CLI framework)
- rich (terminal formatting)
- tabulate (table output)
- tqdm (progress bars)

**Build:**
- PyInstaller (executable generation)

## Important Architectural Principles

When working on this codebase:

1. **Non-Destructive Operations**: NEVER modify, move, or rename source files. All operations must be read-only on originals.

2. **Reversibility**: Every operation must be reversible. Delete functions should cleanly remove all related data.

3. **Evidence Model**: Files contain evidence of orders, not absolute truth. One file can relate to multiple orders; multiple files can relate to one order.

4. **Layer Separation**: Respect the 4-layer architecture. Don't mix indexing logic with search logic or UI concerns.

5. **Local-First**: Avoid external dependencies unless explicitly required (AI phase). All data stays local.

6. **Transparency**: Always provide context for why results were found (snippets, hierarchies, ranks).

7. **Extensibility**: Use Factory and Strategy patterns when adding new extractors or search engines.

## Future Roadmap

**Implemented (MVP):**
- [x] Full-text indexing (PDF, Excel, TXT)
- [x] FTS5 search with operators
- [x] CLI interface
- [x] GUI Desktop (PyQt6)
- [x] Saved searches
- [x] Visual query builder
- [x] CSV export
- [x] Standalone executable

**Phase 2 (AI Integration):**
- [ ] Anthropic Claude API integration
- [ ] Intelligent quotation analysis
- [ ] Automatic extraction: dates, amounts, products, suppliers
- [ ] Structured report generation

**Phase 3 (Refinements):**
- [ ] OCR for scanned PDFs
- [ ] DOCX/ODT support
- [ ] Duplicate detection
- [ ] Tagging system
