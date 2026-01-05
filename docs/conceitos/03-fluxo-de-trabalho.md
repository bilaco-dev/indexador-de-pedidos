# Fluxo de Trabalho

## Visão Geral

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   INDEXAR    │────>│   PESQUISAR  │────>│   ANALISAR   │────>│  RELATÓRIO   │
│   pastas     │     │   termos     │     │    com IA    │     │  + ações     │
└──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
```

---

## 1. Indexação

### Fluxo de Nova Indexação

```
Usuário seleciona pasta
         │
         ▼
┌─────────────────────┐
│  FileScanner varre  │
│  todos os arquivos  │
└──────────┬──────────┘
           │
           ▼
    Para cada arquivo:
           │
           ▼
┌─────────────────────┐
│  Calcula SHA256     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐     SIM     ┌─────────────────────┐
│  Hash existe no     │────────────>│  Reutiliza conteúdo │
│  cache?             │             │  do cache           │
└──────────┬──────────┘             └──────────┬──────────┘
           │ NÃO                               │
           ▼                                   │
┌─────────────────────┐                        │
│  ExtractorFactory   │                        │
│  extrai conteúdo    │                        │
└──────────┬──────────┘                        │
           │                                   │
           ▼                                   │
┌─────────────────────┐                        │
│  Salva no cache     │                        │
└──────────┬──────────┘                        │
           │                                   │
           └───────────────┬───────────────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │  Salva Arquivo      │
                │  no banco           │
                └─────────────────────┘
```

### Fluxo de Resincronização

```
Usuário clica [Reindexar]
         │
         ▼
┌─────────────────────────────────────────────┐
│  Compara arquivos no filesystem vs banco    │
└──────────────────────┬──────────────────────┘
                       │
         ┌─────────────┼─────────────┬─────────────┐
         │             │             │             │
         ▼             ▼             ▼             ▼
    Existe +       Existe +      Novo          Sumiu
    Hash igual     Hash diff     arquivo       do disco
         │             │             │             │
         ▼             ▼             ▼             ▼
      SKIP        ATUALIZAR     ADICIONAR     REMOVER
    (nada)        (reprocessa)   (indexa)     (deleta)
```

---

## 2. Pesquisa

### Definição de Critérios

```
┌────────────────────────────────────────────┐
│ Termos Positivos (DEVE conter todos):      │
│ ┌────────────────────────────────────────┐ │
│ │ LONA, TARPAULIN, 8X10                  │ │
│ └────────────────────────────────────────┘ │
│                                            │
│ Termos Negativos (NÃO DEVE conter):        │
│ ┌────────────────────────────────────────┐ │
│ │ ORÇAMENTO, CANCELADO                   │ │
│ └────────────────────────────────────────┘ │
│                                            │
│ Tipo de Busca:                             │
│ ○ Simples    ● Profunda                    │
└────────────────────────────────────────────┘
```

### Busca Simples

```
Critérios de busca
         │
         ▼
┌─────────────────────┐
│  Query FTS5         │
│  termo1 AND termo2  │
│  NOT termo_negativo │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Arquivos que       │
│  satisfazem         │
│  critérios          │
└─────────────────────┘
```

### Busca Profunda

```
Critérios de busca
         │
         ▼
┌─────────────────────┐
│  Busca Simples      │
│  (arquivos match)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Coletar pastas     │
│  dos resultados     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Expandir: buscar   │
│  todos arquivos     │
│  nessas pastas      │
│  e subpastas        │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  União de           │
│  resultados         │
│  (sem duplicatas)   │
└─────────────────────┘
```

---

## 3. Análise com IA

```
Resultado da Busca
(lista de arquivos)
         │
         ▼
┌─────────────────────┐
│  Preparar dados     │
│  - nome             │
│  - conteúdo         │
│  - pasta            │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Montar prompt      │
│  com contexto e     │
│  instruções         │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Enviar para        │
│  API Claude         │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Receber JSON       │
│  estruturado        │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Dados de pedidos:  │
│  - número           │
│  - data             │
│  - cliente          │
│  - itens            │
│  - valores          │
└─────────────────────┘
```

---

## 4. Relatório

### Exibição

```
┌─────────────────────────────────────────────────────────┐
│                 RELATÓRIO DE PEDIDOS                    │
├─────────────────────────────────────────────────────────┤
│ Cabeçalho: critérios, data geração                      │
├─────────────────────────────────────────────────────────┤
│ PEDIDO 1 (data mais recente)                            │
│   ★ Itens localizados (match com busca)                 │
│   • Outros itens do pedido                              │
├─────────────────────────────────────────────────────────┤
│ PEDIDO 2                                                │
│   ★ Itens localizados                                   │
│   • Outros itens                                        │
├─────────────────────────────────────────────────────────┤
│ ...                                                     │
└─────────────────────────────────────────────────────────┘
```

### Ações Disponíveis

```
┌────────────────────┐
│  Aba Relatório     │
│  ├── Ver scroll    │
│  └── Exportar Word │
├────────────────────┤
│  Aba Arquivos      │
│  ├── Abrir arquivo │
│  ├── Abrir pasta   │
│  ├── Selecionar    │
│  ├── Zipar         │
│  └── Excluir       │
└────────────────────┘
```

---

## 5. Ciclo Completo

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   ┌──────────┐                                                  │
│   │ INDEXAR  │◄─────────────────────────────────┐               │
│   └────┬─────┘                                  │               │
│        │                                        │               │
│        ▼                                        │               │
│   ┌──────────┐     ┌──────────┐     ┌──────────┴─────┐         │
│   │ PESQUISAR│────>│ ANALISAR │────>│   RELATÓRIO    │         │
│   └────┬─────┘     │   (IA)   │     │   + AÇÕES      │         │
│        │           └──────────┘     └────────────────┘         │
│        │                                                        │
│        ▼                                                        │
│   ┌──────────┐                                                  │
│   │  SALVAR  │ (pesquisa para reutilizar)                       │
│   │ PESQUISA │                                                  │
│   └──────────┘                                                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

Versão 2.0 - Janeiro 2025
