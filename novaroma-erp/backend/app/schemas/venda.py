"""
Schemas Pydantic para Vendas e Itens de Venda
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TipoVenda(str, Enum):
    VENDA = "VENDA"
    DEVOLUCAO = "DEVOLUCAO"
    COMPLEMENTO = "COMPLEMENTO"


class TipoNF(str, Enum):
    ENTRADA = "0"
    SAIDA = "1"


class StatusVenda(str, Enum):
    LIBERADO = "LIBERADO"
    BLOQUEADO = "BLOQUEADO"
    CANCELADO = "CANCELADO"


class ItemVendaBase(BaseModel):
    produto_id: int
    quantidade: float = Field(..., gt=0)
    valor_unitario: float = Field(..., gt=0)
    valor_total: float = Field(..., gt=0)
    cfop: Optional[str] = None


class ItemVendaCreate(ItemVendaBase):
    pass


class ItemVendaResponse(ItemVendaBase):
    id: int
    venda_id: int

    class Config:
        from_attributes = True


class VendaBase(BaseModel):
    cliente_id: int
    data_emissao: Optional[datetime] = None
    data_entrega: Optional[datetime] = None
    tipo_venda: TipoVenda = TipoVenda.VENDA
    natureza_operacao: Optional[str] = None
    cfop: Optional[str] = None
    tipo_nf: TipoNF = TipoNF.SAIDA
    status: StatusVenda = StatusVenda.LIBERADO
    valor_produtos: float = Field(default=0.0, ge=0)
    valor_desconto: float = Field(default=0.0, ge=0)
    valor_frete: float = Field(default=0.0, ge=0)
    valor_total: float = Field(default=0.0, ge=0)
    observacao: Optional[str] = None


class VendaCreate(VendaBase):
    itens: List[ItemVendaCreate] = []


class VendaUpdate(BaseModel):
    cliente_id: Optional[int] = None
    data_entrega: Optional[datetime] = None
    tipo_venda: Optional[TipoVenda] = None
    natureza_operacao: Optional[str] = None
    cfop: Optional[str] = None
    tipo_nf: Optional[TipoNF] = None
    status: Optional[StatusVenda] = None
    valor_desconto: Optional[float] = Field(None, ge=0)
    valor_frete: Optional[float] = Field(None, ge=0)
    observacao: Optional[str] = None


class VendaStatusUpdate(BaseModel):
    status: StatusVenda


class VendaResponse(VendaBase):
    id: int
    numero: str
    itens: List[ItemVendaResponse] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
