"""
Serviço de Clientes — lógica de negócio para gerenciamento de clientes
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from fastapi import HTTPException, status
from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteUpdate


async def get_clientes(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    busca: str = None,
    status_filtro: str = None
):
    """Retorna lista de clientes com filtros opcionais de busca e status."""
    query = select(Cliente)

    if busca:
        query = query.where(
            or_(
                Cliente.nome.ilike(f"%{busca}%"),
                Cliente.cpf_cnpj.ilike(f"%{busca}%"),
                Cliente.cidade.ilike(f"%{busca}%"),
            )
        )

    if status_filtro:
        query = query.where(Cliente.status == status_filtro)

    query = query.offset(skip).limit(limit).order_by(Cliente.nome)
    result = await db.execute(query)
    return result.scalars().all()


async def get_cliente(db: AsyncSession, cliente_id: int) -> Cliente:
    """Busca um cliente pelo ID. Lança 404 se não encontrado."""
    result = await db.execute(select(Cliente).where(Cliente.id == cliente_id))
    cliente = result.scalar_one_or_none()
    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cliente {cliente_id} não encontrado"
        )
    return cliente


async def criar_cliente(db: AsyncSession, dados: ClienteCreate) -> Cliente:
    """Cria um novo cliente. Verifica duplicidade de CPF/CNPJ."""
    # Verifica se CPF/CNPJ já existe
    result = await db.execute(
        select(Cliente).where(Cliente.cpf_cnpj == dados.cpf_cnpj)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CPF/CNPJ já cadastrado no sistema"
        )

    cliente = Cliente(**dados.model_dump())
    db.add(cliente)
    await db.flush()
    await db.refresh(cliente)
    return cliente


async def atualizar_cliente(
    db: AsyncSession,
    cliente_id: int,
    dados: ClienteUpdate
) -> Cliente:
    """Atualiza os dados de um cliente existente."""
    cliente = await get_cliente(db, cliente_id)

    # Atualiza apenas os campos fornecidos (partial update)
    update_data = dados.model_dump(exclude_unset=True)
    for campo, valor in update_data.items():
        setattr(cliente, campo, valor)

    await db.flush()
    await db.refresh(cliente)
    return cliente


async def excluir_cliente(db: AsyncSession, cliente_id: int):
    """Exclui um cliente (soft delete via status inativo ou remoção física)."""
    cliente = await get_cliente(db, cliente_id)
    await db.delete(cliente)
    await db.flush()
    return {"message": "Cliente excluído com sucesso"}


async def get_historico_cliente(db: AsyncSession, cliente_id: int):
    """Retorna o histórico de vendas e contas de um cliente."""
    from app.models.venda import Venda
    from app.models.financeiro import ContaReceber

    # Verifica se cliente existe
    await get_cliente(db, cliente_id)

    # Busca vendas do cliente
    result_vendas = await db.execute(
        select(Venda)
        .where(Venda.cliente_id == cliente_id)
        .order_by(Venda.created_at.desc())
        .limit(20)
    )
    vendas = result_vendas.scalars().all()

    # Busca contas a receber do cliente
    result_cr = await db.execute(
        select(ContaReceber)
        .where(ContaReceber.cliente_id == cliente_id)
        .order_by(ContaReceber.data_vencimento.desc())
        .limit(20)
    )
    contas_receber = result_cr.scalars().all()

    return {
        "vendas": vendas,
        "contas_receber": contas_receber
    }
