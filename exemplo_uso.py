#!/usr/bin/env python3
"""
Exemplo de uso programático do sistema de indexação.
"""
from src.indexer.indexer import Indexador
from src.database.fts_search import FullTextSearch


def exemplo_basico():
    """Exemplo básico de indexação e busca."""
    print("=== Exemplo Básico ===\n")

    # Criar indexador
    indexador = Indexador(db_path='data/indexador.db')

    # Indexar uma pasta
    print("Indexando pasta...")

    def callback_progresso(atual, total, arquivo):
        if atual % 10 == 0:  # Mostrar a cada 10 arquivos
            print(f"  {atual}/{total}: {arquivo}")

    pasta_para_indexar = "/caminho/para/sua/pasta"  # ALTERE AQUI

    try:
        indexacao_id = indexador.criar_indexacao(
            pasta_para_indexar,
            callback_progresso=callback_progresso
        )
        print(f"\nIndexação criada com ID: {indexacao_id}")

    except ValueError as e:
        print(f"Erro: {e}")
        print("\nALTERE a variável 'pasta_para_indexar' no código para uma pasta válida.")
        return


def exemplo_busca():
    """Exemplo de busca no conteúdo indexado."""
    print("\n=== Exemplo de Busca ===\n")

    fts = FullTextSearch(db_path='data/indexador.db')

    # Buscar termo simples
    termo = "LONA"
    print(f"Buscando: '{termo}'")

    resultados = fts.buscar(termo, limit=10)

    if resultados:
        print(f"\nEncontrados {len(resultados)} resultados:\n")

        for i, r in enumerate(resultados, 1):
            print(f"{i}. {r['nome']}")
            print(f"   Caminho: {r['caminho']}")
            print(f"   Trecho: {r['snippet']}")
            print()
    else:
        print("Nenhum resultado encontrado.")


def exemplo_busca_multiplos_termos():
    """Exemplo de busca com múltiplos termos."""
    print("\n=== Busca com Múltiplos Termos ===\n")

    fts = FullTextSearch(db_path='data/indexador.db')

    # Buscar múltiplos termos com OR
    termos = ["LONA", "TARPAULIN", "LONA PRETA"]
    print(f"Buscando (OR): {termos}")

    resultados = fts.buscar_multiplos_termos(termos, operador='OR', limit=10)

    print(f"\nEncontrados {len(resultados)} resultados")

    # Buscar múltiplos termos com AND
    termos = ["LONA", "PRETA"]
    print(f"\nBuscando (AND): {termos}")

    resultados = fts.buscar_multiplos_termos(termos, operador='AND', limit=10)

    print(f"Encontrados {len(resultados)} resultados")


def exemplo_listar_indexacoes():
    """Exemplo de listagem de indexações."""
    print("\n=== Listar Indexações ===\n")

    indexador = Indexador(db_path='data/indexador.db')

    indexacoes = indexador.listar_indexacoes()

    if indexacoes:
        for idx in indexacoes:
            print(f"ID: {idx['id']}")
            print(f"  Pasta: {idx['pasta_raiz']}")
            print(f"  Data: {idx['data_criacao'].strftime('%d/%m/%Y %H:%M')}")
            print(f"  Arquivos: {idx['total_arquivos']}")
            print(f"  Status: {idx['status']}")
            print()
    else:
        print("Nenhuma indexação encontrada.")


def exemplo_estatisticas():
    """Exemplo de estatísticas do sistema."""
    print("\n=== Estatísticas do Sistema ===\n")

    indexador = Indexador(db_path='data/indexador.db')

    stats = indexador.obter_estatisticas()

    print(f"Total de indexações: {stats['total_indexacoes']}")
    print(f"Total de arquivos: {stats['total_arquivos']}")
    print(f"Arquivos extraídos: {stats['total_arquivos_extraidos']}")
    print(f"Taxa de sucesso: {stats['taxa_sucesso_extracao']:.1f}%")
    print(f"Documentos no FTS: {stats['fts']['total_documentos']}")


def exemplo_completo():
    """Exemplo completo: indexar, buscar e analisar."""
    print("=== Exemplo Completo ===\n")

    # 1. Listar indexações existentes
    exemplo_listar_indexacoes()

    # 2. Criar nova indexação (descomente para usar)
    # exemplo_basico()

    # 3. Fazer buscas
    # exemplo_busca()
    # exemplo_busca_multiplos_termos()

    # 4. Estatísticas
    exemplo_estatisticas()


if __name__ == '__main__':
    # Executar exemplo completo
    exemplo_completo()

    # Ou executar exemplos individuais:
    # exemplo_basico()
    # exemplo_busca()
    # exemplo_busca_multiplos_termos()
    # exemplo_listar_indexacoes()
    # exemplo_estatisticas()
