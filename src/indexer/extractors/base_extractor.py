"""
Classe base para extractors de conteúdo de arquivos.
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional


class BaseExtractor(ABC):
    """Classe abstrata base para todos os extractors."""

    @abstractmethod
    def pode_processar(self, file_path: str) -> bool:
        """
        Verifica se o extractor pode processar o arquivo.

        Args:
            file_path: Caminho do arquivo

        Returns:
            True se pode processar, False caso contrário
        """
        pass

    @abstractmethod
    def extrair(self, file_path: str) -> Dict:
        """
        Extrai conteúdo do arquivo.

        Args:
            file_path: Caminho do arquivo

        Returns:
            Dicionário com:
                - sucesso: bool
                - conteudo: str (texto extraído)
                - erro: str (mensagem de erro se falhou)
                - metadados: dict (informações adicionais)
        """
        pass

    def _criar_resultado(self, sucesso: bool, conteudo: str = '',
                        erro: str = '', metadados: dict = None) -> Dict:
        """Helper para criar resultado padronizado."""
        return {
            'sucesso': sucesso,
            'conteudo': conteudo,
            'erro': erro,
            'metadados': metadados or {}
        }
