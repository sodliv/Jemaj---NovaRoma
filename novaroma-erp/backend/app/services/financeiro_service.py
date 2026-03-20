"""
Serviço Financeiro — lógica de negócio para bancos, contas, fluxo de caixa
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from fastapi import HTTPException, status
from datetime import datetime, timedelta
from app.models.financeiro import (
    Banco, CategoriaFinanceira, CentroCusto, FormaPagamento,
    ContaPagar, ContaReceber, Lancamento, StatusConta, TipoLancamento
)
from app.schemas.financeiro import (
    BancoCreate, CategoriaCreate, CentroCustoCreate, FormaPagamentoCreate,
    ContaPagarCreate, ContaReceberCreate, ContaPagarBaixa, ContaReceberBaixa,
    LancamentoCreate
)


# ===== BANCOS =====
async def get_bancos(db: AsyncSession):
    """Retorna todos os bancos ativos."""
    result = await db.execute(select(Banco).where(Banco.status == True).order_by(Banco.nome))
    return result.scalars().all()


async def criar_banco(db: AsyncSession, dados: BancoCreate) -> Banco:
    """Cria um novo banco."""
    banco = Banco(**dados.model_dump())
    banco.saldo_atual = dados.saldo_inicial  # Saldo inicial = saldo atual no cadastro
    db.add(banco)
    await db.flush()
    await db.refresh(banco)
    return banco


# ===== CATEGORIAS =====
async def get_categorias(db: AsyncSession, tipo: str = None):
    """Retorna categorias financeiras, com filtro opcional por tipo."""
    query = select(CategoriaFinanceira).where(CategoriaFinanceira.status == True)
    if tipo:
        query = query.where(CategoriaFinanceira.tipo == tipo)
    result = await db.execute(query.order_by(CategoriaFinanceira.nome))
    return result.scalars().all()


async def criar_categoria(db: AsyncSession, dados: CategoriaCreate) -> CategoriaFinanceira:
    """Cria uma nova categoria financeira."""
    cat = CategoriaFinanceira(**dados.model_dump())
    db.add(cat)
    await db.flush()
    await db.refresh(cat)
    return cat


# ===== CENTRO DE CUSTO =====
async def get_centros_custo(db: AsyncSession):
    """Retorna todos os centros de custo ativos."""
    result = await db.execute(
        select(CentroCusto).where(CentroCusto.status == True).order_by(CentroCusto.nome)
    )
    return result.scalars().all()


async def criar_centro_custo(db: AsyncSession, dados: CentroCustoCreate) -> CentroCusto:
    """Cria um novo centro de custo."""
    cc = CentroCusto(**dados.model_dump())
    db.add(cc)
    await db.flush()
    await db.refresh(cc)
    return cc


# ===== FORMAS DE PAGAMENTO =====
async def get_formas_pagamento(db: AsyncSession):
    """Retorna todas as formas de pagamento ativas."""
    result = await db.execute(
        select(FormaPagamento).where(FormaPagamento.status == True).order_by(FormaPagamento.nome)
    )
    return result.scalars().all()


async def criar_forma_pagamento(db: AsyncSession, dados: FormaPagamentoCreate) -> FormaPagamento:
    """Cria uma nova forma de pagamento."""
    fp = FormaPagamento(**dados.model_dump())
    db.add(fp)
    await db.flush()
    await db.refresh(fp)
    return fp


# ===== CONTAS A PAGAR =====
async def get_contas_pagar(db: AsyncSession, status_filtro: str = None, skip: int = 0, limit: int = 100):
    """Retorna contas a pagar com filtro opcional de status."""
    query = select(ContaPagar)
    if status_filtro:
        query = query.where(ContaPagar.status == status_filtro)
    query = query.order_by(ContaPagar.data_vencimento).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def criar_conta_pagar(db: AsyncSession, dados: ContaPagarCreate) -> ContaPagar:
    """Cria uma nova conta a pagar."""
    conta = ContaPagar(**dados.model_dump())
    db.add(conta)
    await db.flush()
    await db.refresh(conta)
    return conta


async def registrar_baixa_conta_pagar(
    db: AsyncSession,
    conta_id: int,
    dados: ContaPagarBaixa
) -> ContaPagar:
    """
    Registra o pagamento de uma conta.
    Atualiza o status para PAGO e gera lançamento no banco.
    """
    result = await db.execute(select(ContaPagar).where(ContaPagar.id == conta_id))
    conta = result.scalar_one_or_none()
    if not conta:
        raise HTTPException(status_code=404, detail="Conta a pagar não encontrada")

    if conta.status == StatusConta.PAGO:
        raise HTTPException(status_code=400, detail="Conta já está paga")

    conta.status = StatusConta.PAGO
    conta.data_pagamento = dados.data_pagamento
    if dados.banco_id:
        conta.banco_id = dados.banco_id

    # Gera lançamento de saída no banco
    banco_id = dados.banco_id or conta.banco_id
    if banco_id:
        await atualizar_saldo_banco(db, banco_id, float(conta.valor), "SAIDA")
        lancamento = Lancamento(
            tipo=TipoLancamento.SAIDA,
            descricao=f"Pagamento: {conta.descricao or conta.fornecedor}",
            valor=conta.valor,
            data_lancamento=dados.data_pagamento,
            banco_id=banco_id,
            categoria_id=conta.categoria_id,
            forma_pagamento_id=conta.forma_pagamento_id,
            referencia=f"CP-{conta.id}"
        )
        db.add(lancamento)

    await db.flush()
    await db.refresh(conta)
    return conta


# ===== CONTAS A RECEBER =====
async def get_contas_receber(db: AsyncSession, status_filtro: str = None, skip: int = 0, limit: int = 100):
    """Retorna contas a receber com filtro opcional de status."""
    query = select(ContaReceber)
    if status_filtro:
        query = query.where(ContaReceber.status == status_filtro)
    query = query.order_by(ContaReceber.data_vencimento).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def criar_conta_receber(db: AsyncSession, dados: ContaReceberCreate) -> ContaReceber:
    """Cria uma nova conta a receber."""
    conta = ContaReceber(**dados.model_dump())
    db.add(conta)
    await db.flush()
    await db.refresh(conta)
    return conta


async def registrar_baixa_conta_receber(
    db: AsyncSession,
    conta_id: int,
    dados: ContaReceberBaixa
) -> ContaReceber:
    """
    Registra o recebimento de uma conta.
    Atualiza o status para PAGO e gera lançamento de entrada.
    """
    result = await db.execute(select(ContaReceber).where(ContaReceber.id == conta_id))
    conta = result.scalar_one_or_none()
    if not conta:
        raise HTTPException(status_code=404, detail="Conta a receber não encontrada")

    if conta.status == StatusConta.PAGO:
        raise HTTPException(status_code=400, detail="Conta já foi recebida")

    conta.status = StatusConta.PAGO
    conta.data_recebimento = dados.data_recebimento
    if dados.banco_id:
        conta.banco_id = dados.banco_id

    # Gera lançamento de entrada no banco
    banco_id = dados.banco_id or conta.banco_id
    if banco_id:
        await atualizar_saldo_banco(db, banco_id, float(conta.valor), "ENTRADA")
        lancamento = Lancamento(
            tipo=TipoLancamento.ENTRADA,
            descricao=f"Recebimento: {conta.descricao or 'Conta a receber'}",
            valor=conta.valor,
            data_lancamento=dados.data_recebimento,
            banco_id=banco_id,
            categoria_id=conta.categoria_id,
            forma_pagamento_id=conta.forma_pagamento_id,
            referencia=f"CR-{conta.id}"
        )
        db.add(lancamento)

    await db.flush()
    await db.refresh(conta)
    return conta


# ===== LANÇAMENTOS =====
async def get_lancamentos(
    db: AsyncSession,
    data_inicio: datetime = None,
    data_fim: datetime = None,
    banco_id: int = None,
    skip: int = 0,
    limit: int = 100
):
    """Retorna lançamentos financeiros com filtros de período e banco."""
    query = select(Lancamento)
    if data_inicio:
        query = query.where(Lancamento.data_lancamento >= data_inicio)
    if data_fim:
        query = query.where(Lancamento.data_lancamento <= data_fim)
    if banco_id:
        query = query.where(Lancamento.banco_id == banco_id)
    query = query.order_by(Lancamento.data_lancamento.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def criar_lancamento(db: AsyncSession, dados: LancamentoCreate) -> Lancamento:
    """Cria um lançamento manual e atualiza o saldo do banco."""
    lancamento = Lancamento(**dados.model_dump())
    db.add(lancamento)

    if dados.banco_id:
        await atualizar_saldo_banco(db, dados.banco_id, dados.valor, dados.tipo.value)

    await db.flush()
    await db.refresh(lancamento)
    return lancamento


# ===== FLUXO DE CAIXA =====
async def get_fluxo_caixa(db: AsyncSession, data_inicio: datetime, data_fim: datetime):
    """
    Retorna o fluxo de caixa agrupado por dia.
    Mostra entradas, saídas e saldo acumulado por período.
    """
    result = await db.execute(
        select(Lancamento)
        .where(
            and_(
                Lancamento.data_lancamento >= data_inicio,
                Lancamento.data_lancamento <= data_fim
            )
        )
        .order_by(Lancamento.data_lancamento)
    )
    lancamentos = result.scalars().all()

    # Agrupa por data
    fluxo = {}
    for lanc in lancamentos:
        data_str = lanc.data_lancamento.strftime("%Y-%m-%d")
        if data_str not in fluxo:
            fluxo[data_str] = {"data": data_str, "entradas": 0.0, "saidas": 0.0}
        if lanc.tipo == TipoLancamento.ENTRADA:
            fluxo[data_str]["entradas"] += float(lanc.valor)
        else:
            fluxo[data_str]["saidas"] += float(lanc.valor)

    # Calcula saldo acumulado
    saldo = 0.0
    resultado = []
    for data_str in sorted(fluxo.keys()):
        dia = fluxo[data_str]
        saldo += dia["entradas"] - dia["saidas"]
        dia["saldo"] = round(saldo, 2)
        resultado.append(dia)

    return resultado


async def get_saldo_bancos(db: AsyncSession):
    """Retorna o saldo atual de todos os bancos ativos."""
    result = await db.execute(select(Banco).where(Banco.status == True))
    bancos = result.scalars().all()
    total = sum(float(b.saldo_atual) for b in bancos)
    return {
        "bancos": [{"id": b.id, "nome": b.nome, "saldo": float(b.saldo_atual)} for b in bancos],
        "total": round(total, 2)
    }


async def get_contas_vencer(db: AsyncSession, dias: int = 7):
    """Retorna contas a pagar que vencem nos próximos N dias."""
    hoje = datetime.now()
    limite = hoje + timedelta(days=dias)
    result = await db.execute(
        select(ContaPagar)
        .where(
            and_(
                ContaPagar.data_vencimento <= limite,
                ContaPagar.status == StatusConta.ABERTO
            )
        )
        .order_by(ContaPagar.data_vencimento)
    )
    return result.scalars().all()


async def atualizar_saldo_banco(db: AsyncSession, banco_id: int, valor: float, tipo: str):
    """
    Atualiza o saldo de um banco após uma movimentação.
    
    Args:
        banco_id: ID do banco
        valor: Valor da movimentação
        tipo: "ENTRADA" aumenta o saldo, "SAIDA" diminui
    """
    result = await db.execute(select(Banco).where(Banco.id == banco_id))
    banco = result.scalar_one_or_none()
    if banco:
        saldo_atual = float(banco.saldo_atual)
        if tipo == "ENTRADA":
            banco.saldo_atual = saldo_atual + valor
        else:
            banco.saldo_atual = saldo_atual - valor
        await db.flush()
