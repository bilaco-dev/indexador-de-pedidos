# Sistema de Indexação de Pedidos

Sistema local de indexação, análise e reconstrução de pedidos comerciais a partir de grandes volumes de arquivos desorganizados.

## Características

- **Indexação Full-Text**: Indexa conteúdo completo de PDF, Excel, TXT, XML e outros formatos
- **Busca Avançada**: Sistema de busca rápido usando SQLite FTS5
- **Hierarquia Contextual**: Considera nome do arquivo, pasta pai e toda hierarquia de pastas
- **Histórico de Indexações**: Mantém snapshots históricos para comparação
- **100% Local**: Banco de dados SQLite, sem dependências externas
- **Reversível**: Todas as operações são não-destrutivas

## Instalação

### Requisitos

- Python 3.8 ou superior
- pip

### Passo a Passo

1. Clone o repositório:
```bash
git clone <url-do-repositorio>
cd indexador-de-pedidos
```

2. Crie um ambiente virtual (recomendado):
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Uso Rápido

### 1. Indexar uma Pasta

```bash
python cli.py indexar /caminho/para/sua/pasta
```

Exemplo:
```bash
python cli.py indexar C:\Documentos\Pedidos2024
```

Isso irá:
- Varrer recursivamente todos os arquivos
- Extrair texto de PDFs, planilhas, documentos
- Criar índice full-text de todo conteúdo
- Salvar hierarquia de pastas e metadados

### 2. Listar Indexações

```bash
python cli.py listar
```

Mostra todas as indexações criadas com:
- ID
- Pasta raiz
- Data de criação
- Total de arquivos
- Status

### 3. Buscar Conteúdo

```bash
python cli.py buscar "LONA PRETA"
```

Busca o termo em todo conteúdo indexado e mostra:
- Arquivos onde foi encontrado
- Caminho completo
- Trecho (snippet) com o termo destacado

Opções:
```bash
# Buscar apenas em uma indexação específica
python cli.py buscar "LONA PRETA" --indexacao 1

# Limitar número de resultados
python cli.py buscar "LONA PRETA" --limite 100
```

### 4. Estatísticas

```bash
python cli.py estatisticas
```

Mostra:
- Total de indexações
- Total de arquivos indexados
- Taxa de sucesso de extração
- Estatísticas do índice FTS

### 5. Deletar Indexação

```bash
python cli.py deletar 1
```

Remove uma indexação e todos os dados associados.

## Tipos de Arquivo Suportados

### Extração de Texto Completo

- **PDF**: `.pdf` (usando pdfplumber ou PyPDF2)
- **Excel**: `.xlsx`, `.xlsm`, `.xls` (todas as planilhas)
- **Texto**: `.txt`, `.log`, `.csv`, `.tsv`, `.md`
- **Estruturados**: `.json`, `.xml`, `.html`

### Catalogação (sem extração de texto)

- **Imagens**: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.webp`, `.svg`

## Estrutura do Banco de Dados

O sistema usa SQLite com o seguinte schema:

### Tabelas Principais

- **indexacoes**: Snapshots de indexação
- **arquivos**: Metadados de todos arquivos indexados
- **conteudo_fts**: Índice FTS5 para busca full-text
- **metadados**: Metadados estruturados extraídos
- **pesquisas**: Pesquisas salvas (futuro)
- **relatorios**: Relatórios gerados por IA (futuro)

## Exemplos de Uso Avançado

### Busca com Múltiplos Termos

```bash
# Busca com OR (qualquer termo)
python cli.py buscar "LONA OR TARPAULIN"

# Busca com AND (todos os termos)
python cli.py buscar "LONA AND PRETA"

# Busca de frase exata
python cli.py buscar '"LONA PRETA 8X10"'
```

### Reindexação

Para criar um novo snapshot da mesma pasta:

```bash
python cli.py indexar /caminho/para/pasta
```

Isso NÃO apaga a indexação anterior - cria uma nova para comparação.

## Uso Programático

### Python API

```python
from src.indexer.indexer import Indexador
from src.database.fts_search import FullTextSearch

# Criar indexador
indexador = Indexador(db_path='data/indexador.db')

# Indexar pasta
def progresso(atual, total, arquivo):
    print(f"{atual}/{total}: {arquivo}")

indexacao_id = indexador.criar_indexacao(
    '/caminho/para/pasta',
    callback_progresso=progresso
)

# Buscar
fts = FullTextSearch('data/indexador.db')
resultados = fts.buscar('LONA PRETA', limit=50)

for r in resultados:
    print(f"{r['nome']}: {r['snippet']}")
```

## Roadmap / Próximas Features

### Fase 2: Integração com IA

- [ ] Cliente para Anthropic Claude API
- [ ] Análise inteligente de cotações
- [ ] Geração de relatórios estruturados
- [ ] Extração automática de: datas, valores, produtos, fornecedores

### Fase 3: Interface Gráfica

- [ ] GUI Desktop (PyQt6)
- [ ] Visualização de hierarquia de pastas
- [ ] Preview de arquivos
- [ ] Edição visual de pesquisas
- [ ] Exportação de relatórios

### Fase 4: Refinamentos

- [ ] Suporte a mais formatos (DOCX, ODT)
- [ ] OCR para PDFs escaneados
- [ ] Detecção inteligente de duplicatas
- [ ] Sistema de tags e categorias
- [ ] Exportação para Excel/PDF

## Arquitetura

```
indexador-de-pedidos/
├── src/
│   ├── indexer/
│   │   ├── extractors/       # Extractors por tipo de arquivo
│   │   ├── file_scanner.py   # Varredura recursiva
│   │   └── indexer.py        # Coordenador principal
│   ├── database/
│   │   ├── models.py         # Schema SQLAlchemy
│   │   └── fts_search.py     # Sistema FTS5
│   ├── ai/                   # Integração IA (futuro)
│   ├── search/               # Engine de busca avançada (futuro)
│   └── ui/                   # Interface gráfica (futuro)
├── data/
│   └── indexador.db          # Banco SQLite
├── cli.py                    # Interface linha de comando
└── requirements.txt
```

## Troubleshooting

### Erro ao instalar pdfplumber

Se houver problemas com pdfplumber no Windows:
```bash
pip install --upgrade pip
pip install pdfplumber
```

### Erro de encoding ao ler arquivos

O sistema tenta múltiplas codificações automaticamente. Se ainda assim falhar, o arquivo será marcado como erro mas a indexação continuará.

### Banco de dados travado

Se aparecer erro de database locked:
```bash
# Feche todos os processos que estão usando o banco
# No Windows, use o Process Explorer
# No Linux: lsof data/indexador.db
```

### Performance lenta

Para grandes volumes (>10.000 arquivos):
- Use SSD ao invés de HD
- Aumente a RAM disponível
- Considere indexar por lotes menores

## Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## Licença

MIT License

## Contato

Para dúvidas ou sugestões, abra uma issue no repositório.
