"""
Router FastAPI para Vendas — CRUD, status e tipos de venda
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.schemas.venda import VendaCreate, VendaUpdate, VendaResponse, VendaStatusUpdate
from app.services import venda_service

router = APIRouter(prefix="/vendas", tags=["Vendas"])


@router.get("", response_model=List[VendaResponse])
async def listar_vendas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    busca: Optional[str] = Query(None),
    tipo: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    data_inicio: Optional[datetime] = Query(None),
    data_fim: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Lista vendas com filtros de tipo, status e período."""
    return await venda_service.get_vendas(
        db, skip=skip, limit=limit, busca=busca,
        tipo=tipo, status_filtro=status,
        data_inicio=data_inicio, data_fim=data_fim
    )


@router.post("", response_model=VendaResponse, status_code=201)
async def criar_venda(dados: VendaCreate, db: AsyncSession = Depends(get_db)):
    """Cria uma nova venda com seus itens."""
    return await venda_service.criar_venda(db, dados)


@router.get("/{venda_id}", response_model=VendaResponse)
async def obter_venda(venda_id: int, db: AsyncSession = Depends(get_db)):
    """Obtém uma venda pelo ID."""
    return await venda_service.get_venda(db, venda_id)


@router.put("/{venda_id}", response_model=VendaResponse)
async def atualizar_venda(
    venda_id: int,
    dados: VendaUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Atualiza os dados de uma venda."""
    return await venda_service.atualizar_venda(db, venda_id, dados)


@router.delete("/{venda_id}", status_code=200)
async def excluir_venda(venda_id: int, db: AsyncSession = Depends(get_db)):
    """Remove uma venda do sistema."""
    return await venda_service.excluir_venda(db, venda_id)


@router.put("/{venda_id}/status", response_model=VendaResponse)
async def atualizar_status_venda(
    venda_id: int,
    dados: VendaStatusUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Atualiza apenas o status de uma venda (LIBERADO/BLOQUEADO/CANCELADO)."""
    return await venda_service.atualizar_status_venda(db, venda_id, dados)
