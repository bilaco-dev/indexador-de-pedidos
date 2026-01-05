# Guia Completo do CLI

## Visão Geral

O CLI (Command Line Interface) é a principal interface para interagir com o sistema.

**Sintaxe básica:**
```bash
python cli.py <comando> [opções] [argumentos]
```

## Comandos Disponíveis

### `indexar` - Criar Nova Indexação

Indexa uma pasta e todos seus arquivos recursivamente.

**Sintaxe:**
```bash
python cli.py indexar <pasta> [--db <caminho_banco>]
```

**Argumentos:**
- `pasta` (obrigatório): Caminho da pasta a indexar

**Opções:**
- `--db`: Caminho do banco de dados (padrão: `data/indexador.db`)

**Exemplos:**

```bash
# Indexar pasta atual
python cli.py indexar .

# Indexar pasta específica
python cli.py indexar /documentos/pedidos_2024

# Usar banco alternativo
python cli.py indexar /docs --db /outro/local/banco.db

# Windows (caminhos com espaço - usar aspas)
python cli.py indexar "C:\Meus Documentos\Pedidos"
```

**Saída:**
```
Iniciando indexação de: /documentos/pedidos_2024

[████████████████████] 100% - Processando: arquivo.pdf

✓ Indexação concluída!
ID da indexação: 1
Total de arquivos indexados: 1.234
```

**Tempo:** Depende do volume. ~1-5 arquivos/segundo.

---

### `listar` - Listar Indexações

Lista todas as indexações criadas.

**Sintaxe:**
```bash
python cli.py listar [--db <caminho_banco>]
```

**Opções:**
- `--db`: Caminho do banco (padrão: `data/indexador.db`)

**Exemplo:**

```bash
python cli.py listar
```

**Saída:**
```
┏━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ ID ┃ Pasta Raiz            ┃ Data Criação   ┃ Arquivos ┃ Status   ┃
┡━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ 1  │ /docs/pedidos_2024    │ 05/01/26 10:00 │ 1234     │ concluida│
│ 2  │ /docs/pedidos_2024    │ 15/01/26 14:30 │ 1456     │ concluida│
│ 3  │ /docs/fornecedores    │ 20/01/26 09:15 │ 567      │ concluida│
└────┴───────────────────────┴────────────────┴──────────┴──────────┘
```

---

### `buscar` - Buscar Termo no Conteúdo

Busca um termo ou expressão no conteúdo indexado.

**Sintaxe:**
```bash
python cli.py buscar <termo> [opções]
```

**Argumentos:**
- `termo` (obrigatório): Termo ou expressão a buscar

**Opções:**
- `--indexacao <id>`: Buscar apenas nesta indexação
- `--limite <numero>`: Máximo de resultados (padrão: 50)
- `--db <caminho>`: Caminho do banco

**Exemplos:**

```bash
# Busca simples
python cli.py buscar "LONA PRETA"

# Buscar em indexação específica
python cli.py buscar "LONA PRETA" --indexacao 1

# Limitar resultados
python cli.py buscar "LONA" --limite 10

# Busca com operadores
python cli.py buscar "LONA AND PRETA"
python cli.py buscar "LONA OR TARPAULIN"
python cli.py buscar "LONA NOT ORÇAMENTO"

# Frase exata (use aspas simples fora, duplas dentro)
python cli.py buscar '"LONA PRETA 8X10"'

# Windows (inverter aspas)
python cli.py buscar "'LONA PRETA 8X10'"
```

**Saída:**
```
Buscando: 'LONA PRETA'

Encontrados 47 resultados:

1. orcamento_fornecedor_a.pdf
   Caminho: /docs/2024/Jan/Fornecedor_A/orcamento_fornecedor_a.pdf
   Pasta: /docs/2024/Jan/Fornecedor_A
   Trecho: ...ITEM 3: <mark>LONA PRETA</mark> 8X10 - R$ 450,00...

2. cotacao_janeiro.xlsx
   Caminho: /docs/2024/Jan/cotacao_janeiro.xlsx
   Pasta: /docs/2024/Jan
   Trecho: ...<mark>LONA PRETA</mark> | 50 unidades | R$ 22.500...

[... mais resultados]
```

---

### `estatisticas` - Ver Estatísticas do Sistema

Mostra estatísticas gerais do banco de dados.

**Sintaxe:**
```bash
python cli.py estatisticas [--db <caminho>]
```

**Exemplo:**

```bash
python cli.py estatisticas
```

**Saída:**
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┓
┃ Métrica                      ┃ Valor ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━┩
│ Total de Indexações          │ 3     │
│ Total de Arquivos            │ 3257  │
│ Arquivos Extraídos           │ 3102  │
│ Taxa de Sucesso              │ 95.2% │
│ Documentos no FTS            │ 3102  │
└──────────────────────────────┴───────┘
```

---

### `deletar` - Deletar Indexação

Remove uma indexação e todos dados associados.

**Sintaxe:**
```bash
python cli.py deletar <indexacao_id> [--db <caminho>]
```

**Argumentos:**
- `indexacao_id` (obrigatório): ID da indexação a deletar

**Opções:**
- `--db`: Caminho do banco

**Exemplo:**

```bash
python cli.py deletar 1
```

**Confirmação:**
```
Tem certeza que deseja deletar esta indexação? [y/N]: y

✓ Indexação 1 deletada com sucesso!
```

**⚠️ ATENÇÃO:** Esta operação não pode ser desfeita!

---

## Operadores de Busca FTS5

O sistema usa SQLite FTS5 que suporta operadores avançados:

### AND - Todos os Termos

```bash
python cli.py buscar "LONA AND PRETA"
```
Encontra documentos que contêm AMBOS os termos.

### OR - Qualquer Termo

```bash
python cli.py buscar "LONA OR TARPAULIN"
```
Encontra documentos que contêm qualquer um dos termos.

### NOT - Excluir Termo

```bash
python cli.py buscar "LONA NOT ORÇAMENTO"
```
Encontra documentos com "LONA" mas SEM "ORÇAMENTO".

### Frase Exata

```bash
python cli.py buscar '"LONA PRETA 8X10"'
```
Encontra exatamente esta sequência de palavras.

### Combinações

```bash
python cli.py buscar '(LONA OR TARPAULIN) AND (8X10 OR 10X12)'
```
Expressões complexas são possíveis.

### Proximidade (NEAR)

```bash
python cli.py buscar 'LONA NEAR/5 PRETA'
```
Termos próximos (até 5 palavras de distância).

### Wildcard (Prefix)

```bash
python cli.py buscar 'LON*'
```
Encontra: LONA, LONAS, etc.

---

## Dicas e Truques

### 1. Piping com Grep (Linux/macOS)

```bash
# Filtrar apenas Janeiro
python cli.py buscar "LONA" | grep "Janeiro"

# Contar resultados
python cli.py buscar "LONA" | grep -c "Caminho:"

# Salvar em arquivo
python cli.py buscar "LONA" > resultados.txt
```

### 2. Redirecionamento de Saída

```bash
# Salvar resultados
python cli.py buscar "LONA PRETA" > lona_preta.txt

# Salvar estatísticas
python cli.py estatisticas > stats.txt
```

### 3. Busca Case-Insensitive

Busca é automáticamente case-insensitive:
```bash
python cli.py buscar "lona"     # Encontra LONA, Lona, lona
python cli.py buscar "LONA"     # Mesmo resultado
```

### 4. Buscar Múltiplos Termos

```bash
# Criar script
for termo in "LONA" "TARPAULIN" "GEOMEMBRANA"; do
    echo "Buscando: $termo"
    python cli.py buscar "$termo" --limite 5
    echo "---"
done
```

### 5. Comparar Indexações

```bash
# Salvar resultados de cada indexação
python cli.py buscar "LONA" --indexacao 1 > index1.txt
python cli.py buscar "LONA" --indexacao 2 > index2.txt

# Comparar
diff index1.txt index2.txt
```

---

## Códigos de Saída

O CLI retorna códigos de saída úteis para scripts:

| Código | Significado |
|--------|-------------|
| 0 | Sucesso |
| 1 | Erro genérico |
| 2 | Argumento inválido |

**Exemplo de uso em script:**

```bash
#!/bin/bash
python cli.py indexar /docs

if [ $? -eq 0 ]; then
    echo "Indexação OK"
    python cli.py buscar "LONA" > relatorio.txt
else
    echo "Erro na indexação"
    exit 1
fi
```

---

## Variáveis de Ambiente

### INDEXADOR_DB_PATH

Define banco padrão sem usar `--db`:

```bash
export INDEXADOR_DB_PATH=/outro/local/banco.db
python cli.py listar
```

---

## Automação

### Cron Job (Linux)

Indexar diariamente às 2h da manhã:

```bash
# Editar crontab
crontab -e

# Adicionar linha:
0 2 * * * cd /caminho/projeto && /caminho/venv/bin/python cli.py indexar /docs
```

### Task Scheduler (Windows)

1. Abrir "Agendador de Tarefas"
2. Criar nova tarefa básica
3. Ação: Executar programa
4. Programa: `C:\caminho\venv\Scripts\python.exe`
5. Argumentos: `cli.py indexar C:\Documentos\Pedidos`
6. Iniciar em: `C:\caminho\projeto`

---

## Solução de Problemas CLI

### Comando não encontrado

```bash
# Certifique-se que está no diretório do projeto
cd /caminho/projeto

# E que venv está ativado
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate      # Windows
```

### Erro: "Permission denied"

Pasta sem permissão de leitura:
```bash
# Linux: dar permissão
chmod -R +r /pasta/a/indexar

# Ou executar como admin (não recomendado)
sudo python cli.py indexar /pasta
```

### Busca não encontra nada

1. Verificar se indexação existe:
```bash
python cli.py listar
```

2. Verificar se arquivo foi indexado:
```bash
python cli.py estatisticas
# Ver "Total de Arquivos"
```

3. Tentar busca mais genérica:
```bash
python cli.py buscar "LONA"  # Ao invés de "LONA PRETA 8X10"
```

---

## Próximos Passos

- [Buscas Avançadas](05-buscas-avancadas.md) - Técnicas avançadas de busca
- [API Python](04-api-python.md) - Uso programático
- [Troubleshooting](06-troubleshooting.md) - Resolução de problemas
