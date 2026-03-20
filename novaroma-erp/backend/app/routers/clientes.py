"""
Router FastAPI para Clientes — CRUD completo e histórico
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.core.database import get_db
from app.schemas.cliente import ClienteCreate, ClienteUpdate, ClienteResponse
from app.services import cliente_service

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.get("", response_model=List[ClienteResponse])
async def listar_clientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    busca: Optional[str] = Query(None, description="Busca por nome ou CPF/CNPJ"),
    status: Optional[str] = Query(None, description="Filtro por status"),
    db: AsyncSession = Depends(get_db)
):
    """Lista todos os clientes com paginação e filtros."""
    return await cliente_service.get_clientes(db, skip=skip, limit=limit, busca=busca, status_filtro=status)


@router.post("", response_model=ClienteResponse, status_code=201)
async def criar_cliente(dados: ClienteCreate, db: AsyncSession = Depends(get_db)):
    """Cria um novo cliente."""
    return await cliente_service.criar_cliente(db, dados)


@router.get("/{cliente_id}", response_model=ClienteResponse)
async def obter_cliente(cliente_id: int, db: AsyncSession = Depends(get_db)):
    """Obtém um cliente pelo ID."""
    return await cliente_service.get_cliente(db, cliente_id)


@router.put("/{cliente_id}", response_model=ClienteResponse)
async def atualizar_cliente(
    cliente_id: int,
    dados: ClienteUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Atualiza os dados de um cliente."""
    return await cliente_service.atualizar_cliente(db, cliente_id, dados)


@router.delete("/{cliente_id}", status_code=200)
async def excluir_cliente(cliente_id: int, db: AsyncSession = Depends(get_db)):
    """Remove um cliente do sistema."""
    return await cliente_service.excluir_cliente(db, cliente_id)


@router.get("/{cliente_id}/historico")
async def historico_cliente(cliente_id: int, db: AsyncSession = Depends(get_db)):
    """Retorna o histórico de vendas e financeiro de um cliente."""
    return await cliente_service.get_historico_cliente(db, cliente_id)
