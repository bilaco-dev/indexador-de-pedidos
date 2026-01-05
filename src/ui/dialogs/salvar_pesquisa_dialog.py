"""
Diálogo para salvar pesquisa.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QGroupBox, QMessageBox
)
from PyQt6.QtCore import Qt


class SalvarPesquisaDialog(QDialog):
    """Diálogo para salvar uma pesquisa."""

    def __init__(
        self,
        db_path: str = 'data/indexador.db',
        query_texto: str = '',
        criterios_json: dict = None,
        indexacao_id: int = None,
        parent=None
    ):
        super().__init__(parent)
        self.db_path = db_path
        self.query_texto = query_texto
        self.criterios_json = criterios_json or self._criar_criterios_simples(query_texto)
        self.indexacao_id = indexacao_id
        self.pesquisa_id = None  # ID da pesquisa salva
        self._setup_ui()

    def _criar_criterios_simples(self, query: str) -> dict:
        """Cria estrutura de critérios simples a partir do texto."""
        return {
            'version': 1,
            'operator': 'AND',
            'terms': [
                {
                    'type': 'text',
                    'value': query,
                    'field': 'conteudo',
                    'modifier': 'contains'
                }
            ],
            'filters': {}
        }

    def _setup_ui(self):
        """Configura a interface do diálogo."""
        self.setWindowTitle('Salvar Pesquisa')
        self.setMinimumWidth(450)
        self.setModal(True)

        layout = QVBoxLayout(self)

        # Grupo: Informações da pesquisa
        info_group = QGroupBox('Informações da Pesquisa')
        info_layout = QVBoxLayout(info_group)

        # Nome
        nome_layout = QHBoxLayout()
        nome_label = QLabel('Nome:')
        nome_label.setMinimumWidth(80)
        self.nome_input = QLineEdit()
        self.nome_input.setPlaceholderText('Ex: Lonas Rural 2023')
        nome_layout.addWidget(nome_label)
        nome_layout.addWidget(self.nome_input, 1)
        info_layout.addLayout(nome_layout)

        # Descrição
        desc_label = QLabel('Descrição (opcional):')
        info_layout.addWidget(desc_label)

        self.descricao_input = QTextEdit()
        self.descricao_input.setMaximumHeight(80)
        self.descricao_input.setPlaceholderText(
            'Descreva o objetivo desta pesquisa...'
        )
        info_layout.addWidget(self.descricao_input)

        layout.addWidget(info_group)

        # Grupo: Preview da query
        preview_group = QGroupBox('Query')
        preview_layout = QVBoxLayout(preview_group)

        self.query_label = QLabel(self.query_texto or '(vazia)')
        self.query_label.setStyleSheet(
            'background-color: #f5f5f5; padding: 8px; '
            'border-radius: 4px; font-family: monospace;'
        )
        self.query_label.setWordWrap(True)
        preview_layout.addWidget(self.query_label)

        layout.addWidget(preview_group)

        # Filtro de indexação
        if self.indexacao_id:
            filtro_label = QLabel(f'Filtro: Indexação #{self.indexacao_id}')
            filtro_label.setStyleSheet('color: #666; font-size: 11px;')
            layout.addWidget(filtro_label)

        # Botões
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancelar = QPushButton('Cancelar')
        btn_cancelar.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancelar)

        btn_salvar = QPushButton('Salvar')
        btn_salvar.setDefault(True)
        btn_salvar.clicked.connect(self._salvar)
        btn_layout.addWidget(btn_salvar)

        layout.addLayout(btn_layout)

        # Foco no nome
        self.nome_input.setFocus()

    def _salvar(self):
        """Salva a pesquisa."""
        nome = self.nome_input.text().strip()

        if not nome:
            QMessageBox.warning(
                self,
                'Nome obrigatório',
                'Por favor, informe um nome para a pesquisa.'
            )
            self.nome_input.setFocus()
            return

        try:
            from src.database.pesquisa_repository import PesquisaRepository

            repo = PesquisaRepository(self.db_path)
            pesquisa = repo.salvar(
                nome=nome,
                descricao=self.descricao_input.toPlainText().strip() or None,
                criterios_json=self.criterios_json,
                query_texto=self.query_texto,
                indexacao_id=self.indexacao_id
            )

            self.pesquisa_id = pesquisa['id']

            QMessageBox.information(
                self,
                'Sucesso',
                f'Pesquisa "{nome}" salva com sucesso!'
            )

            self.accept()

        except Exception as e:
            QMessageBox.critical(
                self,
                'Erro ao salvar',
                f'Ocorreu um erro ao salvar a pesquisa:\n\n{e}'
            )

    def get_pesquisa_id(self) -> int:
        """Retorna o ID da pesquisa salva."""
        return self.pesquisa_id
