"""
Router FastAPI para Relatórios — indicadores, relatórios e exportações
"""
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime, timedelta
from io import BytesIO
from app.core.database import get_db
from app.services import relatorio_service

router = APIRouter(prefix="/relatorios", tags=["Relatórios"])


@router.get("/dashboard")
async def dashboard(db: AsyncSession = Depends(get_db)):
    """Retorna os KPIs e indicadores para o dashboard principal."""
    return await relatorio_service.indicadores_dashboard(db)


@router.get("/vendas")
async def relatorio_vendas(
    data_inicio: Optional[datetime] = Query(None),
    data_fim: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Relatório de vendas por período com faturamento e ticket médio."""
    if not data_inicio:
        data_inicio = datetime.now().replace(day=1, hour=0, minute=0, second=0)
    if not data_fim:
        data_fim = datetime.now()
    return await relatorio_service.relatorio_vendas(db, data_inicio, data_fim)


@router.get("/financeiro")
async def relatorio_financeiro(
    data_inicio: Optional[datetime] = Query(None),
    data_fim: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Relatório financeiro com receitas, despesas e lucro bruto."""
    if not data_inicio:
        data_inicio = datetime.now().replace(day=1, hour=0, minute=0, second=0)
    if not data_fim:
        data_fim = datetime.now()
    return await relatorio_service.relatorio_financeiro(db, data_inicio, data_fim)


@router.get("/clientes")
async def relatorio_clientes(db: AsyncSession = Depends(get_db)):
    """Ranking de clientes por faturamento total."""
    return await relatorio_service.relatorio_clientes(db)


@router.get("/exportar/csv")
async def exportar_csv(
    tipo: str = Query("vendas", description="Tipo de relatório: vendas, financeiro ou clientes"),
    data_inicio: Optional[datetime] = Query(None),
    data_fim: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Exporta um relatório em formato CSV para download."""
    if not data_inicio:
        data_inicio = datetime.now().replace(day=1, hour=0, minute=0, second=0)
    if not data_fim:
        data_fim = datetime.now()

    if tipo == "vendas":
        dados_rel = await relatorio_service.relatorio_vendas(db, data_inicio, data_fim)
        dados = dados_rel.get("vendas", [])
    elif tipo == "financeiro":
        dados_rel = await relatorio_service.relatorio_financeiro(db, data_inicio, data_fim)
        dados = dados_rel.get("lancamentos", [])
    elif tipo == "clientes":
        dados = await relatorio_service.relatorio_clientes(db)
    else:
        dados = []

    conteudo = relatorio_service.exportar_csv(dados)
    return StreamingResponse(
        iter([conteudo]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=relatorio_{tipo}.csv"}
    )


@router.get("/exportar/excel")
async def exportar_excel(
    tipo: str = Query("vendas", description="Tipo de relatório: vendas, financeiro ou clientes"),
    data_inicio: Optional[datetime] = Query(None),
    data_fim: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Exporta um relatório em formato Excel para download."""
    if not data_inicio:
        data_inicio = datetime.now().replace(day=1, hour=0, minute=0, second=0)
    if not data_fim:
        data_fim = datetime.now()

    if tipo == "vendas":
        dados_rel = await relatorio_service.relatorio_vendas(db, data_inicio, data_fim)
        dados = dados_rel.get("vendas", [])
        nome_aba = "Vendas"
    elif tipo == "financeiro":
        dados_rel = await relatorio_service.relatorio_financeiro(db, data_inicio, data_fim)
        dados = dados_rel.get("lancamentos", [])
        nome_aba = "Financeiro"
    elif tipo == "clientes":
        dados = await relatorio_service.relatorio_clientes(db)
        nome_aba = "Clientes"
    else:
        dados = []
        nome_aba = "Relatório"

    excel_bytes = relatorio_service.exportar_excel(dados, nome_aba)
    return StreamingResponse(
        excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=relatorio_{tipo}.xlsx"}
    )
