# API Reference: Classe Indexador

## Visão Geral

A classe `Indexador` é o coordenador principal do sistema de indexação. Ela orquestra o scanner de arquivos, os extractors e o armazenamento no banco de dados.

**Localização:** `src/indexer/indexer.py`

## Importação

```python
from src.indexer.indexer import Indexador
```

## Construtor

### `Indexador(db_path='data/indexador.db')`

Cria uma nova instância do indexador.

**Parâmetros:**
- `db_path` (str, opcional): Caminho do banco de dados SQLite
  - Padrão: `'data/indexador.db'`
  - O diretório será criado automaticamente se não existir

**Retorna:**
- Instância de `Indexador`

**Exemplo:**

```python
# Usar banco padrão
indexador = Indexador()

# Usar banco personalizado
indexador = Indexador(db_path='/meu/banco/pedidos.db')
```

**Exceções:**
- Nenhuma (diretório é criado automaticamente)

---

## Métodos Principais

### `criar_indexacao(pasta_raiz, callback_progresso=None)`

Cria uma nova indexação de uma pasta.

**Parâmetros:**
- `pasta_raiz` (str, obrigatório): Caminho da pasta a indexar
- `callback_progresso` (callable, opcional): Função de callback para progresso
  - Assinatura: `callback(atual: int, total: int, arquivo: str)`
  - `atual`: Número do arquivo atual
  - `total`: Total de arquivos
  - `arquivo`: Nome do arquivo sendo processado

**Retorna:**
- `int`: ID da indexação criada

**Exceções:**
- `ValueError`: Se a pasta não existir
- `PermissionError`: Se não houver permissão de leitura
- `Exception`: Outros erros durante indexação

**Exemplo Básico:**

```python
indexador = Indexador()

indexacao_id = indexador.criar_indexacao('/documentos/pedidos')
print(f"Indexação criada: {indexacao_id}")
```

**Exemplo com Callback:**

```python
def meu_progresso(atual, total, arquivo):
    percentual = (atual / total) * 100
    print(f"[{percentual:.1f}%] {arquivo}")

indexacao_id = indexador.criar_indexacao(
    pasta_raiz='/documentos/pedidos',
    callback_progresso=meu_progresso
)
```

**Exemplo com Barra de Progresso:**

```python
from tqdm import tqdm

def progresso_tqdm(atual, total, arquivo):
    if not hasattr(progresso_tqdm, 'pbar'):
        progresso_tqdm.pbar = tqdm(total=total)

    progresso_tqdm.pbar.update(1)
    progresso_tqdm.pbar.set_description(arquivo[:50])

    if atual == total:
        progresso_tqdm.pbar.close()
        delattr(progresso_tqdm, 'pbar')

indexacao_id = indexador.criar_indexacao(
    '/documentos/pedidos',
    callback_progresso=progresso_tqdm
)
```

**Comportamento Interno:**

1. Valida que a pasta existe
2. Cria registro de indexação no banco (status: 'em_andamento')
3. Varre recursivamente todos arquivos
4. Para cada arquivo:
   - Coleta metadados (FileScanner)
   - Extrai conteúdo (ExtractorFactory)
   - Salva no banco (SQLAlchemy)
   - Indexa no FTS5
5. Atualiza totais e marca status como 'concluida'
6. Retorna ID da indexação

---

### `listar_indexacoes()`

Lista todas as indexações existentes.

**Parâmetros:**
- Nenhum

**Retorna:**
- `List[Dict]`: Lista de dicionários com informações das indexações
  - Ordenados por data de criação (mais recente primeiro)

**Estrutura do Dicionário Retornado:**

```python
{
    'id': int,                    # ID da indexação
    'pasta_raiz': str,            # Caminho da pasta indexada
    'data_criacao': datetime,     # Quando foi criada
    'total_arquivos': int,        # Total de arquivos indexados
    'status': str                 # 'em_andamento', 'concluida', 'erro'
}
```

**Exemplo:**

```python
indexador = Indexador()
indexacoes = indexador.listar_indexacoes()

for idx in indexacoes:
    print(f"ID: {idx['id']}")
    print(f"  Pasta: {idx['pasta_raiz']}")
    print(f"  Data: {idx['data_criacao']}")
    print(f"  Arquivos: {idx['total_arquivos']}")
    print(f"  Status: {idx['status']}")
    print()
```

**Exemplo de Saída:**

```
ID: 3
  Pasta: /documentos/pedidos_2024
  Data: 2024-01-15 14:30:00
  Arquivos: 1456
  Status: concluida

ID: 2
  Pasta: /documentos/pedidos_2024
  Data: 2024-01-05 10:00:00
  Arquivos: 1234
  Status: concluida

ID: 1
  Pasta: /documentos/fornecedores
  Data: 2024-01-01 09:15:00
  Arquivos: 567
  Status: concluida
```

---

### `obter_indexacao(indexacao_id)`

Obtém informações detalhadas de uma indexação específica.

**Parâmetros:**
- `indexacao_id` (int, obrigatório): ID da indexação

**Retorna:**
- `Dict` ou `None`: Dicionário com informações ou None se não existir

**Estrutura do Dicionário:**

```python
{
    'id': int,
    'pasta_raiz': str,
    'data_criacao': datetime,
    'total_arquivos': int,
    'status': str
}
```

**Exemplo:**

```python
indexador = Indexador()
info = indexador.obter_indexacao(1)

if info:
    print(f"Indexação {info['id']} encontrada")
    print(f"Pasta: {info['pasta_raiz']}")
    print(f"Total: {info['total_arquivos']} arquivos")
else:
    print("Indexação não encontrada")
```

---

### `deletar_indexacao(indexacao_id)`

Deleta uma indexação e todos os dados associados.

**Parâmetros:**
- `indexacao_id` (int, obrigatório): ID da indexação a deletar

**Retorna:**
- Nenhum

**Exceções:**
- Nenhuma (silenciosamente ignora se ID não existir)

**Comportamento:**
- Remove índice FTS5
- Remove todos arquivos associados (cascade)
- Remove metadados associados (cascade)
- Remove a indexação

**Exemplo:**

```python
indexador = Indexador()

# Deletar indexação antiga
indexador.deletar_indexacao(1)
print("Indexação deletada")

# Verificar que foi deletada
info = indexador.obter_indexacao(1)
assert info is None
```

**⚠️ ATENÇÃO:** Esta operação é irreversível!

---

### `obter_estatisticas()`

Retorna estatísticas gerais do sistema.

**Parâmetros:**
- Nenhum

**Retorna:**
- `Dict`: Dicionário com estatísticas

**Estrutura do Dicionário:**

```python
{
    'total_indexacoes': int,           # Total de indexações
    'total_arquivos': int,             # Total de arquivos em todas indexações
    'total_arquivos_extraidos': int,   # Arquivos com extração bem-sucedida
    'taxa_sucesso_extracao': float,    # Porcentagem (0-100)
    'fts': {
        'total_documentos': int        # Documentos no índice FTS5
    }
}
```

**Exemplo:**

```python
indexador = Indexador()
stats = indexador.obter_estatisticas()

print(f"Total de indexações: {stats['total_indexacoes']}")
print(f"Total de arquivos: {stats['total_arquivos']}")
print(f"Taxa de sucesso: {stats['taxa_sucesso_extracao']:.1f}%")
print(f"FTS documentos: {stats['fts']['total_documentos']}")
```

**Exemplo de Saída:**

```
Total de indexações: 3
Total de arquivos: 3257
Taxa de sucesso: 95.2%
FTS documentos: 3102
```

---

## Atributos Públicos

### `indexador.db_path`

Caminho do banco de dados SQLite.

**Tipo:** `str`

**Exemplo:**

```python
indexador = Indexador()
print(f"Banco: {indexador.db_path}")
# Saída: Banco: data/indexador.db
```

### `indexador.engine`

Engine do SQLAlchemy.

**Tipo:** `sqlalchemy.engine.Engine`

**Uso Avançado:**

```python
indexador = Indexador()

# Executar query SQL direta
with indexador.engine.connect() as conn:
    result = conn.execute("SELECT COUNT(*) FROM arquivos")
    total = result.scalar()
    print(f"Total de arquivos: {total}")
```

### `indexador.extractor_factory`

Instância do ExtractorFactory.

**Tipo:** `ExtractorFactory`

**Uso Avançado:**

```python
indexador = Indexador()

# Ver extractors disponíveis
stats = indexador.extractor_factory.obter_estatisticas()
print(f"Extractors: {stats['tipos_extractors']}")
print(f"Extensões: {stats['extensoes_suportadas']}")
```

### `indexador.fts`

Instância do FullTextSearch.

**Tipo:** `FullTextSearch`

**Uso:**

```python
indexador = Indexador()

# Buscar diretamente
resultados = indexador.fts.buscar("LONA PRETA", limit=10)
```

---

## Exemplos Completos

### Exemplo 1: Indexar Múltiplas Pastas

```python
from src.indexer.indexer import Indexador

indexador = Indexador()

pastas = [
    '/documentos/pedidos_2024',
    '/documentos/fornecedores',
    '/documentos/clientes'
]

for pasta in pastas:
    print(f"\nIndexando: {pasta}")

    try:
        indexacao_id = indexador.criar_indexacao(pasta)
        info = indexador.obter_indexacao(indexacao_id)
        print(f"✓ Concluído: {info['total_arquivos']} arquivos")
    except ValueError as e:
        print(f"✗ Erro: {e}")
```

### Exemplo 2: Comparar Duas Indexações

```python
from src.indexer.indexer import Indexador

indexador = Indexador()

# Indexar primeira vez
idx1 = indexador.criar_indexacao('/documentos/pedidos')
info1 = indexador.obter_indexacao(idx1)

# ... tempo passa, arquivos são adicionados ...

# Indexar segunda vez
idx2 = indexador.criar_indexacao('/documentos/pedidos')
info2 = indexador.obter_indexacao(idx2)

# Comparar
diferenca = info2['total_arquivos'] - info1['total_arquivos']
print(f"Arquivos novos: {diferenca}")
```

### Exemplo 3: Manutenção - Limpar Indexações Antigas

```python
from src.indexer.indexer import Indexador
from datetime import datetime, timedelta

indexador = Indexador()

# Listar todas
todas = indexador.listar_indexacoes()

# Manter apenas últimas 3 mais recentes
if len(todas) > 3:
    antigas = todas[3:]  # Já estão ordenadas por data desc

    for idx in antigas:
        print(f"Deletando indexação {idx['id']} de {idx['data_criacao']}")
        indexador.deletar_indexacao(idx['id'])

print(f"Mantidas {min(len(todas), 3)} indexações")
```

### Exemplo 4: Indexação com Logging

```python
from src.indexer.indexer import Indexador
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    filename='indexacao.log'
)

def callback_com_log(atual, total, arquivo):
    if atual % 100 == 0:  # Log a cada 100 arquivos
        logging.info(f"Progresso: {atual}/{total} - {arquivo}")

indexador = Indexador()
indexacao_id = indexador.criar_indexacao(
    '/documentos/pedidos',
    callback_progresso=callback_com_log
)

logging.info(f"Indexação {indexacao_id} concluída")
```

---

## Tratamento de Erros

### Pasta Não Existe

```python
indexador = Indexador()

try:
    indexador.criar_indexacao('/pasta/inexistente')
except ValueError as e:
    print(f"Erro: {e}")
    # Saída: Erro: Pasta não existe: /pasta/inexistente
```

### Sem Permissão

```python
indexador = Indexador()

try:
    indexador.criar_indexacao('/root/sem_permissao')
except PermissionError as e:
    print(f"Sem permissão: {e}")
```

### Disco Cheio

```python
indexador = Indexador()

try:
    indexador.criar_indexacao('/pasta/muito/grande')
except Exception as e:
    print(f"Erro durante indexação: {e}")
    # Verificar espaço em disco
```

---

## Performance

### Estimativas

- **Varredura**: ~100-500 arquivos/segundo (depende do disco)
- **Extração TXT**: ~1000-5000 arquivos/segundo
- **Extração PDF**: ~5-50 arquivos/segundo (depende do tamanho)
- **Extração Excel**: ~10-100 arquivos/segundo

### Otimizações

```python
# Para grandes volumes, desabilitar hash (mais rápido)
# Isso requer modificação no FileScanner
# (não disponível via API pública ainda)
```

---

## Thread Safety

⚠️ A classe `Indexador` **NÃO é thread-safe**.

**Não faça:**

```python
# ERRADO - não use em múltiplas threads
import threading

indexador = Indexador()

def indexar_pasta(pasta):
    indexador.criar_indexacao(pasta)

threads = [
    threading.Thread(target=indexar_pasta, args=('/pasta1',)),
    threading.Thread(target=indexar_pasta, args=('/pasta2',))
]
for t in threads:
    t.start()
```

**Faça:**

```python
# CORRETO - uma instância por thread
import threading

def indexar_pasta(pasta):
    indexador = Indexador()  # Nova instância
    indexador.criar_indexacao(pasta)

threads = [
    threading.Thread(target=indexar_pasta, args=('/pasta1',)),
    threading.Thread(target=indexar_pasta, args=('/pasta2',))
]
for t in threads:
    t.start()
```

---

## Próximos Passos

- [API FullTextSearch](02-fts-search.md)
- [API Extractors](03-extractors.md)
- [API Models](05-models.md)
