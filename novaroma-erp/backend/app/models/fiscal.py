"""
Models SQLAlchemy para o módulo Fiscal
Inclui: Notas Fiscais e Naturezas de Operação
"""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class TipoNota(str, enum.Enum):
    NFE = "NFE"
    MDFE = "MDFE"


class StatusNota(str, enum.Enum):
    RASCUNHO = "RASCUNHO"
    EMITIDA = "EMITIDA"
    CANCELADA = "CANCELADA"
    DENEGADA = "DENEGADA"


class StatusNatureza(str, enum.Enum):
    LIBERADO = "LIBERADO"
    BLOQUEADO = "BLOQUEADO"


class NotaFiscal(Base):
    """Model de Nota Fiscal Eletrônica (NF-e / MDF-e)."""
    __tablename__ = "notas_fiscais"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(20), nullable=False, index=True)
    serie = Column(String(5), default="001")
    tipo = Column(SAEnum(TipoNota), default=TipoNota.NFE, nullable=False)
    chave_acesso = Column(String(44), unique=True, nullable=True)
    status = Column(SAEnum(StatusNota), default=StatusNota.RASCUNHO, nullable=False)

    # Referências
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=True)
    venda_id = Column(Integer, ForeignKey("vendas.id"), nullable=True)

    valor_total = Column(Numeric(15, 2), default=0.00)
    data_emissao = Column(DateTime(timezone=True), nullable=True)
    xml_conteudo = Column(Text, nullable=True)
    protocolo = Column(String(50), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relacionamentos
    cliente = relationship("Cliente")
    venda = relationship("Venda", back_populates="notas_fiscais")


class NaturezaOperacao(Base):
    """
    Model de Natureza de Operação — define o tipo de operação fiscal.
    Campos idênticos ao SIC7: CFOP, tpNF, Financeiro, N Estoque, finNFe, PDV.
    """
    __tablename__ = "naturezas_operacao"

    id = Column(Integer, primary_key=True, index=True)
    descricao = Column(String(200), nullable=False)
    cfop = Column(String(5), nullable=False)
    tipo_nf = Column(String(10), default="SAIDA")
    tipo_movimentacao_estoque = Column(String(50), nullable=True)
    financeiro = Column(Boolean, default=True)
    fin_nfe = Column(String(10), nullable=True)
    tipo_doc = Column(String(50), nullable=True)
    pdv = Column(Boolean, default=False)
    devolucao = Column(Boolean, default=False)
    status = Column(SAEnum(StatusNatureza), default=StatusNatureza.LIBERADO, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
