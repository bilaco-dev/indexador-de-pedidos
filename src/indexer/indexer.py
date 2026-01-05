"""
Indexador principal que coordena todo o processo de indexação.
"""
import os
import json
from datetime import datetime
from typing import Callable, Optional, Dict
from sqlalchemy.orm import Session

from .file_scanner import FileScanner
from .extractors.extractor_factory import ExtractorFactory
from ..database.models import (
    Indexacao, Arquivo, inicializar_banco, criar_sessao
)
from ..database.fts_search import FullTextSearch


class Indexador:
    """Gerencia o processo completo de indexação."""

    def __init__(self, db_path: str = 'data/indexador.db'):
        """
        Inicializa o indexador.

        Args:
            db_path: Caminho do banco de dados SQLite
        """
        self.db_path = db_path

        # Criar diretório de dados se não existir
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        # Inicializar banco de dados
        self.engine = inicializar_banco(db_path)
        self.extractor_factory = ExtractorFactory()
        self.fts = FullTextSearch(db_path)

    def criar_indexacao(self, pasta_raiz: str,
                       callback_progresso: Optional[Callable] = None) -> int:
        """
        Cria uma nova indexação de uma pasta.

        Args:
            pasta_raiz: Caminho da pasta raiz para indexar
            callback_progresso: Função chamada com progresso (atual, total, arquivo)

        Returns:
            ID da indexação criada

        Raises:
            ValueError: Se a pasta não existir
        """
        # Validar pasta
        if not os.path.exists(pasta_raiz):
            raise ValueError(f"Pasta não existe: {pasta_raiz}")

        # Criar sessão do banco
        session = criar_sessao(self.engine)

        try:
            # Criar registro de indexação
            indexacao = Indexacao(
                pasta_raiz=os.path.abspath(pasta_raiz),
                status='em_andamento'
            )
            session.add(indexacao)
            session.commit()

            # Scanner de arquivos
            scanner = FileScanner(pasta_raiz)

            # Callback interno para atualizar progresso
            arquivos_processados = 0
            total_arquivos = scanner.contar_arquivos()

            def _callback_interno(info_arquivo):
                nonlocal arquivos_processados
                arquivos_processados += 1

                if callback_progresso:
                    callback_progresso(
                        arquivos_processados,
                        total_arquivos,
                        info_arquivo['nome_arquivo']
                    )

            # Varrer arquivos
            arquivos_info = scanner.varrer(callback=_callback_interno)

            # Indexar cada arquivo
            total_indexados = 0
            for idx, info in enumerate(arquivos_info, 1):
                try:
                    self._indexar_arquivo(session, indexacao.id, info)
                    total_indexados += 1

                    if callback_progresso:
                        callback_progresso(
                            idx,
                            len(arquivos_info),
                            f"Indexando: {info['nome_arquivo']}"
                        )

                except Exception as e:
                    # Continuar mesmo se um arquivo falhar
                    print(f"Erro ao indexar {info['caminho_completo']}: {e}")
                    continue

            # Atualizar status da indexação
            indexacao.total_arquivos = total_indexados
            indexacao.status = 'concluida'
            session.commit()

            return indexacao.id

        except Exception as e:
            # Marcar indexação como erro
            if 'indexacao' in locals():
                indexacao.status = 'erro'
                session.commit()
            raise e

        finally:
            session.close()

    def _indexar_arquivo(self, session: Session, indexacao_id: int,
                        info: Dict):
        """
        Indexa um arquivo individual.

        Args:
            session: Sessão do SQLAlchemy
            indexacao_id: ID da indexação
            info: Informações do arquivo do scanner
        """
        # Extrair conteúdo
        resultado_extracao = self.extractor_factory.extrair(info['caminho_completo'])

        # Criar registro do arquivo
        arquivo = Arquivo(
            indexacao_id=indexacao_id,
            caminho_completo=info['caminho_completo'],
            nome_arquivo=info['nome_arquivo'],
            pasta_pai=info['pasta_pai'],
            hierarquia_pastas=info['hierarquia_pastas'],
            hash_conteudo=info['hash_conteudo'],
            tamanho_bytes=info['tamanho_bytes'],
            data_modificacao=info['data_modificacao'],
            tipo_arquivo=info['tipo_arquivo'],
            eh_imagem=info['eh_imagem'],
            conteudo_texto=resultado_extracao['conteudo'],
            extracao_sucesso=resultado_extracao['sucesso'],
            erro_extracao=resultado_extracao['erro']
        )

        session.add(arquivo)
        session.flush()  # Para obter o ID do arquivo

        # Indexar no FTS se tiver conteúdo
        if resultado_extracao['sucesso'] and resultado_extracao['conteudo']:
            self.fts.indexar_arquivo(
                arquivo_id=arquivo.id,
                caminho=info['caminho_completo'],
                nome=info['nome_arquivo'],
                pasta=info['pasta_pai'],
                hierarquia=json.dumps(info['hierarquia_pastas'], ensure_ascii=False),
                conteudo=resultado_extracao['conteudo']
            )

        session.commit()

    def listar_indexacoes(self) -> list:
        """
        Lista todas as indexações.

        Returns:
            Lista de dicionários com informações das indexações
        """
        session = criar_sessao(self.engine)

        try:
            indexacoes = session.query(Indexacao).order_by(
                Indexacao.data_criacao.desc()
            ).all()

            resultado = []
            for idx in indexacoes:
                resultado.append({
                    'id': idx.id,
                    'pasta_raiz': idx.pasta_raiz,
                    'data_criacao': idx.data_criacao,
                    'total_arquivos': idx.total_arquivos,
                    'status': idx.status
                })

            return resultado

        finally:
            session.close()

    def obter_indexacao(self, indexacao_id: int) -> Optional[Dict]:
        """
        Obtém informações de uma indexação específica.

        Args:
            indexacao_id: ID da indexação

        Returns:
            Dicionário com informações ou None se não existir
        """
        session = criar_sessao(self.engine)

        try:
            indexacao = session.query(Indexacao).filter_by(id=indexacao_id).first()

            if not indexacao:
                return None

            return {
                'id': indexacao.id,
                'pasta_raiz': indexacao.pasta_raiz,
                'data_criacao': indexacao.data_criacao,
                'total_arquivos': indexacao.total_arquivos,
                'status': indexacao.status
            }

        finally:
            session.close()

    def deletar_indexacao(self, indexacao_id: int):
        """
        Deleta uma indexação e todos seus arquivos.

        Args:
            indexacao_id: ID da indexação
        """
        session = criar_sessao(self.engine)

        try:
            # Limpar índice FTS
            self.fts.limpar_indexacao(indexacao_id)

            # Deletar indexação (cascade vai deletar arquivos)
            indexacao = session.query(Indexacao).filter_by(id=indexacao_id).first()
            if indexacao:
                session.delete(indexacao)
                session.commit()

        finally:
            session.close()

    def obter_estatisticas(self) -> Dict:
        """
        Retorna estatísticas gerais do sistema.

        Returns:
            Dicionário com estatísticas
        """
        session = criar_sessao(self.engine)

        try:
            total_indexacoes = session.query(Indexacao).count()
            total_arquivos = session.query(Arquivo).count()
            total_arquivos_extraidos = session.query(Arquivo).filter_by(
                extracao_sucesso=True
            ).count()

            fts_stats = self.fts.obter_estatisticas()

            return {
                'total_indexacoes': total_indexacoes,
                'total_arquivos': total_arquivos,
                'total_arquivos_extraidos': total_arquivos_extraidos,
                'taxa_sucesso_extracao': (
                    total_arquivos_extraidos / total_arquivos * 100
                    if total_arquivos > 0 else 0
                ),
                'fts': fts_stats
            }

        finally:
            session.close()
