"""
Painel lateral com lista de indexações e pesquisas salvas.
"""
from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QPushButton, QFrame, QHBoxLayout, QMenu, QMessageBox
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QAction

from ..dialogs.nova_indexacao_dialog import NovaIndexacaoDialog


class IndexacaoPanel(QWidget):
    """Painel lateral com indexações e pesquisas."""

    # Sinais
    indexacao_criada = pyqtSignal(int)  # ID da indexação
    indexacao_selecionada = pyqtSignal(int)  # ID da indexação

    def __init__(self, db_path: str = 'data/indexador.db'):
        super().__init__()
        self.db_path = db_path
        self._setup_ui()
        self._carregar_indexacoes()

    def _setup_ui(self):
        """Configura a interface do painel."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # === Seção Indexações ===
        indexacoes_label = QLabel('INDEXAÇÕES')
        indexacoes_label.setStyleSheet('font-weight: bold; color: #666;')
        layout.addWidget(indexacoes_label)

        self.indexacoes_list = QListWidget()
        self.indexacoes_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.indexacoes_list.customContextMenuRequested.connect(self._on_context_menu_indexacao)
        self.indexacoes_list.itemClicked.connect(self._on_indexacao_clicked)
        self.indexacoes_list.itemDoubleClicked.connect(self._on_indexacao_double_clicked)
        layout.addWidget(self.indexacoes_list, 1)

        # Botão nova indexação
        btn_nova = QPushButton('+ Nova Indexação')
        btn_nova.clicked.connect(self.abrir_dialog_nova_indexacao)
        layout.addWidget(btn_nova)

        # Separador
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(separator)

        # === Seção Pesquisas Salvas ===
        pesquisas_label = QLabel('PESQUISAS SALVAS')
        pesquisas_label.setStyleSheet('font-weight: bold; color: #666;')
        layout.addWidget(pesquisas_label)

        self.pesquisas_list = QListWidget()
        self.pesquisas_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        layout.addWidget(self.pesquisas_list, 1)

        # Placeholder para pesquisas
        placeholder_item = QListWidgetItem('(nenhuma pesquisa salva)')
        placeholder_item.setFlags(Qt.ItemFlag.NoItemFlags)
        self.pesquisas_list.addItem(placeholder_item)

    def _carregar_indexacoes(self):
        """Carrega lista de indexações do banco."""
        from src.indexer.indexer import Indexador

        self.indexacoes_list.clear()

        try:
            indexador = Indexador(self.db_path)
            indexacoes = indexador.listar_indexacoes()

            if not indexacoes:
                placeholder = QListWidgetItem('(nenhuma indexação)')
                placeholder.setFlags(Qt.ItemFlag.NoItemFlags)
                self.indexacoes_list.addItem(placeholder)
                return

            for idx in indexacoes:
                item = QListWidgetItem()
                item.setData(Qt.ItemDataRole.UserRole, idx['id'])

                # Formatar data
                data = idx['data_criacao']
                if isinstance(data, datetime):
                    data_str = data.strftime('%d/%m/%Y %H:%M')
                else:
                    data_str = str(data)

                # Formatar pasta (mostrar só os últimos 2 níveis)
                pasta = idx['pasta_raiz']
                partes = pasta.replace('\\', '/').split('/')
                pasta_curta = '/'.join(partes[-2:]) if len(partes) > 2 else pasta

                # Status
                status_icon = '✓' if idx['status'] == 'concluida' else '...'

                texto = f"{status_icon} {data_str}\n   {pasta_curta}\n   {idx['total_arquivos']} arquivos"
                item.setText(texto)
                item.setToolTip(pasta)

                self.indexacoes_list.addItem(item)

        except Exception as e:
            error_item = QListWidgetItem(f'Erro: {e}')
            error_item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.indexacoes_list.addItem(error_item)

    def abrir_dialog_nova_indexacao(self):
        """Abre o diálogo para criar nova indexação."""
        dialog = NovaIndexacaoDialog(self.db_path, self)

        if dialog.exec():
            indexacao_id = dialog.indexacao_id
            if indexacao_id:
                self._carregar_indexacoes()
                self.indexacao_criada.emit(indexacao_id)

    def _on_indexacao_clicked(self, item: QListWidgetItem):
        """Callback quando indexação é clicada."""
        indexacao_id = item.data(Qt.ItemDataRole.UserRole)
        if indexacao_id:
            self.indexacao_selecionada.emit(indexacao_id)

    def _on_indexacao_double_clicked(self, item: QListWidgetItem):
        """Callback quando indexação recebe duplo clique."""
        # Por enquanto, mesmo comportamento do clique simples
        self._on_indexacao_clicked(item)

    def _on_context_menu_indexacao(self, position):
        """Mostra menu de contexto para indexação."""
        item = self.indexacoes_list.itemAt(position)
        if not item:
            return

        indexacao_id = item.data(Qt.ItemDataRole.UserRole)
        if not indexacao_id:
            return

        menu = QMenu(self)

        # Ação: Buscar nesta indexação
        buscar_action = QAction('Buscar nesta indexação', self)
        buscar_action.triggered.connect(
            lambda: self.indexacao_selecionada.emit(indexacao_id)
        )
        menu.addAction(buscar_action)

        menu.addSeparator()

        # Ação: Deletar
        deletar_action = QAction('Deletar indexação', self)
        deletar_action.triggered.connect(
            lambda: self._deletar_indexacao(indexacao_id)
        )
        menu.addAction(deletar_action)

        menu.exec(self.indexacoes_list.mapToGlobal(position))

    def _deletar_indexacao(self, indexacao_id: int):
        """Deleta uma indexação após confirmação."""
        resposta = QMessageBox.question(
            self,
            'Confirmar exclusão',
            f'Tem certeza que deseja deletar a indexação {indexacao_id}?\n\n'
            'Esta ação não pode ser desfeita.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if resposta == QMessageBox.StandardButton.Yes:
            try:
                from src.indexer.indexer import Indexador

                indexador = Indexador(self.db_path)
                indexador.deletar_indexacao(indexacao_id)
                self._carregar_indexacoes()

                QMessageBox.information(
                    self,
                    'Sucesso',
                    f'Indexação {indexacao_id} deletada com sucesso.'
                )

            except Exception as e:
                QMessageBox.critical(
                    self,
                    'Erro',
                    f'Erro ao deletar indexação:\n{e}'
                )

    def atualizar(self):
        """Recarrega as listas."""
        self._carregar_indexacoes()
