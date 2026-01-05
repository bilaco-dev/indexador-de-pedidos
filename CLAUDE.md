# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a **non-destructive, evidence-oriented indexing system** for commercial documents (PDFs, Excel, text files). The system never modifies source files - it creates searchable snapshots in SQLite with full-text search (FTS5).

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
│   │   ├── file_scanner.py   # Recursive directory scanning
│   │   └── indexer.py        # Main orchestrator
│   ├── database/             # Layer 1: Data persistence
│   │   ├── models.py         # SQLAlchemy models
│   │   └── fts_search.py     # FTS5 full-text search
│   ├── ai/                   # Layer 3: AI integration (future)
│   ├── search/               # Layer 2: Advanced search (future)
│   └── ui/                   # Layer 4: GUI (future)
├── data/
│   └── indexador.db          # SQLite database (all indexed data)
├── docs/                     # Comprehensive documentation
├── config/                   # Configuration examples
├── cli.py                    # CLI entry point
└── exemplo_uso.py            # Programmatic usage examples
```

## Common Commands

### Development Setup

```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### CLI Usage

```bash
# Index a folder (creates snapshot, never modifies originals)
python cli.py indexar <folder_path> [--db <db_path>]

# List all indexations with metadata
python cli.py listar [--db <db_path>]

# Search indexed content with FTS5
python cli.py buscar <term> [--indexacao <id>] [--limite <n>] [--db <db_path>]

# Show statistics
python cli.py estatisticas [--db <db_path>]

# Delete an indexation (reversible operation)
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
python cli.py buscar "LONA NOT ORÇAMENTO"
```

### Programmatic Usage

See `exemplo_uso.py` for complete examples:

```python
from src.indexer.indexer import Indexador
from src.database.fts_search import FullTextSearch

# Create indexation with progress callback
indexador = Indexador(db_path='data/indexador.db')

def progress_callback(current, total, file):
    print(f"{current}/{total}: {file}")

indexacao_id = indexador.criar_indexacao(
    '/path/to/folder',
    callback_progresso=progress_callback
)

# Search with FTS5
fts = FullTextSearch('data/indexador.db')
results = fts.buscar('LONA PRETA', limit=50)

for r in results:
    print(f"{r['nome']}: {r['snippet']}")
```

## Architecture

### Layered Design

```
Layer 4: Interface (CLI, future GUI/REST API)
    ↓
Layer 3: Analysis & Intelligence (AI - future, using Anthropic Claude)
    ↓
Layer 2: Search & Query (SQLite FTS5 full-text search)
    ↓
Layer 1: Indexing & Storage (File scanning, extraction, SQLite)
```

### Key Design Patterns

1. **Factory Pattern** (`ExtractorFactory` in `src/indexer/extractors/extractor_factory.py`)
   - Routes files to appropriate extractor based on file type
   - Handles unsupported formats gracefully

2. **Strategy Pattern** (`BaseExtractor` + implementations)
   - Different extraction strategies per file type
   - Base class: `src/indexer/extractors/base_extractor.py`
   - Implementations: `pdf_extractor.py`, `xlsx_extractor.py`, `txt_extractor.py`

3. **Repository Pattern** (SQLAlchemy Models)
   - Data access abstraction in `src/database/models.py`

4. **Callback Pattern** (Progress reporting)
   - Used in `FileScanner.varrer()` and `Indexador.criar_indexacao()`

### Data Flow

**Indexing:**
```
Filesystem → FileScanner → Indexador → ExtractorFactory → Extractor
    ↓
Database Models (Arquivo, Indexacao) → SQLite
    ↓
FullTextSearch → FTS5 Index
```

**Searching:**
```
User Query → FullTextSearch.buscar() → FTS5 Query
    ↓
Results (arquivo_id + snippets) → JOIN with 'arquivos' table
    ↓
Enriched results with metadata → User
```

### Database Models

Located in `src/database/models.py`:

- **Indexacao**: Snapshot of an indexation session (id, pasta_raiz, data_criacao, total_arquivos, status)
- **Arquivo**: File metadata and extracted content (caminho_completo, nome_arquivo, hierarquia_pastas, conteudo_texto, hash_conteudo)
- **Metadado**: Structured metadata for future AI extraction (arquivo_id, tipo_metadado, valor, confianca)
- **Pesquisa**: Saved searches (future feature)
- **Relatorio**: AI-generated reports (future feature)

### Supported File Types

**Full text extraction:**
- PDF: `.pdf` (pdfplumber with PyPDF2 fallback)
- Excel: `.xlsx`, `.xlsm`, `.xls` (openpyxl/pandas)
- Text: `.txt`, `.log`, `.csv`, `.tsv`, `.md`
- Structured: `.json`, `.xml`, `.html`

**Cataloging only (no text extraction):**
- Images: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.webp`, `.svg`

## Key Implementation Details

### Adding New File Extractors

To add support for a new file type:

1. Create extractor class in `src/indexer/extractors/`:
```python
from .base_extractor import BaseExtractor

class DocxExtractor(BaseExtractor):
    def pode_processar(self, file_path: str) -> bool:
        return file_path.lower().endswith('.docx')

    def extrair(self, file_path: str) -> Dict:
        # Implementation using python-docx
        pass
```

2. Register in `ExtractorFactory.__init__()`:
```python
self.extractors.append(DocxExtractor())
```

### Full-Text Search with FTS5

Located in `src/database/fts_search.py`:

- Uses SQLite FTS5 for fast inverted-index searching
- Generates snippets with highlights
- Automatic relevance ranking
- Supports query operators: AND, OR, NOT, phrase matching
- Optimized for ~100k documents locally

### File Scanner Behavior

`FileScanner` in `src/indexer/file_scanner.py`:

- Recursively scans directories
- Collects metadata: path, size, modification date, hierarchical folder structure
- Generates SHA256 hash only for files < 10MB (performance optimization)
- Non-destructive: only reads, never modifies

### Error Handling in Extractors

All extractors implement graceful fallbacks:
- PDF: tries pdfplumber first, falls back to PyPDF2
- Excel: tries openpyxl first, falls back to pandas
- Text: tries multiple encodings (utf-8, latin1, cp1252, etc.)
- Failed extractions are logged but don't halt indexing

## Testing

Currently no test suite is present. When adding tests:

```bash
# Install pytest
pip install pytest pytest-cov

# Run tests
pytest tests/

# Run with coverage
pytest --cov=src tests/
```

## Technology Stack

**Core:**
- Python 3.8+
- SQLAlchemy 2.0+ (ORM)
- SQLite 3.x with FTS5 (database + full-text search)

**Extractors:**
- pdfplumber, PyPDF2 (PDF)
- openpyxl, pandas (Excel)
- python-docx (Word - future)
- lxml (XML/HTML)

**CLI:**
- click (CLI framework)
- rich (terminal formatting)
- tabulate (table output)
- tqdm (progress bars)

**AI Integration (future):**
- anthropic (Claude API client)

## Performance Characteristics

**Expected benchmarks:**
- Indexing 1,000 files: ~2-5 minutes
- Indexing 10,000 files: ~20-50 minutes
- Search query: < 100ms
- List indexations: < 50ms

**Known bottlenecks:**
- PDF extraction (slow on large/scanned PDFs)
- File hashing disabled for files > 10MB
- FTS5 optimal up to ~100k documents (then consider Elasticsearch)

## Future Roadmap

**Phase 2 (AI Integration):**
- Anthropic Claude API integration
- Intelligent quotation analysis
- Automatic extraction: dates, amounts, products, suppliers
- Structured report generation

**Phase 3 (GUI):**
- Desktop GUI with PyQt6
- Folder hierarchy visualization
- File preview
- Visual search editing

**Phase 4 (Refinements):**
- OCR for scanned PDFs
- Duplicate detection
- Tagging system
- Export to Excel/PDF

## Important Architectural Principles

When working on this codebase:

1. **Non-Destructive Operations**: NEVER modify, move, or rename source files. All operations must be read-only on originals.

2. **Reversibility**: Every operation must be reversible. Delete functions should cleanly remove all related data.

3. **Evidence Model**: Files contain evidence of orders, not absolute truth. One file can relate to multiple orders; multiple files can relate to one order.

4. **Layer Separation**: Respect the 4-layer architecture. Don't mix indexing logic with search logic or UI concerns.

5. **Local-First**: Avoid external dependencies unless explicitly required (AI phase). All data stays local.

6. **Transparency**: Always provide context for why results were found (snippets, hierarchies, ranks).

7. **Extensibility**: Use Factory and Strategy patterns when adding new extractors or search engines.
