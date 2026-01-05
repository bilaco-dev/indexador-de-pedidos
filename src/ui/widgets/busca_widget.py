"""
Widget de busca com campo de texto e botões.
"""
import time
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QPushButton, QLabel
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QKeyEvent


class BuscaWidget(QWidget):
    """Widget de busca com campo de texto e botões."""

    # Sinal emitido quando busca é executada (query, resultados, tempo_segundos)
    busca_executada = pyqtSignal(str, list, float)

    def __init__(self, db_path: str = 'data/indexador.db'):
        super().__init__()
        self.db_path = db_path
        self.indexacao_filtro = None  # ID da indexação para filtrar
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface do widget."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 8)

        # Campo de busca
        self.campo_busca = QLineEdit()
        self.campo_busca.setPlaceholderText(
            'Digite sua busca... (ex: LONA AND RURAL NOT ORÇAMENTO)'
        )
        self.campo_busca.returnPressed.connect(self._executar_busca)
        layout.addWidget(self.campo_busca, 1)

        # Botão buscar
        self.btn_buscar = QPushButton('Buscar')
        self.btn_buscar.clicked.connect(self._executar_busca)
        self.btn_buscar.setMinimumWidth(80)
        layout.addWidget(self.btn_buscar)

        # Botão query builder (Sprint 4)
        self.btn_builder = QPushButton('Construtor')
        self.btn_builder.setToolTip('Abrir construtor visual de pesquisas')
        self.btn_builder.clicked.connect(self._abrir_query_builder)
        layout.addWidget(self.btn_builder)

        # Botão salvar (Sprint 3)
        self.btn_salvar = QPushButton('Salvar')
        self.btn_salvar.setToolTip('Salvar pesquisa atual')
        self.btn_salvar.setEnabled(False)  # Habilitado após executar busca
        layout.addWidget(self.btn_salvar)

        # Label de filtro (mostra quando filtrando por indexação)
        self.label_filtro = QLabel()
        self.label_filtro.setStyleSheet('color: #666; font-size: 11px;')
        self.label_filtro.hide()
        layout.addWidget(self.label_filtro)

    def _executar_busca(self):
        """Executa a busca com o texto atual."""
        query = self.campo_busca.text().strip()

        if not query:
            return

        inicio = time.time()

        try:
            from src.database.fts_search import FullTextSearch

            fts = FullTextSearch(self.db_path)
            resultados = fts.buscar(
                query,
                indexacao_id=self.indexacao_filtro,
                limit=100
            )

            tempo = time.time() - inicio

            # Habilitar botão salvar
            self.btn_salvar.setEnabled(True)

            # Emitir sinal com resultados
            self.busca_executada.emit(query, resultados, tempo)

        except Exception as e:
            # Emitir busca com erro
            self.busca_executada.emit(query, [], 0)

            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(
                self,
                'Erro na busca',
                f'Erro ao executar busca:\n\n{e}\n\n'
                'Verifique a sintaxe da query.'
            )

    def _abrir_query_builder(self):
        """Abre o diálogo do construtor de queries."""
        # TODO: Implementar em Sprint 4
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(
            self,
            'Em desenvolvimento',
            'O construtor visual de pesquisas será implementado em breve.'
        )

    def set_indexacao_filtro(self, indexacao_id: int = None):
        """Define filtro por indexação."""
        self.indexacao_filtro = indexacao_id

        if indexacao_id:
            self.label_filtro.setText(f'Filtrando: indexação #{indexacao_id}')
            self.label_filtro.show()
        else:
            self.label_filtro.hide()

    def limpar_filtro(self):
        """Remove filtro de indexação."""
        self.set_indexacao_filtro(None)

    def set_query(self, query: str):
        """Define o texto da busca."""
        self.campo_busca.setText(query)

    def get_query(self) -> str:
        """Retorna o texto atual da busca."""
        return self.campo_busca.text().strip()

    def focus(self):
        """Coloca foco no campo de busca."""
        self.campo_busca.setFocus()
