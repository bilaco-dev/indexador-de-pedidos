"""
Lista de resultados de busca.
"""
import os
import re
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QScrollArea, QLabel, QFrame,
    QHBoxLayout, QPushButton, QSizePolicy
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont


class ResultadoItem(QFrame):
    """Widget para um item de resultado."""

    abrir_clicado = pyqtSignal(str)  # caminho do arquivo
    detalhes_clicado = pyqtSignal(dict)  # dados do resultado

    def __init__(self, resultado: dict, query: str = ''):
        super().__init__()
        self.resultado = resultado
        self.query = query
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface do item."""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFrameShadow(QFrame.Shadow.Raised)
        self.setStyleSheet('''
            ResultadoItem {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 8px;
            }
            ResultadoItem:hover {
                background-color: #f5f5f5;
                border-color: #999;
            }
        ''')

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        # Linha 1: Ícone + Nome do arquivo
        header_layout = QHBoxLayout()

        # Ícone baseado no tipo
        tipo = self._detectar_tipo()
        icone = self._get_icone(tipo)
        icone_label = QLabel(icone)
        icone_label.setFont(QFont('Segoe UI Emoji', 14))
        header_layout.addWidget(icone_label)

        # Nome do arquivo
        nome_label = QLabel(self.resultado.get('nome', 'Arquivo'))
        nome_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        nome_label.setStyleSheet('color: #333;')
        header_layout.addWidget(nome_label, 1)

        layout.addLayout(header_layout)

        # Linha 2: Caminho
        caminho = self.resultado.get('caminho', '')
        caminho_curto = self._encurtar_caminho(caminho)
        caminho_label = QLabel(caminho_curto)
        caminho_label.setStyleSheet('color: #666; font-size: 10px;')
        caminho_label.setToolTip(caminho)
        layout.addWidget(caminho_label)

        # Linha 3: Snippet
        snippet = self.resultado.get('snippet', '')
        if snippet:
            snippet_label = QLabel(self._formatar_snippet(snippet))
            snippet_label.setWordWrap(True)
            snippet_label.setStyleSheet('color: #444; font-size: 11px; padding: 4px 0;')
            snippet_label.setTextFormat(Qt.TextFormat.RichText)
            layout.addWidget(snippet_label)

        # Linha 4: Botões
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_abrir = QPushButton('Abrir')
        btn_abrir.setMaximumWidth(80)
        btn_abrir.setToolTip('Abrir arquivo no aplicativo padrão')
        btn_abrir.setStyleSheet('''
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
        ''')
        btn_abrir.clicked.connect(
            lambda: self.abrir_clicado.emit(self.resultado.get('caminho', ''))
        )
        btn_layout.addWidget(btn_abrir)

        btn_detalhes = QPushButton('Detalhes')
        btn_detalhes.setMaximumWidth(80)
        btn_detalhes.setToolTip('Ver informações detalhadas do arquivo')
        btn_detalhes.clicked.connect(
            lambda: self.detalhes_clicado.emit(self.resultado)
        )
        btn_layout.addWidget(btn_detalhes)

        layout.addLayout(btn_layout)

    def _detectar_tipo(self) -> str:
        """Detecta o tipo de arquivo."""
        nome = self.resultado.get('nome', '').lower()
        if nome.endswith('.pdf'):
            return 'pdf'
        elif nome.endswith(('.xlsx', '.xls', '.xlsm')):
            return 'excel'
        elif nome.endswith(('.doc', '.docx')):
            return 'word'
        elif nome.endswith(('.txt', '.log', '.csv')):
            return 'texto'
        elif nome.endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
            return 'imagem'
        else:
            return 'outro'

    def _get_icone(self, tipo: str) -> str:
        """Retorna emoji de ícone para o tipo."""
        icones = {
            'pdf': '\U0001F4D1',     # bookmark tabs
            'excel': '\U0001F4CA',   # bar chart
            'word': '\U0001F4DD',    # memo
            'texto': '\U0001F4C4',   # page facing up
            'imagem': '\U0001F5BC', # framed picture
            'outro': '\U0001F4C1',   # file folder
        }
        return icones.get(tipo, '\U0001F4C4')

    def _encurtar_caminho(self, caminho: str, max_len: int = 60) -> str:
        """Encurta o caminho para exibição."""
        if len(caminho) <= max_len:
            return caminho

        partes = caminho.replace('\\', '/').split('/')

        # Manter início e fim
        if len(partes) > 4:
            inicio = '/'.join(partes[:2])
            fim = '/'.join(partes[-2:])
            return f"{inicio}/.../{fim}"

        return '...' + caminho[-(max_len - 3):]

    def _formatar_snippet(self, snippet: str) -> str:
        """Formata o snippet para exibição com HTML."""
        # O FTS5 retorna <mark>...</mark> para destacar termos
        # Converter para HTML com estilo
        snippet = snippet.replace('<mark>', '<span style="background-color: #ffeb3b; font-weight: bold;">')
        snippet = snippet.replace('</mark>', '</span>')
        return snippet


class ResultadosList(QWidget):
    """Lista de resultados de busca."""

    arquivo_aberto = pyqtSignal(str)  # caminho do arquivo

    def __init__(self):
        super().__init__()
        self.resultados_atuais = []  # Lista de resultados atuais
        self.query_atual = ''  # Query usada na busca
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Header com contagem
        self.header_label = QLabel('Resultados')
        self.header_label.setStyleSheet('font-weight: bold; color: #333; padding: 4px 0;')
        layout.addWidget(self.header_label)

        # Área de scroll para resultados
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet('QScrollArea { border: none; background: transparent; }')

        # Container dos resultados
        self.container = QWidget()
        self.container_layout = QVBoxLayout(self.container)
        self.container_layout.setContentsMargins(0, 0, 8, 0)
        self.container_layout.setSpacing(8)
        self.container_layout.addStretch()

        scroll.setWidget(self.container)
        layout.addWidget(scroll, 1)

        # Mensagem inicial
        self._mostrar_mensagem('Digite sua busca acima e pressione Enter.\n\nDica: Use AND, OR e NOT para buscas avançadas.')

    def _mostrar_mensagem(self, texto: str):
        """Mostra mensagem no lugar dos resultados."""
        self._limpar()

        msg = QLabel(texto)
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg.setStyleSheet('color: #666; font-style: italic; padding: 40px;')
        self.container_layout.insertWidget(0, msg)

        self.header_label.setText('Resultados')

    def _limpar(self):
        """Remove todos os itens."""
        while self.container_layout.count() > 1:  # Manter o stretch
            item = self.container_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def exibir_resultados(self, resultados: list, query: str = ''):
        """Exibe lista de resultados."""
        self._limpar()

        # Armazenar para exportação
        self.resultados_atuais = resultados
        self.query_atual = query

        if not resultados:
            self._mostrar_mensagem('Nenhum resultado encontrado.')
            return

        self.header_label.setText(f'Resultados ({len(resultados)})')

        for resultado in resultados:
            item = ResultadoItem(resultado, query)
            item.abrir_clicado.connect(self.arquivo_aberto.emit)
            item.detalhes_clicado.connect(self._mostrar_detalhes)

            # Inserir antes do stretch
            self.container_layout.insertWidget(
                self.container_layout.count() - 1,
                item
            )

    def _mostrar_detalhes(self, resultado: dict):
        """Mostra detalhes de um resultado."""
        from ..dialogs.detalhes_arquivo_dialog import DetalhesArquivoDialog

        dialog = DetalhesArquivoDialog(resultado, self.window())
        dialog.exec()

    def exportar_csv(self, caminho: str) -> bool:
        """
        Exporta resultados atuais para CSV.

        Args:
            caminho: Caminho do arquivo CSV

        Returns:
            True se exportou com sucesso
        """
        import csv
        import re
        from datetime import datetime

        if not self.resultados_atuais:
            return False

        try:
            with open(caminho, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f, delimiter=';')

                # Cabeçalho
                writer.writerow([
                    'Nome',
                    'Caminho',
                    'Pasta',
                    'Tipo',
                    'Snippet',
                    'Rank'
                ])

                # Dados
                for resultado in self.resultados_atuais:
                    # Limpar HTML do snippet
                    snippet = resultado.get('snippet', '')
                    snippet = re.sub(r'<[^>]+>', '', snippet)

                    # Detectar tipo
                    nome = resultado.get('nome', '')
                    if nome.lower().endswith('.pdf'):
                        tipo = 'PDF'
                    elif nome.lower().endswith(('.xlsx', '.xls')):
                        tipo = 'Excel'
                    elif nome.lower().endswith(('.txt', '.log', '.csv')):
                        tipo = 'Texto'
                    else:
                        tipo = 'Outro'

                    writer.writerow([
                        nome,
                        resultado.get('caminho', ''),
                        resultado.get('pasta', ''),
                        tipo,
                        snippet,
                        resultado.get('rank', '')
                    ])

                # Rodapé com metadados
                writer.writerow([])
                writer.writerow(['# Exportado em:', datetime.now().strftime('%d/%m/%Y %H:%M:%S')])
                writer.writerow(['# Query:', self.query_atual])
                writer.writerow(['# Total:', len(self.resultados_atuais)])

            return True

        except Exception as e:
            print(f"Erro ao exportar CSV: {e}")
            return False

    def tem_resultados(self) -> bool:
        """Verifica se há resultados para exportar."""
        return bool(self.resultados_atuais)
