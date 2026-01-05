"""
Extractor para arquivos PDF.
"""
import os
from typing import Dict
from .base_extractor import BaseExtractor

try:
    import pdfplumber
    PDFPLUMBER_DISPONIVEL = True
except ImportError:
    PDFPLUMBER_DISPONIVEL = False

try:
    import PyPDF2
    PYPDF2_DISPONIVEL = True
except ImportError:
    PYPDF2_DISPONIVEL = False


class PdfExtractor(BaseExtractor):
    """Extrai conteúdo de arquivos PDF."""

    def pode_processar(self, file_path: str) -> bool:
        """Verifica se é arquivo PDF."""
        _, ext = os.path.splitext(file_path.lower())
        return ext == '.pdf'

    def extrair(self, file_path: str) -> Dict:
        """
        Extrai texto de PDF.

        Tenta primeiro com pdfplumber (melhor qualidade),
        depois com PyPDF2 se falhar.
        """
        # Verificar dependências
        if not PDFPLUMBER_DISPONIVEL and not PYPDF2_DISPONIVEL:
            return self._criar_resultado(
                sucesso=False,
                erro="Nenhuma biblioteca PDF disponível (instale pdfplumber ou PyPDF2)"
            )

        # Tentar com pdfplumber primeiro (melhor extração)
        if PDFPLUMBER_DISPONIVEL:
            resultado = self._extrair_com_pdfplumber(file_path)
            if resultado['sucesso']:
                return resultado

        # Fallback para PyPDF2
        if PYPDF2_DISPONIVEL:
            return self._extrair_com_pypdf2(file_path)

        return self._criar_resultado(
            sucesso=False,
            erro="Não foi possível extrair texto do PDF"
        )

    def _extrair_com_pdfplumber(self, file_path: str) -> Dict:
        """Extrai usando pdfplumber."""
        try:
            texto_completo = []
            total_paginas = 0

            with pdfplumber.open(file_path) as pdf:
                total_paginas = len(pdf.pages)

                for pagina in pdf.pages:
                    texto = pagina.extract_text()
                    if texto:
                        texto_completo.append(texto)

            conteudo = '\n\n'.join(texto_completo)

            return self._criar_resultado(
                sucesso=True,
                conteudo=conteudo,
                metadados={
                    'metodo': 'pdfplumber',
                    'total_paginas': total_paginas,
                    'tamanho_caracteres': len(conteudo)
                }
            )

        except Exception as e:
            return self._criar_resultado(
                sucesso=False,
                erro=f"Erro com pdfplumber: {str(e)}"
            )

    def _extrair_com_pypdf2(self, file_path: str) -> Dict:
        """Extrai usando PyPDF2."""
        try:
            texto_completo = []
            total_paginas = 0

            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                total_paginas = len(reader.pages)

                for pagina in reader.pages:
                    texto = pagina.extract_text()
                    if texto:
                        texto_completo.append(texto)

            conteudo = '\n\n'.join(texto_completo)

            return self._criar_resultado(
                sucesso=True,
                conteudo=conteudo,
                metadados={
                    'metodo': 'PyPDF2',
                    'total_paginas': total_paginas,
                    'tamanho_caracteres': len(conteudo)
                }
            )

        except Exception as e:
            return self._criar_resultado(
                sucesso=False,
                erro=f"Erro com PyPDF2: {str(e)}"
            )
