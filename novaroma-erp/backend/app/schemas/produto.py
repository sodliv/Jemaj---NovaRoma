"""
Schemas Pydantic para Produtos
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class StatusProduto(str, Enum):
    ATIVO = "ativo"
    INATIVO = "inativo"


class ProdutoBase(BaseModel):
    codigo: str = Field(..., max_length=50, description="Código único do produto")
    descricao: str = Field(..., min_length=2, max_length=300)
    unidade: str = Field(default="UN", max_length=6)
    ncm: Optional[str] = Field(None, max_length=10)
    cfop_padrao: Optional[str] = Field(None, max_length=5)
    preco_custo: float = Field(default=0.0, ge=0)
    preco_venda: float = Field(default=0.0, ge=0)
    margem_lucro: float = Field(default=0.0, ge=0)
    estoque_atual: float = Field(default=0.0)
    estoque_minimo: float = Field(default=0.0, ge=0)
    status: StatusProduto = StatusProduto.ATIVO


class ProdutoCreate(ProdutoBase):
    pass


class ProdutoUpdate(BaseModel):
    codigo: Optional[str] = None
    descricao: Optional[str] = None
    unidade: Optional[str] = None
    ncm: Optional[str] = None
    cfop_padrao: Optional[str] = None
    preco_custo: Optional[float] = Field(None, ge=0)
    preco_venda: Optional[float] = Field(None, ge=0)
    margem_lucro: Optional[float] = Field(None, ge=0)
    estoque_atual: Optional[float] = None
    estoque_minimo: Optional[float] = Field(None, ge=0)
    status: Optional[StatusProduto] = None


class ProdutoResponse(ProdutoBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
