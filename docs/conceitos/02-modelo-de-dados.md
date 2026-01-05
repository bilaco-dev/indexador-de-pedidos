# Modelo de Dados

## Visão Geral

O sistema utiliza SQLite com SQLAlchemy ORM. O modelo é simples e focado em três entidades principais.

```
┌─────────────────┐       ┌─────────────────┐
│   INDEXACAO     │───┐   │   HASH_CACHE    │
├─────────────────┤   │   ├─────────────────┤
│ id              │   │   │ hash (PK)       │
│ pasta_raiz      │   │   │ conteudo_texto  │
│ data_criacao    │   │   │ data_extracao   │
│ data_ultima_sync│   │   └─────────────────┘
│ total_arquivos  │   │
│ status          │   │
└─────────────────┘   │
                      │
              ┌───────┘
              │
              ▼
┌─────────────────┐
│    ARQUIVO      │
├─────────────────┤
│ id              │
│ indexacao_id(FK)│
│ caminho_completo│
│ nome_arquivo    │
│ pasta_pai       │
│ hash_conteudo   │◄────── referencia HASH_CACHE
│ tamanho_bytes   │
│ data_modificacao│
│ tipo_arquivo    │
│ conteudo_texto  │
│ data_indexacao  │
│ erro_extracao   │
└─────────────────┘

┌─────────────────┐       ┌─────────────────┐
│   PESQUISA      │───┐   │   RELATORIO     │
├─────────────────┤   │   ├─────────────────┤
│ id              │   │   │ id              │
│ nome            │   └──>│ pesquisa_id(FK) │
│ termos_positivos│       │ dados_json      │
│ termos_negativos│       │ data_geracao    │
│ tipo_busca      │       │ modelo_ia       │
│ indexacoes_json │       │ tokens_usados   │
│ data_criacao    │       └─────────────────┘
│ ultima_execucao │
│ vezes_executada │
└─────────────────┘
```

---

## Entidades

### Indexacao

Representa uma pasta indexada. Cada indexação é um snapshot independente.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | Chave primária |
| pasta_raiz | String | Caminho absoluto da pasta |
| data_criacao | DateTime | Quando foi criada |
| data_ultima_sync | DateTime | Última resincronização |
| total_arquivos | Integer | Quantidade de arquivos |
| status | String | 'ativa', 'sincronizando', 'erro' |

### Arquivo

Representa um arquivo indexado com seu conteúdo extraído.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | Chave primária |
| indexacao_id | Integer | FK para Indexacao |
| caminho_completo | String | Caminho absoluto |
| nome_arquivo | String | Nome com extensão |
| pasta_pai | String | Pasta onde está |
| hash_conteudo | String | SHA256 do arquivo |
| tamanho_bytes | Integer | Tamanho em bytes |
| data_modificacao | DateTime | Data de modificação do arquivo |
| tipo_arquivo | String | pdf, xlsx, docx, txt, xml |
| conteudo_texto | Text | Texto extraído (indexado FTS5) |
| data_indexacao | DateTime | Quando foi indexado |
| erro_extracao | Text | Mensagem de erro, se houver |

### HashCache

Cache de conteúdo por hash para evitar reprocessamento.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| hash | String | SHA256 (PK) |
| conteudo_texto | Text | Texto extraído |
| data_extracao | DateTime | Quando foi extraído |

### Pesquisa

Pesquisa salva pelo usuário.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | Chave primária |
| nome | String | Nome da pesquisa |
| termos_positivos | JSON | Lista de termos obrigatórios |
| termos_negativos | JSON | Lista de termos excluídos |
| tipo_busca | String | 'simples' ou 'profunda' |
| indexacoes_json | JSON | IDs das indexações no escopo |
| data_criacao | DateTime | Quando foi criada |
| ultima_execucao | DateTime | Última vez executada |
| vezes_executada | Integer | Contador de execuções |

### Relatorio

Relatório gerado pela IA.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | Chave primária |
| pesquisa_id | Integer | FK para Pesquisa |
| dados_json | JSON | Dados estruturados extraídos |
| data_geracao | DateTime | Quando foi gerado |
| modelo_ia | String | Modelo usado (claude-3-5-sonnet, etc) |
| tokens_usados | Integer | Tokens consumidos |

---

## Full-Text Search (FTS5)

O campo `conteudo_texto` da tabela `arquivos` é indexado em uma tabela virtual FTS5 para busca rápida.

```sql
CREATE VIRTUAL TABLE arquivos_fts USING fts5(
    conteudo_texto,
    content='arquivos',
    content_rowid='id'
);
```

### Queries de busca

**Busca simples com termos positivos:**
```sql
SELECT * FROM arquivos 
WHERE id IN (
    SELECT rowid FROM arquivos_fts 
    WHERE arquivos_fts MATCH 'termo1 AND termo2'
)
```

**Exclusão de termos negativos:**
```sql
AND id NOT IN (
    SELECT rowid FROM arquivos_fts 
    WHERE arquivos_fts MATCH 'termo_negativo'
)
```

---

## Cache de Hash

O cache funciona assim:

1. Ao indexar um arquivo, calcula SHA256
2. Verifica se hash existe em `hash_cache`
3. Se existe → usa `conteudo_texto` do cache
4. Se não existe → extrai conteúdo → salva no cache

**Benefício:** Arquivos duplicados em pastas diferentes são processados apenas uma vez.

---

Versão 2.0 - Janeiro 2025
