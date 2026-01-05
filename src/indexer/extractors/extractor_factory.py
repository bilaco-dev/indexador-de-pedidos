"""
Factory para gerenciar diferentes tipos de extractors.
"""
import os
from typing import Dict, Optional
from .txt_extractor import TxtExtractor
from .pdf_extractor import PdfExtractor
from .xlsx_extractor import XlsxExtractor


class ExtractorFactory:
    """Gerencia e coordena todos os extractors disponíveis."""

    def __init__(self):
        """Inicializa todos os extractors."""
        self.extractors = [
            TxtExtractor(),
            PdfExtractor(),
            XlsxExtractor(),
        ]

    def extrair(self, file_path: str) -> Dict:
        """
        Extrai conteúdo de um arquivo usando o extractor apropriado.

        Args:
            file_path: Caminho do arquivo

        Returns:
            Dicionário com resultado da extração
        """
        # Verificar se arquivo existe
        if not os.path.exists(file_path):
            return {
                'sucesso': False,
                'conteudo': '',
                'erro': f'Arquivo não encontrado: {file_path}',
                'metadados': {}
            }

        # Verificar se é imagem
        if self._eh_imagem(file_path):
            return {
                'sucesso': True,
                'conteudo': '',
                'erro': '',
                'metadados': {
                    'tipo': 'imagem',
                    'mensagem': 'Arquivo de imagem catalogado (sem extração de texto)'
                }
            }

        # Tentar encontrar extractor apropriado
        for extractor in self.extractors:
            if extractor.pode_processar(file_path):
                return extractor.extrair(file_path)

        # Nenhum extractor encontrado
        _, ext = os.path.splitext(file_path)
        return {
            'sucesso': False,
            'conteudo': '',
            'erro': f'Nenhum extractor disponível para arquivos {ext}',
            'metadados': {}
        }

    def _eh_imagem(self, file_path: str) -> bool:
        """Verifica se é arquivo de imagem."""
        extensoes_imagem = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg'}
        _, ext = os.path.splitext(file_path.lower())
        return ext in extensoes_imagem

    def obter_extensoes_suportadas(self) -> set:
        """Retorna todas as extensões suportadas."""
        extensoes = set()

        for extractor in self.extractors:
            if hasattr(extractor, 'EXTENSOES_SUPORTADAS'):
                extensoes.update(extractor.EXTENSOES_SUPORTADAS)

        # Adicionar PDF
        extensoes.add('.pdf')

        return extensoes

    def obter_estatisticas(self) -> Dict:
        """Retorna estatísticas sobre extractors disponíveis."""
        return {
            'total_extractors': len(self.extractors),
            'extensoes_suportadas': list(self.obter_extensoes_suportadas()),
            'tipos_extractors': [type(e).__name__ for e in self.extractors]
        }
