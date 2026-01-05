# Documentacao - Sistema de Indexacao de Pedidos

Documentacao completa do Sistema de Indexacao de Pedidos.

## Status do Projeto: MVP Completo

O sistema esta totalmente funcional com:
- Interface grafica desktop (PyQt6)
- Executavel standalone para Windows
- Pesquisas salvas e construtor visual
- Exportacao para CSV

## Indice da Documentacao

### Guias de Uso

| Guia | Descricao |
|------|-----------|
| [Instalacao](guias/01-instalacao.md) | Como instalar e configurar |
| [Primeiros Passos](guias/02-primeiros-passos.md) | Tutorial inicial |
| [Guia do CLI](guias/03-cli.md) | Comandos de linha de comando |
| [Guia da GUI](guias/04-gui.md) | Interface grafica desktop |

### Conceitos

| Documento | Descricao |
|-----------|-----------|
| [Principios Fundamentais](conceitos/01-principios-fundamentais.md) | Filosofia do sistema |
| [Modelo de Dados](conceitos/02-modelo-de-dados.md) | Estrutura conceitual |
| [Fluxo de Trabalho](conceitos/03-fluxo-de-trabalho.md) | Como usar o sistema |

### Arquitetura

| Documento | Descricao |
|-----------|-----------|
| [Visao Geral](arquitetura/01-visao-geral.md) | Arquitetura em camadas |
| [Especificacao Tecnica MVP](especificacao-tecnica-mvp.md) | Detalhes de implementacao |

### API Reference

| Modulo | Descricao |
|--------|-----------|
| [Indexador](api/01-indexador.md) | Classe principal de indexacao |

## Inicio Rapido

### Usando o Executavel (Recomendado)

1. Baixe `IndexadorPedidos.exe` da pasta `dist/`
2. Execute com duplo-clique
3. Clique em "Nova Indexacao" no menu
4. Selecione uma pasta com documentos
5. Aguarde a indexacao
6. Use o campo de busca para encontrar conteudo

### Usando Python

```bash
# Instalar
pip install -r requirements.txt

# GUI
python gui.py

# CLI
python cli.py indexar "C:\Documentos\Pedidos"
python cli.py buscar "LONA PRETA"
```

## Funcionalidades Implementadas

### Interface Grafica (GUI)

- **Painel de Indexacoes**: Lista todas as pastas indexadas
- **Pesquisas Salvas**: Guarde queries para reutilizar
- **Campo de Busca**: Suporta AND, OR, NOT, frases
- **Construtor Visual**: Monte queries sem digitar sintaxe
- **Lista de Resultados**: Preview com snippet destacado
- **Detalhes do Arquivo**: Informacoes completas + abrir
- **Exportar CSV**: Salve resultados para Excel

### Atalhos de Teclado

| Atalho | Acao |
|--------|------|
| Ctrl+N | Nova indexacao |
| Ctrl+F / F3 | Foco na busca |
| F5 | Re-executar busca |
| Escape | Limpar busca |
| Ctrl+S | Salvar pesquisa |
| Ctrl+B | Construtor visual |
| Ctrl+E | Exportar CSV |
| Ctrl+Q | Sair |

### Tipos de Arquivo Suportados

**Extracao completa:**
- PDF (.pdf)
- Excel (.xlsx, .xls, .xlsm)
- Texto (.txt, .log, .csv, .md)
- Estruturados (.json, .xml, .html)

**Catalogacao:**
- Imagens (.jpg, .png, .gif, .bmp)

### Sintaxe de Busca

```
LONA                    # termo simples
LONA AND PRETA          # ambos termos
LONA OR TARPAULIN       # qualquer termo
LONA NOT ORCAMENTO      # excluir termo
"LONA PRETA 8X10"       # frase exata
(LONA OR TARP) AND RURAL  # agrupamento
```

## Arquitetura

```
src/
├── indexer/           # Camada 1: Indexacao
│   ├── extractors/    # PDF, Excel, TXT
│   ├── file_scanner.py
│   └── indexer.py
├── database/          # Camada 1: Persistencia
│   ├── models.py      # SQLAlchemy
│   ├── fts_search.py  # FTS5
│   └── pesquisa_repository.py
├── search/            # Camada 2: Busca
│   └── query_parser.py
└── ui/                # Camada 4: Interface
    ├── main_window.py
    ├── widgets/
    └── dialogs/
```

## Roadmap

### Implementado
- [x] Indexacao de documentos
- [x] Busca full-text FTS5
- [x] CLI completo
- [x] GUI Desktop PyQt6
- [x] Pesquisas salvas
- [x] Construtor de queries
- [x] Exportacao CSV
- [x] Executavel Windows

### Planejado
- [ ] Integracao IA (Claude API)
- [ ] OCR para PDFs escaneados
- [ ] Suporte DOCX/ODT
- [ ] Sistema de tags

## FAQ

**O sistema modifica meus arquivos?**
Nao. O sistema apenas le e indexa. Nenhuma operacao destrutiva.

**Posso indexar a mesma pasta varias vezes?**
Sim! Cada indexacao e um snapshot independente.

**Funciona offline?**
Sim, 100% local. Banco SQLite embutido.

**Como funciona a busca?**
SQLite FTS5 (Full-Text Search) com ranking de relevancia.

## Licenca

MIT License
