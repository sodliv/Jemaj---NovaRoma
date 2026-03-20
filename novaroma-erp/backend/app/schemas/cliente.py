"""
Schemas Pydantic para Clientes
"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from enum import Enum
import re


class TipoPessoa(str, Enum):
    FISICA = "F"
    JURIDICA = "J"


class StatusCliente(str, Enum):
    ATIVO = "ativo"
    INATIVO = "inativo"
    BLOQUEADO = "bloqueado"


class ClienteBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=200, description="Nome completo ou razão social")
    cpf_cnpj: str = Field(..., description="CPF (000.000.000-00) ou CNPJ (00.000.000/0001-00)")
    tipo_pessoa: TipoPessoa = TipoPessoa.JURIDICA
    email: Optional[str] = Field(None, max_length=120)
    telefone: Optional[str] = Field(None, max_length=20)
    celular: Optional[str] = Field(None, max_length=20)
    cep: Optional[str] = Field(None, max_length=9)
    logradouro: Optional[str] = Field(None, max_length=200)
    numero: Optional[str] = Field(None, max_length=10)
    complemento: Optional[str] = Field(None, max_length=100)
    bairro: Optional[str] = Field(None, max_length=100)
    cidade: Optional[str] = Field(None, max_length=100)
    estado: Optional[str] = Field(None, max_length=2)
    limite_credito: Optional[float] = Field(default=0.0, ge=0)
    status: StatusCliente = StatusCliente.ATIVO

    @validator("cpf_cnpj")
    def validar_cpf_cnpj(cls, v):
        # Remove formatação
        numeros = re.sub(r"[^\d]", "", v)
        if len(numeros) not in (11, 14):
            raise ValueError("CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos")
        return v


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=200)
    cpf_cnpj: Optional[str] = None
    tipo_pessoa: Optional[TipoPessoa] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    celular: Optional[str] = None
    cep: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    limite_credito: Optional[float] = Field(None, ge=0)
    status: Optional[StatusCliente] = None


class ClienteResponse(ClienteBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
