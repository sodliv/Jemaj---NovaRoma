"""
Serviço de Vendas — lógica de negócio para gerenciamento de vendas
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from fastapi import HTTPException, status
from datetime import datetime
from app.models.venda import Venda, ItemVenda
from app.schemas.venda import VendaCreate, VendaUpdate, VendaStatusUpdate


async def gerar_numero_venda(db: AsyncSession) -> str:
    """Gera o próximo número sequencial de venda."""
    result = await db.execute(select(func.count(Venda.id)))
    count = result.scalar() or 0
    return f"VDA{str(count + 1).zfill(6)}"


async def get_vendas(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    busca: str = None,
    tipo: str = None,
    status_filtro: str = None,
    data_inicio: datetime = None,
    data_fim: datetime = None,
):
    """Retorna lista de vendas com filtros."""
    query = select(Venda)

    if busca:
        query = query.where(Venda.numero.ilike(f"%{busca}%"))

    if tipo:
        query = query.where(Venda.tipo_venda == tipo)

    if status_filtro:
        query = query.where(Venda.status == status_filtro)

    if data_inicio:
        query = query.where(Venda.data_emissao >= data_inicio)

    if data_fim:
        query = query.where(Venda.data_emissao <= data_fim)

    query = query.offset(skip).limit(limit).order_by(Venda.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


async def get_venda(db: AsyncSession, venda_id: int) -> Venda:
    """Busca uma venda pelo ID."""
    result = await db.execute(select(Venda).where(Venda.id == venda_id))
    venda = result.scalar_one_or_none()
    if not venda:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Venda {venda_id} não encontrada"
        )
    return venda


async def criar_venda(db: AsyncSession, dados: VendaCreate) -> Venda:
    """Cria uma nova venda com seus itens."""
    numero = await gerar_numero_venda(db)

    # Cria a venda sem os itens
    venda_data = dados.model_dump(exclude={"itens"})
    venda = Venda(numero=numero, **venda_data)
    db.add(venda)
    await db.flush()  # Obtém o ID da venda

    # Adiciona os itens da venda
    valor_total = 0.0
    for item_data in dados.itens:
        item = ItemVenda(venda_id=venda.id, **item_data.model_dump())
        db.add(item)
        valor_total += float(item_data.valor_total)

    # Calcula o valor total da venda
    venda.valor_produtos = valor_total
    venda.valor_total = valor_total - float(dados.valor_desconto or 0) + float(dados.valor_frete or 0)

    await db.flush()
    await db.refresh(venda)
    return venda


async def atualizar_venda(
    db: AsyncSession,
    venda_id: int,
    dados: VendaUpdate
) -> Venda:
    """Atualiza dados de uma venda existente."""
    venda = await get_venda(db, venda_id)

    update_data = dados.model_dump(exclude_unset=True)
    for campo, valor in update_data.items():
        setattr(venda, campo, valor)

    await db.flush()
    await db.refresh(venda)
    return venda


async def atualizar_status_venda(
    db: AsyncSession,
    venda_id: int,
    dados: VendaStatusUpdate
) -> Venda:
    """Atualiza apenas o status de uma venda."""
    venda = await get_venda(db, venda_id)
    venda.status = dados.status
    await db.flush()
    await db.refresh(venda)
    return venda


async def excluir_venda(db: AsyncSession, venda_id: int):
    """Exclui uma venda e seus itens."""
    venda = await get_venda(db, venda_id)
    await db.delete(venda)
    await db.flush()
    return {"message": "Venda excluída com sucesso"}
