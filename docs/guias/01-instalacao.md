# Instalação

## Requisitos

- Python 3.10 ou superior
- Windows 10/11 (principal), Linux/Mac (compatível)
- 4GB RAM mínimo
- Conexão com internet (apenas para análise com IA)

---

## Instalação Rápida

### 1. Clone ou baixe o repositório

```bash
git clone <url-do-repositorio>
cd indexador-de-pedidos
```

### 2. Crie um ambiente virtual

```bash
python -m venv venv
```

### 3. Ative o ambiente

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

### 5. Configure a API da Anthropic (opcional)

Para usar análise com IA, você precisa de uma chave da API do Claude.

Crie um arquivo `.env` na raiz do projeto:

```
ANTHROPIC_API_KEY=sua-chave-aqui
```

Ou defina a variável de ambiente diretamente:

**Windows:**
```bash
set ANTHROPIC_API_KEY=sua-chave-aqui
```

**Linux/Mac:**
```bash
export ANTHROPIC_API_KEY=sua-chave-aqui
```

### 6. Execute

```bash
python gui.py
```

---

## Estrutura de Arquivos Criados

Após a primeira execução, o sistema cria:

```
indexador-de-pedidos/
├── data/
│   └── indexador.db    # Banco de dados SQLite
└── ...
```

O banco de dados contém todo o índice. Para resetar, basta deletar este arquivo.

---

## Executável (Windows)

Para criar um executável standalone:

```bash
pip install pyinstaller
pyinstaller IndexadorPedidos.spec
```

O executável será criado em `dist/IndexadorPedidos.exe`.

---

## Verificação da Instalação

Execute o teste básico:

```bash
python -c "from src.database.models import inicializar_banco; inicializar_banco(); print('OK')"
```

Se imprimir "OK", a instalação está correta.

---

## Problemas Comuns

### Erro: "No module named PyQt6"

```bash
pip install PyQt6
```

### Erro: "No module named anthropic"

```bash
pip install anthropic
```

### Erro de permissão ao criar banco

Verifique se a pasta `data/` existe e tem permissão de escrita:

```bash
mkdir data
```

### Interface não abre / fecha imediatamente

Execute com log de erros:

```bash
python gui.py 2>&1 | tee log.txt
```

Verifique o arquivo `log.txt` para detalhes do erro.

---

## Próximos Passos

Após a instalação, consulte:

- [Primeiros Passos](02-primeiros-passos.md) - Tutorial inicial
- [Manual do Usuário](03-manual-usuario.md) - Guia completo

---

Versão 2.0 - Janeiro 2025
