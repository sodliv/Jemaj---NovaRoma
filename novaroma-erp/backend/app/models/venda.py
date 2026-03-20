"""
Models SQLAlchemy para Vendas e Itens de Venda
"""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class TipoVenda(str, enum.Enum):
    VENDA = "VENDA"
    DEVOLUCAO = "DEVOLUCAO"
    COMPLEMENTO = "COMPLEMENTO"


class TipoNF(str, enum.Enum):
    ENTRADA = "0"
    SAIDA = "1"


class StatusVenda(str, enum.Enum):
    LIBERADO = "LIBERADO"
    BLOQUEADO = "BLOQUEADO"
    CANCELADO = "CANCELADO"


class Venda(Base):
    """Model principal de Venda — cabeçalho do documento."""
    __tablename__ = "vendas"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(20), unique=True, nullable=False, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    data_emissao = Column(DateTime(timezone=True), server_default=func.now())
    data_entrega = Column(DateTime(timezone=True), nullable=True)

    tipo_venda = Column(SAEnum(TipoVenda), default=TipoVenda.VENDA, nullable=False)
    natureza_operacao = Column(String(100), nullable=True)
    cfop = Column(String(5), nullable=True)
    tipo_nf = Column(SAEnum(TipoNF), default=TipoNF.SAIDA, nullable=False)
    status = Column(SAEnum(StatusVenda), default=StatusVenda.LIBERADO, nullable=False)

    # Valores financeiros
    valor_produtos = Column(Numeric(15, 2), default=0.00)
    valor_desconto = Column(Numeric(15, 2), default=0.00)
    valor_frete = Column(Numeric(15, 2), default=0.00)
    valor_total = Column(Numeric(15, 2), default=0.00)

    observacao = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relacionamentos
    cliente = relationship("Cliente", back_populates="vendas")
    itens = relationship("ItemVenda", back_populates="venda", cascade="all, delete-orphan")
    notas_fiscais = relationship("NotaFiscal", back_populates="venda", lazy="select")
    contas_receber = relationship("ContaReceber", back_populates="venda", lazy="select")


class ItemVenda(Base):
    """Model de Item de Venda — detalhes de cada produto na venda."""
    __tablename__ = "itens_venda"

    id = Column(Integer, primary_key=True, index=True)
    venda_id = Column(Integer, ForeignKey("vendas.id", ondelete="CASCADE"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    quantidade = Column(Numeric(15, 3), nullable=False)
    valor_unitario = Column(Numeric(15, 2), nullable=False)
    valor_total = Column(Numeric(15, 2), nullable=False)
    cfop = Column(String(5), nullable=True)

    # Relacionamentos
    venda = relationship("Venda", back_populates="itens")
    produto = relationship("Produto", back_populates="itens_venda")
