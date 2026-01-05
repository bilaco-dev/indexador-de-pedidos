# Guia da Interface Grafica (GUI)

Este guia explica como usar a interface grafica desktop do Indexador de Pedidos.

## Iniciando a Aplicacao

### Via Executavel (Recomendado)

1. Localize `IndexadorPedidos.exe` na pasta `dist/`
2. Copie para qualquer pasta desejada
3. Execute com duplo-clique

O banco de dados sera criado automaticamente em `data/indexador.db` no mesmo diretorio do executavel.

### Via Python

```bash
python gui.py
```

## Visao Geral da Interface

```
+------------------+----------------------------------------+
|  INDEXACOES      |  [Campo de Busca] [Buscar] [Construtor]|
|  + Nova...       |  [Salvar]                              |
|  - Pedidos 2024  |----------------------------------------|
|  - Orcamentos    |  RESULTADOS (45)                       |
|                  |  +----------------------------------+  |
|  PESQUISAS       |  | [PDF] arquivo1.pdf               |  |
|  - Lonas (5x)    |  | C:/Docs/.../arquivo1.pdf         |  |
|  - Fornecedores  |  | ...texto com termo destacado...  |  |
|                  |  | [Abrir] [Detalhes]               |  |
+------------------+----------------------------------------+
| BD: 3 indexacoes | 1500 arquivos  | 45 resultados (0.05s) |
+---------------------------------------------------------------+
```

## Painel Esquerdo

### Lista de Indexacoes

Mostra todas as pastas indexadas com:
- Nome da pasta raiz
- Data de criacao
- Quantidade de arquivos

**Acoes disponiveis (clique direito):**
- **Filtrar busca**: Limita buscas a esta indexacao
- **Reindexar**: Cria nova indexacao da mesma pasta
- **Deletar**: Remove indexacao e todos os dados

### Pesquisas Salvas

Mostra queries salvas com contador de execucoes.

**Acoes disponiveis (clique direito):**
- **Executar**: Roda a pesquisa
- **Editar**: Modifica nome/descricao
- **Duplicar**: Cria copia para modificar
- **Deletar**: Remove a pesquisa

## Painel Direito

### Campo de Busca

Digite termos de busca usando a sintaxe FTS5:

| Operador | Exemplo | Descricao |
|----------|---------|-----------|
| Termo | `LONA` | Busca simples |
| AND | `LONA AND PRETA` | Ambos termos obrigatorios |
| OR | `LONA OR TARPAULIN` | Qualquer termo |
| NOT | `LONA NOT ORCAMENTO` | Exclui termo |
| Frase | `"LONA PRETA 8X10"` | Sequencia exata |
| Grupo | `(A OR B) AND C` | Agrupa condicoes |

Pressione **Enter** ou clique **Buscar** para executar.

### Botao Construtor

Abre o construtor visual de queries:

1. Clique em **Construtor**
2. Adicione termos com os botoes **+ Termo** ou **+ Grupo**
3. Selecione o operador (AND/OR/NOT)
4. Clique **Aplicar** para usar a query

O construtor converte automaticamente para texto FTS5.

### Botao Salvar

Salva a pesquisa atual para reutilizacao:

1. Execute uma busca
2. Clique **Salvar**
3. Digite um nome descritivo
4. Opcionalmente adicione descricao
5. Clique **Salvar**

A pesquisa aparecera no painel esquerdo.

### Lista de Resultados

Cada resultado mostra:
- **Icone**: Tipo de arquivo (PDF, Excel, etc.)
- **Nome**: Nome do arquivo
- **Caminho**: Localizacao completa
- **Snippet**: Trecho com termo destacado

**Botoes de cada resultado:**
- **Abrir**: Abre o arquivo no aplicativo padrao
- **Detalhes**: Mostra informacoes completas

### Dialogo de Detalhes

Ao clicar em **Detalhes**, voce ve:
- Nome e icone do arquivo
- Caminho completo (copiavel)
- Pasta pai
- Hierarquia de pastas
- Relevancia (rank)
- Trecho encontrado

**Botoes:**
- **Abrir Pasta**: Abre o Explorer na pasta
- **Abrir Arquivo**: Abre o arquivo

## Menu Principal

### Arquivo

| Item | Atalho | Acao |
|------|--------|------|
| Nova Indexacao | Ctrl+N | Inicia wizard de indexacao |
| Exportar Resultados | Ctrl+E | Salva resultados em CSV |
| Sair | Ctrl+Q | Fecha a aplicacao |

### Editar

| Item | Atalho | Acao |
|------|--------|------|
| Salvar Pesquisa | Ctrl+S | Salva busca atual |

### Ver

| Item | Atalho | Acao |
|------|--------|------|
| Construtor de Pesquisa | Ctrl+B | Abre query builder |

### Ajuda

| Item | Acao |
|------|------|
| Sobre | Informacoes da versao |

## Atalhos de Teclado

| Atalho | Acao |
|--------|------|
| Ctrl+N | Nova indexacao |
| Ctrl+F | Foco no campo de busca |
| F3 | Foco no campo de busca |
| F5 | Re-executar ultima busca |
| Escape | Limpar campo de busca |
| Ctrl+S | Salvar pesquisa atual |
| Ctrl+B | Abrir construtor visual |
| Ctrl+E | Exportar para CSV |
| Ctrl+Q | Sair |
| Enter | Executar busca (no campo) |

## Fluxo de Trabalho Tipico

### 1. Primeira Indexacao

1. Abra a aplicacao
2. Menu **Arquivo > Nova Indexacao** (ou Ctrl+N)
3. Clique **Selecionar Pasta**
4. Escolha a pasta com documentos
5. Clique **Iniciar**
6. Aguarde a barra de progresso
7. Clique **Fechar** ao terminar

### 2. Busca Simples

1. Digite no campo de busca: `LONA PRETA`
2. Pressione Enter
3. Veja os resultados com trechos destacados
4. Clique **Abrir** para ver o arquivo

### 3. Busca Avancada

1. Clique **Construtor**
2. Adicione termo: `LONA`
3. Clique **+ Termo**, adicione: `PRETA`
4. Mude operador para **AND**
5. Clique **+ Termo**, adicione: `ORCAMENTO`
6. Mude ultimo operador para **NOT**
7. Clique **Aplicar**
8. Resultado: `LONA AND PRETA NOT ORCAMENTO`

### 4. Salvar Pesquisa

1. Execute uma busca util
2. Clique **Salvar**
3. Nome: "Lonas pretas sem orcamento"
4. Clique **Salvar**
5. A pesquisa aparece no painel esquerdo

### 5. Exportar Resultados

1. Execute uma busca
2. Menu **Arquivo > Exportar Resultados** (ou Ctrl+E)
3. Escolha local e nome do arquivo
4. Clique **Salvar**
5. Abra o CSV no Excel

## Barra de Status

A barra inferior mostra:

**Lado esquerdo:**
- Numero de indexacoes no banco
- Total de arquivos indexados

**Lado direito:**
- Quantidade de resultados
- Tempo de busca

**Mensagens temporarias:**
- Confirmacoes de acoes (5 segundos)

## Dicas e Truques

### Busca Eficiente

- Use AND para resultados mais precisos
- Use OR para busca ampla
- Use NOT para excluir ruido
- Use frases exatas entre aspas

### Organizacao

- Crie pesquisas salvas para buscas frequentes
- Use nomes descritivos nas pesquisas
- Agrupe indexacoes por projeto/periodo

### Performance

- Indexe pastas menores para testes iniciais
- Use filtro de indexacao para buscas focadas
- Evite termos muito curtos (1-2 letras)

## Resolucao de Problemas

### Busca nao retorna resultados

- Verifique ortografia
- Tente termos mais simples
- Verifique se a indexacao foi concluida
- Remova filtro de indexacao

### Arquivo nao abre

- Verifique se o arquivo ainda existe
- Verifique permissoes
- Tente "Abrir Pasta" e navegue manualmente

### Interface lenta

- Reduza limite de resultados
- Feche outras aplicacoes
- Considere recriar o banco de dados

### Executavel nao inicia

- Verifique se antivirus nao bloqueou
- Execute como administrador
- Verifique se pasta tem permissao de escrita
