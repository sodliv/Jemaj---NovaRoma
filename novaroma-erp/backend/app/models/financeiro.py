"""
Models SQLAlchemy para o módulo Financeiro
Inclui: Bancos, Categorias, Centro de Custo, Formas de Pagamento,
        Contas a Pagar, Contas a Receber e Lançamentos
"""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class TipoCategoria(str, enum.Enum):
    RECEITA = "RECEITA"
    DESPESA = "DESPESA"


class TipoBanco(str, enum.Enum):
    CONTA_CORRENTE = "CONTA_CORRENTE"
    CONTA_POUPANCA = "CONTA_POUPANCA"
    CAIXA = "CAIXA"
    INVESTIMENTO = "INVESTIMENTO"


class StatusConta(str, enum.Enum):
    ABERTO = "ABERTO"
    PAGO = "PAGO"
    CANCELADO = "CANCELADO"
    VENCIDO = "VENCIDO"


class TipoLancamento(str, enum.Enum):
    ENTRADA = "ENTRADA"
    SAIDA = "SAIDA"


class Banco(Base):
    """Model de Banco — contas bancárias da empresa."""
    __tablename__ = "bancos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    agencia = Column(String(20), nullable=True)
    conta = Column(String(30), nullable=True)
    tipo = Column(SAEnum(TipoBanco), default=TipoBanco.CONTA_CORRENTE)
    saldo_inicial = Column(Numeric(15, 2), default=0.00)
    saldo_atual = Column(Numeric(15, 2), default=0.00)
    status = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relacionamentos
    contas_pagar = relationship("ContaPagar", back_populates="banco", lazy="select")
    contas_receber = relationship("ContaReceber", back_populates="banco", lazy="select")
    lancamentos = relationship("Lancamento", back_populates="banco", lazy="select")


class CategoriaFinanceira(Base):
    """Model de Categoria Financeira — classifica receitas e despesas."""
    __tablename__ = "categorias_financeiras"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    tipo = Column(SAEnum(TipoCategoria), nullable=False)
    descricao = Column(String(300), nullable=True)
    status = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CentroCusto(Base):
    """Model de Centro de Custo — agrupamento gerencial de despesas."""
    __tablename__ = "centro_custo"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(String(300), nullable=True)
    status = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class FormaPagamento(Base):
    """
    Model de Forma de Pagamento — define como os pagamentos são processados.
    Inclui campos como no SIC7: bloqueado, baixa_direto, valor_minimo.
    """
    __tablename__ = "formas_pagamento"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    tipo = Column(String(50), nullable=True)
    prazo_dias = Column(Integer, default=0)
    status = Column(Boolean, default=True)
    valor_minimo = Column(Numeric(15, 2), default=0.00)
    baixa_direto = Column(Boolean, default=False)
    bloqueado = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ContaPagar(Base):
    """Model de Conta a Pagar — obrigações financeiras da empresa."""
    __tablename__ = "contas_pagar"

    id = Column(Integer, primary_key=True, index=True)
    fornecedor = Column(String(200), nullable=False)
    descricao = Column(String(300), nullable=True)
    valor = Column(Numeric(15, 2), nullable=False)
    data_vencimento = Column(DateTime(timezone=True), nullable=False)
    data_pagamento = Column(DateTime(timezone=True), nullable=True)
    status = Column(SAEnum(StatusConta), default=StatusConta.ABERTO, nullable=False)

    # Referências
    banco_id = Column(Integer, ForeignKey("bancos.id"), nullable=True)
    categoria_id = Column(Integer, ForeignKey("categorias_financeiras.id"), nullable=True)
    forma_pagamento_id = Column(Integer, ForeignKey("formas_pagamento.id"), nullable=True)
    centro_custo_id = Column(Integer, ForeignKey("centro_custo.id"), nullable=True)

    observacao = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relacionamentos
    banco = relationship("Banco", back_populates="contas_pagar")
    categoria = relationship("CategoriaFinanceira")
    forma_pagamento = relationship("FormaPagamento")
    centro_custo = relationship("CentroCusto")


class ContaReceber(Base):
    """Model de Conta a Receber — créditos a receber pela empresa."""
    __tablename__ = "contas_receber"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=True)
    venda_id = Column(Integer, ForeignKey("vendas.id"), nullable=True)
    descricao = Column(String(300), nullable=True)
    valor = Column(Numeric(15, 2), nullable=False)
    data_vencimento = Column(DateTime(timezone=True), nullable=False)
    data_recebimento = Column(DateTime(timezone=True), nullable=True)
    status = Column(SAEnum(StatusConta), default=StatusConta.ABERTO, nullable=False)

    # Referências
    banco_id = Column(Integer, ForeignKey("bancos.id"), nullable=True)
    categoria_id = Column(Integer, ForeignKey("categorias_financeiras.id"), nullable=True)
    forma_pagamento_id = Column(Integer, ForeignKey("formas_pagamento.id"), nullable=True)

    observacao = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relacionamentos
    cliente = relationship("Cliente", back_populates="contas_receber")
    venda = relationship("Venda", back_populates="contas_receber")
    banco = relationship("Banco", back_populates="contas_receber")
    categoria = relationship("CategoriaFinanceira")
    forma_pagamento = relationship("FormaPagamento")


class Lancamento(Base):
    """
    Model de Lançamento Financeiro — registro de todas as movimentações
    bancárias, sejam entradas ou saídas.
    """
    __tablename__ = "lancamentos"

    id = Column(Integer, primary_key=True, index=True)
    tipo = Column(SAEnum(TipoLancamento), nullable=False)
    descricao = Column(String(300), nullable=False)
    valor = Column(Numeric(15, 2), nullable=False)
    data_lancamento = Column(DateTime(timezone=True), nullable=False)

    # Referências
    banco_id = Column(Integer, ForeignKey("bancos.id"), nullable=True)
    categoria_id = Column(Integer, ForeignKey("categorias_financeiras.id"), nullable=True)
    forma_pagamento_id = Column(Integer, ForeignKey("formas_pagamento.id"), nullable=True)
    referencia = Column(String(100), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relacionamentos
    banco = relationship("Banco", back_populates="lancamentos")
    categoria = relationship("CategoriaFinanceira")
    forma_pagamento = relationship("FormaPagamento")
