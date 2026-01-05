# Especificação Técnica - Indexador de Pedidos v2.0

## 1. Resumo Executivo

Sistema de indexação e análise de documentos comerciais que:
- Indexa conteúdo de arquivos (PDF, Excel, Word, TXT, XML)
- Permite buscas com termos positivos e negativos
- Analisa resultados com IA para extrair dados estruturados de pedidos
- Gera relatórios visuais e exportáveis

**Princípio fundamental:** O indexador NUNCA move ou altera arquivos durante a indexação. Operações destrutivas (excluir, zipar) são features separadas, executadas apenas sob comando explícito do usuário após análise.

---

## 2. Arquitetura

### 2.1 Visão em Camadas

```
┌─────────────────────────────────────────────────────────┐
│                    CAMADA DE INTERFACE                  │
│                      (PyQt6 - GUI)                      │
├─────────────────────────────────────────────────────────┤
│                   CAMADA DE APLICAÇÃO                   │
│         (Orquestração de fluxos de negócio)             │
├─────────────────────────────────────────────────────────┤
│                   CAMADA DE DOMÍNIO                     │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────┐   │
│  │  Indexação  │ │    Busca    │ │  Análise IA     │   │
│  └─────────────┘ └─────────────┘ └─────────────────┘   │
│  ┌─────────────┐ ┌─────────────┐                       │
│  │  Relatório  │ │   Gestão    │                       │
│  │             │ │  Arquivos   │                       │
│  └─────────────┘ └─────────────┘                       │
├─────────────────────────────────────────────────────────┤
│                CAMADA DE INFRAESTRUTURA                 │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────┐   │
│  │   SQLite    │ │    FTS5     │ │ AI Providers    │   │
│  │  + ORM      │ │ Full-Text   │ │ Claude/GPT/     │   │
│  │             │ │             │ │ Gemini          │   │
│  └─────────────┘ └─────────────┘ └─────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### 2.2 Estrutura de Diretórios

```
indexador-de-pedidos/
├── src/
│   ├── indexer/                    # Módulo de indexação
│   │   ├── __init__.py
│   │   ├── indexer.py              # Orquestrador principal
│   │   ├── file_scanner.py         # Varredura de diretórios
│   │   ├── hash_cache.py           # Cache por hash SHA256
│   │   └── extractors/             # Extratores de conteúdo
│   │       ├── __init__.py
│   │       ├── base_extractor.py   # Interface base
│   │       ├── extractor_factory.py
│   │       ├── pdf_extractor.py
│   │       ├── xlsx_extractor.py
│   │       ├── docx_extractor.py
│   │       └── txt_extractor.py
│   │
│   ├── search/                     # Módulo de busca
│   │   ├── __init__.py
│   │   ├── query_parser.py         # Parser de critérios
│   │   ├── simple_search.py        # Busca simples
│   │   └── deep_search.py          # Busca profunda
│   │
│   ├── ai/                         # Módulo de IA (multi-provider)
│   │   ├── __init__.py
│   │   ├── analyzer.py             # Orquestrador de análise
│   │   ├── prompts.py              # Templates de prompts
│   │   └── providers/              # Provedores de IA
│   │       ├── __init__.py
│   │       ├── base_provider.py    # Interface abstrata
│   │       ├── anthropic_provider.py  # Claude
│   │       ├── openai_provider.py     # GPT
│   │       └── google_provider.py     # Gemini
│   │
│   ├── report/                     # Módulo de relatórios
│   │   ├── __init__.py
│   │   ├── generator.py            # Gerador de relatório
│   │   └── word_exporter.py        # Exportador .docx
│   │
│   ├── database/                   # Módulo de persistência
│   │   ├── __init__.py
│   │   ├── models.py               # Modelos SQLAlchemy
│   │   ├── fts_search.py           # Busca FTS5
│   │   └── repository.py           # Repositórios CRUD
│   │
│   └── ui/                         # Módulo de interface
│       ├── __init__.py
│       ├── main_window.py          # Janela principal
│       ├── widgets/                # Widgets reutilizáveis
│       │   ├── indexacao_panel.py
│       │   ├── pesquisa_panel.py
│       │   ├── busca_widget.py
│       │   └── ...
│       ├── tabs/                   # Abas de resultado
│       │   ├── relatorio_tab.py
│       │   └── arquivos_tab.py
│       └── dialogs/                # Diálogos
│           ├── sobre_dialog.py
│           ├── ajuda_dialog.py
│           ├── configuracoes_dialog.py  # Config IA
│           └── ...
│
├── data/
│   └── indexador.db                # Banco SQLite
├── docs/                           # Documentação
├── gui.py                          # Entry point
└── requirements.txt
```

---

## 3. Modelo de Dados

### 3.1 Diagrama ER

```
┌─────────────────┐       ┌─────────────────┐
│   INDEXACAO     │       │    ARQUIVO      │
├─────────────────┤       ├─────────────────┤
│ id (PK)         │───┐   │ id (PK)         │
│ pasta_raiz      │   │   │ indexacao_id(FK)│──┐
│ data_criacao    │   └──<│ caminho_completo│  │
│ data_ultima_sync│       │ nome_arquivo    │  │
│ total_arquivos  │       │ pasta_pai       │  │
│ status          │       │ hash_conteudo   │  │
└─────────────────┘       │ tamanho_bytes   │  │
                          │ data_modificacao│  │
┌─────────────────┐       │ tipo_arquivo    │  │
│   PESQUISA      │       │ conteudo_texto  │  │
├─────────────────┤       │ data_indexacao  │  │
│ id (PK)         │       └─────────────────┘  │
│ nome            │                            │
│ termos_positivos│       ┌─────────────────┐  │
│ termos_negativos│       │ HASH_CACHE      │  │
│ tipo_busca      │       ├─────────────────┤  │
│ indexacoes_json │       │ hash (PK)       │  │
│ data_criacao    │       │ conteudo_texto  │  │
│ ultima_execucao │       │ data_extracao   │  │
└─────────────────┘       └─────────────────┘  │
        │                                      │
        │         ┌─────────────────┐          │
        │         │   RELATORIO     │          │
        │         ├─────────────────┤          │
        └────────>│ id (PK)         │          │
                  │ pesquisa_id(FK) │          │
                  │ dados_json      │          │
                  │ data_geracao    │          │
                  │ modelo_ia       │          │
                  └─────────────────┘          │
                                               │
┌──────────────────────────────────────────────┘
│ FTS5 Virtual Table (arquivos_fts)
│ - conteudo_texto indexado para busca full-text
└───────────────────────────────────────────────
```

### 3.2 Definição das Tabelas

```python
class Indexacao(Base):
    __tablename__ = 'indexacoes'
    
    id = Column(Integer, primary_key=True)
    pasta_raiz = Column(String, nullable=False)
    data_criacao = Column(DateTime, default=datetime.now)
    data_ultima_sync = Column(DateTime, nullable=True)
    total_arquivos = Column(Integer, default=0)
    status = Column(String, default='ativa')  # ativa, sincronizando, erro
    
    arquivos = relationship('Arquivo', back_populates='indexacao', 
                           cascade='all, delete-orphan')


class Arquivo(Base):
    __tablename__ = 'arquivos'
    
    id = Column(Integer, primary_key=True)
    indexacao_id = Column(Integer, ForeignKey('indexacoes.id'), nullable=False)
    
    # Localização
    caminho_completo = Column(String, nullable=False)
    nome_arquivo = Column(String, nullable=False)
    pasta_pai = Column(String)
    
    # Identificação e cache
    hash_conteudo = Column(String, index=True)  # SHA256
    tamanho_bytes = Column(Integer)
    data_modificacao = Column(DateTime)
    
    # Conteúdo
    tipo_arquivo = Column(String)  # pdf, xlsx, docx, txt, xml
    conteudo_texto = Column(Text)  # Texto extraído para FTS5
    
    # Metadados de indexação
    data_indexacao = Column(DateTime, default=datetime.now)
    erro_extracao = Column(Text, nullable=True)
    
    indexacao = relationship('Indexacao', back_populates='arquivos')


class HashCache(Base):
    """Cache de conteúdo extraído por hash (evita reprocessamento)."""
    __tablename__ = 'hash_cache'
    
    hash = Column(String, primary_key=True)  # SHA256
    conteudo_texto = Column(Text)
    data_extracao = Column(DateTime, default=datetime.now)


class Pesquisa(Base):
    __tablename__ = 'pesquisas'
    
    id = Column(Integer, primary_key=True)
    nome = Column(String(255), nullable=False)
    
    # Critérios de busca
    termos_positivos = Column(JSON)  # Lista de strings
    termos_negativos = Column(JSON)  # Lista de strings
    tipo_busca = Column(String, default='simples')  # simples, profunda
    
    # Escopo
    indexacoes_json = Column(JSON)  # IDs das indexações incluídas
    
    # Auditoria
    data_criacao = Column(DateTime, default=datetime.now)
    ultima_execucao = Column(DateTime, nullable=True)
    vezes_executada = Column(Integer, default=0)
    
    relatorios = relationship('Relatorio', back_populates='pesquisa',
                             cascade='all, delete-orphan')


class Relatorio(Base):
    __tablename__ = 'relatorios'
    
    id = Column(Integer, primary_key=True)
    pesquisa_id = Column(Integer, ForeignKey('pesquisas.id'), nullable=False)
    
    # Dados extraídos pela IA
    dados_json = Column(JSON)
    
    # Metadados
    data_geracao = Column(DateTime, default=datetime.now)
    modelo_ia = Column(String)  # ex: claude-3-5-sonnet
    tokens_usados = Column(Integer)
    
    pesquisa = relationship('Pesquisa', back_populates='relatorios')
```

---

## 4. Módulo de Indexação

### 4.1 Fluxo de Indexação

```
┌─────────────────┐
│  Pasta Raiz     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────┐
│  FileScanner    │────>│ Lista de arquivos│
│  (varredura)    │     │ com metadados    │
└─────────────────┘     └────────┬─────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Calcular Hash   │     │ Calcular Hash   │     │ Calcular Hash   │
│ SHA256          │     │ SHA256          │     │ SHA256          │
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Hash existe     │     │ Hash existe     │     │ Hash NÃO existe │
│ no cache?       │     │ no cache?       │     │ no cache        │
│     SIM         │     │     SIM         │     │                 │
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Reutiliza       │     │ Reutiliza       │     │ ExtractorFactory│
│ conteúdo cache  │     │ conteúdo cache  │     │ processa arquivo│
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │                       │                       │
         │                       │                       ▼
         │                       │              ┌─────────────────┐
         │                       │              │ Salva no cache  │
         │                       │              │ (hash→conteúdo) │
         │                       │              └────────┬────────┘
         │                       │                       │
         └───────────────────────┴───────────────────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │ Salva Arquivo   │
                        │ no banco        │
                        └─────────────────┘
```

### 4.2 Resincronização Incremental

```python
def resync_indexacao(indexacao_id: int):
    """
    Resincroniza uma indexação existente.
    
    Lógica:
    1. Listar arquivos atuais no filesystem
    2. Listar arquivos na base de dados
    3. Comparar:
       - Arquivo existe + hash igual → MANTER (skip)
       - Arquivo existe + hash diferente → ATUALIZAR
       - Arquivo novo (não está na base) → ADICIONAR
       - Arquivo sumiu (está na base, não no filesystem) → REMOVER
    """
    pass
```

**Tabela de decisão:**

| Filesystem | Base de Dados | Hash | Ação |
|------------|---------------|------|------|
| Existe | Existe | Igual | Nada |
| Existe | Existe | Diferente | Reprocessar |
| Existe | Não existe | - | Adicionar |
| Não existe | Existe | - | Remover |

### 4.3 Extractors

```python
class BaseExtractor(ABC):
    """Interface base para todos os extratores."""
    
    @abstractmethod
    def pode_processar(self, caminho: str) -> bool:
        """Retorna True se este extrator suporta o arquivo."""
        pass
    
    @abstractmethod
    def extrair(self, caminho: str) -> ExtractionResult:
        """Extrai texto do arquivo."""
        pass


@dataclass
class ExtractionResult:
    sucesso: bool
    conteudo: str
    erro: Optional[str] = None


class ExtractorFactory:
    """Factory que roteia para o extrator correto."""
    
    def __init__(self):
        self.extractors = [
            PdfExtractor(),
            XlsxExtractor(),
            DocxExtractor(),
            TxtExtractor(),
            XmlExtractor(),
        ]
    
    def extrair(self, caminho: str) -> ExtractionResult:
        for extractor in self.extractors:
            if extractor.pode_processar(caminho):
                return extractor.extrair(caminho)
        
        return ExtractionResult(
            sucesso=False,
            conteudo='',
            erro='Tipo de arquivo não suportado'
        )
```

---

## 5. Módulo de Busca

### 5.1 Critérios de Busca

```python
@dataclass
class CriteriosBusca:
    termos_positivos: List[str]  # DEVE conter todos
    termos_negativos: List[str]  # NÃO DEVE conter nenhum
    indexacoes_ids: List[int]    # Escopo da busca
    tipo: str                    # 'simples' ou 'profunda'
```

### 5.2 Busca Simples

Retorna apenas arquivos cujo conteúdo satisfaz os critérios.

```sql
-- Query FTS5 gerada
SELECT a.* 
FROM arquivos a
JOIN arquivos_fts fts ON a.id = fts.rowid
WHERE arquivos_fts MATCH 'termo1 AND termo2 AND termo3'
  AND a.indexacao_id IN (1, 2, 3)
  AND a.id NOT IN (
    SELECT rowid FROM arquivos_fts 
    WHERE arquivos_fts MATCH 'termo_negativo1 OR termo_negativo2'
  )
```

### 5.3 Busca Profunda

1. Executa busca simples
2. Coleta todas as pastas dos resultados
3. Expande para incluir todos os arquivos nessas pastas e subpastas

```python
def busca_profunda(criterios: CriteriosBusca) -> ResultadoBusca:
    # 1. Busca simples
    resultados_simples = busca_simples(criterios)
    
    # 2. Coletar pastas únicas
    pastas = set()
    for arquivo in resultados_simples.arquivos:
        pastas.add(arquivo.pasta_pai)
    
    # 3. Expandir: buscar todos arquivos nessas pastas e subpastas
    arquivos_expandidos = []
    for pasta in pastas:
        arquivos_na_pasta = db.query(Arquivo).filter(
            Arquivo.caminho_completo.like(f'{pasta}%')
        ).all()
        arquivos_expandidos.extend(arquivos_na_pasta)
    
    # 4. Unir resultados (sem duplicatas)
    todos_arquivos = list(set(resultados_simples.arquivos + arquivos_expandidos))
    
    return ResultadoBusca(
        arquivos=todos_arquivos,
        arquivos_match_direto=resultados_simples.arquivos,  # Marcados
        criterios=criterios
    )
```

### 5.4 Estrutura do Resultado

```python
@dataclass
class ArquivoResultado:
    id: int
    nome: str
    caminho_completo: str
    pasta_pai: str
    conteudo_texto: str
    match_direto: bool  # True se veio da busca simples

@dataclass
class ResultadoBusca:
    arquivos: List[ArquivoResultado]
    total: int
    tempo_busca_ms: float
    criterios: CriteriosBusca
```

---

## 6. Módulo de IA

### 6.1 Fluxo de Análise

```
┌─────────────────┐
│ ResultadoBusca  │
│ (conjunto de    │
│  arquivos)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Preparar dados  │
│ - nome arquivo  │
│ - conteúdo      │
│ - pasta         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Montar Prompt   │
│ com contexto e  │
│ instruções      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  API Claude     │
│  (Anthropic)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Parse resposta  │
│ JSON estruturado│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ DadosPedidos    │
│ estruturados    │
└─────────────────┘
```

### 6.2 Prompt Template

```python
PROMPT_ANALISE = """
Você é um assistente especializado em análise de documentos comerciais.

## Contexto
O usuário está buscando informações sobre pedidos comerciais. 
Termos buscados: {termos_positivos}
Termos excluídos: {termos_negativos}

## Arquivos para análise
{lista_arquivos}

## Tarefa
Analise todos os arquivos e extraia informações estruturadas dos pedidos encontrados.

Para cada pedido identificado, extraia:
- Número do pedido (se disponível)
- Data do pedido
- Cliente
- Fornecedor  
- Lista de itens com:
  - Descrição do produto
  - Código do produto
  - Quantidade
  - Valor unitário
  - Valor total
  - Se este item corresponde aos termos buscados (match_busca: true/false)
- Valor total do pedido
- Observações relevantes

## Formato de resposta
Responda APENAS com JSON válido no seguinte formato:
{schema_json}
"""
```

### 6.3 Schema de Resposta

```python
@dataclass
class ItemPedido:
    descricao: str
    codigo: Optional[str]
    quantidade: Optional[float]
    unidade: Optional[str]
    valor_unitario: Optional[float]
    valor_total: Optional[float]
    match_busca: bool  # True se corresponde aos termos buscados
    imagem_path: Optional[str]  # Caminho da imagem, se encontrada

@dataclass  
class Pedido:
    numero: Optional[str]
    data: Optional[str]
    cliente: Optional[str]
    fornecedor: Optional[str]
    itens: List[ItemPedido]
    valor_total: Optional[float]
    arquivos_origem: List[str]  # Caminhos dos arquivos de onde veio
    observacoes: Optional[str]

@dataclass
class ResultadoAnaliseIA:
    pedidos: List[Pedido]
    modelo_usado: str
    tokens_usados: int
    tempo_processamento_ms: float
```

---

## 7. Módulo de Relatório

### 7.1 Estrutura Visual

```
┌─────────────────────────────────────────────────────────────────────┐
│                     RELATÓRIO DE PEDIDOS                            │
├─────────────────────────────────────────────────────────────────────┤
│ Critérios de busca:                                                 │
│   Termos incluídos: LONA, TARPAULIN, 8X10                          │
│   Termos excluídos: ORÇAMENTO                                       │
│   Tipo de busca: Profunda                                           │
│   Data de geração: 05/01/2026 14:30                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│ ═══════════════════════════════════════════════════════════════════ │
│ PEDIDO: 20RUR001                                                    │
│ Data: 10/02/2020 | Cliente: RURAL MAKRO | Fornecedor: SUPPLIER X    │
│ ═══════════════════════════════════════════════════════════════════ │
│                                                                     │
│ ★ ITENS LOCALIZADOS (correspondem à busca)                         │
│ ┌───────┬─────────────────────┬───────┬──────────┬─────────────┐   │
│ │ Foto  │ Descrição           │ Qtd   │ Unitário │ Total       │   │
│ ├───────┼─────────────────────┼───────┼──────────┼─────────────┤   │
│ │ [img] │ LONA PRETA 8X10     │ 100   │ $15.00   │ $1,500.00   │   │
│ │ [img] │ TARPAULIN AZUL 6X8  │ 50    │ $12.00   │ $600.00     │   │
│ └───────┴─────────────────────┴───────┴──────────┴─────────────┘   │
│                                                                     │
│ OUTROS ITENS DO PEDIDO                                              │
│ ┌───────┬─────────────────────┬───────┬──────────┬─────────────┐   │
│ │ Foto  │ Descrição           │ Qtd   │ Unitário │ Total       │   │
│ ├───────┼─────────────────────┼───────┼──────────┼─────────────┤   │
│ │ [img] │ CORDA SISAL 10MM    │ 200m  │ $0.50    │ $100.00     │   │
│ │       │ FRETE               │ 1     │ $150.00  │ $150.00     │   │
│ └───────┴─────────────────────┴───────┴──────────┴─────────────┘   │
│                                                                     │
│ TOTAL DO PEDIDO: $2,350.00                                          │
│ Arquivos: proforma.pdf, packing_list.xlsx                           │
│                                                                     │
│ ═══════════════════════════════════════════════════════════════════ │
│ PEDIDO: 19RUR045                                                    │
│ Data: 15/11/2019 | Cliente: AGROSHOPPING | Fornecedor: SUPPLIER Y   │
│ ═══════════════════════════════════════════════════════════════════ │
│ ...                                                                 │
└─────────────────────────────────────────────────────────────────────┘
```

### 7.2 Exportação Word

```python
class WordExporter:
    """Exporta relatório para documento Word (.docx)."""
    
    def exportar(self, resultado_ia: ResultadoAnaliseIA, 
                 criterios: CriteriosBusca,
                 caminho_saida: str) -> bool:
        """
        Gera documento Word formatado.
        
        Estrutura:
        1. Cabeçalho com título e metadados
        2. Seção de critérios de busca
        3. Para cada pedido (ordem data desc):
           - Header com número, data, cliente, fornecedor
           - Tabela de itens localizados (com destaque)
           - Tabela de outros itens
           - Total do pedido
        4. Rodapé com estatísticas
        """
        pass
```

---

## 8. Interface do Usuário

### 8.1 Layout Principal

```
┌─────────────────────────────────────────────────────────────────────────┐
│  Arquivo   Editar   Ver   Ajuda                                         │
├────────────────┬────────────────────────────────────────────────────────┤
│                │                                                        │
│  INDEXAÇÕES    │  ┌──────────────────────────────────────────────────┐  │
│                │  │ CRITÉRIOS DE BUSCA                               │  │
│  ☑ C:\Pedidos  │  │                                                  │  │
│  ☐ D:\Backup   │  │ Termos que DEVEM estar presentes:                │  │
│  ☑ E:\Arquivo  │  │ ┌──────────────────────────────────────────────┐ │  │
│                │  │ │ LONA, TARPAULIN, 8X10                        │ │  │
│  [+ Nova]      │  │ └──────────────────────────────────────────────┘ │  │
│  [↻ Reindexar] │  │                                                  │  │
│  [✕ Excluir]   │  │ Termos que NÃO DEVEM estar presentes:            │  │
│                │  │ ┌──────────────────────────────────────────────┐ │  │
│ ───────────────│  │ │ ORÇAMENTO, CANCELADO                         │ │  │
│                │  │ └──────────────────────────────────────────────┘ │  │
│  PESQUISAS     │  │                                                  │  │
│  SALVAS        │  │ Tipo de busca:                                   │  │
│                │  │ ○ Simples (apenas arquivos com os termos)        │  │
│  › Lonas 2020  │  │ ● Profunda (inclui arquivos relacionados)        │  │
│  › Cliente X   │  │                                                  │  │
│  › Bombas      │  │ [🔍 Buscar]  [💾 Salvar Pesquisa]                │  │
│                │  └──────────────────────────────────────────────────┘  │
│  [▶ Executar]  │                                                        │
│  [✕ Excluir]   │  ┌──────────────────┬───────────────────────────────┐  │
│                │  │ 📋 Relatório     │ 📁 Arquivos                   │  │
│                │  ├──────────────────┴───────────────────────────────┤  │
│                │  │                                                  │  │
│                │  │  [Conteúdo da aba selecionada]                   │  │
│                │  │                                                  │  │
│                │  │                                                  │  │
│                │  │                                                  │  │
│                │  │                                                  │  │
│                │  └──────────────────────────────────────────────────┘  │
│                │                                                        │
│                │  [📄 Exportar Word]  [📦 Zipar]  [🗑️ Excluir]          │
├────────────────┴────────────────────────────────────────────────────────┤
│  3 indexações | 2.451 arquivos | Última busca: 1.2s | 47 resultados     │
└─────────────────────────────────────────────────────────────────────────┘
```

### 8.2 Aba "Relatório"

Exibe o relatório formatado conforme seção 7.1, com scroll vertical.

### 8.3 Aba "Arquivos"

```
┌─────────────────────────────────────────────────────────────────────┐
│ 📁 Estrutura de Arquivos Localizados                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│ ☑ 📁 C:\Pedidos\2020\20RUR001\                         [Abrir]     │
│   ☑ 📄 proforma.pdf                                    [Abrir]     │
│   ☑ 📄 packing_list.xlsx                               [Abrir]     │
│   ☐ 📁 fotos\                                          [Abrir]     │
│     ☐ 🖼️ lona_preta.jpg                               [Abrir]     │
│     ☐ 🖼️ tarpaulin.jpg                                [Abrir]     │
│                                                                     │
│ ☐ 📁 C:\Pedidos\2019\19RUR045\                         [Abrir]     │
│   ☐ 📄 invoice.pdf                                     [Abrir]     │
│   ☐ 📄 cotacao.xlsx                                    [Abrir]     │
│                                                                     │
│ ─────────────────────────────────────────────────────────────────── │
│                                                                     │
│ Selecionados: 4 itens                                               │
│                                                                     │
│ [☑ Selecionar Todos]  [☐ Desmarcar Todos]                          │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

**Comportamentos:**
- Clique no nome → Abre no aplicativo padrão
- Clique em [Abrir] → Abre pasta no Explorer
- Checkbox → Seleciona para ações em lote
- Botão [Zipar] → Cria ZIP dos selecionados
- Botão [Excluir] → Remove do filesystem (com confirmação)

### 8.4 Menus

```
Arquivo
├── Nova Indexação...        Ctrl+N
├── ─────────────────────
├── Exportar Relatório...    Ctrl+E
├── ─────────────────────
└── Sair                     Ctrl+Q

Editar
├── Nova Pesquisa...         Ctrl+P
├── Salvar Pesquisa          Ctrl+S
├── ─────────────────────
└── Configurações...         Ctrl+,
    └── Inteligência Artificial (Provedor, Modelo, API Key)

Ver
├── Atualizar                F5
├── ─────────────────────
├── Painel de Indexações     Ctrl+1
└── Painel de Pesquisas      Ctrl+2

Ajuda
├── Como Funciona...         F1
├── ─────────────────────
└── Sobre
```

### 8.5 Dialog "Sobre"

```
┌─────────────────────────────────────────────┐
│                                             │
│         INDEXADOR DE PEDIDOS                │
│              Versão 2.0                     │
│                                             │
│   Sistema de indexação inteligente e        │
│   análise de pedidos comerciais com IA      │
│                                             │
│   ─────────────────────────────────────     │
│                                             │
│   Desenvolvido por:                         │
│   Eduardo Pinheiro                          │
│                                             │
│   🔗 https://meubio.site/eduardopinheiro    │
│      [link clicável]                        │
│                                             │
│                  [OK]                       │
│                                             │
└─────────────────────────────────────────────┘
```

### 8.6 Dialog "Como Funciona"

Abre uma janela com a documentação completa do sistema (este documento ou versão resumida).

---

## 9. Requisitos Técnicos

### 9.1 Dependências

```
# Core
sqlalchemy>=2.0.0
python-dotenv>=1.0.0

# Extractors
PyPDF2>=3.0.0
pdfplumber>=0.10.0
openpyxl>=3.1.0
pandas>=2.0.0
python-docx>=1.0.0
lxml>=4.9.0

# AI Providers
anthropic>=0.25.0
openai>=1.0.0
google-generativeai>=0.5.0

# Security
cryptography>=41.0.0

# GUI
PyQt6>=6.4.0

# Utilities
tqdm>=4.66.0
```

### 9.2 Requisitos de Sistema

- Python 3.10+
- Windows 10/11 (principal), Linux/Mac (compatível)
- 4GB RAM mínimo
- Conexão internet para análise com IA

---

## 10. Cronograma de Implementação

### Fase 1: Core (Semana 1-2)
- [ ] Refatorar modelo de dados
- [ ] Implementar hash cache
- [ ] Implementar resync incremental
- [ ] Atualizar extractors

### Fase 2: Busca (Semana 3)
- [ ] Implementar busca simples com termos +/-
- [ ] Implementar busca profunda (expansão)
- [ ] Testes de busca

### Fase 3: IA (Semana 4)
- [ ] Integração com API Anthropic
- [ ] Prompts e schemas
- [ ] Parser de resposta

### Fase 4: Relatório (Semana 5)
- [ ] Gerador de relatório visual
- [ ] Exportador Word
- [ ] Tratamento de imagens

### Fase 5: Interface (Semana 6-7)
- [ ] Refatorar MainWindow
- [ ] Implementar abas (Relatório/Arquivos)
- [ ] Gestão de arquivos (zipar/excluir)
- [ ] Menus e dialogs

### Fase 6: Polimento (Semana 8)
- [ ] Testes end-to-end
- [ ] Documentação final
- [ ] Build executável

---

## 11. Contato

**Desenvolvido por:** Eduardo Pinheiro  
**Site:** https://meubio.site/eduardopinheiro

---

Versão 2.0 - Janeiro 2025
