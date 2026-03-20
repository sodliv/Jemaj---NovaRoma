"""
Model SQLAlchemy para Produtos
"""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class StatusProduto(str, enum.Enum):
    ATIVO = "ativo"
    INATIVO = "inativo"


class Produto(Base):
    """Model de Produto — cadastro, preços e estoque."""
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, nullable=False, index=True)
    descricao = Column(String(300), nullable=False)
    unidade = Column(String(6), default="UN", nullable=False)
    ncm = Column(String(10), nullable=True)
    cfop_padrao = Column(String(5), nullable=True)

    # Preços
    preco_custo = Column(Numeric(15, 2), default=0.00)
    preco_venda = Column(Numeric(15, 2), default=0.00)
    margem_lucro = Column(Numeric(8, 2), default=0.00)

    # Estoque
    estoque_atual = Column(Numeric(15, 3), default=0.000)
    estoque_minimo = Column(Numeric(15, 3), default=0.000)

    status = Column(SAEnum(StatusProduto), default=StatusProduto.ATIVO, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relacionamentos
    itens_venda = relationship("ItemVenda", back_populates="produto", lazy="select")
