# Visão Geral da Arquitetura

## Arquitetura em Camadas

O sistema é organizado em 4 camadas independentes:

```
┌───────────────────────────────────────────────────────┐
│  Camada 4: Interface (CLI, GUI futuro, API REST)     │
│  - Apresentação de dados                              │
│  - Comandos do usuário                                │
│  - Formatação de saída                                │
├───────────────────────────────────────────────────────┤
│  Camada 3: Análise e Inteligência (Futuro)           │
│  - Claude API integration                             │
│  - Geração de relatórios                              │
│  - Extração de metadados estruturados                 │
│  - Agrupamento de evidências                          │
├───────────────────────────────────────────────────────┤
│  Camada 2: Busca e Consulta                          │
│  - Full-Text Search (FTS5)                            │
│  - Query builders                                     │
│  - Filtros e ordenação                                │
│  - Ranking de relevância                              │
├───────────────────────────────────────────────────────┤
│  Camada 1: Indexação e Armazenamento                 │
│  - File scanner                                       │
│  - Content extractors                                 │
│  - Database models (SQLAlchemy)                       │
│  - SQLite storage                                     │
└───────────────────────────────────────────────────────┘
```

## Estrutura de Diretórios

```
indexador-de-pedidos/
│
├── src/                          # Código-fonte principal
│   ├── __init__.py
│   │
│   ├── indexer/                  # Camada 1: Indexação
│   │   ├── __init__.py
│   │   ├── file_scanner.py       # Varredura de arquivos
│   │   ├── indexer.py            # Coordenador principal
│   │   └── extractors/           # Extractors modulares
│   │       ├── __init__.py
│   │       ├── base_extractor.py         # Classe abstrata
│   │       ├── pdf_extractor.py          # Extrator de PDF
│   │       ├── xlsx_extractor.py         # Extrator de Excel
│   │       ├── txt_extractor.py          # Extrator de texto
│   │       └── extractor_factory.py      # Factory pattern
│   │
│   ├── database/                 # Camada 1: Persistência
│   │   ├── __init__.py
│   │   ├── models.py             # Models SQLAlchemy
│   │   └── fts_search.py         # Full-Text Search
│   │
│   ├── search/                   # Camada 2: Busca (futuro)
│   │   └── __init__.py
│   │
│   ├── ai/                       # Camada 3: IA (futuro)
│   │   └── __init__.py
│   │
│   └── ui/                       # Camada 4: Interface (futuro)
│       └── __init__.py
│
├── data/                         # Banco de dados
│   └── indexador.db              # SQLite database
│
├── config/                       # Configurações
│   └── config.example.yaml
│
├── docs/                         # Documentação
│   ├── conceitos/
│   ├── arquitetura/
│   ├── guias/
│   ├── api/
│   └── exemplos/
│
├── tests/                        # Testes unitários
│
├── cli.py                        # Interface CLI
├── exemplo_uso.py                # Exemplos
├── requirements.txt              # Dependências
└── README.md
```

## Fluxo de Dados

### 1. Indexação

```
Pasta no Filesystem
      ↓
FileScanner.varrer()
      ↓
Lista de metadados de arquivos
      ↓
ExtractorFactory.extrair(arquivo)
      ↓
Conteúdo de texto extraído
      ↓
SQLAlchemy Models (Arquivo)
      ↓
SQLite Database
      ↓
FTS5 Index (para busca)
```

### 2. Busca

```
Query do usuário
      ↓
FullTextSearch.buscar(termo)
      ↓
FTS5 Query em SQLite
      ↓
Lista de arquivo_id + snippets
      ↓
Join com tabela 'arquivos'
      ↓
Resultados enriquecidos com metadados
      ↓
Retorno ao usuário
```

### 3. Análise (Futuro)

```
Resultados de busca
      ↓
ContextBuilder.preparar(resultados)
      ↓
Prompt estruturado
      ↓
Claude API call
      ↓
Resposta JSON estruturada
      ↓
ReportGenerator.parsear()
      ↓
Relatório salvo no banco
      ↓
Exibição ao usuário
```

## Componentes Principais

### 1. File Scanner

**Responsabilidade:** Varrer recursivamente uma pasta e coletar metadados.

**Localização:** `src/indexer/file_scanner.py`

**Principais Métodos:**
```python
class FileScanner:
    def varrer(self, callback=None) -> List[Dict]
    def contar_arquivos(self) -> int
    def obter_estatisticas_previas(self) -> Dict
```

**Informações Coletadas:**
- Caminho completo do arquivo
- Hierarquia de pastas (lista)
- Nome do arquivo
- Tamanho em bytes
- Data de modificação
- Hash SHA256 (para arquivos < 10MB)
- Tipo de arquivo (extensão)

### 2. Extractors System

**Responsabilidade:** Extrair conteúdo de texto de diferentes tipos de arquivo.

**Localização:** `src/indexer/extractors/`

**Padrão de Design:** Factory + Strategy

**Classes:**

```python
# Classe abstrata base
class BaseExtractor(ABC):
    @abstractmethod
    def pode_processar(self, file_path: str) -> bool

    @abstractmethod
    def extrair(self, file_path: str) -> Dict

# Implementações concretas
class PdfExtractor(BaseExtractor):
    # Usa pdfplumber ou PyPDF2

class XlsxExtractor(BaseExtractor):
    # Usa openpyxl ou pandas

class TxtExtractor(BaseExtractor):
    # Lê texto direto com múltiplas encodings

# Coordenador
class ExtractorFactory:
    def extrair(self, file_path: str) -> Dict
```

**Adicionar Novo Extractor:**

```python
# 1. Criar classe
class DocxExtractor(BaseExtractor):
    def pode_processar(self, file_path):
        return file_path.endswith('.docx')

    def extrair(self, file_path):
        # Implementação
        pass

# 2. Registrar no factory (em __init__)
self.extractors.append(DocxExtractor())
```

### 3. Database Models

**Responsabilidade:** Definir schema do banco e ORM.

**Localização:** `src/database/models.py`

**ORM:** SQLAlchemy

**Principais Models:**

```python
class Indexacao(Base):
    # Snapshot de uma indexação
    id, pasta_raiz, data_criacao, total_arquivos, status

class Arquivo(Base):
    # Metadados de um arquivo
    id, indexacao_id, caminho_completo, nome_arquivo,
    hierarquia_pastas, conteudo_texto, hash_conteudo, ...

class Metadado(Base):
    # Metadados estruturados extraídos
    id, arquivo_id, tipo_metadado, valor, confianca

class Pesquisa(Base):
    # Pesquisa salva pelo usuário
    id, nome, descricao, criterios (JSON)

class Relatorio(Base):
    # Relatório gerado por IA
    id, pesquisa_id, conteudo_json, conteudo_html, ...
```

### 4. Full-Text Search

**Responsabilidade:** Busca rápida no conteúdo indexado.

**Localização:** `src/database/fts_search.py`

**Tecnologia:** SQLite FTS5

**Principais Métodos:**

```python
class FullTextSearch:
    def indexar_arquivo(...)       # Adiciona ao índice FTS
    def buscar(query, ...)          # Busca simples
    def buscar_multiplos_termos(...) # Busca com múltiplos termos
    def buscar_em_campo(...)        # Busca em campo específico
    def limpar_indexacao(...)       # Remove índice
```

**Características FTS5:**
- Busca extremamente rápida (índice invertido)
- Suporta operadores (AND, OR, NOT)
- Gera snippets com highlights
- Ranking de relevância automático
- Remoção de acentos configurável

### 5. Indexador Principal

**Responsabilidade:** Orquestrar todo o processo de indexação.

**Localização:** `src/indexer/indexer.py`

**Principais Métodos:**

```python
class Indexador:
    def criar_indexacao(pasta_raiz, callback) -> int
    def listar_indexacoes() -> List[Dict]
    def obter_indexacao(id) -> Dict
    def deletar_indexacao(id)
    def obter_estatisticas() -> Dict
```

**Fluxo Interno:**

```python
def criar_indexacao(pasta_raiz):
    # 1. Criar registro no banco
    indexacao = Indexacao(pasta_raiz=pasta_raiz)

    # 2. Varrer arquivos
    scanner = FileScanner(pasta_raiz)
    arquivos_info = scanner.varrer()

    # 3. Para cada arquivo:
    for info in arquivos_info:
        # 3.1. Extrair conteúdo
        conteudo = extractor_factory.extrair(info.caminho)

        # 3.2. Salvar no banco
        arquivo = Arquivo(...)
        session.add(arquivo)

        # 3.3. Indexar no FTS
        fts.indexar_arquivo(arquivo.id, conteudo)

    # 4. Finalizar
    indexacao.status = 'concluida'
    return indexacao.id
```

## Padrões de Design Utilizados

### 1. Factory Pattern

**Onde:** `ExtractorFactory`

**Por quê:** Selecionar extractor apropriado baseado no tipo de arquivo sem acoplamento rígido.

```python
factory = ExtractorFactory()
resultado = factory.extrair("documento.pdf")  # Usa PdfExtractor
resultado = factory.extrair("planilha.xlsx")  # Usa XlsxExtractor
```

### 2. Strategy Pattern

**Onde:** `BaseExtractor` e subclasses

**Por quê:** Diferentes estratégias de extração por tipo de arquivo.

### 3. Repository Pattern (implícito)

**Onde:** Classes Model do SQLAlchemy

**Por quê:** Abstração do acesso a dados.

### 4. Callback Pattern

**Onde:** `FileScanner.varrer(callback)`

**Por quê:** Permitir progresso em tempo real sem bloquear.

```python
def meu_callback(atual, total, arquivo):
    print(f"{atual}/{total}: {arquivo}")

scanner.varrer(callback=meu_callback)
```

## Tecnologias e Bibliotecas

### Core

| Biblioteca | Versão | Propósito |
|------------|--------|-----------|
| Python | 3.8+ | Linguagem principal |
| SQLAlchemy | 2.0+ | ORM e Database toolkit |
| SQLite | 3.x | Banco de dados embutido |

### Extractors

| Biblioteca | Propósito | Fallback |
|------------|-----------|----------|
| pdfplumber | Extração de PDF (melhor qualidade) | PyPDF2 |
| PyPDF2 | Extração de PDF (fallback) | - |
| openpyxl | Excel (.xlsx) | pandas |
| pandas | Excel e CSV | - |
| lxml | XML parsing | - |

### CLI e Interface

| Biblioteca | Propósito |
|------------|-----------|
| click | Framework CLI |
| rich | Output formatado e colorido |
| tqdm | Barra de progresso |

### IA (Futuro)

| Biblioteca | Propósito |
|------------|-----------|
| anthropic | Cliente oficial Claude API |

## Decisões Arquiteturais

### Por Que SQLite?

**Vantagens:**
- ✅ Zero configuração (embutido)
- ✅ Arquivo único portátil
- ✅ FTS5 nativo (full-text search)
- ✅ Performance excelente para uso local
- ✅ ACID compliant
- ✅ Sem servidor separado

**Desvantagens:**
- ❌ Não ideal para múltiplos usuários simultâneos
- ❌ Limite prático ~1TB (não é problema para este uso)

### Por Que SQLAlchemy?

**Vantagens:**
- ✅ Abstração de banco (fácil migrar se necessário)
- ✅ ORM maduro e confiável
- ✅ Type hints e autocompletion
- ✅ Migrations com Alembic (futuro)

### Por Que FTS5 ao Invés de Elasticsearch?

**Vantagens FTS5:**
- ✅ Embutido no SQLite (zero dependências extras)
- ✅ Mais que suficiente para uso local
- ✅ Sem complexidade de servidor separado
- ✅ Performance adequada até ~100k documentos

**Quando migrar para Elasticsearch:**
- Múltiplos usuários simultâneos
- Volumes muito grandes (>500k documentos)
- Necessidade de busca distribuída

## Performance e Escalabilidade

### Benchmarks Esperados

| Operação | Quantidade | Tempo Esperado |
|----------|------------|----------------|
| Indexar arquivos | 1.000 | ~2-5 min |
| Indexar arquivos | 10.000 | ~20-50 min |
| Buscar termo | Qualquer | < 100ms |
| Listar indexações | Qualquer | < 50ms |

### Gargalos Conhecidos

1. **Extração de PDF:** Pode ser lento em PDFs grandes ou escaneados
2. **Hash de arquivos grandes:** Desabilitado para arquivos > 10MB
3. **Context window da API:** Limitado a ~200k tokens (fase IA)

### Otimizações Implementadas

- Hash apenas de arquivos < 10MB
- FTS5 com índices otimizados
- Extração com fallbacks (pdfplumber → PyPDF2)
- Múltiplas encodings tentadas para texto
- Commit em batch no banco

## Segurança

### Considerações

- ✅ Apenas leitura dos arquivos originais
- ✅ Nenhuma modificação destrutiva
- ✅ Banco local (não exposto)
- ✅ Sem upload de dados sensíveis (exceto fase IA opcional)

### Recomendações

- Fazer backup regular do `data/indexador.db`
- Não versionar o banco no Git (incluído em `.gitignore`)
- Proteger API keys (nunca commitar)
- Revisar dados antes de enviar para API externa (fase IA)

## Próximos Passos

- [Camadas do Sistema](02-camadas.md)
- [Banco de Dados e Schema](03-banco-de-dados.md)
- [Sistema de Extractors](04-extractors.md)
- [Full-Text Search (FTS5)](05-fts5.md)
