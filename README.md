# Sistema de Indexacao de Pedidos

Sistema local de indexacao, analise e reconstrucao de pedidos comerciais a partir de grandes volumes de arquivos desorganizados.

## Caracteristicas Principais

- **Interface Grafica Desktop**: GUI completa com PyQt6 para Windows
- **Executavel Standalone**: `IndexadorPedidos.exe` - roda sem instalacao
- **Indexacao Full-Text**: Indexa conteudo completo de PDF, Excel, TXT, XML e outros formatos
- **Busca Avancada**: Sistema de busca rapido usando SQLite FTS5 com operadores AND, OR, NOT
- **Construtor Visual de Pesquisas**: Interface grafica para montar queries complexas
- **Pesquisas Salvas**: Salve e reutilize pesquisas frequentes
- **Exportacao CSV**: Exporte resultados para analise em Excel
- **Hierarquia Contextual**: Considera nome do arquivo, pasta pai e toda hierarquia
- **100% Local**: Banco de dados SQLite, sem dependencias externas
- **Nao-Destrutivo**: Nunca modifica arquivos originais

## Instalacao

### Opcao 1: Executavel (Recomendado para Usuarios)

1. Baixe `IndexadorPedidos.exe` da pasta `dist/`
2. Coloque em qualquer pasta
3. Execute com duplo-clique

O banco de dados sera criado automaticamente em `data/indexador.db` no mesmo diretorio.

### Opcao 2: Python (Para Desenvolvedores)

```bash
# Clone o repositorio
git clone <url-do-repositorio>
cd indexador-de-pedidos

# Crie ambiente virtual
python -m venv venv
venv\Scripts\activate  # Windows

# Instale dependencias
pip install -r requirements.txt

# Execute a GUI
python gui.py

# Ou use o CLI
python cli.py --help
```

## Interface Grafica (GUI)

### Tela Principal

```
+------------------+----------------------------------------+
|  INDEXACOES      |  [Campo de Busca] [Buscar] [Construtor]|
|  - Pedidos 2024  |----------------------------------------|
|  - Orcamentos    |  RESULTADOS                            |
|                  |  +----------------------------------+  |
|  PESQUISAS       |  | arquivo1.pdf                     |  |
|  - Lonas         |  | C:/Docs/.../arquivo1.pdf         |  |
|  - Fornecedores  |  | ...trecho com <mark>termo</mark> |  |
|                  |  | [Abrir] [Detalhes]               |  |
+------------------+----------------------------------------+
|  BD: 3 indexacoes | 1500 arquivos    | 45 resultados (0.05s)|
+---------------------------------------------------------------+
```

### Funcionalidades da GUI

#### Painel Esquerdo
- **Lista de Indexacoes**: Todas as pastas indexadas
- **Pesquisas Salvas**: Queries reutilizaveis com contagem de uso
- **Acoes**: Criar indexacao, deletar, executar pesquisa

#### Painel Direito
- **Campo de Busca**: Digite termos com operadores (AND, OR, NOT)
- **Construtor Visual**: Monte queries sem digitar sintaxe
- **Resultados**: Lista com preview, botoes Abrir/Detalhes
- **Exportar**: Salve resultados em CSV

### Atalhos de Teclado

| Atalho | Acao |
|--------|------|
| `Ctrl+N` | Nova indexacao |
| `Ctrl+F` / `F3` | Foco no campo de busca |
| `F5` | Re-executar busca |
| `Escape` | Limpar busca |
| `Ctrl+S` | Salvar pesquisa |
| `Ctrl+B` | Abrir construtor visual |
| `Ctrl+E` | Exportar resultados |
| `Ctrl+Q` | Sair |

## Interface de Linha de Comando (CLI)

### Comandos Principais

```bash
# Indexar uma pasta
python cli.py indexar C:\Documentos\Pedidos2024

# Listar indexacoes
python cli.py listar

# Buscar conteudo
python cli.py buscar "LONA PRETA"

# Buscar com operadores
python cli.py buscar "LONA AND PRETA NOT ORCAMENTO"

# Buscar em indexacao especifica
python cli.py buscar "LONA" --indexacao 1 --limite 50

# Ver estatisticas
python cli.py estatisticas

# Deletar indexacao
python cli.py deletar 1
```

### Sintaxe de Busca

| Operador | Exemplo | Descricao |
|----------|---------|-----------|
| Termo simples | `LONA` | Busca o termo |
| AND | `LONA AND PRETA` | Ambos termos |
| OR | `LONA OR TARPAULIN` | Qualquer termo |
| NOT | `LONA NOT ORCAMENTO` | Exclui termo |
| Frase | `"LONA PRETA 8X10"` | Frase exata |
| Grupo | `(LONA OR TARP) AND RURAL` | Agrupamento |

## Tipos de Arquivo Suportados

### Extracao de Texto Completo
- **PDF**: `.pdf` (pdfplumber com fallback PyPDF2)
- **Excel**: `.xlsx`, `.xlsm`, `.xls` (todas as planilhas)
- **Texto**: `.txt`, `.log`, `.csv`, `.tsv`, `.md`
- **Estruturados**: `.json`, `.xml`, `.html`

### Catalogacao (sem extracao)
- **Imagens**: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`

## Arquitetura do Sistema

```
indexador-de-pedidos/
├── src/
│   ├── indexer/              # Camada 1: Indexacao
│   │   ├── extractors/       # Extratores por tipo de arquivo
│   │   ├── file_scanner.py   # Varredura recursiva
│   │   └── indexer.py        # Orquestrador principal
│   ├── database/             # Camada 1: Persistencia
│   │   ├── models.py         # Modelos SQLAlchemy
│   │   ├── fts_search.py     # Busca FTS5
│   │   └── pesquisa_repository.py  # CRUD de pesquisas
│   ├── search/               # Camada 2: Busca avancada
│   │   └── query_parser.py   # Parser de queries
│   └── ui/                   # Camada 4: Interface grafica
│       ├── main_window.py    # Janela principal
│       ├── widgets/          # Componentes reutilizaveis
│       │   ├── indexacao_panel.py
│       │   ├── busca_widget.py
│       │   └── resultados_list.py
│       └── dialogs/          # Dialogos modais
│           ├── nova_indexacao_dialog.py
│           ├── salvar_pesquisa_dialog.py
│           ├── query_builder_dialog.py
│           └── detalhes_arquivo_dialog.py
├── data/
│   └── indexador.db          # Banco SQLite
├── dist/
│   └── IndexadorPedidos.exe  # Executavel standalone
├── cli.py                    # Interface linha de comando
├── gui.py                    # Ponto de entrada da GUI
└── requirements.txt
```

## Modelo de Dados

### Tabelas Principais

```
indexacoes          arquivos              pesquisas
+-----------+       +----------------+    +---------------+
| id        |       | id             |    | id            |
| pasta_raiz|       | indexacao_id   |    | nome          |
| data      |       | caminho        |    | query_texto   |
| total     |       | nome           |    | criterios_json|
| status    |       | conteudo_texto |    | indexacao_id  |
+-----------+       | hierarquia     |    | vezes_executada|
                    +----------------+    +---------------+
```

### Indice Full-Text (FTS5)

O conteudo de todos os arquivos e indexado em uma tabela virtual FTS5 para busca ultra-rapida com ranking de relevancia.

## Uso Programatico (API Python)

```python
from src.indexer.indexer import Indexador
from src.database.fts_search import FullTextSearch
from src.database.pesquisa_repository import PesquisaRepository

# Criar indexacao
indexador = Indexador('data/indexador.db')
indexacao_id = indexador.criar_indexacao(
    'C:/Documentos/Pedidos',
    callback_progresso=lambda atual, total, arq: print(f'{atual}/{total}')
)

# Buscar
fts = FullTextSearch('data/indexador.db')
resultados = fts.buscar('LONA AND PRETA', limit=100)

for r in resultados:
    print(f"{r['nome']}: {r['snippet']}")

# Salvar pesquisa
repo = PesquisaRepository('data/indexador.db')
repo.salvar(
    nome='Lonas Pretas',
    query_texto='LONA AND PRETA',
    criterios_json={'type': 'AND', 'terms': ['LONA', 'PRETA']}
)
```

## Gerando o Executavel

```bash
# Instale PyInstaller
pip install pyinstaller

# Gere o executavel
pyinstaller --onefile --windowed --name "IndexadorPedidos" gui.py

# O executavel estara em dist/IndexadorPedidos.exe
```

## Stack Tecnologica

| Componente | Tecnologia |
|------------|------------|
| GUI | PyQt6 |
| Banco de Dados | SQLite + FTS5 |
| ORM | SQLAlchemy 2.0 |
| PDF | pdfplumber, PyPDF2 |
| Excel | openpyxl, pandas |
| CLI | click, rich, tabulate |
| Build | PyInstaller |

## Filosofia do Sistema

1. **Nao-Destrutivo**: Arquivos originais NUNCA sao modificados
2. **Evidencia vs Verdade**: Arquivos sao evidencias de pedidos, nao verdade absoluta
3. **Exploratorio**: Usuario controla todas as decisoes
4. **Reversivel**: Todas operacoes podem ser desfeitas
5. **Local-First**: 100% local, sem dependencias de nuvem

## Roadmap

### Implementado
- [x] Indexacao de PDF, Excel, TXT
- [x] Busca full-text com FTS5
- [x] CLI completo
- [x] GUI Desktop (PyQt6)
- [x] Pesquisas salvas
- [x] Construtor visual de queries
- [x] Exportacao CSV
- [x] Executavel standalone

### Planejado
- [ ] Integracao com IA (Claude API)
- [ ] OCR para PDFs escaneados
- [ ] Suporte a DOCX, ODT
- [ ] Deteccao de duplicatas
- [ ] Sistema de tags

## Troubleshooting

### Erro ao abrir executavel
- Certifique-se de que o antivirus nao esta bloqueando
- Execute como administrador se necessario

### Banco de dados travado
- Feche todas as instancias do programa
- Delete o arquivo `.db-journal` se existir

### Busca lenta
- Reindexe pastas muito grandes em lotes menores
- Use SSD ao inves de HD

## Licenca

MIT License

## Contato

Para duvidas ou sugestoes, abra uma issue no repositorio.
