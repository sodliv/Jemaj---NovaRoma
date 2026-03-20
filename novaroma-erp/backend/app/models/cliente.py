"""
Model SQLAlchemy para Clientes
"""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class TipoPessoa(str, enum.Enum):
    FISICA = "F"
    JURIDICA = "J"


class StatusCliente(str, enum.Enum):
    ATIVO = "ativo"
    INATIVO = "inativo"
    BLOQUEADO = "bloqueado"


class Cliente(Base):
    """Model de Cliente — dados pessoais, endereço e configurações comerciais."""
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(200), nullable=False, index=True)
    cpf_cnpj = Column(String(18), unique=True, nullable=False, index=True)
    tipo_pessoa = Column(SAEnum(TipoPessoa), default=TipoPessoa.JURIDICA, nullable=False)
    email = Column(String(120), nullable=True)
    telefone = Column(String(20), nullable=True)
    celular = Column(String(20), nullable=True)

    # Endereço
    cep = Column(String(9), nullable=True)
    logradouro = Column(String(200), nullable=True)
    numero = Column(String(10), nullable=True)
    complemento = Column(String(100), nullable=True)
    bairro = Column(String(100), nullable=True)
    cidade = Column(String(100), nullable=True)
    estado = Column(String(2), nullable=True)

    # Configurações comerciais
    limite_credito = Column(Numeric(15, 2), default=0.00)
    status = Column(SAEnum(StatusCliente), default=StatusCliente.ATIVO, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relacionamentos
    vendas = relationship("Venda", back_populates="cliente", lazy="select")
    contas_receber = relationship("ContaReceber", back_populates="cliente", lazy="select")
