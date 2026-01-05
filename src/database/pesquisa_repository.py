"""
Repositório para gerenciar pesquisas salvas.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any

from sqlalchemy.orm import Session

from .models import Pesquisa, inicializar_banco, criar_sessao


class PesquisaRepository:
    """Gerencia persistência de pesquisas."""

    def __init__(self, db_path: str = 'data/indexador.db'):
        """
        Inicializa o repositório.

        Args:
            db_path: Caminho do banco de dados SQLite
        """
        self.db_path = db_path
        self.engine = inicializar_banco(db_path)

    def _get_session(self) -> Session:
        """Cria uma nova sessão."""
        return criar_sessao(self.engine)

    def listar(self, limite: int = 100) -> List[Dict]:
        """
        Lista todas as pesquisas ordenadas por última execução.

        Args:
            limite: Número máximo de pesquisas a retornar

        Returns:
            Lista de dicionários com dados das pesquisas
        """
        session = self._get_session()

        try:
            pesquisas = session.query(Pesquisa).order_by(
                Pesquisa.ultima_execucao.desc().nullslast(),
                Pesquisa.data_criacao.desc()
            ).limit(limite).all()

            return [self._to_dict(p) for p in pesquisas]

        finally:
            session.close()

    def obter(self, pesquisa_id: int) -> Optional[Dict]:
        """
        Obtém pesquisa por ID.

        Args:
            pesquisa_id: ID da pesquisa

        Returns:
            Dicionário com dados da pesquisa ou None
        """
        session = self._get_session()

        try:
            pesquisa = session.query(Pesquisa).filter_by(id=pesquisa_id).first()

            if pesquisa:
                return self._to_dict(pesquisa)
            return None

        finally:
            session.close()

    def salvar(
        self,
        nome: str,
        criterios_json: Dict[str, Any],
        descricao: str = None,
        query_texto: str = None,
        indexacao_id: int = None
    ) -> Dict:
        """
        Cria nova pesquisa.

        Args:
            nome: Nome da pesquisa
            criterios_json: Estrutura de critérios
            descricao: Descrição opcional
            query_texto: Texto livre original
            indexacao_id: ID da indexação para filtrar (None = todas)

        Returns:
            Dicionário com dados da pesquisa criada
        """
        session = self._get_session()

        try:
            pesquisa = Pesquisa(
                nome=nome,
                descricao=descricao,
                criterios_json=criterios_json,
                query_texto=query_texto,
                indexacao_id=indexacao_id
            )

            session.add(pesquisa)
            session.commit()

            return self._to_dict(pesquisa)

        finally:
            session.close()

    def atualizar(self, pesquisa_id: int, **campos) -> Optional[Dict]:
        """
        Atualiza campos de uma pesquisa.

        Args:
            pesquisa_id: ID da pesquisa
            **campos: Campos a atualizar

        Returns:
            Dicionário atualizado ou None se não encontrada
        """
        session = self._get_session()

        try:
            pesquisa = session.query(Pesquisa).filter_by(id=pesquisa_id).first()

            if not pesquisa:
                return None

            # Campos permitidos para atualização
            campos_permitidos = [
                'nome', 'descricao', 'criterios_json',
                'query_texto', 'indexacao_id'
            ]

            for campo, valor in campos.items():
                if campo in campos_permitidos:
                    setattr(pesquisa, campo, valor)

            session.commit()
            return self._to_dict(pesquisa)

        finally:
            session.close()

    def deletar(self, pesquisa_id: int) -> bool:
        """
        Remove pesquisa.

        Args:
            pesquisa_id: ID da pesquisa

        Returns:
            True se removida, False se não encontrada
        """
        session = self._get_session()

        try:
            pesquisa = session.query(Pesquisa).filter_by(id=pesquisa_id).first()

            if not pesquisa:
                return False

            session.delete(pesquisa)
            session.commit()
            return True

        finally:
            session.close()

    def registrar_execucao(self, pesquisa_id: int) -> bool:
        """
        Incrementa contador e atualiza timestamp de execução.

        Args:
            pesquisa_id: ID da pesquisa

        Returns:
            True se atualizada, False se não encontrada
        """
        session = self._get_session()

        try:
            pesquisa = session.query(Pesquisa).filter_by(id=pesquisa_id).first()

            if not pesquisa:
                return False

            pesquisa.vezes_executada = (pesquisa.vezes_executada or 0) + 1
            pesquisa.ultima_execucao = datetime.now()

            session.commit()
            return True

        finally:
            session.close()

    def duplicar(self, pesquisa_id: int, novo_nome: str) -> Optional[Dict]:
        """
        Cria cópia de uma pesquisa.

        Args:
            pesquisa_id: ID da pesquisa original
            novo_nome: Nome para a cópia

        Returns:
            Dicionário com dados da cópia ou None
        """
        session = self._get_session()

        try:
            original = session.query(Pesquisa).filter_by(id=pesquisa_id).first()

            if not original:
                return None

            copia = Pesquisa(
                nome=novo_nome,
                descricao=original.descricao,
                criterios_json=original.criterios_json,
                query_texto=original.query_texto,
                indexacao_id=original.indexacao_id
            )

            session.add(copia)
            session.commit()

            return self._to_dict(copia)

        finally:
            session.close()

    def buscar_por_nome(self, termo: str, limite: int = 20) -> List[Dict]:
        """
        Busca pesquisas por nome.

        Args:
            termo: Termo a buscar no nome
            limite: Número máximo de resultados

        Returns:
            Lista de pesquisas encontradas
        """
        session = self._get_session()

        try:
            pesquisas = session.query(Pesquisa).filter(
                Pesquisa.nome.ilike(f'%{termo}%')
            ).order_by(
                Pesquisa.ultima_execucao.desc().nullslast()
            ).limit(limite).all()

            return [self._to_dict(p) for p in pesquisas]

        finally:
            session.close()

    def _to_dict(self, pesquisa: Pesquisa) -> Dict:
        """Converte objeto Pesquisa para dicionário."""
        return {
            'id': pesquisa.id,
            'nome': pesquisa.nome,
            'descricao': pesquisa.descricao,
            'criterios_json': pesquisa.criterios_json,
            'query_texto': pesquisa.query_texto,
            'indexacao_id': pesquisa.indexacao_id,
            'data_criacao': pesquisa.data_criacao,
            'data_atualizacao': pesquisa.data_atualizacao,
            'vezes_executada': pesquisa.vezes_executada or 0,
            'ultima_execucao': pesquisa.ultima_execucao
        }
