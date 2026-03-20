"""
Schemas Pydantic para o módulo Financeiro
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class TipoCategoria(str, Enum):
    RECEITA = "RECEITA"
    DESPESA = "DESPESA"


class TipoBanco(str, Enum):
    CONTA_CORRENTE = "CONTA_CORRENTE"
    CONTA_POUPANCA = "CONTA_POUPANCA"
    CAIXA = "CAIXA"
    INVESTIMENTO = "INVESTIMENTO"


class StatusConta(str, Enum):
    ABERTO = "ABERTO"
    PAGO = "PAGO"
    CANCELADO = "CANCELADO"
    VENCIDO = "VENCIDO"


class TipoLancamento(str, Enum):
    ENTRADA = "ENTRADA"
    SAIDA = "SAIDA"


# --- Banco ---
class BancoBase(BaseModel):
    nome: str = Field(..., max_length=100)
    agencia: Optional[str] = Field(None, max_length=20)
    conta: Optional[str] = Field(None, max_length=30)
    tipo: TipoBanco = TipoBanco.CONTA_CORRENTE
    saldo_inicial: float = Field(default=0.0)
    saldo_atual: float = Field(default=0.0)
    status: bool = True


class BancoCreate(BancoBase):
    pass


class BancoUpdate(BaseModel):
    nome: Optional[str] = None
    agencia: Optional[str] = None
    conta: Optional[str] = None
    tipo: Optional[TipoBanco] = None
    saldo_inicial: Optional[float] = None
    saldo_atual: Optional[float] = None
    status: Optional[bool] = None


class BancoResponse(BancoBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Categoria Financeira ---
class CategoriaBase(BaseModel):
    nome: str = Field(..., max_length=100)
    tipo: TipoCategoria
    descricao: Optional[str] = None
    status: bool = True


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaUpdate(BaseModel):
    nome: Optional[str] = None
    tipo: Optional[TipoCategoria] = None
    descricao: Optional[str] = None
    status: Optional[bool] = None


class CategoriaResponse(CategoriaBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Centro de Custo ---
class CentroCustoBase(BaseModel):
    nome: str = Field(..., max_length=100)
    descricao: Optional[str] = None
    status: bool = True


class CentroCustoCreate(CentroCustoBase):
    pass


class CentroCustoUpdate(BaseModel):
    nome: Optional[str] = None
    descricao: Optional[str] = None
    status: Optional[bool] = None


class CentroCustoResponse(CentroCustoBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Forma de Pagamento ---
class FormaPagamentoBase(BaseModel):
    nome: str = Field(..., max_length=100)
    tipo: Optional[str] = None
    prazo_dias: int = Field(default=0, ge=0)
    status: bool = True
    valor_minimo: float = Field(default=0.0, ge=0)
    baixa_direto: bool = False
    bloqueado: bool = False


class FormaPagamentoCreate(FormaPagamentoBase):
    pass


class FormaPagamentoUpdate(BaseModel):
    nome: Optional[str] = None
    tipo: Optional[str] = None
    prazo_dias: Optional[int] = None
    status: Optional[bool] = None
    valor_minimo: Optional[float] = None
    baixa_direto: Optional[bool] = None
    bloqueado: Optional[bool] = None


class FormaPagamentoResponse(FormaPagamentoBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Conta a Pagar ---
class ContaPagarBase(BaseModel):
    fornecedor: str = Field(..., max_length=200)
    descricao: Optional[str] = None
    valor: float = Field(..., gt=0)
    data_vencimento: datetime
    data_pagamento: Optional[datetime] = None
    status: StatusConta = StatusConta.ABERTO
    banco_id: Optional[int] = None
    categoria_id: Optional[int] = None
    forma_pagamento_id: Optional[int] = None
    centro_custo_id: Optional[int] = None
    observacao: Optional[str] = None


class ContaPagarCreate(ContaPagarBase):
    pass


class ContaPagarUpdate(BaseModel):
    fornecedor: Optional[str] = None
    descricao: Optional[str] = None
    valor: Optional[float] = Field(None, gt=0)
    data_vencimento: Optional[datetime] = None
    data_pagamento: Optional[datetime] = None
    status: Optional[StatusConta] = None
    banco_id: Optional[int] = None
    categoria_id: Optional[int] = None
    forma_pagamento_id: Optional[int] = None
    centro_custo_id: Optional[int] = None
    observacao: Optional[str] = None


class ContaPagarBaixa(BaseModel):
    data_pagamento: datetime
    banco_id: Optional[int] = None


class ContaPagarResponse(ContaPagarBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Conta a Receber ---
class ContaReceberBase(BaseModel):
    cliente_id: Optional[int] = None
    venda_id: Optional[int] = None
    descricao: Optional[str] = None
    valor: float = Field(..., gt=0)
    data_vencimento: datetime
    data_recebimento: Optional[datetime] = None
    status: StatusConta = StatusConta.ABERTO
    banco_id: Optional[int] = None
    categoria_id: Optional[int] = None
    forma_pagamento_id: Optional[int] = None
    observacao: Optional[str] = None


class ContaReceberCreate(ContaReceberBase):
    pass


class ContaReceberUpdate(BaseModel):
    descricao: Optional[str] = None
    valor: Optional[float] = Field(None, gt=0)
    data_vencimento: Optional[datetime] = None
    data_recebimento: Optional[datetime] = None
    status: Optional[StatusConta] = None
    banco_id: Optional[int] = None
    categoria_id: Optional[int] = None
    forma_pagamento_id: Optional[int] = None
    observacao: Optional[str] = None


class ContaReceberBaixa(BaseModel):
    data_recebimento: datetime
    banco_id: Optional[int] = None


class ContaReceberResponse(ContaReceberBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Lançamento ---
class LancamentoBase(BaseModel):
    tipo: TipoLancamento
    descricao: str = Field(..., max_length=300)
    valor: float = Field(..., gt=0)
    data_lancamento: datetime
    banco_id: Optional[int] = None
    categoria_id: Optional[int] = None
    forma_pagamento_id: Optional[int] = None
    referencia: Optional[str] = None


class LancamentoCreate(LancamentoBase):
    pass


class LancamentoResponse(LancamentoBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
