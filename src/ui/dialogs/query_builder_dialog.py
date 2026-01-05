"""
Diálogo visual para construir queries de pesquisa.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QGroupBox, QComboBox, QScrollArea, QWidget,
    QFrame, QCheckBox, QMessageBox, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from src.search.query_parser import QueryParser


class TermWidget(QFrame):
    """Widget para um termo de busca individual."""

    removido = pyqtSignal(object)  # self
    alterado = pyqtSignal()

    FIELDS = [
        ('conteudo', 'Conteúdo'),
        ('nome_arquivo', 'Nome do arquivo'),
        ('caminho', 'Caminho'),
        ('todos', 'Todos os campos'),
    ]

    MODIFIERS = [
        ('contains', 'contém'),
        ('not_contains', 'NÃO contém'),
        ('exact', 'exatamente'),
        ('starts_with', 'começa com'),
        ('ends_with', 'termina com'),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface do termo."""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet('''
            TermWidget {
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 4px;
            }
        ''')

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # Campo (onde buscar)
        self.field_combo = QComboBox()
        self.field_combo.setMinimumWidth(120)
        for value, label in self.FIELDS:
            self.field_combo.addItem(label, value)
        self.field_combo.currentIndexChanged.connect(self._on_change)
        layout.addWidget(self.field_combo)

        # Modificador (como buscar)
        self.modifier_combo = QComboBox()
        self.modifier_combo.setMinimumWidth(100)
        for value, label in self.MODIFIERS:
            self.modifier_combo.addItem(label, value)
        self.modifier_combo.currentIndexChanged.connect(self._on_change)
        layout.addWidget(self.modifier_combo)

        # Valor
        self.value_input = QLineEdit()
        self.value_input.setPlaceholderText('Digite o termo...')
        self.value_input.textChanged.connect(self._on_change)
        layout.addWidget(self.value_input, 1)

        # Botão remover
        btn_remover = QPushButton('×')
        btn_remover.setMaximumWidth(30)
        btn_remover.setToolTip('Remover termo')
        btn_remover.clicked.connect(lambda: self.removido.emit(self))
        layout.addWidget(btn_remover)

    def _on_change(self):
        """Emite sinal quando algo muda."""
        self.alterado.emit()

    def get_term(self) -> dict:
        """Retorna o termo como dicionário."""
        return {
            'type': 'text',
            'value': self.value_input.text().strip(),
            'field': self.field_combo.currentData(),
            'modifier': self.modifier_combo.currentData()
        }

    def set_term(self, term: dict):
        """Define o termo a partir de dicionário."""
        # Campo
        field = term.get('field', 'conteudo')
        for i in range(self.field_combo.count()):
            if self.field_combo.itemData(i) == field:
                self.field_combo.setCurrentIndex(i)
                break

        # Modificador
        modifier = term.get('modifier', 'contains')
        for i in range(self.modifier_combo.count()):
            if self.modifier_combo.itemData(i) == modifier:
                self.modifier_combo.setCurrentIndex(i)
                break

        # Valor
        self.value_input.setText(term.get('value', ''))

    def is_valid(self) -> bool:
        """Verifica se o termo é válido."""
        return bool(self.value_input.text().strip())


class GroupWidget(QFrame):
    """Widget para um grupo de termos."""

    removido = pyqtSignal(object)  # self
    alterado = pyqtSignal()

    def __init__(self, parent=None, is_root: bool = False):
        super().__init__(parent)
        self.is_root = is_root
        self.terms = []  # Lista de TermWidget ou GroupWidget
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface do grupo."""
        if not self.is_root:
            self.setFrameShape(QFrame.Shape.StyledPanel)
            self.setStyleSheet('''
                GroupWidget {
                    background-color: #f0f0f0;
                    border: 1px solid #ccc;
                    border-radius: 4px;
                    margin: 4px;
                }
            ''')

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        # Header do grupo
        header = QHBoxLayout()

        if not self.is_root:
            label = QLabel('Subgrupo')
            label.setStyleSheet('font-weight: bold; color: #666;')
            header.addWidget(label)

        # Operador do grupo
        self.operator_combo = QComboBox()
        self.operator_combo.addItem('E (AND)', 'AND')
        self.operator_combo.addItem('OU (OR)', 'OR')
        self.operator_combo.currentIndexChanged.connect(self._on_change)
        header.addWidget(self.operator_combo)

        header.addStretch()

        if not self.is_root:
            # Botão remover grupo
            btn_remover = QPushButton('× Remover grupo')
            btn_remover.clicked.connect(lambda: self.removido.emit(self))
            header.addWidget(btn_remover)

        main_layout.addLayout(header)

        # Container de termos
        self.terms_container = QWidget()
        self.terms_layout = QVBoxLayout(self.terms_container)
        self.terms_layout.setContentsMargins(0, 0, 0, 0)
        self.terms_layout.setSpacing(4)
        main_layout.addWidget(self.terms_container)

        # Botões de adicionar
        btn_layout = QHBoxLayout()

        btn_add_term = QPushButton('+ Adicionar termo')
        btn_add_term.clicked.connect(self.adicionar_termo)
        btn_layout.addWidget(btn_add_term)

        btn_add_group = QPushButton('+ Adicionar subgrupo')
        btn_add_group.clicked.connect(self.adicionar_grupo)
        btn_layout.addWidget(btn_add_group)

        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

    def _on_change(self):
        """Emite sinal quando algo muda."""
        self.alterado.emit()

    def adicionar_termo(self, term_data: dict = None) -> TermWidget:
        """Adiciona um novo termo ao grupo."""
        term = TermWidget()
        if term_data:
            term.set_term(term_data)
        term.removido.connect(self._remover_item)
        term.alterado.connect(self._on_change)
        self.terms.append(term)
        self.terms_layout.addWidget(term)
        self._on_change()
        return term

    def adicionar_grupo(self) -> 'GroupWidget':
        """Adiciona um subgrupo."""
        grupo = GroupWidget(is_root=False)
        grupo.removido.connect(self._remover_item)
        grupo.alterado.connect(self._on_change)
        self.terms.append(grupo)
        self.terms_layout.addWidget(grupo)
        self._on_change()
        return grupo

    def _remover_item(self, item):
        """Remove um termo ou grupo."""
        if item in self.terms:
            self.terms.remove(item)
            item.setParent(None)
            item.deleteLater()
            self._on_change()

    def get_terms(self) -> list:
        """Retorna lista de termos do grupo."""
        result = []
        for item in self.terms:
            if isinstance(item, TermWidget):
                term = item.get_term()
                if term.get('value'):  # Ignorar termos vazios
                    result.append(term)
            elif isinstance(item, GroupWidget):
                sub_terms = item.get_terms()
                if sub_terms:  # Ignorar grupos vazios
                    result.append({
                        'type': 'group',
                        'operator': item.operator_combo.currentData(),
                        'terms': sub_terms
                    })
        return result

    def get_operator(self) -> str:
        """Retorna o operador do grupo."""
        return self.operator_combo.currentData()

    def clear(self):
        """Remove todos os termos."""
        for item in self.terms[:]:
            self._remover_item(item)

    def load_terms(self, terms: list):
        """Carrega termos a partir de lista."""
        self.clear()
        for term in terms:
            if term.get('type') == 'group':
                grupo = self.adicionar_grupo()
                # Definir operador
                op = term.get('operator', 'AND')
                idx = 0 if op == 'AND' else 1
                grupo.operator_combo.setCurrentIndex(idx)
                # Carregar sub-termos
                grupo.load_terms(term.get('terms', []))
            else:
                self.adicionar_termo(term)


class QueryBuilderDialog(QDialog):
    """Diálogo para construir queries visualmente."""

    def __init__(self, db_path: str = 'data/indexador.db',
                 criterios: dict = None, parent=None):
        super().__init__(parent)
        self.db_path = db_path
        self.parser = QueryParser()
        self.resultado_criterios = None
        self._setup_ui()

        # Carregar critérios se fornecidos
        if criterios:
            self._carregar_criterios(criterios)
        else:
            # Adicionar um termo inicial
            self.root_group.adicionar_termo()

    def _setup_ui(self):
        """Configura a interface do diálogo."""
        self.setWindowTitle('Construtor de Pesquisa')
        self.setMinimumSize(700, 500)
        self.setModal(True)

        layout = QVBoxLayout(self)

        # Área de scroll para o grupo principal
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        # Grupo raiz
        self.root_group = GroupWidget(is_root=True)
        self.root_group.alterado.connect(self._atualizar_preview)
        scroll.setWidget(self.root_group)
        layout.addWidget(scroll, 1)

        # Filtros
        filtros_group = QGroupBox('Filtros')
        filtros_layout = QHBoxLayout(filtros_group)

        filtros_layout.addWidget(QLabel('Tipos de arquivo:'))

        self.check_pdf = QCheckBox('PDF')
        self.check_pdf.setChecked(True)
        self.check_pdf.stateChanged.connect(self._atualizar_preview)
        filtros_layout.addWidget(self.check_pdf)

        self.check_excel = QCheckBox('Excel')
        self.check_excel.setChecked(True)
        self.check_excel.stateChanged.connect(self._atualizar_preview)
        filtros_layout.addWidget(self.check_excel)

        self.check_texto = QCheckBox('Texto')
        self.check_texto.setChecked(True)
        self.check_texto.stateChanged.connect(self._atualizar_preview)
        filtros_layout.addWidget(self.check_texto)

        self.check_outros = QCheckBox('Outros')
        self.check_outros.setChecked(True)
        self.check_outros.stateChanged.connect(self._atualizar_preview)
        filtros_layout.addWidget(self.check_outros)

        filtros_layout.addStretch()
        layout.addWidget(filtros_group)

        # Preview
        preview_group = QGroupBox('Preview da Query')
        preview_layout = QVBoxLayout(preview_group)

        self.preview_label = QLabel('')
        self.preview_label.setWordWrap(True)
        self.preview_label.setStyleSheet(
            'background-color: #f5f5f5; padding: 8px; '
            'border-radius: 4px; font-family: monospace;'
        )
        preview_layout.addWidget(self.preview_label)

        layout.addWidget(preview_group)

        # Botões
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancelar = QPushButton('Cancelar')
        btn_cancelar.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancelar)

        btn_aplicar = QPushButton('Aplicar')
        btn_aplicar.clicked.connect(self._aplicar)
        btn_layout.addWidget(btn_aplicar)

        btn_executar = QPushButton('Executar')
        btn_executar.setDefault(True)
        btn_executar.clicked.connect(self._executar)
        btn_layout.addWidget(btn_executar)

        layout.addLayout(btn_layout)

        # Atualizar preview inicial
        self._atualizar_preview()

    def _atualizar_preview(self):
        """Atualiza o preview da query."""
        criterios = self._construir_criterios()
        query_text = self.parser.to_display(criterios)

        if query_text:
            self.preview_label.setText(query_text)
        else:
            self.preview_label.setText('(adicione termos para ver o preview)')

    def _construir_criterios(self) -> dict:
        """Constrói estrutura de critérios a partir da interface."""
        terms = self.root_group.get_terms()
        operator = self.root_group.get_operator()

        # Filtros de tipo
        tipos = []
        if self.check_pdf.isChecked():
            tipos.append('pdf')
        if self.check_excel.isChecked():
            tipos.extend(['xlsx', 'xls', 'xlsm'])
        if self.check_texto.isChecked():
            tipos.extend(['txt', 'log', 'csv', 'md'])
        if self.check_outros.isChecked():
            tipos.extend(['json', 'xml', 'html', 'docx'])

        return {
            'version': 1,
            'operator': operator,
            'terms': terms,
            'filters': {
                'tipos_arquivo': tipos if tipos else None
            }
        }

    def _carregar_criterios(self, criterios: dict):
        """Carrega critérios na interface."""
        # Operador principal
        operator = criterios.get('operator', 'AND')
        idx = 0 if operator == 'AND' else 1
        self.root_group.operator_combo.setCurrentIndex(idx)

        # Termos
        terms = criterios.get('terms', [])
        self.root_group.load_terms(terms)

        # Filtros
        filtros = criterios.get('filters', {})
        tipos = filtros.get('tipos_arquivo', [])
        if tipos:
            self.check_pdf.setChecked('pdf' in tipos)
            self.check_excel.setChecked(any(t in tipos for t in ['xlsx', 'xls']))
            self.check_texto.setChecked(any(t in tipos for t in ['txt', 'log', 'csv']))
            self.check_outros.setChecked(any(t in tipos for t in ['json', 'xml', 'html']))

        self._atualizar_preview()

    def _aplicar(self):
        """Aplica os critérios sem executar."""
        criterios = self._construir_criterios()

        # Validar
        valido, erro = self.parser.validate(criterios)
        if not valido:
            QMessageBox.warning(self, 'Critérios inválidos', erro)
            return

        if not criterios.get('terms'):
            QMessageBox.warning(
                self, 'Pesquisa vazia',
                'Adicione pelo menos um termo de busca.'
            )
            return

        self.resultado_criterios = criterios
        self.accept()

    def _executar(self):
        """Aplica e marca para executar."""
        self._aplicar()

    def get_criterios(self) -> dict:
        """Retorna os critérios construídos."""
        return self.resultado_criterios

    def get_query_text(self) -> str:
        """Retorna o texto da query."""
        if self.resultado_criterios:
            return self.parser.to_display(self.resultado_criterios)
        return ''
