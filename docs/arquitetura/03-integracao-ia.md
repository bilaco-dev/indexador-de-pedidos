# Integração com IA

## Visão Geral

O sistema suporta múltiplos provedores de IA para análise de documentos. O usuário configura sua própria API key e escolhe qual provedor usar.

### Provedores Suportados

| Provedor | Empresa | Modelos Principais |
|----------|---------|-------------------|
| Claude | Anthropic | claude-sonnet-4-20250514, claude-opus-4-20250514 |
| GPT | OpenAI | gpt-4o, gpt-4o-mini, gpt-4-turbo |
| Gemini | Google | gemini-1.5-pro, gemini-1.5-flash, gemini-2.0-flash |

---

## Arquitetura

### Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────────┐
│                         UI Layer                                │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              ConfiguracoesDialog                          │  │
│  │  ┌─────────────────────────────────────────────────────┐  │  │
│  │  │  Provedor: [Claude ▼]                               │  │  │
│  │  │  Modelo:   [claude-sonnet-4-20250514 ▼]             │  │  │
│  │  │  API Key:  [sk-ant-xxx...xxx]  [Testar]             │  │  │
│  │  └─────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│                       Service Layer                             │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    AIAnalyzer                             │  │
│  │   analyze(dados, config) → AnalysisResult                 │  │
│  └───────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│                      Provider Layer                             │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐   │
│  │ AnthropicProvider│ │  OpenAIProvider │ │  GeminiProvider │   │
│  │                 │ │                 │ │                 │   │
│  │ • Claude API    │ │ • OpenAI API    │ │ • Google AI API │   │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘   │
│           │                   │                   │             │
│           └───────────────────┼───────────────────┘             │
│                               │                                 │
│                    ┌──────────▼──────────┐                      │
│                    │    AIProvider       │                      │
│                    │    (Interface)      │                      │
│                    └─────────────────────┘                      │
└─────────────────────────────────────────────────────────────────┘
```

### Interface Base

```python
# src/ai/providers/base_provider.py

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class AIConfig:
    """Configuração para chamada de IA."""
    provider: str          # 'anthropic', 'openai', 'google'
    model: str             # ID do modelo
    api_key: str           # API key do usuário
    max_tokens: int = 8192
    temperature: float = 0.2

@dataclass
class AnalysisResult:
    """Resultado da análise de IA."""
    pedidos: List[dict]         # Dados estruturados extraídos
    tokens_entrada: int         # Tokens de input
    tokens_saida: int           # Tokens de output
    modelo: str                 # Modelo usado
    tempo_ms: float             # Tempo de processamento
    sucesso: bool
    erro: Optional[str] = None

class AIProvider(ABC):
    """Interface abstrata para provedores de IA."""
    
    @property
    @abstractmethod
    def id(self) -> str:
        """ID único do provider (ex: 'anthropic')."""
        pass
    
    @property
    @abstractmethod
    def nome(self) -> str:
        """Nome para exibição (ex: 'Claude (Anthropic)')."""
        pass
    
    @property
    @abstractmethod
    def url_console(self) -> str:
        """URL para obter API key."""
        pass
    
    @abstractmethod
    def modelos_disponiveis(self) -> List[dict]:
        """
        Lista de modelos suportados.
        Retorna: [{'id': 'model-id', 'nome': 'Nome Exibição', 'contexto': 128000}, ...]
        """
        pass
    
    @abstractmethod
    def testar_conexao(self, api_key: str) -> tuple[bool, str]:
        """
        Testa se a API key é válida.
        Retorna: (sucesso, mensagem)
        """
        pass
    
    @abstractmethod
    def analisar(self, arquivos: List[dict], criterios: dict, 
                 config: AIConfig) -> AnalysisResult:
        """
        Analisa conjunto de arquivos e extrai dados de pedidos.
        
        Args:
            arquivos: Lista de {'nome', 'caminho', 'conteudo', 'pasta'}
            criterios: {'termos_positivos': [...], 'termos_negativos': [...]}
            config: Configuração da chamada
            
        Returns:
            AnalysisResult com pedidos estruturados
        """
        pass
```

---

## Implementações

### Anthropic (Claude)

```python
# src/ai/providers/anthropic_provider.py

import anthropic
from .base_provider import AIProvider, AIConfig, AnalysisResult

class AnthropicProvider(AIProvider):
    
    @property
    def id(self) -> str:
        return "anthropic"
    
    @property
    def nome(self) -> str:
        return "Claude (Anthropic)"
    
    @property
    def url_console(self) -> str:
        return "https://console.anthropic.com/settings/keys"
    
    def modelos_disponiveis(self) -> list[dict]:
        return [
            {'id': 'claude-sonnet-4-20250514', 'nome': 'Claude Sonnet 4', 'contexto': 200000},
            {'id': 'claude-opus-4-20250514', 'nome': 'Claude Opus 4', 'contexto': 200000},
            {'id': 'claude-3-5-sonnet-20241022', 'nome': 'Claude 3.5 Sonnet', 'contexto': 200000},
            {'id': 'claude-3-5-haiku-20241022', 'nome': 'Claude 3.5 Haiku (rápido)', 'contexto': 200000},
        ]
    
    def testar_conexao(self, api_key: str) -> tuple[bool, str]:
        try:
            client = anthropic.Anthropic(api_key=api_key)
            response = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=10,
                messages=[{"role": "user", "content": "ping"}]
            )
            return True, "✓ Conexão estabelecida com sucesso"
        except anthropic.AuthenticationError:
            return False, "✗ API Key inválida"
        except anthropic.RateLimitError:
            return True, "✓ API Key válida (rate limit atingido)"
        except Exception as e:
            return False, f"✗ Erro: {str(e)}"
    
    def analisar(self, arquivos: list[dict], criterios: dict,
                 config: AIConfig) -> AnalysisResult:
        import time
        from .prompts import montar_prompt_analise, SYSTEM_PROMPT
        
        inicio = time.time()
        
        try:
            client = anthropic.Anthropic(api_key=config.api_key)
            
            prompt = montar_prompt_analise(arquivos, criterios)
            
            response = client.messages.create(
                model=config.model,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}]
            )
            
            resultado = self._parse_resposta(response.content[0].text)
            
            return AnalysisResult(
                pedidos=resultado,
                tokens_entrada=response.usage.input_tokens,
                tokens_saida=response.usage.output_tokens,
                modelo=config.model,
                tempo_ms=(time.time() - inicio) * 1000,
                sucesso=True
            )
            
        except Exception as e:
            return AnalysisResult(
                pedidos=[],
                tokens_entrada=0,
                tokens_saida=0,
                modelo=config.model,
                tempo_ms=(time.time() - inicio) * 1000,
                sucesso=False,
                erro=str(e)
            )
    
    def _parse_resposta(self, texto: str) -> list[dict]:
        """Extrai JSON da resposta."""
        import json
        import re
        
        # Tentar extrair JSON do texto
        match = re.search(r'\{[\s\S]*\}', texto)
        if match:
            try:
                data = json.loads(match.group())
                return data.get('pedidos', [])
            except json.JSONDecodeError:
                pass
        
        return []
```

### OpenAI (GPT)

```python
# src/ai/providers/openai_provider.py

from openai import OpenAI
from .base_provider import AIProvider, AIConfig, AnalysisResult

class OpenAIProvider(AIProvider):
    
    @property
    def id(self) -> str:
        return "openai"
    
    @property
    def nome(self) -> str:
        return "GPT (OpenAI)"
    
    @property
    def url_console(self) -> str:
        return "https://platform.openai.com/api-keys"
    
    def modelos_disponiveis(self) -> list[dict]:
        return [
            {'id': 'gpt-4o', 'nome': 'GPT-4o', 'contexto': 128000},
            {'id': 'gpt-4o-mini', 'nome': 'GPT-4o Mini (econômico)', 'contexto': 128000},
            {'id': 'gpt-4-turbo', 'nome': 'GPT-4 Turbo', 'contexto': 128000},
        ]
    
    def testar_conexao(self, api_key: str) -> tuple[bool, str]:
        try:
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                max_tokens=10,
                messages=[{"role": "user", "content": "ping"}]
            )
            return True, "✓ Conexão estabelecida com sucesso"
        except Exception as e:
            if "invalid_api_key" in str(e).lower():
                return False, "✗ API Key inválida"
            return False, f"✗ Erro: {str(e)}"
    
    def analisar(self, arquivos: list[dict], criterios: dict,
                 config: AIConfig) -> AnalysisResult:
        import time
        from .prompts import montar_prompt_analise, SYSTEM_PROMPT
        
        inicio = time.time()
        
        try:
            client = OpenAI(api_key=config.api_key)
            
            prompt = montar_prompt_analise(arquivos, criterios)
            
            response = client.chat.completions.create(
                model=config.model,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ]
            )
            
            resultado = self._parse_resposta(response.choices[0].message.content)
            
            return AnalysisResult(
                pedidos=resultado,
                tokens_entrada=response.usage.prompt_tokens,
                tokens_saida=response.usage.completion_tokens,
                modelo=config.model,
                tempo_ms=(time.time() - inicio) * 1000,
                sucesso=True
            )
            
        except Exception as e:
            return AnalysisResult(
                pedidos=[],
                tokens_entrada=0,
                tokens_saida=0,
                modelo=config.model,
                tempo_ms=(time.time() - inicio) * 1000,
                sucesso=False,
                erro=str(e)
            )
```

### Google (Gemini)

```python
# src/ai/providers/google_provider.py

import google.generativeai as genai
from .base_provider import AIProvider, AIConfig, AnalysisResult

class GeminiProvider(AIProvider):
    
    @property
    def id(self) -> str:
        return "google"
    
    @property
    def nome(self) -> str:
        return "Gemini (Google)"
    
    @property
    def url_console(self) -> str:
        return "https://aistudio.google.com/app/apikey"
    
    def modelos_disponiveis(self) -> list[dict]:
        return [
            {'id': 'gemini-2.0-flash', 'nome': 'Gemini 2.0 Flash', 'contexto': 1000000},
            {'id': 'gemini-1.5-pro', 'nome': 'Gemini 1.5 Pro', 'contexto': 2000000},
            {'id': 'gemini-1.5-flash', 'nome': 'Gemini 1.5 Flash (rápido)', 'contexto': 1000000},
        ]
    
    def testar_conexao(self, api_key: str) -> tuple[bool, str]:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content("ping")
            return True, "✓ Conexão estabelecida com sucesso"
        except Exception as e:
            if "API_KEY_INVALID" in str(e):
                return False, "✗ API Key inválida"
            return False, f"✗ Erro: {str(e)}"
    
    def analisar(self, arquivos: list[dict], criterios: dict,
                 config: AIConfig) -> AnalysisResult:
        import time
        from .prompts import montar_prompt_analise, SYSTEM_PROMPT
        
        inicio = time.time()
        
        try:
            genai.configure(api_key=config.api_key)
            
            model = genai.GenerativeModel(
                model_name=config.model,
                system_instruction=SYSTEM_PROMPT,
                generation_config={
                    'max_output_tokens': config.max_tokens,
                    'temperature': config.temperature,
                }
            )
            
            prompt = montar_prompt_analise(arquivos, criterios)
            response = model.generate_content(prompt)
            
            resultado = self._parse_resposta(response.text)
            
            # Gemini não retorna contagem exata de tokens facilmente
            tokens_estimados = len(prompt) // 4
            
            return AnalysisResult(
                pedidos=resultado,
                tokens_entrada=tokens_estimados,
                tokens_saida=len(response.text) // 4,
                modelo=config.model,
                tempo_ms=(time.time() - inicio) * 1000,
                sucesso=True
            )
            
        except Exception as e:
            return AnalysisResult(
                pedidos=[],
                tokens_entrada=0,
                tokens_saida=0,
                modelo=config.model,
                tempo_ms=(time.time() - inicio) * 1000,
                sucesso=False,
                erro=str(e)
            )
```

---

## Factory e Registry

```python
# src/ai/providers/__init__.py

from typing import Dict, List, Type
from .base_provider import AIProvider, AIConfig, AnalysisResult
from .anthropic_provider import AnthropicProvider
from .openai_provider import OpenAIProvider
from .google_provider import GeminiProvider

# Registry de providers
_PROVIDERS: Dict[str, Type[AIProvider]] = {
    'anthropic': AnthropicProvider,
    'openai': OpenAIProvider,
    'google': GeminiProvider,
}

def get_provider(provider_id: str) -> AIProvider:
    """Retorna instância do provider pelo ID."""
    if provider_id not in _PROVIDERS:
        raise ValueError(f"Provider desconhecido: {provider_id}")
    return _PROVIDERS[provider_id]()

def list_providers() -> List[dict]:
    """
    Lista todos os providers disponíveis.
    Retorna: [{'id': 'anthropic', 'nome': 'Claude (Anthropic)', 'url': '...'}, ...]
    """
    result = []
    for pid, provider_class in _PROVIDERS.items():
        provider = provider_class()
        result.append({
            'id': pid,
            'nome': provider.nome,
            'url_console': provider.url_console,
        })
    return result

def get_modelos(provider_id: str) -> List[dict]:
    """Retorna modelos disponíveis para um provider."""
    provider = get_provider(provider_id)
    return provider.modelos_disponiveis()

# Exports
__all__ = [
    'AIProvider', 'AIConfig', 'AnalysisResult',
    'AnthropicProvider', 'OpenAIProvider', 'GeminiProvider',
    'get_provider', 'list_providers', 'get_modelos',
]
```

---

## Prompts

```python
# src/ai/providers/prompts.py

SYSTEM_PROMPT = """Você é um assistente especializado em análise de documentos comerciais de importação/exportação.

Sua tarefa é analisar documentos e extrair informações estruturadas de pedidos comerciais.

Regras:
1. Extraia TODOS os pedidos encontrados nos documentos
2. Para cada pedido, identifique todos os itens, mesmo os que não correspondem à busca
3. Marque claramente quais itens correspondem aos termos buscados (match_busca: true)
4. Use valores numéricos sem formatação (ex: 1500.00, não "1.500,00")
5. Datas no formato YYYY-MM-DD
6. Se um campo não for encontrado, use null
7. Responda APENAS com JSON válido, sem texto adicional
"""

SCHEMA_RESPOSTA = """{
  "pedidos": [
    {
      "numero": "string ou null",
      "data": "YYYY-MM-DD ou null",
      "cliente": "string ou null",
      "fornecedor": "string ou null",
      "itens": [
        {
          "descricao": "string",
          "codigo": "string ou null",
          "quantidade": number ou null,
          "unidade": "string ou null",
          "valor_unitario": number ou null,
          "valor_total": number ou null,
          "match_busca": boolean
        }
      ],
      "valor_total": number ou null,
      "moeda": "string (USD, BRL, etc) ou null",
      "arquivos_origem": ["lista de nomes de arquivos"],
      "observacoes": "string ou null"
    }
  ]
}"""

def montar_prompt_analise(arquivos: list[dict], criterios: dict) -> str:
    """
    Monta o prompt para análise.
    
    Args:
        arquivos: Lista de {'nome', 'caminho', 'conteudo', 'pasta'}
        criterios: {'termos_positivos': [...], 'termos_negativos': [...]}
    """
    termos_pos = ", ".join(criterios.get('termos_positivos', []))
    termos_neg = ", ".join(criterios.get('termos_negativos', []))
    
    # Montar lista de arquivos
    arquivos_texto = []
    for arq in arquivos:
        arquivos_texto.append(f"""
--- ARQUIVO: {arq['nome']} ---
Pasta: {arq['pasta']}
Conteúdo:
{arq['conteudo'][:10000]}  # Limitar conteúdo
{"[...conteúdo truncado...]" if len(arq['conteudo']) > 10000 else ""}
--- FIM ARQUIVO ---
""")
    
    prompt = f"""## Contexto da Busca

O usuário está procurando documentos relacionados a:
- Termos que DEVEM estar presentes: {termos_pos or "(nenhum)"}
- Termos que NÃO DEVEM estar presentes: {termos_neg or "(nenhum)"}

## Arquivos para Análise

{chr(10).join(arquivos_texto)}

## Tarefa

Analise todos os arquivos acima e extraia informações de pedidos comerciais.
Para cada item encontrado, verifique se corresponde aos termos buscados e marque match_busca adequadamente.

## Formato de Resposta

Responda APENAS com JSON válido seguindo este schema:
{SCHEMA_RESPOSTA}
"""
    
    return prompt
```

---

## Configuração e Armazenamento

### Modelo de Configuração

```python
# src/config/settings.py

import json
import os
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional
from cryptography.fernet import Fernet
import base64
import hashlib

@dataclass
class AISettings:
    provider: str = "anthropic"
    model: str = "claude-sonnet-4-20250514"
    api_key_encrypted: str = ""
    max_tokens: int = 8192
    temperature: float = 0.2

@dataclass
class AppSettings:
    ai: AISettings = None
    
    def __post_init__(self):
        if self.ai is None:
            self.ai = AISettings()

class SettingsManager:
    """Gerencia configurações do aplicativo."""
    
    def __init__(self, config_dir: str = None):
        if config_dir is None:
            config_dir = Path.home() / '.indexador-pedidos'
        
        self.config_dir = Path(config_dir)
        self.config_file = self.config_dir / 'settings.json'
        self._settings: Optional[AppSettings] = None
        self._encryption_key = self._get_encryption_key()
    
    def _get_encryption_key(self) -> bytes:
        """Gera chave de criptografia baseada na máquina."""
        import uuid
        machine_id = str(uuid.getnode())
        # SHA256 do machine_id, base64 encoded para Fernet
        hash_bytes = hashlib.sha256(machine_id.encode()).digest()
        return base64.urlsafe_b64encode(hash_bytes)
    
    def _encrypt(self, text: str) -> str:
        """Criptografa texto."""
        if not text:
            return ""
        f = Fernet(self._encryption_key)
        return f.encrypt(text.encode()).decode()
    
    def _decrypt(self, encrypted: str) -> str:
        """Descriptografa texto."""
        if not encrypted:
            return ""
        try:
            f = Fernet(self._encryption_key)
            return f.decrypt(encrypted.encode()).decode()
        except Exception:
            return ""
    
    def load(self) -> AppSettings:
        """Carrega configurações do arquivo."""
        if self._settings is not None:
            return self._settings
        
        if not self.config_file.exists():
            self._settings = AppSettings()
            return self._settings
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            ai_data = data.get('ai', {})
            self._settings = AppSettings(
                ai=AISettings(**ai_data)
            )
        except Exception:
            self._settings = AppSettings()
        
        return self._settings
    
    def save(self, settings: AppSettings):
        """Salva configurações no arquivo."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        data = {
            'ai': asdict(settings.ai)
        }
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        self._settings = settings
    
    def get_api_key(self) -> str:
        """Retorna API key descriptografada."""
        settings = self.load()
        return self._decrypt(settings.ai.api_key_encrypted)
    
    def set_api_key(self, api_key: str):
        """Define e criptografa API key."""
        settings = self.load()
        settings.ai.api_key_encrypted = self._encrypt(api_key)
        self.save(settings)
```

---

## Interface de Configuração

```
┌─────────────────────────────────────────────────────────────────┐
│                    Configurações                           [X]  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ═══════════════════════════════════════════════════════════    │
│  INTELIGÊNCIA ARTIFICIAL                                        │
│  ═══════════════════════════════════════════════════════════    │
│                                                                 │
│  Provedor:                                                      │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ ● Claude (Anthropic)                                    │    │
│  │ ○ GPT (OpenAI)                                          │    │
│  │ ○ Gemini (Google)                                       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  Modelo:                                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ Claude Sonnet 4                                      ▼  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  API Key:                                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ sk-ant-api03-xxxx...xxxxxxxxxxxx            [👁] [📋]  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  [🔗 Obter API Key]                    [✓ Testar Conexão]       │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ ✓ Conexão estabelecida com sucesso                      │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  ───────────────────────────────────────────────────────────    │
│                                                                 │
│  ℹ️ A API Key é armazenada de forma criptografada localmente.   │
│     Os dados são enviados diretamente para o provedor          │
│     selecionado, sem passar por servidores intermediários.     │
│                                                                 │
│                                                                 │
│                                [Cancelar]    [Salvar]           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Dependências

```
# requirements.txt (adicionar)

# IA Providers
anthropic>=0.25.0
openai>=1.0.0
google-generativeai>=0.5.0

# Criptografia
cryptography>=41.0.0
```

---

## Comparativo de Provedores

| Aspecto | Claude | GPT | Gemini |
|---------|--------|-----|--------|
| **Contexto máximo** | 200K tokens | 128K tokens | 2M tokens |
| **Modelo econômico** | Haiku | 4o-mini | Flash |
| **Modelo avançado** | Opus | 4o | Pro |
| **Preço (input/1M)** | ~$3 | ~$5 | ~$1.25 |
| **Preço (output/1M)** | ~$15 | ~$15 | ~$5 |

**Recomendação padrão:** Claude Sonnet 4 (melhor custo-benefício para análise de documentos)

---

## Fluxo de Uso

```
1. Usuário abre Configurações
2. Seleciona provedor (Claude/GPT/Gemini)
3. Seleciona modelo
4. Insere API Key
5. Clica "Testar Conexão"
6. Se OK, clica "Salvar"
7. Ao executar busca, sistema usa configuração salva
```

---

Versão 2.0 - Janeiro 2025
