# Especificação Técnica - MVP

## 1. Resumo das Decisões

| Aspecto | Decisão | Justificativa |
|---------|---------|---------------|
| Framework GUI | PyQt6 | Maduro, bem documentado, profissional |
| Sintaxe de busca | Texto livre + Query builder | Flexibilidade para usuários novatos e avançados |
| Persistência de pesquisas | Apenas critérios | Simplicidade, sempre atualizado |
| Seleção de pastas | Escolha explícita por indexação | Controle total do usuário |

---

## 2. Arquitetura de Módulos

```
src/
├── database/
│   ├── models.py          # Modelos SQLAlchemy (expandir Pesquisa)
│   ├── fts_search.py      # Busca FTS5 (existente)
│   └── pesquisa_repository.py  # NOVO: CRUD de pesquisas
├── indexer/
│   ├── indexer.py         # Orquestrador (existente)
│   ├── file_scanner.py    # Scanner (existente)
│   └── extractors/        # Extratores (existente)
├── search/
│   ├── query_parser.py    # NOVO: Parser de texto livre → FTS5
│   └── query_builder.py   # NOVO: Estrutura de critérios compostos
└── ui/
    ├── main_window.py     # NOVO: Janela principal
    ├── widgets/
    │   ├── indexacao_panel.py    # NOVO: Painel esquerdo (indexações)
    │   ├── pesquisa_panel.py     # NOVO: Painel de pesquisas salvas
    │   ├── busca_widget.py       # NOVO: Campo de busca + botões
    │   ├── query_builder_dialog.py # NOVO: Dialog do query builder
    │   ├── resultados_list.py    # NOVO: Lista de resultados
    │   └── resultado_item.py     # NOVO: Item individual de resultado
    ├── dialogs/
    │   ├── nova_indexacao_dialog.py  # NOVO: Seletor de pasta
    │   ├── salvar_pesquisa_dialog.py # NOVO: Salvar pesquisa
    │   └── detalhes_arquivo_dialog.py # NOVO: Preview expandido
    └── resources/
        ├── styles.qss     # NOVO: Estilos Qt
        └── icons/         # NOVO: Ícones da aplicação
```

---

## 3. Modelo de Dados Expandido

### 3.1 Tabela `pesquisas` (Atualizada)

```python
class Pesquisa(Base):
    """Pesquisa salva pelo usuário."""
    __tablename__ = 'pesquisas'

    id = Column(Integer, primary_key=True)
    nome = Column(String(255), nullable=False)
    descricao = Column(Text)

    # Critérios estruturados
    criterios_json = Column(JSON, nullable=False)
    # Formato: ver seção 3.2

    # Texto livre original (para exibição)
    query_texto = Column(Text)

    # Escopo
    indexacao_id = Column(Integer, ForeignKey('indexacoes.id'), nullable=True)
    # NULL = busca em todas as indexações

    # Auditoria
    data_criacao = Column(DateTime, default=datetime.now)
    data_atualizacao = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    vezes_executada = Column(Integer, default=0)
    ultima_execucao = Column(DateTime, nullable=True)
```

### 3.2 Estrutura de `criterios_json`

```json
{
  "version": 1,
  "operator": "AND",
  "terms": [
    {
      "type": "text",
      "value": "LONA",
      "field": "conteudo",
      "modifier": "contains"
    },
    {
      "type": "group",
      "operator": "OR",
      "terms": [
        {
          "type": "text",
          "value": "RURAL",
          "field": "conteudo",
          "modifier": "contains"
        },
        {
          "type": "text",
          "value": "MAKRO",
          "field": "conteudo",
          "modifier": "contains"
        }
      ]
    },
    {
      "type": "text",
      "value": "ORÇAMENTO",
      "field": "conteudo",
      "modifier": "not_contains"
    }
  ],
  "filters": {
    "tipos_arquivo": ["pdf", "xlsx"],
    "indexacao_ids": [1, 2]
  }
}
```

### 3.3 Campos de `term`

| Campo | Valores Possíveis | Descrição |
|-------|-------------------|-----------|
| `type` | `text`, `group` | Termo simples ou grupo aninhado |
| `value` | string | Texto a buscar |
| `field` | `conteudo`, `nome_arquivo`, `caminho`, `todos` | Onde buscar |
| `modifier` | `contains`, `not_contains`, `exact`, `starts_with`, `ends_with` | Como buscar |
| `operator` | `AND`, `OR` | Para grupos |

---

## 4. Componentes da Interface

### 4.1 MainWindow

```
┌─────────────────────────────────────────────────────────────────────┐
│  [Menu: Arquivo | Editar | Ver | Ajuda]                             │
├───────────────┬─────────────────────────────────────────────────────┤
│               │                                                     │
│  IndexPanel   │              CentralWidget                          │
│  (200px)      │                                                     │
│               │   ┌─────────────────────────────────────────────┐   │
│  ┌─────────┐  │   │  BuscaWidget                                │   │
│  │Indexações│  │   │  [Campo texto] [Buscar] [Builder] [Salvar] │   │
│  │         │  │   └─────────────────────────────────────────────┘   │
│  │ ▸ item  │  │                                                     │
│  │ ▸ item  │  │   ┌─────────────────────────────────────────────┐   │
│  │         │  │   │  ResultadosList                             │   │
│  │[+ Nova] │  │   │                                             │   │
│  ├─────────┤  │   │  ┌─────────────────────────────────────┐   │   │
│  │Pesquisas│  │   │  │ ResultadoItem                       │   │   │
│  │         │  │   │  │ 📄 nome.pdf                         │   │   │
│  │ ▸ item  │  │   │  │ ...snippet com destaque...          │   │   │
│  │ ▸ item  │  │   │  │ [Abrir] [Detalhes]                  │   │   │
│  │         │  │   │  └─────────────────────────────────────┘   │   │
│  └─────────┘  │   │                                             │   │
│               │   │  ... mais resultados ...                    │   │
│               │   │                                             │   │
│               │   └─────────────────────────────────────────────┘   │
│               │                                                     │
├───────────────┴─────────────────────────────────────────────────────┤
│  StatusBar: 2 indexações | 1.247 arquivos | Busca: 0.12s | 47 res.  │
└─────────────────────────────────────────────────────────────────────┘
```

### 4.2 QueryBuilderDialog

```
┌─────────────────────────────────────────────────────────────────┐
│  Construtor de Pesquisa                                    [X]  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Grupo Principal                              [AND ▼]    │   │
│  │                                                         │   │
│  │  ┌─────────────────────────────────────────────────┐   │   │
│  │  │ [conteudo ▼] [contém ▼] [LONA          ] [×]   │   │   │
│  │  └─────────────────────────────────────────────────┘   │   │
│  │                                                         │   │
│  │  ┌─────────────────────────────────────────────────┐   │   │
│  │  │ Subgrupo                              [OR ▼]    │   │   │
│  │  │  [conteudo ▼] [contém ▼] [RURAL       ] [×]    │   │   │
│  │  │  [conteudo ▼] [contém ▼] [MAKRO       ] [×]    │   │   │
│  │  │  [+ Adicionar termo]                            │   │   │
│  │  └─────────────────────────────────────────────────┘   │   │
│  │                                                         │   │
│  │  ┌─────────────────────────────────────────────────┐   │   │
│  │  │ [conteudo ▼] [NÃO contém ▼] [ORÇAMENTO ] [×]   │   │   │
│  │  └─────────────────────────────────────────────────┘   │   │
│  │                                                         │   │
│  │  [+ Adicionar termo]  [+ Adicionar grupo]              │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Filtros                                                 │   │
│  │  Tipos: [✓] PDF  [✓] Excel  [ ] Texto  [ ] Outros      │   │
│  │  Indexações: [Todas ▼]                                  │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  Preview: LONA AND (RURAL OR MAKRO) NOT ORÇAMENTO              │
│                                                                 │
│                              [Cancelar]  [Aplicar]  [Executar] │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Fluxos Principais

### 5.1 Criar Nova Indexação

```
Usuário clica [+ Nova Indexação]
    │
    ▼
NovaIndexacaoDialog abre
    │
    ▼
Usuário seleciona pasta via QFileDialog
    │
    ▼
Dialog mostra preview: "Encontrados X arquivos em Y pastas"
    │
    ▼
Usuário confirma
    │
    ▼
ProgressDialog com barra de progresso
    │ (callback do Indexador atualiza UI)
    ▼
IndexPanel atualiza lista
    │
    ▼
Novo item aparece selecionado
```

### 5.2 Executar Busca

```
Usuário digita "LONA AND RURAL" no campo
    │
    ▼
QueryParser.parse(texto)
    │
    ├── Válido: retorna CriteriosJSON
    │       │
    │       ▼
    │   FullTextSearch.buscar_avancado(criterios)
    │       │
    │       ▼
    │   ResultadosList.exibir(resultados)
    │
    └── Inválido: StatusBar mostra erro de sintaxe
```

### 5.3 Salvar Pesquisa

```
Usuário executa busca com resultados
    │
    ▼
Clica [Salvar Pesquisa]
    │
    ▼
SalvarPesquisaDialog abre
    │
    ▼
Usuário preenche nome e descrição
    │
    ▼
PesquisaRepository.salvar(criterios, nome, descricao)
    │
    ▼
PesquisaPanel atualiza lista
```

---

## 6. API de Busca Avançada

### 6.1 QueryParser

```python
# src/search/query_parser.py

class QueryParser:
    """Converte texto livre em estrutura de critérios."""

    def parse(self, texto: str) -> dict:
        """
        Entrada: "LONA AND (RURAL OR MAKRO) NOT ORÇAMENTO"
        Saída: estrutura criterios_json (ver seção 3.2)

        Suporta:
        - Termos simples: palavra
        - AND implícito: "LONA RURAL" = "LONA AND RURAL"
        - AND explícito: "LONA AND RURAL"
        - OR: "LONA OR TARPAULIN"
        - NOT: "NOT ORÇAMENTO" ou "-ORÇAMENTO"
        - Frase exata: "\"LONA PRETA 8X10\""
        - Grupos: "(RURAL OR MAKRO)"
        - Aninhamento: "LONA AND (RURAL OR (MAKRO AND 2023))"
        """
        pass

    def to_fts5(self, criterios: dict) -> str:
        """
        Converte criterios_json para sintaxe FTS5.

        Entrada: {"operator": "AND", "terms": [...]}
        Saída: "LONA AND (RURAL OR MAKRO) NOT ORÇAMENTO"
        """
        pass

    def to_display(self, criterios: dict) -> str:
        """
        Converte criterios_json para texto legível.

        Para exibição no campo de busca após usar query builder.
        """
        pass
```

### 6.2 FullTextSearch Expandido

```python
# src/database/fts_search.py (adicionar)

class FullTextSearch:
    # ... métodos existentes ...

    def buscar_avancado(
        self,
        criterios: dict,
        indexacao_ids: list[int] = None,
        tipos_arquivo: list[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> dict:
        """
        Busca com critérios estruturados.

        Retorna:
        {
            "total": 47,
            "tempo_ms": 120,
            "resultados": [
                {
                    "arquivo_id": 123,
                    "nome": "cotacao.pdf",
                    "caminho": "/docs/2023/cotacao.pdf",
                    "tipo": "pdf",
                    "indexacao_id": 1,
                    "snippet": "...LONA PRETA para RURAL...",
                    "rank": 0.95,
                    "termos_encontrados": ["LONA", "RURAL"]
                },
                ...
            ]
        }
        """
        pass
```

### 6.3 PesquisaRepository

```python
# src/database/pesquisa_repository.py

class PesquisaRepository:
    """Gerencia persistência de pesquisas."""

    def __init__(self, db_path: str):
        pass

    def listar(self) -> list[Pesquisa]:
        """Lista todas as pesquisas ordenadas por última execução."""
        pass

    def obter(self, id: int) -> Pesquisa:
        """Obtém pesquisa por ID."""
        pass

    def salvar(self, nome: str, descricao: str, criterios: dict,
               query_texto: str = None, indexacao_id: int = None) -> Pesquisa:
        """Cria nova pesquisa."""
        pass

    def atualizar(self, id: int, **campos) -> Pesquisa:
        """Atualiza campos de uma pesquisa."""
        pass

    def deletar(self, id: int) -> bool:
        """Remove pesquisa."""
        pass

    def registrar_execucao(self, id: int) -> None:
        """Incrementa contador e atualiza timestamp de execução."""
        pass

    def duplicar(self, id: int, novo_nome: str) -> Pesquisa:
        """Cria cópia de uma pesquisa."""
        pass
```

---

## 7. Dependências Adicionais

```
# requirements.txt (adicionar)

PyQt6>=6.4.0
PyQt6-Qt6>=6.4.0
```

---

## 8. Ordem de Implementação

### Sprint 1: Fundação GUI
1. Estrutura básica PyQt6 (`main_window.py`)
2. IndexPanel com lista de indexações existentes
3. Diálogo de nova indexação com seletor de pasta
4. Integração com `Indexador` existente + progress bar

### Sprint 2: Busca Básica
5. BuscaWidget com campo de texto
6. Integração com `FullTextSearch` existente
7. ResultadosList com exibição de snippets
8. Botão "Abrir arquivo" (abre no app padrão)

### Sprint 3: Pesquisas Persistentes
9. Atualizar modelo `Pesquisa`
10. Implementar `PesquisaRepository`
11. PesquisaPanel com CRUD
12. Diálogos salvar/carregar pesquisa

### Sprint 4: Query Builder
13. Implementar `QueryParser` completo
14. QueryBuilderDialog visual
15. Conversão bidirecional (texto ↔ estrutura)
16. Filtros por tipo de arquivo

### Sprint 5: Polimento
17. Ícones e estilos visuais
18. Atalhos de teclado
19. Exportar resultados para CSV
20. Diálogo de detalhes do arquivo

---

## 9. Critérios de Aceite do MVP

- [ ] Usuário consegue criar indexação de pasta via GUI
- [ ] Usuário consegue buscar com texto livre (AND/OR/NOT)
- [ ] Resultados exibem snippet com termos destacados
- [ ] Usuário consegue abrir arquivo original com um clique
- [ ] Usuário consegue salvar pesquisa com nome
- [ ] Usuário consegue reexecutar pesquisa salva
- [ ] Query builder permite construir busca sem digitar
- [ ] Resultados podem ser exportados para CSV
- [ ] Interface responsiva com status de operações

---

## 10. Riscos e Mitigações

| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| PyQt6 complexo demais | Média | Alto | Começar com widgets básicos, evitar customização excessiva |
| Parser de query com bugs | Alta | Médio | Testes unitários extensivos, fallback para FTS5 direto |
| Performance com muitos resultados | Média | Médio | Paginação, lazy loading da lista |
| Conflitos com FTS5 syntax | Média | Baixo | Escapar caracteres especiais, documentar limitações |
