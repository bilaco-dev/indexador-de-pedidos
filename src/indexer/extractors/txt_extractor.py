"""
Extractor para arquivos de texto simples (.txt, .log, .csv, etc).
"""
import os
from typing import Dict
from .base_extractor import BaseExtractor


class TxtExtractor(BaseExtractor):
    """Extrai conteúdo de arquivos de texto simples."""

    EXTENSOES_SUPORTADAS = {'.txt', '.log', '.csv', '.tsv', '.md', '.json', '.xml', '.html'}

    def pode_processar(self, file_path: str) -> bool:
        """Verifica se é arquivo de texto suportado."""
        _, ext = os.path.splitext(file_path.lower())
        return ext in self.EXTENSOES_SUPORTADAS

    def extrair(self, file_path: str) -> Dict:
        """
        Extrai conteúdo de arquivo de texto.

        Tenta múltiplas codificações para evitar erros.
        """
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    conteudo = f.read()

                return self._criar_resultado(
                    sucesso=True,
                    conteudo=conteudo,
                    metadados={
                        'encoding': encoding,
                        'tamanho_caracteres': len(conteudo),
                        'linhas': conteudo.count('\n') + 1
                    }
                )
            except (UnicodeDecodeError, UnicodeError):
                continue
            except Exception as e:
                return self._criar_resultado(
                    sucesso=False,
                    erro=f"Erro ao ler arquivo: {str(e)}"
                )

        return self._criar_resultado(
            sucesso=False,
            erro="Não foi possível decodificar arquivo com nenhuma codificação testada"
        )
