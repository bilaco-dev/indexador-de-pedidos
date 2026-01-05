#!/usr/bin/env python
"""
Ponto de entrada da interface gráfica do Indexador de Pedidos.

Uso:
    python gui.py [--db CAMINHO_BANCO]

Exemplos:
    python gui.py
    python gui.py --db data/meu_banco.db
"""
import sys
import argparse
import os

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from src.ui import MainWindow


def get_app_dir():
    """Retorna o diretório da aplicação (funciona com PyInstaller)."""
    if getattr(sys, 'frozen', False):
        # Executando como executável PyInstaller
        return os.path.dirname(sys.executable)
    else:
        # Executando como script Python
        return os.path.dirname(os.path.abspath(__file__))


def main():
    """Inicia a aplicação GUI."""
    # Diretório base da aplicação
    app_dir = get_app_dir()

    # Parser de argumentos
    parser = argparse.ArgumentParser(
        description='Indexador de Pedidos - Interface Gráfica'
    )
    parser.add_argument(
        '--db',
        default=os.path.join(app_dir, 'data', 'indexador.db'),
        help='Caminho do banco de dados SQLite (padrão: data/indexador.db)'
    )
    args = parser.parse_args()

    # Garantir que diretório de dados existe
    db_dir = os.path.dirname(args.db)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    # Criar aplicação Qt
    app = QApplication(sys.argv)
    app.setApplicationName('Indexador de Pedidos')
    app.setApplicationVersion('1.0.0')
    app.setOrganizationName('Indexador')

    # Estilo básico
    app.setStyle('Fusion')

    # Criar e mostrar janela principal
    window = MainWindow(db_path=args.db)
    window.show()

    # Executar loop de eventos
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
