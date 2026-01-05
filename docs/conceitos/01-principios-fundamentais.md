# Princípios Fundamentais

## Filosofia do Sistema

O Indexador de Pedidos foi projetado com princípios claros que guiam todas as decisões de implementação.

### 1. Não-Destrutivo por Padrão

**O sistema NUNCA move, renomeia ou altera arquivos durante a indexação.**

- A indexação é uma operação de leitura
- O índice é uma cópia do conteúdo, não uma referência destrutiva
- Operações destrutivas (excluir, zipar) são features separadas, sob comando explícito do usuário

### 2. Indexação Inteligente

**Evitar trabalho redundante sempre que possível.**

- Hash SHA256 identifica arquivos únicos
- Cache de conteúdo: se o hash já existe, reutiliza extração anterior
- Resync incremental: só processa diferenças

### 3. Busca em Dois Níveis

**Busca Simples:** Retorna exatamente o que você pediu.
- Arquivos cujo conteúdo contém os termos positivos
- Excluindo arquivos com termos negativos

**Busca Profunda:** Retorna contexto completo.
- Busca simples + todos arquivos nas mesmas pastas
- Útil para ver pedidos completos (proforma + fotos + packing list)

### 4. IA como Parser

**A Inteligência Artificial não é o motor de busca, é o formatador.**

- FTS5 (SQLite) faz a busca rápida
- IA recebe o conjunto filtrado e extrai dados estruturados
- Resultado: dados de pedidos organizados, não lista de arquivos

### 5. Transparência

**O usuário sempre sabe o que está acontecendo.**

- Progress bars em operações longas
- Status bar com estatísticas
- Relatório mostra quais arquivos originaram cada dado

### 6. Local-First

**Seus dados ficam no seu computador.**

- Banco SQLite local
- Única comunicação externa: API de IA (opcional)
- Funciona offline (exceto análise IA)

---

## Modelo Conceitual

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  ARQUIVOS   │────>│   ÍNDICE    │────>│   BUSCA     │
│  (pastas)   │     │  (SQLite)   │     │ (FTS5)      │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                                               ▼
                                        ┌─────────────┐
                                        │     IA      │
                                        │  (Claude)   │
                                        └──────┬──────┘
                                               │
                                               ▼
                                        ┌─────────────┐
                                        │ RELATÓRIO   │
                                        │ estruturado │
                                        └─────────────┘
```

---

## Diferença para Outros Sistemas

| Aspecto | Organizadores | Este Sistema |
|---------|---------------|--------------|
| Move arquivos? | Sim | Não |
| Cria pastas? | Sim | Não |
| Requer IA para busca? | Às vezes | Não |
| IA para quê? | Classificação | Extração de dados |
| Resultado | Arquivos organizados | Relatório estruturado |

---

## Quando Usar

✅ **Use este sistema quando:**
- Tem muitos documentos espalhados
- Precisa encontrar informações específicas (produto, cliente, código)
- Quer ver dados consolidados de pedidos
- Precisa gerar relatórios

❌ **NÃO use este sistema quando:**
- Quer organizar fisicamente seus arquivos
- Precisa de OCR (PDFs escaneados sem texto)
- Quer editar os documentos

---

Versão 2.0 - Janeiro 2025
