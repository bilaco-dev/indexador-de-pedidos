# Primeiros Passos

## Tutorial Rápido (5 minutos)

Este guia vai te ensinar a usar o sistema em 5 minutos.

### 1. Preparar Dados de Teste

Crie uma pasta de teste com alguns arquivos:

```bash
mkdir test_data
cd test_data
```

Crie alguns arquivos de exemplo:

**arquivo1.txt:**
```
ORÇAMENTO - Janeiro 2024
Produto: LONA PRETA 8X10
Cliente: Rural Makro
Valor: R$ 450,00
Data: 15/01/2024
```

**arquivo2.txt:**
```
COTAÇÃO
Produto: TARPAULIN BLACK 10X12
Fornecedor: ABC Indústria
Preço: USD 120
```

**arquivo3.txt:**
```
NOTA FISCAL
Pedido: PED-2024-001
LONA PRETA 8X10
Quantidade: 50 unidades
Total: R$ 22.500,00
```

```bash
cd ..  # Voltar para pasta do projeto
```

### 2. Sua Primeira Indexação

```bash
python cli.py indexar test_data
```

**Saída esperada:**
```
Iniciando indexação de: test_data

[████████████████████] 100%

✓ Indexação concluída!
ID da indexação: 1
Total de arquivos indexados: 3
```

**O que aconteceu?**
- Sistema varreu recursivamente `test_data/`
- Extraiu texto de todos arquivos
- Salvou no banco `data/indexador.db`
- Criou índice FTS5 para busca rápida

### 3. Sua Primeira Busca

```bash
python cli.py buscar "LONA PRETA"
```

**Saída esperada:**
```
Buscando: 'LONA PRETA'

Encontrados 2 resultados:

1. arquivo1.txt
   Caminho: /caminho/completo/test_data/arquivo1.txt
   Pasta: /caminho/completo/test_data
   Trecho: ...Produto: LONA PRETA 8X10...

2. arquivo3.txt
   Caminho: /caminho/completo/test_data/arquivo3.txt
   Pasta: /caminho/completo/test_data
   Trecho: ...LONA PRETA 8X10...
```

**Funcionou!** O sistema encontrou os 2 arquivos que mencionam "LONA PRETA".

### 4. Ver Suas Indexações

```bash
python cli.py listar
```

**Saída:**
```
┏━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ ID ┃ Pasta Raiz     ┃ Data Criação   ┃ Arquivos ┃ Status   ┃
┡━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ 1  │ test_data      │ 05/01/26 14:30 │ 3        │ concluida│
└────┴────────────────┴────────────────┴──────────┴──────────┘
```

### 5. Estatísticas

```bash
python cli.py estatisticas
```

**Saída:**
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┓
┃ Métrica                       ┃ Valor ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━┩
│ Total de Indexações           │ 1     │
│ Total de Arquivos             │ 3     │
│ Arquivos Extraídos            │ 3     │
│ Taxa de Sucesso               │ 100%  │
│ Documentos no FTS             │ 3     │
└───────────────────────────────┴───────┘
```

**🎉 Parabéns!** Você completou o básico.

## Caso de Uso Real

Agora vamos usar com dados reais.

### Cenário

Você tem uma pasta com pedidos históricos:
```
/empresa/documentos/pedidos_2024/
  ├── Janeiro/
  │   ├── Fornecedor_A/
  │   │   ├── orcamento_001.pdf
  │   │   └── cotacao_002.xlsx
  │   └── Fornecedor_B/
  │       └── proposta.pdf
  ├── Fevereiro/
  │   └── ...
  └── Marco/
      └── ...
```

### Passo 1: Indexar Tudo

```bash
python cli.py indexar /empresa/documentos/pedidos_2024
```

Aguarde... pode demorar alguns minutos dependendo do volume.

```
Iniciando indexação de: /empresa/documentos/pedidos_2024

Processando: orcamento_001.pdf
[████████████░░░░░░░░] 65% - Processando: proposta.pdf

...

✓ Indexação concluída!
ID da indexação: 2
Total de arquivos indexados: 1.234
```

### Passo 2: Buscar Produto Específico

```bash
python cli.py buscar "LONA PRETA 8X10"
```

Muito rápido (< 1 segundo):

```
Encontrados 47 resultados:

1. orcamento_fornecedor_a.pdf
   Caminho: /empresa/.../Janeiro/Fornecedor_A/orcamento_fornecedor_a.pdf
   Trecho: ...LONA PRETA 8X10 - Qtd: 50 - Valor: R$ 450,00...

2. cotacao_rural_makro.xlsx
   ...

[mostrando 50 primeiros resultados]
```

### Passo 3: Refinar Busca

Muitos resultados? Refine:

```bash
# Apenas Janeiro
python cli.py buscar "LONA PRETA" | grep "Janeiro"

# Excluir orçamentos (não aprovados)
python cli.py buscar "LONA PRETA NOT orçamento"

# Apenas Fornecedor A
python cli.py buscar "LONA PRETA" | grep "Fornecedor_A"
```

**Ou use operadores FTS5:**

```bash
# Busca com AND
python cli.py buscar "LONA AND PRETA AND 8X10"

# Busca com OR
python cli.py buscar "LONA OR TARPAULIN"

# Frase exata
python cli.py buscar '"LONA PRETA 8X10"'
```

### Passo 4: Reindexar Quando Houver Mudanças

Um mês depois, novos arquivos foram adicionados:

```bash
python cli.py indexar /empresa/documentos/pedidos_2024
```

Isso cria uma NOVA indexação (não apaga a antiga):

```bash
python cli.py listar
```

```
┏━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ ID ┃ Pasta Raiz                   ┃ Data         ┃ Arquivos ┃
┡━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ 2  │ /empresa/.../pedidos_2024    │ 05/01/26 ... │ 1234     │ ← antiga
│ 3  │ /empresa/.../pedidos_2024    │ 05/02/26 ... │ 1456     │ ← nova
└────┴──────────────────────────────┴──────────────┴──────────┘
```

**Diferença:** 1456 - 1234 = 222 arquivos novos!

### Passo 5: Buscar em Indexação Específica

```bash
# Buscar apenas na indexação mais recente
python cli.py buscar "LONA PRETA" --indexacao 3

# Ou na antiga (para comparar)
python cli.py buscar "LONA PRETA" --indexacao 2
```

## Uso Programático (Python)

Se preferir usar via código Python:

```python
from src.indexer.indexer import Indexador
from src.database.fts_search import FullTextSearch

# 1. Indexar
indexador = Indexador()

def progresso(atual, total, arquivo):
    print(f"{atual}/{total}: {arquivo}")

indexacao_id = indexador.criar_indexacao(
    '/empresa/documentos/pedidos_2024',
    callback_progresso=progresso
)

print(f"Indexação criada: {indexacao_id}")

# 2. Buscar
fts = FullTextSearch()
resultados = fts.buscar("LONA PRETA", limit=50)

for r in resultados:
    print(f"\n{r['nome']}")
    print(f"  Caminho: {r['caminho']}")
    print(f"  Trecho: {r['snippet']}")

# 3. Estatísticas
stats = indexador.obter_estatisticas()
print(f"\nTotal indexado: {stats['total_arquivos']} arquivos")
```

## Boas Práticas

### 1. Nomenclatura de Pastas

Para melhores resultados, organize pastas de forma lógica:

**Bom:**
```
/documentos/
  ├── 2024/
  │   ├── Janeiro/
  │   │   ├── Fornecedor_A/
  │   │   └── Fornecedor_B/
  │   └── Fevereiro/
```

**Por quê?** A hierarquia é capturada e pode ser usada na busca.

### 2. Indexações Periódicas

Recomendação:
- **Diária:** Se muitos arquivos novos diariamente
- **Semanal:** Para volume moderado
- **Mensal:** Para volume baixo

```bash
# Exemplo: script de backup semanal
#!/bin/bash
python cli.py indexar /empresa/documentos
# Manter últimas 4 indexações, deletar antigas
```

### 3. Backup do Banco

```bash
# Backup simples
cp data/indexador.db backup/indexador_$(date +%Y%m%d).db

# Ou comprimir
tar -czf backup/indexador_$(date +%Y%m%d).tar.gz data/
```

### 4. Limpeza de Indexações Antigas

```bash
# Listar
python cli.py listar

# Deletar antigas (manter últimas 3)
python cli.py deletar 1
python cli.py deletar 2
```

## Perguntas Frequentes

**P: Posso indexar múltiplas pastas?**
R: Sim! Crie uma indexação para cada pasta. Depois busque em todas.

**P: O sistema altera meus arquivos originais?**
R: NÃO. Apenas lê. Nunca modifica ou move.

**P: E se eu deletar um arquivo da pasta original?**
R: A indexação antiga ainda vai mostrar. Crie nova indexação para atualizar.

**P: Quanto espaço o banco ocupa?**
R: ~10-20% do tamanho total dos arquivos indexados (aproximado).

**P: Posso buscar em arquivos PDF escaneados (imagens)?**
R: Não na versão atual. OCR está planejado para versão futura.

## Próximos Passos

- [Guia Completo do CLI](03-cli.md) - Todos os comandos detalhados
- [Buscas Avançadas](05-buscas-avancadas.md) - Operadores e filtros
- [Casos de Uso](../exemplos/01-casos-de-uso.md) - Exemplos reais
- [API Python](04-api-python.md) - Uso programático avançado
