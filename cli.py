#!/usr/bin/env python3
"""
CLI para o Sistema de Indexação de Pedidos
"""
import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from datetime import datetime

from src.indexer.indexer import Indexador
from src.database.fts_search import FullTextSearch

console = Console()


@click.group()
def cli():
    """Sistema de Indexação de Pedidos - CLI"""
    pass


@cli.command()
@click.argument('pasta', type=click.Path(exists=True))
@click.option('--db', default='data/indexador.db', help='Caminho do banco de dados')
def indexar(pasta, db):
    """Indexa uma pasta e todos seus arquivos."""
    console.print(f"\n[bold cyan]Iniciando indexação de:[/bold cyan] {pasta}\n")

    indexador = Indexador(db_path=db)

    # Callback de progresso
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:

        task = None

        def callback(atual, total, arquivo):
            nonlocal task
            if task is None:
                task = progress.add_task("Indexando...", total=total)
            progress.update(task, completed=atual, description=f"Processando: {arquivo[:50]}")

        try:
            indexacao_id = indexador.criar_indexacao(pasta, callback_progresso=callback)

            console.print(f"\n[bold green]✓ Indexação concluída![/bold green]")
            console.print(f"ID da indexação: {indexacao_id}\n")

            # Mostrar estatísticas
            info = indexador.obter_indexacao(indexacao_id)
            console.print(f"Total de arquivos indexados: {info['total_arquivos']}")

        except Exception as e:
            console.print(f"\n[bold red]✗ Erro:[/bold red] {e}\n")


@cli.command()
@click.option('--db', default='data/indexador.db', help='Caminho do banco de dados')
def listar(db):
    """Lista todas as indexações."""
    indexador = Indexador(db_path=db)
    indexacoes = indexador.listar_indexacoes()

    if not indexacoes:
        console.print("\n[yellow]Nenhuma indexação encontrada.[/yellow]\n")
        return

    table = Table(title="Indexações")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Pasta Raiz", style="magenta")
    table.add_column("Data Criação", style="green")
    table.add_column("Arquivos", justify="right", style="yellow")
    table.add_column("Status", style="blue")

    for idx in indexacoes:
        table.add_row(
            str(idx['id']),
            idx['pasta_raiz'],
            idx['data_criacao'].strftime('%d/%m/%Y %H:%M'),
            str(idx['total_arquivos']),
            idx['status']
        )

    console.print()
    console.print(table)
    console.print()


@cli.command()
@click.argument('termo')
@click.option('--indexacao', type=int, help='Filtrar por ID da indexação')
@click.option('--limite', default=50, help='Número máximo de resultados')
@click.option('--db', default='data/indexador.db', help='Caminho do banco de dados')
def buscar(termo, indexacao, limite, db):
    """Busca um termo no conteúdo indexado."""
    console.print(f"\n[bold cyan]Buscando:[/bold cyan] '{termo}'\n")

    fts = FullTextSearch(db_path=db)
    resultados = fts.buscar(termo, indexacao_id=indexacao, limit=limite)

    if not resultados:
        console.print("[yellow]Nenhum resultado encontrado.[/yellow]\n")
        return

    console.print(f"[green]Encontrados {len(resultados)} resultados:[/green]\n")

    for idx, resultado in enumerate(resultados, 1):
        console.print(f"[bold]{idx}. {resultado['nome']}[/bold]")
        console.print(f"   [dim]Caminho:[/dim] {resultado['caminho']}")
        console.print(f"   [dim]Pasta:[/dim] {resultado['pasta']}")

        if resultado['snippet']:
            console.print(f"   [dim]Trecho:[/dim] {resultado['snippet']}")

        console.print()


@cli.command()
@click.option('--db', default='data/indexador.db', help='Caminho do banco de dados')
def estatisticas(db):
    """Mostra estatísticas do sistema."""
    indexador = Indexador(db_path=db)
    stats = indexador.obter_estatisticas()

    table = Table(title="Estatísticas do Sistema")
    table.add_column("Métrica", style="cyan")
    table.add_column("Valor", style="green", justify="right")

    table.add_row("Total de Indexações", str(stats['total_indexacoes']))
    table.add_row("Total de Arquivos", str(stats['total_arquivos']))
    table.add_row("Arquivos Extraídos com Sucesso", str(stats['total_arquivos_extraidos']))
    table.add_row("Taxa de Sucesso", f"{stats['taxa_sucesso_extracao']:.1f}%")
    table.add_row("Documentos no FTS", str(stats['fts']['total_documentos']))

    console.print()
    console.print(table)
    console.print()


@cli.command()
@click.argument('indexacao_id', type=int)
@click.option('--db', default='data/indexador.db', help='Caminho do banco de dados')
@click.confirmation_option(prompt='Tem certeza que deseja deletar esta indexação?')
def deletar(indexacao_id, db):
    """Deleta uma indexação."""
    indexador = Indexador(db_path=db)

    try:
        indexador.deletar_indexacao(indexacao_id)
        console.print(f"\n[bold green]✓ Indexação {indexacao_id} deletada com sucesso![/bold green]\n")
    except Exception as e:
        console.print(f"\n[bold red]✗ Erro:[/bold red] {e}\n")


if __name__ == '__main__':
    cli()
