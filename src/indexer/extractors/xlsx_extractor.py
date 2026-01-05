"""
Extractor para arquivos Excel (.xlsx, .xls).
"""
import os
from typing import Dict
from .base_extractor import BaseExtractor

try:
    import openpyxl
    OPENPYXL_DISPONIVEL = True
except ImportError:
    OPENPYXL_DISPONIVEL = False

try:
    import pandas as pd
    PANDAS_DISPONIVEL = True
except ImportError:
    PANDAS_DISPONIVEL = False


class XlsxExtractor(BaseExtractor):
    """Extrai conteúdo de arquivos Excel."""

    EXTENSOES_SUPORTADAS = {'.xlsx', '.xlsm', '.xls'}

    def pode_processar(self, file_path: str) -> bool:
        """Verifica se é arquivo Excel."""
        _, ext = os.path.splitext(file_path.lower())
        return ext in self.EXTENSOES_SUPORTADAS

    def extrair(self, file_path: str) -> Dict:
        """
        Extrai texto de planilhas Excel.

        Tenta primeiro com openpyxl, depois pandas.
        """
        if not OPENPYXL_DISPONIVEL and not PANDAS_DISPONIVEL:
            return self._criar_resultado(
                sucesso=False,
                erro="Nenhuma biblioteca Excel disponível (instale openpyxl ou pandas)"
            )

        # Preferir openpyxl para .xlsx
        _, ext = os.path.splitext(file_path.lower())
        if ext in {'.xlsx', '.xlsm'} and OPENPYXL_DISPONIVEL:
            resultado = self._extrair_com_openpyxl(file_path)
            if resultado['sucesso']:
                return resultado

        # Fallback ou .xls: usar pandas
        if PANDAS_DISPONIVEL:
            return self._extrair_com_pandas(file_path)

        return self._criar_resultado(
            sucesso=False,
            erro="Não foi possível extrair conteúdo do Excel"
        )

    def _extrair_com_openpyxl(self, file_path: str) -> Dict:
        """Extrai usando openpyxl."""
        try:
            wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)

            textos = []
            total_planilhas = len(wb.sheetnames)
            total_celulas = 0

            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]
                textos.append(f"\n=== PLANILHA: {sheet_name} ===\n")

                for row in sheet.iter_rows(values_only=True):
                    valores = [str(cell) if cell is not None else '' for cell in row]
                    valores_filtrados = [v for v in valores if v.strip()]

                    if valores_filtrados:
                        textos.append(' | '.join(valores_filtrados))
                        total_celulas += len(valores_filtrados)

            wb.close()
            conteudo = '\n'.join(textos)

            return self._criar_resultado(
                sucesso=True,
                conteudo=conteudo,
                metadados={
                    'metodo': 'openpyxl',
                    'total_planilhas': total_planilhas,
                    'total_celulas_com_conteudo': total_celulas,
                    'tamanho_caracteres': len(conteudo)
                }
            )

        except Exception as e:
            return self._criar_resultado(
                sucesso=False,
                erro=f"Erro com openpyxl: {str(e)}"
            )

    def _extrair_com_pandas(self, file_path: str) -> Dict:
        """Extrai usando pandas."""
        try:
            # Ler todas as planilhas
            excel_file = pd.ExcelFile(file_path)

            textos = []
            total_planilhas = len(excel_file.sheet_names)
            total_linhas = 0

            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                textos.append(f"\n=== PLANILHA: {sheet_name} ===\n")

                # Converter DataFrame para texto
                # Incluir cabeçalhos
                textos.append(' | '.join(str(col) for col in df.columns))

                # Incluir dados
                for _, row in df.iterrows():
                    valores = [str(v) if pd.notna(v) else '' for v in row]
                    valores_filtrados = [v for v in valores if v.strip()]

                    if valores_filtrados:
                        textos.append(' | '.join(valores_filtrados))
                        total_linhas += 1

            conteudo = '\n'.join(textos)

            return self._criar_resultado(
                sucesso=True,
                conteudo=conteudo,
                metadados={
                    'metodo': 'pandas',
                    'total_planilhas': total_planilhas,
                    'total_linhas': total_linhas,
                    'tamanho_caracteres': len(conteudo)
                }
            )

        except Exception as e:
            return self._criar_resultado(
                sucesso=False,
                erro=f"Erro com pandas: {str(e)}"
            )
