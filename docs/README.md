# Documentação Completa - Sistema de Indexação de Pedidos

Bem-vindo à documentação completa do Sistema de Indexação de Pedidos.

## Índice da Documentação

### 📚 Conceitos Fundamentais
- [Conceitos e Princípios do Sistema](conceitos/01-principios-fundamentais.md)
- [Modelo de Dados Conceitual](conceitos/02-modelo-de-dados.md)
- [Fluxo de Trabalho](conceitos/03-fluxo-de-trabalho.md)

### 🏗️ Arquitetura
- [Visão Geral da Arquitetura](arquitetura/01-visao-geral.md)
- [Camadas do Sistema](arquitetura/02-camadas.md)
- [Banco de Dados e Schema](arquitetura/03-banco-de-dados.md)
- [Sistema de Extractors](arquitetura/04-extractors.md)
- [Full-Text Search (FTS5)](arquitetura/05-fts5.md)

### 📖 Guias de Uso
- [Instalação](guias/01-instalacao.md)
- [Primeiros Passos](guias/02-primeiros-passos.md)
- [Guia do CLI](guias/03-cli.md)
- [Uso Programático (API Python)](guias/04-api-python.md)
- [Buscas Avançadas](guias/05-buscas-avancadas.md)
- [Troubleshooting](guias/06-troubleshooting.md)

### 🔧 API Reference
- [Classe Indexador](api/01-indexador.md)
- [Classe FullTextSearch](api/02-fts-search.md)
- [Extractors](api/03-extractors.md)
- [File Scanner](api/04-file-scanner.md)
- [Models (SQLAlchemy)](api/05-models.md)

### 💡 Exemplos Práticos
- [Casos de Uso Comuns](exemplos/01-casos-de-uso.md)
- [Indexação e Busca Básica](exemplos/02-indexacao-basica.md)
- [Buscas Complexas](exemplos/03-buscas-complexas.md)
- [Integração com Outros Sistemas](exemplos/04-integracao.md)
- [Scripts Úteis](exemplos/05-scripts-uteis.md)

### 🚀 Desenvolvimento e Contribuição
- [Guia de Desenvolvimento](guias/07-desenvolvimento.md)
- [Adicionando Novos Extractors](guias/08-novos-extractors.md)
- [Testes](guias/09-testes.md)
- [Roadmap e Futuras Features](guias/10-roadmap.md)

## Início Rápido

Se você está começando agora, recomendamos seguir esta ordem:

1. **[Conceitos Fundamentais](conceitos/01-principios-fundamentais.md)** - Entenda a filosofia do sistema
2. **[Instalação](guias/01-instalacao.md)** - Configure o ambiente
3. **[Primeiros Passos](guias/02-primeiros-passos.md)** - Crie sua primeira indexação
4. **[Guia do CLI](guias/03-cli.md)** - Aprenda os comandos principais

## Perguntas Frequentes

**P: O sistema move ou altera meus arquivos originais?**
R: Não. O sistema apenas lê e indexa. Nenhuma operação destrutiva é realizada.

**P: Posso indexar a mesma pasta múltiplas vezes?**
R: Sim! Cada indexação é um snapshot independente. Útil para comparar evolução.

**P: Quais formatos de arquivo são suportados?**
R: PDF, Excel (xlsx/xls), TXT, CSV, JSON, XML, HTML, Markdown. Imagens são catalogadas (sem extração de texto).

**P: O sistema funciona offline?**
R: Sim, 100% local. Banco SQLite embutido. A integração com IA (Claude API) é opcional e planejada para fase futura.

**P: Como funciona a busca?**
R: Usa SQLite FTS5 (Full-Text Search), extremamente rápido. Busca em conteúdo completo + nomes + caminhos.

## Contribuindo

Encontrou um erro na documentação? Tem uma sugestão?

- Abra uma issue no repositório
- Envie um pull request com melhorias
- Entre em contato através dos canais oficiais

## Licença

Este projeto está licenciado sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.
