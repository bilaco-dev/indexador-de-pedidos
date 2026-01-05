# Manual do Usuário - Indexador de Pedidos

## O que é este sistema?

O Indexador de Pedidos é uma ferramenta que ajuda você a encontrar e analisar documentos comerciais (pedidos, orçamentos, cotações, etc.) espalhados em diversas pastas do seu computador.

**O sistema NÃO move seus arquivos.** Ele apenas lê e indexa o conteúdo para facilitar buscas.

---

## Como funciona?

### Passo 1: Indexar suas pastas

Primeiro, você precisa dizer ao sistema quais pastas ele deve analisar.

1. Clique em **[+ Nova]** no painel de Indexações
2. Selecione a pasta que contém seus documentos
3. Aguarde a indexação completar

O sistema vai ler todos os arquivos suportados (PDF, Excel, Word, TXT, XML) e guardar o conteúdo em um banco de dados local para buscas rápidas.

**Dica:** Você pode indexar várias pastas diferentes. Cada uma fica independente.

---

### Passo 2: Definir sua pesquisa

Agora você pode buscar por produtos, clientes, códigos, etc.

#### Termos que DEVEM estar presentes
Digite os termos que os arquivos precisam conter. 

Exemplo: `LONA, TARPAULIN, 8X10`

Isso vai encontrar arquivos que contenham TODAS essas palavras.

#### Termos que NÃO DEVEM estar presentes
Digite os termos para excluir arquivos.

Exemplo: `ORÇAMENTO, CANCELADO`

Isso vai excluir arquivos que contenham qualquer uma dessas palavras.

---

### Passo 3: Escolher o tipo de busca

#### Busca Simples
Retorna apenas os arquivos que contêm os termos buscados.

**Use quando:** Você quer apenas os documentos específicos.

#### Busca Profunda
Retorna os arquivos que contêm os termos + todos os outros arquivos nas mesmas pastas.

**Use quando:** Você quer ver o contexto completo. Por exemplo, se encontrou uma proforma, a busca profunda também traz as fotos, packing lists e outros documentos do mesmo pedido.

---

### Passo 4: Analisar com IA

Após a busca, o sistema envia os arquivos encontrados para análise com Inteligência Artificial.

A IA lê todos os documentos e extrai automaticamente:
- Número do pedido
- Data
- Cliente e Fornecedor
- Lista de produtos com quantidades e valores
- E mais...

Você não precisa fazer nada, é automático!

---

### Passo 5: Ver o relatório

O resultado aparece em duas abas:

#### Aba "Relatório"
Mostra os pedidos organizados por data, com:
- Os itens que você buscou destacados primeiro
- Depois os outros itens do mesmo pedido
- Fotos dos produtos (quando disponíveis)
- Valores e totais

#### Aba "Arquivos"
Mostra a estrutura de pastas onde os arquivos foram encontrados:
- Clique no nome para abrir o arquivo
- Marque os checkboxes para selecionar
- Use os botões para zipar ou excluir

---

## Funcionalidades extras

### Salvar pesquisas
Você pode salvar suas pesquisas para reutilizar depois:
1. Faça uma busca
2. Clique em **[Salvar Pesquisa]**
3. Dê um nome

As pesquisas salvas aparecem no painel esquerdo. Basta clicar para executar novamente.

### Exportar para Word
Clique em **[Exportar Word]** para gerar um documento .docx formatado com todo o relatório.

### Reindexar
Se você adicionou novos arquivos nas pastas, clique em **[Reindexar]** para atualizar o índice. O sistema é inteligente: só processa arquivos novos ou modificados.

### Zipar arquivos
Na aba "Arquivos":
1. Marque os arquivos/pastas desejados
2. Clique em **[Zipar]**
3. Escolha onde salvar o ZIP

### Excluir arquivos
⚠️ **Cuidado:** Esta ação remove os arquivos do seu computador!

1. Marque os arquivos/pastas
2. Clique em **[Excluir]**
3. Confirme a exclusão

---

## Atalhos de teclado

| Atalho | Ação |
|--------|------|
| Ctrl+N | Nova indexação |
| Ctrl+P | Nova pesquisa |
| Ctrl+S | Salvar pesquisa |
| Ctrl+E | Exportar relatório |
| F5 | Atualizar |
| F1 | Ajuda |
| Ctrl+Q | Sair |

---

## Formatos suportados

| Formato | Extensões |
|---------|-----------|
| PDF | .pdf |
| Excel | .xlsx, .xls |
| Word | .docx |
| Texto | .txt, .csv, .log |
| XML | .xml, .html |

---

## Perguntas frequentes

**O sistema muda meus arquivos?**
Não. A indexação apenas lê. As únicas operações que modificam arquivos são "Excluir" e "Zipar", que você precisa executar manualmente.

**Precisa de internet?**
Só para a análise com IA. A indexação e busca funcionam 100% offline.

**Por que a busca profunda retorna mais arquivos?**
Porque ela inclui todos os arquivos nas mesmas pastas dos resultados. É útil para ver o contexto completo de um pedido.

**Posso indexar a mesma pasta duas vezes?**
Sim, mas não é necessário. Use "Reindexar" para atualizar.

**A IA vê meus dados?**
Os dados são enviados para a API do Claude (Anthropic) apenas para análise. Não são armazenados externamente.

---

## Suporte

**Desenvolvido por:** Eduardo Pinheiro  
**Contato:** https://meubio.site/eduardopinheiro

---

Versão 2.0
