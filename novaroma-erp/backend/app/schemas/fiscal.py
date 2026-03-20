"""
Schemas Pydantic para o módulo Fiscal
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class TipoNota(str, Enum):
    NFE = "NFE"
    MDFE = "MDFE"


class StatusNota(str, Enum):
    RASCUNHO = "RASCUNHO"
    EMITIDA = "EMITIDA"
    CANCELADA = "CANCELADA"
    DENEGADA = "DENEGADA"


class StatusNatureza(str, Enum):
    LIBERADO = "LIBERADO"
    BLOQUEADO = "BLOQUEADO"


# --- Nota Fiscal ---
class NotaFiscalBase(BaseModel):
    numero: str = Field(..., max_length=20)
    serie: str = Field(default="001", max_length=5)
    tipo: TipoNota = TipoNota.NFE
    status: StatusNota = StatusNota.RASCUNHO
    cliente_id: Optional[int] = None
    venda_id: Optional[int] = None
    valor_total: float = Field(default=0.0, ge=0)
    data_emissao: Optional[datetime] = None
    xml_conteudo: Optional[str] = None
    protocolo: Optional[str] = None
    chave_acesso: Optional[str] = None


class NotaFiscalCreate(NotaFiscalBase):
    pass


class NotaFiscalUpdate(BaseModel):
    status: Optional[StatusNota] = None
    xml_conteudo: Optional[str] = None
    protocolo: Optional[str] = None
    chave_acesso: Optional[str] = None
    data_emissao: Optional[datetime] = None


class NotaFiscalCancelar(BaseModel):
    justificativa: str = Field(..., min_length=15, max_length=255)


class NotaFiscalResponse(NotaFiscalBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Natureza de Operação ---
class NaturezaOperacaoBase(BaseModel):
    descricao: str = Field(..., max_length=200)
    cfop: str = Field(..., max_length=5)
    tipo_nf: str = Field(default="SAIDA", max_length=10)
    tipo_movimentacao_estoque: Optional[str] = None
    financeiro: bool = True
    fin_nfe: Optional[str] = None
    tipo_doc: Optional[str] = None
    pdv: bool = False
    devolucao: bool = False
    status: StatusNatureza = StatusNatureza.LIBERADO


class NaturezaOperacaoCreate(NaturezaOperacaoBase):
    pass


class NaturezaOperacaoUpdate(BaseModel):
    descricao: Optional[str] = None
    cfop: Optional[str] = None
    tipo_nf: Optional[str] = None
    tipo_movimentacao_estoque: Optional[str] = None
    financeiro: Optional[bool] = None
    fin_nfe: Optional[str] = None
    tipo_doc: Optional[str] = None
    pdv: Optional[bool] = None
    devolucao: Optional[bool] = None
    status: Optional[StatusNatureza] = None


class NaturezaOperacaoResponse(NaturezaOperacaoBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
