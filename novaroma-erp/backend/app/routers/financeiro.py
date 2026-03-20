"""
Router FastAPI para o módulo Financeiro
Inclui: bancos, categorias, centros de custo, formas de pagamento,
        contas a pagar, contas a receber, lançamentos e fluxo de caixa
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime, timedelta
from app.core.database import get_db
from app.schemas.financeiro import (
    BancoCreate, BancoResponse,
    CategoriaCreate, CategoriaResponse,
    CentroCustoCreate, CentroCustoResponse,
    FormaPagamentoCreate, FormaPagamentoResponse,
    ContaPagarCreate, ContaPagarResponse, ContaPagarBaixa,
    ContaReceberCreate, ContaReceberResponse, ContaReceberBaixa,
    LancamentoCreate, LancamentoResponse
)
from app.services import financeiro_service

router = APIRouter(prefix="/financeiro", tags=["Financeiro"])


# ===== BANCOS =====
@router.get("/bancos", response_model=List[BancoResponse])
async def listar_bancos(db: AsyncSession = Depends(get_db)):
    """Lista todos os bancos ativos."""
    return await financeiro_service.get_bancos(db)


@router.post("/bancos", response_model=BancoResponse, status_code=201)
async def criar_banco(dados: BancoCreate, db: AsyncSession = Depends(get_db)):
    """Cria um novo banco."""
    return await financeiro_service.criar_banco(db, dados)


# ===== CATEGORIAS =====
@router.get("/categorias", response_model=List[CategoriaResponse])
async def listar_categorias(
    tipo: Optional[str] = Query(None, description="RECEITA ou DESPESA"),
    db: AsyncSession = Depends(get_db)
):
    """Lista categorias financeiras."""
    return await financeiro_service.get_categorias(db, tipo=tipo)


@router.post("/categorias", response_model=CategoriaResponse, status_code=201)
async def criar_categoria(dados: CategoriaCreate, db: AsyncSession = Depends(get_db)):
    """Cria uma nova categoria financeira."""
    return await financeiro_service.criar_categoria(db, dados)


# ===== CENTRO DE CUSTO =====
@router.get("/centro-custo", response_model=List[CentroCustoResponse])
async def listar_centros_custo(db: AsyncSession = Depends(get_db)):
    """Lista centros de custo."""
    return await financeiro_service.get_centros_custo(db)


@router.post("/centro-custo", response_model=CentroCustoResponse, status_code=201)
async def criar_centro_custo(dados: CentroCustoCreate, db: AsyncSession = Depends(get_db)):
    """Cria um novo centro de custo."""
    return await financeiro_service.criar_centro_custo(db, dados)


# ===== FORMAS DE PAGAMENTO =====
@router.get("/formas-pagamento", response_model=List[FormaPagamentoResponse])
async def listar_formas_pagamento(db: AsyncSession = Depends(get_db)):
    """Lista formas de pagamento ativas."""
    return await financeiro_service.get_formas_pagamento(db)


@router.post("/formas-pagamento", response_model=FormaPagamentoResponse, status_code=201)
async def criar_forma_pagamento(dados: FormaPagamentoCreate, db: AsyncSession = Depends(get_db)):
    """Cria uma nova forma de pagamento."""
    return await financeiro_service.criar_forma_pagamento(db, dados)


# ===== CONTAS A PAGAR =====
@router.get("/contas-pagar", response_model=List[ContaPagarResponse])
async def listar_contas_pagar(
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
):
    """Lista contas a pagar com filtro opcional de status."""
    return await financeiro_service.get_contas_pagar(db, status_filtro=status, skip=skip, limit=limit)


@router.post("/contas-pagar", response_model=ContaPagarResponse, status_code=201)
async def criar_conta_pagar(dados: ContaPagarCreate, db: AsyncSession = Depends(get_db)):
    """Cria uma nova conta a pagar."""
    return await financeiro_service.criar_conta_pagar(db, dados)


@router.put("/contas-pagar/{conta_id}/baixa", response_model=ContaPagarResponse)
async def baixar_conta_pagar(
    conta_id: int,
    dados: ContaPagarBaixa,
    db: AsyncSession = Depends(get_db)
):
    """Registra o pagamento de uma conta a pagar."""
    return await financeiro_service.registrar_baixa_conta_pagar(db, conta_id, dados)


# ===== CONTAS A RECEBER =====
@router.get("/contas-receber", response_model=List[ContaReceberResponse])
async def listar_contas_receber(
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
):
    """Lista contas a receber com filtro opcional de status."""
    return await financeiro_service.get_contas_receber(db, status_filtro=status, skip=skip, limit=limit)


@router.post("/contas-receber", response_model=ContaReceberResponse, status_code=201)
async def criar_conta_receber(dados: ContaReceberCreate, db: AsyncSession = Depends(get_db)):
    """Cria uma nova conta a receber."""
    return await financeiro_service.criar_conta_receber(db, dados)


@router.put("/contas-receber/{conta_id}/baixa", response_model=ContaReceberResponse)
async def baixar_conta_receber(
    conta_id: int,
    dados: ContaReceberBaixa,
    db: AsyncSession = Depends(get_db)
):
    """Registra o recebimento de uma conta a receber."""
    return await financeiro_service.registrar_baixa_conta_receber(db, conta_id, dados)


# ===== FLUXO DE CAIXA =====
@router.get("/fluxo-caixa")
async def fluxo_caixa(
    data_inicio: Optional[datetime] = Query(None),
    data_fim: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Retorna o fluxo de caixa por período."""
    if not data_inicio:
        data_inicio = datetime.now().replace(day=1, hour=0, minute=0, second=0)
    if not data_fim:
        data_fim = datetime.now()
    return await financeiro_service.get_fluxo_caixa(db, data_inicio, data_fim)


# ===== LANÇAMENTOS =====
@router.get("/lancamentos", response_model=List[LancamentoResponse])
async def listar_lancamentos(
    data_inicio: Optional[datetime] = Query(None),
    data_fim: Optional[datetime] = Query(None),
    banco_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
):
    """Lista lançamentos financeiros com filtros de período e banco."""
    return await financeiro_service.get_lancamentos(
        db, data_inicio=data_inicio, data_fim=data_fim,
        banco_id=banco_id, skip=skip, limit=limit
    )


@router.post("/lancamentos", response_model=LancamentoResponse, status_code=201)
async def criar_lancamento(dados: LancamentoCreate, db: AsyncSession = Depends(get_db)):
    """Cria um lançamento manual no fluxo de caixa."""
    return await financeiro_service.criar_lancamento(db, dados)


@router.get("/saldo-bancos")
async def saldo_bancos(db: AsyncSession = Depends(get_db)):
    """Retorna o saldo atual de todos os bancos."""
    return await financeiro_service.get_saldo_bancos(db)
