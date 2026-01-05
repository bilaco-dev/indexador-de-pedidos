"""
Diálogo para criar nova indexação.
"""
import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFileDialog, QProgressBar, QMessageBox,
    QGroupBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal


class IndexacaoWorker(QThread):
    """Worker thread para executar indexação em background."""

    progresso = pyqtSignal(int, int, str)  # atual, total, arquivo
    concluido = pyqtSignal(int)  # indexacao_id
    erro = pyqtSignal(str)  # mensagem de erro

    def __init__(self, db_path: str, pasta: str):
        super().__init__()
        self.db_path = db_path
        self.pasta = pasta
        self.indexacao_id = None

    def run(self):
        """Executa a indexação."""
        try:
            from src.indexer.indexer import Indexador

            indexador = Indexador(self.db_path)

            def callback(atual, total, arquivo):
                self.progresso.emit(atual, total, arquivo)

            self.indexacao_id = indexador.criar_indexacao(
                self.pasta,
                callback_progresso=callback
            )

            self.concluido.emit(self.indexacao_id)

        except Exception as e:
            self.erro.emit(str(e))


class NovaIndexacaoDialog(QDialog):
    """Diálogo para criar nova indexação."""

    def __init__(self, db_path: str = 'data/indexador.db', parent=None):
        super().__init__(parent)
        self.db_path = db_path
        self.indexacao_id = None
        self.worker = None
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface do diálogo."""
        self.setWindowTitle('Nova Indexação')
        self.setMinimumWidth(500)
        self.setModal(True)

        layout = QVBoxLayout(self)

        # Grupo: Seleção de pasta
        pasta_group = QGroupBox('Pasta para indexar')
        pasta_layout = QHBoxLayout(pasta_group)

        self.pasta_input = QLineEdit()
        self.pasta_input.setPlaceholderText('Selecione uma pasta...')
        self.pasta_input.setReadOnly(True)
        pasta_layout.addWidget(self.pasta_input, 1)

        btn_selecionar = QPushButton('Selecionar...')
        btn_selecionar.clicked.connect(self._selecionar_pasta)
        pasta_layout.addWidget(btn_selecionar)

        layout.addWidget(pasta_group)

        # Preview
        self.preview_label = QLabel('')
        self.preview_label.setStyleSheet('color: #666; font-style: italic;')
        layout.addWidget(self.preview_label)

        # Progresso
        self.progress_group = QGroupBox('Progresso')
        progress_layout = QVBoxLayout(self.progress_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        progress_layout.addWidget(self.progress_bar)

        self.progress_label = QLabel('Aguardando...')
        self.progress_label.setStyleSheet('font-size: 11px; color: #666;')
        progress_layout.addWidget(self.progress_label)

        self.progress_group.hide()
        layout.addWidget(self.progress_group)

        # Botões
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.btn_cancelar = QPushButton('Cancelar')
        self.btn_cancelar.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancelar)

        self.btn_indexar = QPushButton('Indexar')
        self.btn_indexar.setEnabled(False)
        self.btn_indexar.clicked.connect(self._iniciar_indexacao)
        btn_layout.addWidget(self.btn_indexar)

        layout.addLayout(btn_layout)

    def _selecionar_pasta(self):
        """Abre diálogo para selecionar pasta."""
        pasta = QFileDialog.getExistingDirectory(
            self,
            'Selecionar pasta para indexar',
            '',
            QFileDialog.Option.ShowDirsOnly
        )

        if pasta:
            self.pasta_input.setText(pasta)
            self._atualizar_preview(pasta)
            self.btn_indexar.setEnabled(True)

    def _atualizar_preview(self, pasta: str):
        """Atualiza preview com contagem de arquivos."""
        try:
            total_arquivos = 0
            total_pastas = 0

            for root, dirs, files in os.walk(pasta):
                total_pastas += len(dirs)
                total_arquivos += len(files)

            self.preview_label.setText(
                f'Encontrados: {total_arquivos} arquivos em {total_pastas} subpastas'
            )

        except Exception as e:
            self.preview_label.setText(f'Erro ao analisar pasta: {e}')

    def _iniciar_indexacao(self):
        """Inicia o processo de indexação."""
        pasta = self.pasta_input.text()

        if not pasta or not os.path.isdir(pasta):
            QMessageBox.warning(self, 'Erro', 'Selecione uma pasta válida.')
            return

        # Mostrar progresso
        self.progress_group.show()
        self.btn_indexar.setEnabled(False)
        self.btn_cancelar.setText('Aguarde...')
        self.btn_cancelar.setEnabled(False)

        # Criar e iniciar worker
        self.worker = IndexacaoWorker(self.db_path, pasta)
        self.worker.progresso.connect(self._on_progresso)
        self.worker.concluido.connect(self._on_concluido)
        self.worker.erro.connect(self._on_erro)
        self.worker.start()

    def _on_progresso(self, atual: int, total: int, arquivo: str):
        """Callback de progresso."""
        if total > 0:
            porcentagem = int((atual / total) * 100)
            self.progress_bar.setValue(porcentagem)

        self.progress_label.setText(f'{atual}/{total}: {arquivo}')

    def _on_concluido(self, indexacao_id: int):
        """Callback quando indexação é concluída."""
        self.indexacao_id = indexacao_id
        self.progress_bar.setValue(100)
        self.progress_label.setText('Indexação concluída!')

        QMessageBox.information(
            self,
            'Sucesso',
            f'Indexação #{indexacao_id} criada com sucesso!'
        )

        self.accept()

    def _on_erro(self, mensagem: str):
        """Callback quando ocorre erro."""
        self.btn_cancelar.setText('Fechar')
        self.btn_cancelar.setEnabled(True)
        self.progress_label.setText(f'Erro: {mensagem}')

        QMessageBox.critical(
            self,
            'Erro na indexação',
            f'Ocorreu um erro durante a indexação:\n\n{mensagem}'
        )

    def closeEvent(self, event):
        """Trata fechamento do diálogo."""
        if self.worker and self.worker.isRunning():
            # Não permitir fechar enquanto indexando
            event.ignore()
            QMessageBox.warning(
                self,
                'Operação em andamento',
                'Aguarde a indexação ser concluída.'
            )
        else:
            event.accept()
