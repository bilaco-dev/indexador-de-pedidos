"""
Modelos de banco de dados SQLAlchemy para o sistema de indexação de pedidos.
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean,
    DateTime, ForeignKey, JSON, create_engine
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()


class Indexacao(Base):
    """Representa um snapshot de indexação de uma pasta em um momento específico."""
    __tablename__ = 'indexacoes'

    id = Column(Integer, primary_key=True)
    pasta_raiz = Column(String, nullable=False)
    data_criacao = Column(DateTime, default=datetime.now)
    total_arquivos = Column(Integer, default=0)
    total_pastas = Column(Integer, default=0)
    status = Column(String, default='em_andamento')  # em_andamento, concluida, erro

    # Relacionamentos
    arquivos = relationship('Arquivo', back_populates='indexacao', cascade='all, delete-orphan')
    relatorios = relationship('Relatorio', back_populates='indexacao', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Indexacao(id={self.id}, pasta='{self.pasta_raiz}', status='{self.status}')>"


class Arquivo(Base):
    """Representa um arquivo indexado com todos seus metadados."""
    __tablename__ = 'arquivos'

    id = Column(Integer, primary_key=True)
    indexacao_id = Column(Integer, ForeignKey('indexacoes.id'), nullable=False)

    # Informações do caminho
    caminho_completo = Column(String, nullable=False)
    nome_arquivo = Column(String, nullable=False)
    pasta_pai = Column(String)
    hierarquia_pastas = Column(JSON)  # Lista de pastas da raiz até o arquivo

    # Informações do arquivo
    hash_conteudo = Column(String)
    tamanho_bytes = Column(Integer)
    data_modificacao = Column(DateTime)
    tipo_arquivo = Column(String)  # pdf, xlsx, txt, xml, docx, image
    eh_imagem = Column(Boolean, default=False)

    # Conteúdo extraído (texto completo)
    conteudo_texto = Column(Text)

    # Status de extração
    extracao_sucesso = Column(Boolean, default=False)
    erro_extracao = Column(Text)

    # Relacionamentos
    indexacao = relationship('Indexacao', back_populates='arquivos')
    metadados = relationship('Metadado', back_populates='arquivo', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Arquivo(id={self.id}, nome='{self.nome_arquivo}', tipo='{self.tipo_arquivo}')>"


class Metadado(Base):
    """Metadados estruturados extraídos dos arquivos."""
    __tablename__ = 'metadados'

    id = Column(Integer, primary_key=True)
    arquivo_id = Column(Integer, ForeignKey('arquivos.id'), nullable=False)

    tipo_metadado = Column(String)  # data, valor, codigo_pedido, produto, fornecedor, cliente
    valor = Column(Text)
    confianca = Column(Float, default=0.0)  # 0.0 a 1.0

    # Relacionamentos
    arquivo = relationship('Arquivo', back_populates='metadados')

    def __repr__(self):
        return f"<Metadado(tipo='{self.tipo_metadado}', valor='{self.valor}', confianca={self.confianca})>"


class Pesquisa(Base):
    """Pesquisa salva pelo usuário."""
    __tablename__ = 'pesquisas'

    id = Column(Integer, primary_key=True)
    nome = Column(String(255), nullable=False)
    descricao = Column(Text)

    # Critérios estruturados (formato JSON com termos, operadores, filtros)
    criterios_json = Column(JSON, nullable=False)

    # Texto livre original (para exibição no campo de busca)
    query_texto = Column(Text)

    # Escopo: NULL = todas indexações, ou ID específico
    indexacao_id = Column(Integer, ForeignKey('indexacoes.id'), nullable=True)

    # Auditoria
    data_criacao = Column(DateTime, default=datetime.now)
    data_atualizacao = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    vezes_executada = Column(Integer, default=0)
    ultima_execucao = Column(DateTime, nullable=True)

    # Relacionamentos
    relatorios = relationship('Relatorio', back_populates='pesquisa', cascade='all, delete-orphan')
    indexacao = relationship('Indexacao', foreign_keys=[indexacao_id])

    def __repr__(self):
        return f"<Pesquisa(id={self.id}, nome='{self.nome}')>"


class Relatorio(Base):
    """Relatório gerado pela análise de IA."""
    __tablename__ = 'relatorios'

    id = Column(Integer, primary_key=True)
    pesquisa_id = Column(Integer, ForeignKey('pesquisas.id'), nullable=False)
    indexacao_id = Column(Integer, ForeignKey('indexacoes.id'), nullable=False)

    # Conteúdo do relatório
    conteudo_json = Column(JSON)  # Resposta estruturada da IA
    conteudo_html = Column(Text)  # Versão renderizada
    resumo = Column(Text)

    # Metadados
    data_geracao = Column(DateTime, default=datetime.now)
    total_evidencias = Column(Integer, default=0)
    modelo_ia = Column(String)  # claude-3-5-sonnet-20241022, etc
    tokens_usados = Column(Integer)

    # Relacionamentos
    pesquisa = relationship('Pesquisa', back_populates='relatorios')
    indexacao = relationship('Indexacao', back_populates='relatorios')

    def __repr__(self):
        return f"<Relatorio(id={self.id}, pesquisa_id={self.pesquisa_id})>"


# Funções auxiliares

def criar_engine(db_path='data/indexador.db'):
    """Cria engine SQLAlchemy."""
    return create_engine(f'sqlite:///{db_path}', echo=False)


def criar_tabelas(engine):
    """Cria todas as tabelas no banco de dados."""
    Base.metadata.create_all(engine)


def criar_sessao(engine):
    """Cria uma sessão para interagir com o banco."""
    Session = sessionmaker(bind=engine)
    return Session()


def inicializar_banco(db_path='data/indexador.db'):
    """Inicializa o banco de dados completo."""
    engine = criar_engine(db_path)
    criar_tabelas(engine)
    return engine
