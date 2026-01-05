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
    # Sinal emitido quando usuário quer salvar pesquisa
    salvar_solicitado = pyqtSignal(str, int)  # query_texto, indexacao_id (ou None)

    def __init__(self, db_path: str = 'data/indexador.db'):
        super().__init__()
        self.db_path = db_path
        self.indexacao_filtro = None  # ID da indexação para filtrar
        self.ultima_pesquisa_id = None  # ID da pesquisa salva carregada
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
        self.btn_buscar.setToolTip('Executar busca (Enter)')
        self.btn_buscar.clicked.connect(self._executar_busca)
        self.btn_buscar.setMinimumWidth(80)
        layout.addWidget(self.btn_buscar)

        # Botão query builder
        self.btn_builder = QPushButton('Construtor')
        self.btn_builder.setToolTip('Abrir construtor visual de pesquisas (Ctrl+B)')
        self.btn_builder.clicked.connect(self._abrir_query_builder)
        layout.addWidget(self.btn_builder)

        # Botão salvar
        self.btn_salvar = QPushButton('Salvar')
        self.btn_salvar.setToolTip('Salvar pesquisa para reutilizar (Ctrl+S)')
        self.btn_salvar.setEnabled(False)  # Habilitado após executar busca
        self.btn_salvar.clicked.connect(self._on_salvar_clicked)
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
        from ..dialogs.query_builder_dialog import QueryBuilderDialog
        from src.search.query_parser import QueryParser

        # Tentar parsear query atual para pré-carregar
        criterios = None
        query_atual = self.get_query()
        if query_atual:
            try:
                parser = QueryParser()
                criterios = parser.parse(query_atual)
            except Exception:
                pass

        dialog = QueryBuilderDialog(
            db_path=self.db_path,
            criterios=criterios,
            parent=self.window()
        )

        if dialog.exec():
            # Obter query do builder
            query_text = dialog.get_query_text()
            if query_text:
                self.campo_busca.setText(query_text)
                self._executar_busca()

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

    def _on_salvar_clicked(self):
        """Callback quando botão salvar é clicado."""
        query = self.get_query()
        if query:
            self.salvar_solicitado.emit(query, self.indexacao_filtro or 0)

    def executar_pesquisa_salva(self, pesquisa: dict):
        """
        Executa uma pesquisa salva.

        Args:
            pesquisa: Dicionário com dados da pesquisa
        """
        # Carregar query
        query_texto = pesquisa.get('query_texto', '')
        if query_texto:
            self.campo_busca.setText(query_texto)

        # Configurar filtro de indexação
        indexacao_id = pesquisa.get('indexacao_id')
        self.set_indexacao_filtro(indexacao_id)

        # Guardar ID da pesquisa
        self.ultima_pesquisa_id = pesquisa.get('id')

        # Executar busca
        if query_texto:
            self._executar_busca()

            # Registrar execução
            try:
                from src.database.pesquisa_repository import PesquisaRepository
                repo = PesquisaRepository(self.db_path)
                repo.registrar_execucao(pesquisa['id'])
            except Exception:
                pass  # Ignorar erros ao registrar execução
