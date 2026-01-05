"""
Diálogo para exibir detalhes de um arquivo.
"""
import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QGroupBox, QFormLayout, QTextEdit,
    QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class DetalhesArquivoDialog(QDialog):
    """Diálogo para exibir detalhes de um arquivo."""

    def __init__(self, resultado: dict, parent=None):
        super().__init__(parent)
        self.resultado = resultado
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface do diálogo."""
        self.setWindowTitle('Detalhes do Arquivo')
        self.setMinimumSize(600, 400)
        self.setModal(True)

        layout = QVBoxLayout(self)

        # Cabeçalho com nome e ícone
        header = QHBoxLayout()

        nome = self.resultado.get('nome', 'Arquivo')
        icone = self._get_icone(nome)

        icone_label = QLabel(icone)
        icone_label.setFont(QFont('Segoe UI Emoji', 24))
        header.addWidget(icone_label)

        nome_label = QLabel(nome)
        nome_label.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        header.addWidget(nome_label, 1)

        layout.addLayout(header)

        # Separador
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(sep)

        # Informações do arquivo
        info_group = QGroupBox('Informações')
        info_layout = QFormLayout(info_group)

        # Caminho
        caminho = self.resultado.get('caminho', 'N/A')
        caminho_label = QLabel(caminho)
        caminho_label.setWordWrap(True)
        caminho_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        info_layout.addRow('Caminho:', caminho_label)

        # Pasta
        pasta = self.resultado.get('pasta', 'N/A')
        pasta_label = QLabel(pasta)
        pasta_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        info_layout.addRow('Pasta:', pasta_label)

        # Hierarquia
        hierarquia = self.resultado.get('hierarquia', 'N/A')
        if isinstance(hierarquia, list):
            hierarquia = ' > '.join(hierarquia)
        hierarquia_label = QLabel(str(hierarquia))
        hierarquia_label.setWordWrap(True)
        hierarquia_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        info_layout.addRow('Hierarquia:', hierarquia_label)

        # Rank
        rank = self.resultado.get('rank', 'N/A')
        rank_label = QLabel(str(rank))
        info_layout.addRow('Relevância:', rank_label)

        layout.addWidget(info_group)

        # Snippet
        snippet_group = QGroupBox('Trecho Encontrado')
        snippet_layout = QVBoxLayout(snippet_group)

        snippet = self.resultado.get('snippet', '')
        if snippet:
            # Converter marcações para exibição
            snippet_html = snippet.replace('<mark>', '<b style="background-color: #ffeb3b;">')
            snippet_html = snippet_html.replace('</mark>', '</b>')

            snippet_text = QLabel(snippet_html)
            snippet_text.setWordWrap(True)
            snippet_text.setTextFormat(Qt.TextFormat.RichText)
            snippet_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            snippet_text.setStyleSheet('padding: 8px; background-color: #f9f9f9; border-radius: 4px;')
            snippet_layout.addWidget(snippet_text)
        else:
            snippet_layout.addWidget(QLabel('(sem trecho disponível)'))

        layout.addWidget(snippet_group)

        # Botões
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        # Botão abrir pasta
        btn_pasta = QPushButton('Abrir Pasta')
        btn_pasta.clicked.connect(self._abrir_pasta)
        btn_layout.addWidget(btn_pasta)

        # Botão abrir arquivo
        btn_abrir = QPushButton('Abrir Arquivo')
        btn_abrir.clicked.connect(self._abrir_arquivo)
        btn_layout.addWidget(btn_abrir)

        # Botão fechar
        btn_fechar = QPushButton('Fechar')
        btn_fechar.clicked.connect(self.accept)
        btn_layout.addWidget(btn_fechar)

        layout.addLayout(btn_layout)

    def _get_icone(self, nome: str) -> str:
        """Retorna emoji de ícone para o tipo de arquivo."""
        nome_lower = nome.lower()
        if nome_lower.endswith('.pdf'):
            return '\U0001F4D1'  # bookmark tabs
        elif nome_lower.endswith(('.xlsx', '.xls', '.xlsm')):
            return '\U0001F4CA'  # bar chart
        elif nome_lower.endswith(('.doc', '.docx')):
            return '\U0001F4DD'  # memo
        elif nome_lower.endswith(('.txt', '.log', '.csv')):
            return '\U0001F4C4'  # page facing up
        elif nome_lower.endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
            return '\U0001F5BC'  # framed picture
        else:
            return '\U0001F4C1'  # file folder

    def _abrir_arquivo(self):
        """Abre o arquivo no aplicativo padrão."""
        caminho = self.resultado.get('caminho', '')
        if caminho and os.path.exists(caminho):
            try:
                os.startfile(caminho)
            except Exception as e:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.warning(self, 'Erro', f'Erro ao abrir arquivo:\n{e}')

    def _abrir_pasta(self):
        """Abre a pasta contendo o arquivo."""
        caminho = self.resultado.get('caminho', '')
        if caminho:
            pasta = os.path.dirname(caminho)
            if os.path.exists(pasta):
                try:
                    os.startfile(pasta)
                except Exception as e:
                    from PyQt6.QtWidgets import QMessageBox
                    QMessageBox.warning(self, 'Erro', f'Erro ao abrir pasta:\n{e}')
