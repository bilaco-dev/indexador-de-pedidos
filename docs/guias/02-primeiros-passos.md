# Primeiros Passos

Este guia vai te ajudar a usar o Indexador de Pedidos pela primeira vez.

---

## 1. Abra o aplicativo

```bash
python gui.py
```

A janela principal abrirá maximizada.

---

## 2. Crie sua primeira indexação

1. No painel esquerdo, clique em **[+ Nova]**
2. Selecione uma pasta que contenha seus documentos (PDFs, planilhas, etc.)
3. Aguarde a indexação completar (barra de progresso)

**Dica:** Comece com uma pasta pequena (100-500 arquivos) para testar.

---

## 3. Faça sua primeira busca

### Defina os termos positivos

No campo "Termos que DEVEM estar presentes", digite palavras-chave separadas por vírgula:

```
LONA, TARPAULIN
```

### Defina os termos negativos (opcional)

No campo "Termos que NÃO DEVEM estar presentes":

```
ORÇAMENTO
```

### Escolha o tipo de busca

- **Simples**: Só arquivos que contêm os termos
- **Profunda**: Inclui outros arquivos nas mesmas pastas

### Execute

Clique em **[🔍 Buscar]**

---

## 4. Veja os resultados

### Aba "Relatório"

A IA analisa os arquivos e apresenta:

- Pedidos identificados (ordenados por data)
- Itens que você buscou (destacados)
- Outros itens do mesmo pedido
- Valores e totais

### Aba "Arquivos"

Estrutura de pastas onde os arquivos foram encontrados:

- Clique no nome para abrir o arquivo
- Use checkboxes para selecionar múltiplos
- Botões para zipar ou excluir

---

## 5. Salve sua pesquisa

Se quiser reutilizar esses critérios:

1. Clique em **[💾 Salvar Pesquisa]**
2. Dê um nome descritivo
3. A pesquisa aparecerá no painel esquerdo

Para executar novamente, basta clicar na pesquisa salva.

---

## 6. Exporte o relatório

Clique em **[📄 Exportar Word]** para gerar um documento .docx formatado.

---

## Exemplo Prático

**Cenário:** Você quer encontrar todos os pedidos de lonas do cliente "RURAL MAKRO" em 2020.

1. **Indexe** a pasta `C:\Pedidos\2020`

2. **Pesquise** com:
   - Positivos: `LONA, RURAL MAKRO`
   - Negativos: `CANCELADO`
   - Tipo: Profunda

3. **Resultado:** O sistema encontra proformas, packing lists, fotos, tudo agrupado por pedido.

4. **Exporte** para Word e envie por email.

---

## Próximos Passos

- [Manual do Usuário](03-manual-usuario.md) - Guia completo de todas as funcionalidades
- [Fluxo de Trabalho](../conceitos/03-fluxo-de-trabalho.md) - Entenda como o sistema funciona

---

Versão 2.0 - Janeiro 2025
