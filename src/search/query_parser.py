"""
Parser para converter queries de texto livre em estrutura JSON e vice-versa.

Suporta:
- Termos simples: palavra
- AND implícito: "LONA RURAL" = "LONA AND RURAL"
- AND explícito: "LONA AND RURAL"
- OR: "LONA OR TARPAULIN"
- NOT: "NOT ORÇAMENTO" ou "-ORÇAMENTO"
- Frase exata: "\"LONA PRETA 8X10\""
- Grupos: "(RURAL OR MAKRO)"
"""
import re
from typing import Dict, List, Any, Tuple


class QueryParser:
    """Converte texto livre em estrutura de critérios e vice-versa."""

    # Operadores reconhecidos
    OPERATORS = {'AND', 'OR', 'NOT', 'E', 'OU', 'NÃO', 'NAO'}

    def __init__(self):
        pass

    def parse(self, texto: str) -> Dict[str, Any]:
        """
        Converte texto livre em estrutura de critérios.

        Args:
            texto: Query em texto livre (ex: "LONA AND (RURAL OR MAKRO) NOT ORÇAMENTO")

        Returns:
            Estrutura criterios_json
        """
        if not texto or not texto.strip():
            return self._criar_estrutura_vazia()

        texto = texto.strip()

        # Normalizar operadores em português
        texto = self._normalizar_operadores(texto)

        # Tokenizar
        tokens = self._tokenizar(texto)

        # Construir árvore
        try:
            terms = self._parse_expression(tokens)
        except Exception:
            # Fallback: tratar como termo único
            terms = [{
                'type': 'text',
                'value': texto,
                'field': 'conteudo',
                'modifier': 'contains'
            }]

        return {
            'version': 1,
            'operator': 'AND',
            'terms': terms,
            'filters': {}
        }

    def _criar_estrutura_vazia(self) -> Dict[str, Any]:
        """Cria estrutura de critérios vazia."""
        return {
            'version': 1,
            'operator': 'AND',
            'terms': [],
            'filters': {}
        }

    def _normalizar_operadores(self, texto: str) -> str:
        """Normaliza operadores em português para inglês."""
        # Preservar conteúdo entre aspas
        partes = []
        em_aspas = False
        atual = []

        for char in texto:
            if char == '"':
                em_aspas = not em_aspas
            atual.append(char)

            if not em_aspas and char == ' ':
                partes.append(''.join(atual))
                atual = []

        if atual:
            partes.append(''.join(atual))

        # Substituir operadores fora de aspas
        resultado = []
        for parte in partes:
            parte_upper = parte.strip().upper()
            if parte_upper in ('E', 'AND'):
                resultado.append('AND ')
            elif parte_upper in ('OU', 'OR'):
                resultado.append('OR ')
            elif parte_upper in ('NÃO', 'NAO', 'NOT'):
                resultado.append('NOT ')
            else:
                resultado.append(parte)

        return ''.join(resultado)

    def _tokenizar(self, texto: str) -> List[str]:
        """
        Divide o texto em tokens.

        Tokens: palavras, operadores, parênteses, frases entre aspas
        """
        tokens = []
        i = 0
        n = len(texto)

        while i < n:
            char = texto[i]

            # Espaço em branco
            if char.isspace():
                i += 1
                continue

            # Parênteses
            if char in '()':
                tokens.append(char)
                i += 1
                continue

            # Frase entre aspas
            if char == '"':
                j = i + 1
                while j < n and texto[j] != '"':
                    j += 1
                frase = texto[i+1:j]
                tokens.append(f'"{frase}"')
                i = j + 1
                continue

            # Operador NOT com hífen
            if char == '-' and (i == 0 or texto[i-1].isspace()):
                # Próxima palavra é negada
                j = i + 1
                while j < n and not texto[j].isspace() and texto[j] not in '()':
                    j += 1
                palavra = texto[i+1:j]
                if palavra:
                    tokens.append('NOT')
                    tokens.append(palavra)
                i = j
                continue

            # Palavra ou operador
            j = i
            while j < n and not texto[j].isspace() and texto[j] not in '()"':
                j += 1
            palavra = texto[i:j]
            if palavra:
                tokens.append(palavra)
            i = j

        return tokens

    def _parse_expression(self, tokens: List[str]) -> List[Dict]:
        """
        Converte lista de tokens em lista de termos.

        Retorna lista de termos com operador implícito AND.
        """
        terms = []
        i = 0
        n = len(tokens)
        current_modifier = 'contains'
        pending_operator = None

        while i < n:
            token = tokens[i]
            token_upper = token.upper()

            # Operador NOT
            if token_upper == 'NOT':
                current_modifier = 'not_contains'
                i += 1
                continue

            # Operador AND/OR
            if token_upper in ('AND', 'OR'):
                pending_operator = token_upper
                i += 1
                continue

            # Grupo (parênteses)
            if token == '(':
                # Encontrar parêntese fechando
                depth = 1
                j = i + 1
                while j < n and depth > 0:
                    if tokens[j] == '(':
                        depth += 1
                    elif tokens[j] == ')':
                        depth -= 1
                    j += 1

                # Parse do grupo
                grupo_tokens = tokens[i+1:j-1]
                grupo_terms = self._parse_expression(grupo_tokens)

                if grupo_terms:
                    # Se temos operador pendente OR, criar grupo OR
                    if pending_operator == 'OR' and terms:
                        last_term = terms.pop()
                        terms.append({
                            'type': 'group',
                            'operator': 'OR',
                            'terms': [last_term] + grupo_terms
                        })
                    else:
                        terms.append({
                            'type': 'group',
                            'operator': 'AND',
                            'terms': grupo_terms
                        })

                i = j
                pending_operator = None
                current_modifier = 'contains'
                continue

            # Termo normal ou frase
            value = token.strip('"')

            term = {
                'type': 'text',
                'value': value,
                'field': 'conteudo',
                'modifier': current_modifier
            }

            # Se operador OR pendente, agrupar com termo anterior
            if pending_operator == 'OR' and terms:
                last_term = terms.pop()
                if last_term.get('type') == 'group' and last_term.get('operator') == 'OR':
                    # Adicionar ao grupo OR existente
                    last_term['terms'].append(term)
                    terms.append(last_term)
                else:
                    # Criar novo grupo OR
                    terms.append({
                        'type': 'group',
                        'operator': 'OR',
                        'terms': [last_term, term]
                    })
            else:
                terms.append(term)

            i += 1
            pending_operator = None
            current_modifier = 'contains'

        return terms

    def to_fts5(self, criterios: Dict[str, Any]) -> str:
        """
        Converte estrutura de critérios para sintaxe FTS5.

        Args:
            criterios: Estrutura criterios_json

        Returns:
            Query string para FTS5
        """
        terms = criterios.get('terms', [])
        if not terms:
            return ''

        return self._terms_to_fts5(terms, criterios.get('operator', 'AND'))

    def _terms_to_fts5(self, terms: List[Dict], operator: str) -> str:
        """Converte lista de termos para FTS5."""
        parts = []

        for term in terms:
            if term.get('type') == 'group':
                # Grupo recursivo
                sub_query = self._terms_to_fts5(
                    term.get('terms', []),
                    term.get('operator', 'AND')
                )
                if sub_query:
                    parts.append(f'({sub_query})')

            elif term.get('type') == 'text':
                value = term.get('value', '')
                modifier = term.get('modifier', 'contains')

                if not value:
                    continue

                # Escapar aspas
                value = value.replace('"', '""')

                if modifier == 'not_contains':
                    parts.append(f'NOT "{value}"')
                elif modifier == 'exact':
                    parts.append(f'"{value}"')
                else:
                    # contains - usar aspas para frase exata se tiver espaço
                    if ' ' in value:
                        parts.append(f'"{value}"')
                    else:
                        parts.append(value)

        return f' {operator} '.join(parts)

    def to_display(self, criterios: Dict[str, Any]) -> str:
        """
        Converte estrutura de critérios para texto legível.

        Args:
            criterios: Estrutura criterios_json

        Returns:
            Texto para exibição no campo de busca
        """
        # Usar mesma lógica do FTS5, mas mais legível
        return self.to_fts5(criterios)

    def from_simple_query(self, query: str, indexacao_id: int = None,
                          tipos_arquivo: List[str] = None) -> Dict[str, Any]:
        """
        Cria estrutura completa a partir de query simples.

        Args:
            query: Texto da busca
            indexacao_id: Filtro de indexação
            tipos_arquivo: Lista de extensões para filtrar

        Returns:
            Estrutura criterios_json completa
        """
        criterios = self.parse(query)

        # Adicionar filtros
        if indexacao_id:
            criterios['filters']['indexacao_ids'] = [indexacao_id]

        if tipos_arquivo:
            criterios['filters']['tipos_arquivo'] = tipos_arquivo

        return criterios

    def validate(self, criterios: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Valida estrutura de critérios.

        Returns:
            (válido, mensagem de erro ou '')
        """
        if not isinstance(criterios, dict):
            return False, 'Critérios devem ser um dicionário'

        if 'terms' not in criterios:
            return False, 'Campo "terms" é obrigatório'

        if not isinstance(criterios['terms'], list):
            return False, 'Campo "terms" deve ser uma lista'

        for i, term in enumerate(criterios['terms']):
            if not isinstance(term, dict):
                return False, f'Termo {i} deve ser um dicionário'

            term_type = term.get('type')
            if term_type not in ('text', 'group'):
                return False, f'Termo {i}: tipo inválido "{term_type}"'

            if term_type == 'text' and not term.get('value'):
                return False, f'Termo {i}: valor é obrigatório'

            if term_type == 'group':
                sub_terms = term.get('terms', [])
                if not sub_terms:
                    return False, f'Termo {i}: grupo vazio'

        return True, ''
