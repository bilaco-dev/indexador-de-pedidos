# Guia de Instalação

## Requisitos do Sistema

### Requisitos Mínimos

- **Sistema Operacional:** Windows 7+, Linux (qualquer distro recente), macOS 10.12+
- **Python:** 3.8 ou superior
- **RAM:** 2 GB mínimo (4 GB recomendado)
- **Espaço em Disco:** 500 MB para o sistema + espaço para banco de dados
- **Permissões:** Leitura nas pastas a serem indexadas

### Requisitos Recomendados

- **Python:** 3.10 ou 3.11
- **RAM:** 8 GB (para grandes volumes)
- **Disco:** SSD para melhor performance
- **CPU:** Multi-core (paralelização futura)

## Instalação no Windows

### Passo 1: Verificar Python

Abra o Prompt de Comando (cmd) ou PowerShell:

```powershell
python --version
```

Deve mostrar algo como: `Python 3.10.x`

**Se não tiver Python instalado:**
1. Baixe em: https://www.python.org/downloads/
2. Durante instalação, marque: **"Add Python to PATH"**
3. Reinicie o terminal após instalação

### Passo 2: Baixar o Projeto

**Opção A - Com Git:**
```powershell
git clone https://github.com/seu-usuario/indexador-de-pedidos.git
cd indexador-de-pedidos
```

**Opção B - Download ZIP:**
1. Baixe o ZIP do repositório
2. Extraia para uma pasta (ex: `C:\indexador-de-pedidos`)
3. Abra terminal nessa pasta

### Passo 3: Criar Ambiente Virtual

```powershell
python -m venv venv
```

### Passo 4: Ativar Ambiente Virtual

```powershell
venv\Scripts\activate
```

Você verá `(venv)` no início da linha do terminal.

### Passo 5: Instalar Dependências

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

Isso vai instalar:
- SQLAlchemy (banco de dados)
- pdfplumber e PyPDF2 (PDFs)
- openpyxl e pandas (Excel)
- click e rich (interface CLI)
- E outras dependências

**Tempo estimado:** 2-5 minutos dependendo da internet.

### Passo 6: Testar Instalação

```powershell
python cli.py --help
```

Deve mostrar a ajuda do CLI.

```powershell
python cli.py estatisticas
```

Deve mostrar estatísticas (tudo zerado se primeira vez).

**✅ Se ambos comandos funcionaram, instalação OK!**

## Instalação no Linux/macOS

### Passo 1: Verificar Python

```bash
python3 --version
```

Deve ser 3.8+.

**Se não tiver:**

Ubuntu/Debian:
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

macOS (com Homebrew):
```bash
brew install python@3.10
```

### Passo 2: Baixar Projeto

```bash
git clone https://github.com/seu-usuario/indexador-de-pedidos.git
cd indexador-de-pedidos
```

### Passo 3: Criar Ambiente Virtual

```bash
python3 -m venv venv
```

### Passo 4: Ativar Ambiente Virtual

```bash
source venv/bin/activate
```

### Passo 5: Instalar Dependências

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Passo 6: Testar Instalação

```bash
python cli.py --help
python cli.py estatisticas
```

**✅ Pronto!**

## Problemas Comuns e Soluções

### Erro: "python não é reconhecido"

**Windows:**
- Python não está no PATH
- Reinstale marcando "Add to PATH"
- Ou use caminho completo: `C:\Python310\python.exe`

**Linux:**
- Use `python3` ao invés de `python`

### Erro ao instalar pdfplumber

**Solução 1:**
```bash
pip install --upgrade pip setuptools wheel
pip install pdfplumber
```

**Solução 2 (Windows):**
- Pode precisar de Visual C++ Build Tools
- Baixe em: https://visualstudio.microsoft.com/visual-cpp-build-tools/

### Erro: "Permission denied"

**Linux/macOS:**
```bash
# Não use sudo com pip
# Use venv como mostrado acima
```

### Erro: "No module named 'sqlite3'"

Python foi compilado sem SQLite (raro).

**Ubuntu/Debian:**
```bash
sudo apt install libsqlite3-dev
# Recompilar Python
```

**Alternativa:**
- Use Python instalado via apt/brew
- Evite compilação manual sem SQLite

### ImportError após instalação

```bash
# Certifique-se que venv está ativado
# Reinstale dependências
pip install --force-reinstall -r requirements.txt
```

## Configuração Inicial (Opcional)

### Configurar API da Anthropic (Futuro)

1. Copie o arquivo de configuração exemplo:
```bash
cp config/config.example.yaml config/config.yaml
```

2. Edite `config/config.yaml`:
```yaml
anthropic:
  api_key: "sk-ant-sua-chave-aqui"
  model: "claude-3-5-sonnet-20241022"
```

3. **IMPORTANTE:** Nunca commite este arquivo (já está em .gitignore)

### Definir Banco de Dados Alternativo

Por padrão: `data/indexador.db`

Para mudar:
```python
from src.indexer.indexer import Indexador

indexador = Indexador(db_path='/outro/caminho/banco.db')
```

## Verificação da Instalação

Execute este script de verificação:

```python
# testar_instalacao.py
print("Testando imports...")

try:
    import sqlalchemy
    print("✓ SQLAlchemy OK")
except:
    print("✗ SQLAlchemy FALHOU")

try:
    import pdfplumber
    print("✓ pdfplumber OK")
except:
    print("✗ pdfplumber FALHOU (PyPDF2 será usado)")

try:
    import openpyxl
    print("✓ openpyxl OK")
except:
    print("✗ openpyxl FALHOU")

try:
    import pandas
    print("✓ pandas OK")
except:
    print("✗ pandas FALHOU")

try:
    from src.indexer.indexer import Indexador
    indexador = Indexador()
    print("✓ Indexador OK")
    print(f"✓ Banco criado: {indexador.db_path}")
except Exception as e:
    print(f"✗ Indexador FALHOU: {e}")

print("\nInstalação completa!")
```

Execute:
```bash
python testar_instalacao.py
```

## Atualização

Para atualizar o sistema:

```bash
# Ativar venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate      # Windows

# Puxar atualizações
git pull origin main

# Atualizar dependências
pip install --upgrade -r requirements.txt
```

## Desinstalação

Para remover completamente:

```bash
# 1. Fazer backup do banco (se necessário)
cp data/indexador.db ~/backup/

# 2. Desativar venv (se ativo)
deactivate

# 3. Deletar pasta do projeto
rm -rf indexador-de-pedidos  # Linux/macOS
# ou deletar manualmente no Windows
```

## Próximos Passos

Após instalação bem-sucedida:

1. [Primeiros Passos](02-primeiros-passos.md) - Crie sua primeira indexação
2. [Guia do CLI](03-cli.md) - Aprenda todos os comandos
3. [Exemplos Práticos](../exemplos/01-casos-de-uso.md) - Casos reais de uso

## Suporte

Se encontrar problemas:

1. Consulte [Troubleshooting](06-troubleshooting.md)
2. Abra uma issue no GitHub
3. Entre em contato com a equipe
