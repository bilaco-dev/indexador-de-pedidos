"""
Janela principal da aplicação.
"""
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QStatusBar, QMenuBar, QMenu, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QShortcut, QKeySequence

from .widgets.indexacao_panel import IndexacaoPanel
from .widgets.busca_widget import BuscaWidget
from .widgets.resultados_list import ResultadosList


class MainWindow(QMainWindow):
    """Janela principal da aplicação."""

    def __init__(self, db_path: str = 'data/indexador.db'):
        super().__init__()
        self.db_path = db_path
        self._setup_ui()
        self._setup_menu()
        self._setup_statusbar()
        self._connect_signals()

    def _setup_ui(self):
        """Configura a interface principal."""
        self.setWindowTitle('Indexador de Pedidos')
        self.setMinimumSize(1024, 768)

        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal com splitter
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # Painel esquerdo (indexações e pesquisas)
        self.indexacao_panel = IndexacaoPanel(self.db_path)
        self.indexacao_panel.setMinimumWidth(200)
        self.indexacao_panel.setMaximumWidth(350)
        splitter.addWidget(self.indexacao_panel)

        # Painel direito (busca + resultados)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(8, 8, 8, 8)

        # Widget de busca
        self.busca_widget = BuscaWidget(self.db_path)
        right_layout.addWidget(self.busca_widget)

        # Lista de resultados
        self.resultados_list = ResultadosList()
        right_layout.addWidget(self.resultados_list, 1)

        splitter.addWidget(right_panel)

        # Proporções do splitter (20% / 80%)
        splitter.setSizes([250, 750])

    def _setup_menu(self):
        """Configura a barra de menu."""
        menubar = self.menuBar()

        # Menu Arquivo
        arquivo_menu = menubar.addMenu('&Arquivo')

        nova_indexacao_action = QAction('&Nova Indexação...', self)
        nova_indexacao_action.setShortcut('Ctrl+N')
        nova_indexacao_action.triggered.connect(self._on_nova_indexacao)
        arquivo_menu.addAction(nova_indexacao_action)

        arquivo_menu.addSeparator()

        exportar_action = QAction('&Exportar Resultados...', self)
        exportar_action.setShortcut('Ctrl+E')
        exportar_action.triggered.connect(self._on_exportar_resultados)
        arquivo_menu.addAction(exportar_action)

        arquivo_menu.addSeparator()

        sair_action = QAction('&Sair', self)
        sair_action.setShortcut('Ctrl+Q')
        sair_action.triggered.connect(self.close)
        arquivo_menu.addAction(sair_action)

        # Menu Editar
        editar_menu = menubar.addMenu('&Editar')

        salvar_pesquisa_action = QAction('&Salvar Pesquisa...', self)
        salvar_pesquisa_action.setShortcut('Ctrl+S')
        salvar_pesquisa_action.triggered.connect(self._on_salvar_pesquisa)
        editar_menu.addAction(salvar_pesquisa_action)

        # Menu Ver
        ver_menu = menubar.addMenu('&Ver')

        query_builder_action = QAction('&Construtor de Pesquisa...', self)
        query_builder_action.setShortcut('Ctrl+B')
        query_builder_action.triggered.connect(self._on_abrir_query_builder)
        ver_menu.addAction(query_builder_action)

        # Menu Ajuda
        ajuda_menu = menubar.addMenu('A&juda')

        sobre_action = QAction('&Sobre', self)
        sobre_action.triggered.connect(self._on_sobre)
        ajuda_menu.addAction(sobre_action)

    def _setup_statusbar(self):
        """Configura a barra de status."""
        from PyQt6.QtWidgets import QLabel

        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)

        # Label permanente para estatísticas (lado esquerdo)
        self.stats_label = QLabel()
        self.stats_label.setStyleSheet('color: #555; padding-left: 4px;')
        self.statusbar.addWidget(self.stats_label, 1)

        # Label para mensagens de busca (lado direito)
        self.busca_label = QLabel()
        self.busca_label.setStyleSheet('color: #333; font-weight: bold;')
        self.statusbar.addPermanentWidget(self.busca_label)

        self._atualizar_status()

    def _connect_signals(self):
        """Conecta sinais entre componentes."""
        # Busca
        self.busca_widget.busca_executada.connect(self._on_busca_executada)
        self.busca_widget.salvar_solicitado.connect(self._on_salvar_pesquisa_solicitado)

        # Indexação
        self.indexacao_panel.indexacao_criada.connect(self._on_indexacao_criada)
        self.indexacao_panel.indexacao_selecionada.connect(self._on_indexacao_selecionada)

        # Pesquisas salvas
        self.indexacao_panel.pesquisa_selecionada.connect(self._on_pesquisa_selecionada)

        # Resultados
        self.resultados_list.arquivo_aberto.connect(self._on_abrir_arquivo)

        # Atalhos de teclado globais
        self._setup_shortcuts()

    def _setup_shortcuts(self):
        """Configura atalhos de teclado globais."""
        # F3 ou Ctrl+F: Foco no campo de busca
        shortcut_f3 = QShortcut(QKeySequence('F3'), self)
        shortcut_f3.activated.connect(self._focar_busca)

        shortcut_ctrl_f = QShortcut(QKeySequence('Ctrl+F'), self)
        shortcut_ctrl_f.activated.connect(self._focar_busca)

        # F5: Re-executar busca atual
        shortcut_f5 = QShortcut(QKeySequence('F5'), self)
        shortcut_f5.activated.connect(self._reexecutar_busca)

        # Escape: Limpar campo de busca
        shortcut_esc = QShortcut(QKeySequence('Escape'), self)
        shortcut_esc.activated.connect(self._limpar_busca)

    def _focar_busca(self):
        """Coloca foco no campo de busca."""
        self.busca_widget.focus()

    def _reexecutar_busca(self):
        """Re-executa a busca atual."""
        if self.busca_widget.get_query():
            self.busca_widget._executar_busca()

    def _limpar_busca(self):
        """Limpa o campo de busca."""
        self.busca_widget.campo_busca.clear()
        self.busca_widget.focus()

    def _atualizar_status(self, mensagem: str = None, tempo_busca: float = None,
                          total_resultados: int = None):
        """Atualiza a barra de status."""
        from src.indexer.indexer import Indexador

        try:
            indexador = Indexador(self.db_path)
            stats = indexador.obter_estatisticas()

            # Estatísticas do banco (lado esquerdo)
            stats_text = f"BD: {stats['total_indexacoes']} indexações | {stats['total_arquivos']} arquivos"
            self.stats_label.setText(stats_text)

            # Informações de busca (lado direito)
            busca_partes = []
            if total_resultados is not None:
                busca_partes.append(f"{total_resultados} resultados")
            if tempo_busca is not None:
                busca_partes.append(f"({tempo_busca:.2f}s)")

            if busca_partes:
                self.busca_label.setText(' '.join(busca_partes))
            else:
                self.busca_label.setText('')

            # Mensagem temporária (se houver)
            if mensagem:
                self.statusbar.showMessage(mensagem, 5000)  # 5 segundos

        except Exception as e:
            self.stats_label.setText(f"Erro: {e}")

    def _on_nova_indexacao(self):
        """Abre diálogo de nova indexação."""
        self.indexacao_panel.abrir_dialog_nova_indexacao()

    def _on_busca_executada(self, query: str, resultados: list, tempo: float):
        """Callback quando uma busca é executada."""
        self.resultados_list.exibir_resultados(resultados, query)
        self._atualizar_status(tempo_busca=tempo, total_resultados=len(resultados))

    def _on_indexacao_criada(self, indexacao_id: int):
        """Callback quando uma indexação é criada."""
        self._atualizar_status(mensagem=f"Indexação {indexacao_id} criada com sucesso")

    def _on_indexacao_selecionada(self, indexacao_id: int):
        """Callback quando uma indexação é selecionada."""
        self.busca_widget.set_indexacao_filtro(indexacao_id)

    def _on_abrir_arquivo(self, caminho: str):
        """Abre um arquivo no aplicativo padrão."""
        try:
            os.startfile(caminho)
        except Exception as e:
            QMessageBox.warning(
                self,
                'Erro ao abrir arquivo',
                f'Não foi possível abrir o arquivo:\n{caminho}\n\nErro: {e}'
            )

    def _on_salvar_pesquisa(self):
        """Abre diálogo para salvar pesquisa atual (via menu)."""
        query = self.busca_widget.get_query()
        if not query:
            QMessageBox.warning(
                self,
                'Nenhuma pesquisa',
                'Execute uma busca antes de salvar.'
            )
            return

        self._abrir_dialog_salvar(query, self.busca_widget.indexacao_filtro)

    def _on_salvar_pesquisa_solicitado(self, query: str, indexacao_id: int):
        """Callback quando salvar é solicitado via botão."""
        self._abrir_dialog_salvar(query, indexacao_id if indexacao_id else None)

    def _abrir_dialog_salvar(self, query: str, indexacao_id: int = None):
        """Abre diálogo de salvar pesquisa."""
        from .dialogs.salvar_pesquisa_dialog import SalvarPesquisaDialog

        dialog = SalvarPesquisaDialog(
            db_path=self.db_path,
            query_texto=query,
            indexacao_id=indexacao_id,
            parent=self
        )

        if dialog.exec():
            # Atualizar lista de pesquisas
            self.indexacao_panel.atualizar()

    def _on_pesquisa_selecionada(self, pesquisa: dict):
        """Callback quando uma pesquisa salva é selecionada."""
        self.busca_widget.executar_pesquisa_salva(pesquisa)
        # Atualizar painel para refletir contador de execuções
        self.indexacao_panel._carregar_pesquisas()

    def _on_abrir_query_builder(self):
        """Abre o construtor visual de pesquisas."""
        self.busca_widget._abrir_query_builder()

    def _on_exportar_resultados(self):
        """Exporta resultados atuais para CSV."""
        from PyQt6.QtWidgets import QFileDialog
        from datetime import datetime

        # Verificar se há resultados
        if not self.resultados_list.tem_resultados():
            QMessageBox.warning(
                self,
                'Nenhum resultado',
                'Execute uma busca antes de exportar.'
            )
            return

        # Nome sugerido com data
        data_str = datetime.now().strftime('%Y%m%d_%H%M%S')
        nome_sugerido = f'resultados_{data_str}.csv'

        # Diálogo para salvar arquivo
        caminho, _ = QFileDialog.getSaveFileName(
            self,
            'Exportar Resultados',
            nome_sugerido,
            'CSV (*.csv);;Todos os arquivos (*.*)'
        )

        if not caminho:
            return

        # Garantir extensão .csv
        if not caminho.lower().endswith('.csv'):
            caminho += '.csv'

        # Exportar
        if self.resultados_list.exportar_csv(caminho):
            QMessageBox.information(
                self,
                'Exportação concluída',
                f'Resultados exportados para:\n{caminho}'
            )
        else:
            QMessageBox.critical(
                self,
                'Erro na exportação',
                'Ocorreu um erro ao exportar os resultados.'
            )

    def _on_sobre(self):
        """Mostra diálogo sobre a aplicação."""
        QMessageBox.about(
            self,
            'Sobre Indexador de Pedidos',
            'Indexador de Pedidos v1.0\n\n'
            'Sistema local de indexação, análise e reconstrução '
            'de pedidos comerciais.\n\n'
            'Desenvolvido com PyQt6 e SQLite FTS5.'
        )
