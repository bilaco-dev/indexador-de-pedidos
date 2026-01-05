# Princípios Fundamentais do Sistema

## Visão Geral

O Sistema de Indexação de Pedidos foi projetado com uma filosofia específica que o diferencia de sistemas convencionais de organização de arquivos.

## Princípio #1: Separação Total entre Indexação e Decisão

### O Problema Tradicional

Sistemas convencionais normalmente:
- Movem arquivos para pastas baseado em regras rígidas
- Renomeiam arquivos automaticamente
- Tomam decisões irreversíveis sem supervisão humana
- Partem do pressuposto que "pastas = verdade"

### Nossa Abordagem

```
Indexar ≠ Classificar ≠ Mover
```

**O sistema:**
- **Apenas lê** os arquivos originais
- **Nunca move** ou renomeia nada
- **Cria um índice** em banco de dados separado
- **Permite explorar** sem alterar a fonte

**Benefícios:**
- Zero risco de perda de dados
- Pode ser executado em arquivos somente-leitura
- Permite testar hipóteses sem comprometimento
- Reversível a qualquer momento

## Princípio #2: Tudo é Reversível e Auditável

### Nenhuma Decisão Destrutiva

Toda operação no sistema é reversível:

| Operação | Reversível? | Como? |
|----------|-------------|-------|
| Indexar pasta | ✅ Sim | Deletar indexação |
| Buscar termos | ✅ Sim | Operação apenas de leitura |
| Criar pesquisa salva | ✅ Sim | Deletar pesquisa |
| Gerar relatório | ✅ Sim | Deletar relatório |

### Auditabilidade Completa

Cada ação deixa rastro:
- Quando foi indexado?
- Quais arquivos foram encontrados?
- Que conteúdo foi extraído?
- Quais buscas foram feitas?
- Que resultados foram obtidos?

```python
# Exemplo: Auditoria de indexação
indexacao = indexador.obter_indexacao(1)
print(f"Criada em: {indexacao['data_criacao']}")
print(f"Pasta: {indexacao['pasta_raiz']}")
print(f"Total arquivos: {indexacao['total_arquivos']}")
print(f"Status: {indexacao['status']}")
```

## Princípio #3: Modelo Orientado a Evidências

### Arquivos São Evidências, Não Verdades

```
Arquivo → Evidência → Hipótese → Pedido Consolidado
```

**Conceito Central:**
- Um arquivo PDF não É um pedido
- Um arquivo PDF CONTÉM evidências de um possível pedido
- Múltiplos arquivos podem contribuir para O MESMO pedido
- Um arquivo pode conter evidências de MÚLTIPLOS pedidos

### Exemplo Prático

```
Estrutura de pastas tradicional (problemática):
📁 Pedidos/
  📁 Pedido_123/
    📄 orcamento.pdf
    📄 nota_fiscal.pdf

Problema: E se o orcamento.pdf mencionar 3 pedidos diferentes?
```

**Nossa abordagem:**

```python
# Arquivo pode gerar múltiplas evidências
arquivo = "orcamento_multiplos_produtos.xlsx"

evidencias = [
    {
        'arquivo': arquivo,
        'linha': 5,
        'produto': 'LONA PRETA',
        'valor': 450.00,
        'cliente': 'Cliente A'
    },
    {
        'arquivo': arquivo,
        'linha': 12,
        'produto': 'TARPAULIN',
        'valor': 120.00,
        'cliente': 'Cliente B'
    }
]
```

Cada evidência é independente e pode ser agrupada diferentemente.

## Princípio #4: Sistema Exploratório

### Usuário no Controle

O sistema é uma ferramenta de **exploração**, não de **automação cega**.

**Filosofia:**
- Fornecer informação, não tomar decisões
- Permitir hipóteses e testes
- Mostrar por que algo foi encontrado
- Deixar o usuário decidir a interpretação final

### Fluxo Exploratório

```
1. Indexar documentos históricos
2. Fazer buscas exploratórias
3. Analisar resultados
4. Refinar critérios
5. Repetir até satisfeito
6. [Futuro] Consolidar em pedidos
```

### Exemplo de Exploração

```bash
# Hipótese 1: Buscar por produto
$ python cli.py buscar "LONA PRETA"
# Resultado: 47 arquivos encontrados

# Hipótese 2: Refinar por cliente
$ python cli.py buscar "LONA PRETA" --filtro "RURAL MAKRO"
# Resultado: 12 arquivos encontrados

# Hipótese 3: Excluir orçamentos
$ python cli.py buscar "LONA PRETA NOT ORÇAMENTO"
# Resultado: 8 arquivos encontrados

# Agora sim, temos algo relevante!
```

## Princípio #5: Local-First

### Sem Dependências Externas

**Totalmente local:**
- Banco de dados SQLite embutido
- Processamento 100% na máquina local
- Nenhuma conexão de rede necessária
- Nenhum upload de dados sensíveis

**Benefícios:**
- Privacidade total
- Funciona offline
- Sem custos de API (na fase atual)
- Sem limites de volume
- Performance previsível

### Portabilidade

Todo o sistema está em:
```
indexador-de-pedidos/
├── src/              # Código
└── data/
    └── indexador.db  # TUDO está aqui
```

**Para fazer backup:**
```bash
cp data/indexador.db backup/indexador_2024-01-05.db
```

**Para compartilhar:**
```bash
zip -r sistema.zip data/ src/ cli.py requirements.txt
```

## Princípio #6: Evolutivo e Extensível

### Preparado para o Futuro

O sistema foi desenhado em **camadas independentes**:

```
┌─────────────────────────────────┐
│  Camada 4: Interface (GUI/CLI)  │
├─────────────────────────────────┤
│  Camada 3: Análise (IA)         │  ← Futuro
├─────────────────────────────────┤
│  Camada 2: Busca (FTS5)         │  ← Atual
├─────────────────────────────────┤
│  Camada 1: Indexação            │  ← Atual
└─────────────────────────────────┘
```

**Adicionar IA não requer refazer camada 1 ou 2.**

### Extensibilidade

Fácil adicionar:
- Novos tipos de arquivo (novos extractors)
- Novos tipos de busca (novos engines)
- Novas interfaces (GUI, web, API REST)
- Novos tipos de análise (IA, ML, regras)

```python
# Adicionar suporte a novo formato
class DocxExtractor(BaseExtractor):
    def pode_processar(self, file_path):
        return file_path.endswith('.docx')

    def extrair(self, file_path):
        # Implementação
        pass

# Registrar no factory
factory.adicionar_extractor(DocxExtractor())
```

## Princípio #7: Transparência Total

### Sempre Explicar "Por Quê"

Cada resultado mostra:
- Por que foi encontrado?
- Onde foi encontrado?
- Que trecho continha o termo?
- Que contexto (pasta, hierarquia)?

```python
resultado = {
    'arquivo': 'orcamento.pdf',
    'caminho': '/2024/Jan/Fornecedor_A/orcamento.pdf',
    'hierarquia': ['2024', 'Jan', 'Fornecedor_A'],
    'snippet': '...LONA PRETA 8x10 - R$ 450,00...',
    'rank': 0.92  # Relevância
}
```

**Nunca uma "caixa preta".**

## Comparação: Antes vs Depois

### Sistema Tradicional (Organizador de Pastas)

```
❌ Move arquivos automaticamente
❌ Renomeia arquivos
❌ Perde contexto original
❌ Difícil reverter
❌ Assume que estrutura de pastas = verdade
❌ Decisões rígidas e programadas
```

### Nosso Sistema (Indexador Exploratório)

```
✅ Nunca move arquivos
✅ Preserva nomes originais
✅ Captura TODO o contexto (hierarquia completa)
✅ Totalmente reversível
✅ Evidências → Hipóteses → Consolidação
✅ Flexível, exploratório, orientado pelo usuário
```

## Próximos Passos

Agora que você entende os princípios, veja:
- [Modelo de Dados Conceitual](02-modelo-de-dados.md)
- [Fluxo de Trabalho](03-fluxo-de-trabalho.md)
- [Visão Geral da Arquitetura](../arquitetura/01-visao-geral.md)
