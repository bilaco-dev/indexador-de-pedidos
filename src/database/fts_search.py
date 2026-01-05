"""
Sistema de busca Full-Text Search usando SQLite FTS5.
"""
import sqlite3
from typing import List, Dict, Tuple


class FullTextSearch:
    """Gerenciador de busca full-text usando FTS5."""

    def __init__(self, db_path='data/indexador.db'):
        self.db_path = db_path
        self._criar_tabela_fts()

    def _criar_tabela_fts(self):
        """Cria a tabela FTS5 se não existir."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Criar tabela FTS5 para conteúdo dos arquivos
        cursor.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS conteudo_fts USING fts5(
                arquivo_id UNINDEXED,
                caminho_completo UNINDEXED,
                nome_arquivo,
                pasta_pai,
                hierarquia_pastas,
                conteudo_texto,
                tokenize='unicode61 remove_diacritics 1'
            )
        """)

        conn.commit()
        conn.close()

    def indexar_arquivo(self, arquivo_id: int, caminho: str, nome: str,
                       pasta: str, hierarquia: str, conteudo: str):
        """Indexa o conteúdo de um arquivo no FTS5."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO conteudo_fts (arquivo_id, caminho_completo, nome_arquivo,
                                      pasta_pai, hierarquia_pastas, conteudo_texto)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (arquivo_id, caminho, nome, pasta, hierarquia, conteudo))

        conn.commit()
        conn.close()

    def buscar(self, query: str, indexacao_id: int = None,
               limit: int = 100) -> List[Dict]:
        """
        Busca no conteúdo indexado.

        Args:
            query: Termo ou expressão de busca (sintaxe FTS5)
            indexacao_id: Filtrar por indexação específica
            limit: Número máximo de resultados

        Returns:
            Lista de dicionários com resultados e snippets
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Query base
        sql = """
            SELECT
                fts.arquivo_id,
                fts.caminho_completo,
                fts.nome_arquivo,
                fts.pasta_pai,
                fts.hierarquia_pastas,
                snippet(conteudo_fts, 5, '<mark>', '</mark>', '...', 64) as snippet,
                rank
            FROM conteudo_fts fts
            INNER JOIN arquivos a ON a.id = fts.arquivo_id
            WHERE conteudo_fts MATCH ?
        """

        params = [query]

        # Filtrar por indexação se especificado
        if indexacao_id:
            sql += " AND a.indexacao_id = ?"
            params.append(indexacao_id)

        sql += " ORDER BY rank LIMIT ?"
        params.append(limit)

        cursor.execute(sql, params)

        resultados = []
        for row in cursor.fetchall():
            resultados.append({
                'arquivo_id': row['arquivo_id'],
                'caminho': row['caminho_completo'],
                'nome': row['nome_arquivo'],
                'pasta': row['pasta_pai'],
                'hierarquia': row['hierarquia_pastas'],
                'snippet': row['snippet'],
                'rank': row['rank']
            })

        conn.close()
        return resultados

    def buscar_multiplos_termos(self, termos: List[str], operador: str = 'OR',
                               indexacao_id: int = None, limit: int = 100) -> List[Dict]:
        """
        Busca múltiplos termos com operador lógico.

        Args:
            termos: Lista de termos para buscar
            operador: 'OR' ou 'AND'
            indexacao_id: Filtrar por indexação
            limit: Máximo de resultados

        Returns:
            Lista de resultados
        """
        # Construir query FTS5
        if operador.upper() == 'AND':
            query = ' AND '.join(f'"{termo}"' for termo in termos)
        else:  # OR
            query = ' OR '.join(f'"{termo}"' for termo in termos)

        return self.buscar(query, indexacao_id, limit)

    def buscar_em_campo(self, campo: str, valor: str,
                       indexacao_id: int = None) -> List[Dict]:
        """
        Busca em um campo específico.

        Args:
            campo: nome_arquivo, pasta_pai, hierarquia_pastas ou conteudo_texto
            valor: Valor a buscar
            indexacao_id: Filtrar por indexação

        Returns:
            Lista de resultados
        """
        query = f'{campo}:"{valor}"'
        return self.buscar(query, indexacao_id)

    def limpar_indexacao(self, indexacao_id: int):
        """Remove todos os registros FTS de uma indexação."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM conteudo_fts
            WHERE arquivo_id IN (
                SELECT id FROM arquivos WHERE indexacao_id = ?
            )
        """, (indexacao_id,))

        conn.commit()
        conn.close()

    def obter_estatisticas(self) -> Dict:
        """Retorna estatísticas do índice FTS."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM conteudo_fts")
        total_documentos = cursor.fetchone()[0]

        conn.close()

        return {
            'total_documentos': total_documentos
        }
