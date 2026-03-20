"""
Router FastAPI para o módulo Fiscal
Inclui: Notas Fiscais (NF-e / MDF-e) e Naturezas de Operação
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.core.database import get_db
from app.schemas.fiscal import (
    NotaFiscalCreate, NotaFiscalResponse, NotaFiscalCancelar,
    NaturezaOperacaoCreate, NaturezaOperacaoResponse
)
from app.services import fiscal_service

router = APIRouter(prefix="/fiscal", tags=["Fiscal"])


# ===== NOTAS FISCAIS =====
@router.get("/notas-fiscais", response_model=List[NotaFiscalResponse])
async def listar_notas_fiscais(
    tipo: Optional[str] = Query(None, description="NFE ou MDFE"),
    status: Optional[str] = Query(None, description="RASCUNHO/EMITIDA/CANCELADA/DENEGADA"),
    db: AsyncSession = Depends(get_db)
):
    """Lista notas fiscais com filtros de tipo e status."""
    return await fiscal_service.get_notas_fiscais(db, tipo=tipo, status_filtro=status)


@router.post("/notas-fiscais", response_model=NotaFiscalResponse, status_code=201)
async def criar_nota_fiscal(dados: NotaFiscalCreate, db: AsyncSession = Depends(get_db)):
    """Cria uma nova nota fiscal em rascunho."""
    return await fiscal_service.criar_nota_fiscal(db, dados)


@router.post("/notas-fiscais/{nota_id}/emitir", response_model=NotaFiscalResponse)
async def emitir_nota_fiscal(nota_id: int, db: AsyncSession = Depends(get_db)):
    """Emite uma nota fiscal (altera status para EMITIDA e gera chave de acesso)."""
    return await fiscal_service.emitir_nfe(db, nota_id)


@router.post("/notas-fiscais/{nota_id}/cancelar", response_model=NotaFiscalResponse)
async def cancelar_nota_fiscal(
    nota_id: int,
    dados: NotaFiscalCancelar,
    db: AsyncSession = Depends(get_db)
):
    """Cancela uma nota fiscal emitida. Justificativa mínima de 15 caracteres."""
    return await fiscal_service.cancelar_nfe(db, nota_id, dados.justificativa)


@router.get("/notas-fiscais/{nota_id}/xml")
async def obter_xml_nota(nota_id: int, db: AsyncSession = Depends(get_db)):
    """Retorna o XML de uma nota fiscal."""
    from sqlalchemy import select
    from app.models.fiscal import NotaFiscal
    result = await db.execute(select(NotaFiscal).where(NotaFiscal.id == nota_id))
    nota = result.scalar_one_or_none()
    if not nota:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Nota fiscal não encontrada")
    return {"id": nota.id, "numero": nota.numero, "xml": nota.xml_conteudo}


# ===== NATUREZAS DE OPERAÇÃO =====
@router.get("/naturezas-operacao", response_model=List[NaturezaOperacaoResponse])
async def listar_naturezas_operacao(
    status: Optional[str] = Query(None, description="LIBERADO ou BLOQUEADO"),
    db: AsyncSession = Depends(get_db)
):
    """Lista naturezas de operação com filtro de status."""
    return await fiscal_service.get_naturezas_operacao(db, status_filtro=status)


@router.post("/naturezas-operacao", response_model=NaturezaOperacaoResponse, status_code=201)
async def criar_natureza_operacao(
    dados: NaturezaOperacaoCreate,
    db: AsyncSession = Depends(get_db)
):
    """Cria uma nova natureza de operação."""
    return await fiscal_service.criar_natureza_operacao(db, dados)


# ===== CONSULTA RECEITA FEDERAL =====
@router.get("/consultar-fornecedor/{cnpj}")
async def consultar_fornecedor(cnpj: str):
    """
    Consulta NF-e de fornecedor na Receita Federal.
    Requer integração com SEFAZ — retorna estrutura mock enquanto não configurado.
    """
    return await fiscal_service.consultar_nfe_fornecedor(cnpj)
