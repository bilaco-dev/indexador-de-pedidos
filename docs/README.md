# Documentação - Indexador de Pedidos v2.0

Sistema de indexação inteligente e análise de pedidos comerciais com IA.

## Índice

### 📚 Conceitos
- [Visão Geral do Sistema](conceitos/01-visao-geral.md)
- [Fluxo de Trabalho](conceitos/02-fluxo-trabalho.md)
- [Tipos de Busca](conceitos/03-tipos-busca.md)

### 🏗️ Arquitetura
- [Arquitetura Geral](arquitetura/01-arquitetura.md)
- [Modelo de Dados](arquitetura/02-modelo-dados.md)
- [Integração com IA](arquitetura/03-integracao-ia.md)

### 📖 Guias
- [Instalação](guias/01-instalacao.md)
- [Primeiros Passos](guias/02-primeiros-passos.md)
- [Manual do Usuário](guias/03-manual-usuario.md)

### 🔧 API
- [Indexador](api/01-indexador.md)
- [Motor de Busca](api/02-busca.md)
- [Analisador IA](api/03-analisador-ia.md)
- [Gerador de Relatórios](api/04-relatorios.md)

---

## Início Rápido

### O que é este sistema?

O Indexador de Pedidos é uma ferramenta que:

1. **Indexa** documentos comerciais (PDF, Excel, Word, TXT, XML)
2. **Busca** por termos específicos (produtos, clientes, códigos)
3. **Analisa** com IA para extrair dados estruturados
4. **Gera relatórios** organizados por pedido

### Fluxo básico

```
Indexar Pastas → Definir Pesquisa → Executar Busca → Analisar com IA → Ver Relatório
```

### Principais funcionalidades

| Funcionalidade | Descrição |
|----------------|-----------|
| **Indexação inteligente** | Cache de duplicatas, resync incremental |
| **Busca simples** | Arquivos que contêm os termos |
| **Busca profunda** | Busca simples + arquivos relacionados nas mesmas pastas |
| **Análise com IA** | Extração automática de dados de pedidos |
| **Relatório visual** | Agrupado por pedido, com imagens |
| **Exportação Word** | Relatório formatado em .docx |
| **Gestão de arquivos** | Abrir, zipar, excluir arquivos encontrados |

---

## Perguntas Frequentes

**P: O sistema move meus arquivos?**  
R: Não. A indexação é 100% não-destrutiva. Seus arquivos permanecem onde estão. As únicas operações que modificam arquivos são explicitamente solicitadas pelo usuário (excluir, zipar) após a análise.

**P: Como funciona o cache de duplicatas?**  
R: O sistema calcula um hash (SHA256) de cada arquivo. Se dois arquivos têm o mesmo hash, o conteúdo é extraído apenas uma vez e reutilizado.

**P: Qual a diferença entre Busca Simples e Profunda?**  
R: A Busca Simples retorna apenas arquivos que contêm os termos buscados. A Busca Profunda inclui também todos os outros arquivos nas mesmas pastas e subpastas dos resultados.

**P: Preciso de internet para usar?**  
R: A indexação e busca funcionam 100% offline. A análise com IA requer conexão com a API do Claude (Anthropic).

**P: Quais formatos são suportados?**  
R: PDF, XLSX, XLS, DOCX, TXT, CSV, XML, HTML, LOG.

---

## Contato

**Desenvolvido por:** Eduardo Pinheiro  
**Site:** https://meubio.site/eduardopinheiro

---

Versão 2.0 - Janeiro 2025
