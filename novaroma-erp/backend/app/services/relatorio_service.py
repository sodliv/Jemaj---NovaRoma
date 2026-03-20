"""
Serviço de Relatórios — indicadores, rankings e exportações
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import datetime, timedelta
from io import BytesIO, StringIO
import csv
from app.models.venda import Venda
from app.models.financeiro import Lancamento, ContaPagar, ContaReceber, Banco, TipoLancamento, StatusConta
from app.models.cliente import Cliente


async def indicadores_dashboard(db: AsyncSession) -> dict:
    """
    Retorna os KPIs principais para o dashboard:
    - Faturamento do mês atual
    - Contas a vencer nos próximos 7 dias
    - Saldo total em bancos
    - Despesas do mês atual
    """
    hoje = datetime.now()
    inicio_mes = hoje.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Faturamento do mês (soma de vendas LIBERADAS)
    result_fat = await db.execute(
        select(func.sum(Venda.valor_total))
        .where(
            and_(
                Venda.data_emissao >= inicio_mes,
                Venda.status == "LIBERADO"
            )
        )
    )
    faturamento_mes = float(result_fat.scalar() or 0)

    # Contas a vencer nos próximos 7 dias
    limite_7d = hoje + timedelta(days=7)
    result_vencer = await db.execute(
        select(func.count(ContaPagar.id))
        .where(
            and_(
                ContaPagar.data_vencimento <= limite_7d,
                ContaPagar.status == StatusConta.ABERTO
            )
        )
    )
    contas_vencer = int(result_vencer.scalar() or 0)

    # Valor total a vencer nos próximos 7 dias
    result_valor_vencer = await db.execute(
        select(func.sum(ContaPagar.valor))
        .where(
            and_(
                ContaPagar.data_vencimento <= limite_7d,
                ContaPagar.status == StatusConta.ABERTO
            )
        )
    )
    valor_vencer = float(result_valor_vencer.scalar() or 0)

    # Saldo total em bancos
    result_saldo = await db.execute(
        select(func.sum(Banco.saldo_atual)).where(Banco.status == True)
    )
    saldo_total = float(result_saldo.scalar() or 0)

    # Despesas do mês (saídas nos lançamentos)
    result_desp = await db.execute(
        select(func.sum(Lancamento.valor))
        .where(
            and_(
                Lancamento.data_lancamento >= inicio_mes,
                Lancamento.tipo == TipoLancamento.SAIDA
            )
        )
    )
    despesas_mes = float(result_desp.scalar() or 0)

    # Últimas 5 vendas
    result_ultimas = await db.execute(
        select(Venda)
        .order_by(Venda.created_at.desc())
        .limit(5)
    )
    ultimas_vendas = result_ultimas.scalars().all()

    return {
        "faturamento_mes": round(faturamento_mes, 2),
        "contas_vencer_qtd": contas_vencer,
        "contas_vencer_valor": round(valor_vencer, 2),
        "saldo_total": round(saldo_total, 2),
        "despesas_mes": round(despesas_mes, 2),
        "ultimas_vendas": [
            {
                "id": v.id,
                "numero": v.numero,
                "cliente_id": v.cliente_id,
                "data": v.data_emissao.isoformat() if v.data_emissao else None,
                "valor_total": float(v.valor_total or 0),
                "status": v.status.value if v.status else None,
            }
            for v in ultimas_vendas
        ]
    }


async def relatorio_vendas(
    db: AsyncSession,
    data_inicio: datetime,
    data_fim: datetime
) -> dict:
    """
    Relatório de vendas por período.
    Retorna: total faturado, quantidade de vendas, ticket médio.
    """
    result = await db.execute(
        select(Venda)
        .where(
            and_(
                Venda.data_emissao >= data_inicio,
                Venda.data_emissao <= data_fim,
                Venda.status == "LIBERADO"
            )
        )
        .order_by(Venda.data_emissao)
    )
    vendas = result.scalars().all()

    total = sum(float(v.valor_total or 0) for v in vendas)
    qtd = len(vendas)
    ticket_medio = total / qtd if qtd > 0 else 0

    return {
        "data_inicio": data_inicio.isoformat(),
        "data_fim": data_fim.isoformat(),
        "total_faturado": round(total, 2),
        "quantidade_vendas": qtd,
        "ticket_medio": round(ticket_medio, 2),
        "vendas": [
            {
                "numero": v.numero,
                "data": v.data_emissao.isoformat() if v.data_emissao else None,
                "cliente_id": v.cliente_id,
                "tipo": v.tipo_venda.value if v.tipo_venda else None,
                "valor_total": float(v.valor_total or 0),
            }
            for v in vendas
        ]
    }


async def relatorio_financeiro(
    db: AsyncSession,
    data_inicio: datetime,
    data_fim: datetime
) -> dict:
    """
    Relatório financeiro por período.
    Retorna: receitas, despesas e lucro bruto.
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

    receitas = sum(float(l.valor) for l in lancamentos if l.tipo == TipoLancamento.ENTRADA)
    despesas = sum(float(l.valor) for l in lancamentos if l.tipo == TipoLancamento.SAIDA)
    lucro = receitas - despesas

    return {
        "data_inicio": data_inicio.isoformat(),
        "data_fim": data_fim.isoformat(),
        "receitas": round(receitas, 2),
        "despesas": round(despesas, 2),
        "lucro_bruto": round(lucro, 2),
        "lancamentos": [
            {
                "tipo": l.tipo.value,
                "descricao": l.descricao,
                "valor": float(l.valor),
                "data": l.data_lancamento.isoformat(),
            }
            for l in lancamentos
        ]
    }


async def relatorio_clientes(db: AsyncSession) -> list:
    """
    Ranking de clientes por faturamento total.
    """
    result = await db.execute(
        select(
            Cliente.id,
            Cliente.nome,
            Cliente.cpf_cnpj,
            func.count(Venda.id).label("total_vendas"),
            func.sum(Venda.valor_total).label("faturamento_total")
        )
        .join(Venda, Venda.cliente_id == Cliente.id, isouter=True)
        .group_by(Cliente.id, Cliente.nome, Cliente.cpf_cnpj)
        .order_by(func.sum(Venda.valor_total).desc().nullslast())
        .limit(50)
    )
    rows = result.all()
    return [
        {
            "id": r.id,
            "nome": r.nome,
            "cpf_cnpj": r.cpf_cnpj,
            "total_vendas": r.total_vendas or 0,
            "faturamento_total": round(float(r.faturamento_total or 0), 2),
        }
        for r in rows
    ]


def exportar_csv(dados: list, campos: list = None) -> str:
    """
    Exporta uma lista de dicionários para formato CSV.
    
    Args:
        dados: Lista de dicionários com os dados
        campos: Lista de campos a incluir (padrão: todos)
    
    Returns:
        String com conteúdo CSV
    """
    if not dados:
        return ""

    output = StringIO()
    fieldnames = campos or list(dados[0].keys())
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(dados)
    return output.getvalue()


def exportar_excel(dados: list, nome_aba: str = "Relatório") -> BytesIO:
    """
    Exporta uma lista de dicionários para arquivo Excel.
    Usa openpyxl para gerar o arquivo.
    
    Args:
        dados: Lista de dicionários com os dados
        nome_aba: Nome da aba no Excel
    
    Returns:
        BytesIO com o conteúdo do arquivo Excel
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        raise HTTPException(status_code=500, detail="Erro ao importar biblioteca openpyxl. Verifique a instalação.")

    wb = Workbook()
    ws = wb.active
    ws.title = nome_aba

    if not dados:
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return output

    # Cabeçalho com estilo
    headers = list(dados[0].keys())
    header_fill = PatternFill(start_color="1565C0", end_color="1565C0", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header.upper().replace("_", " "))
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    # Dados
    for row_idx, item in enumerate(dados, 2):
        for col_idx, key in enumerate(headers, 1):
            ws.cell(row=row_idx, column=col_idx, value=item.get(key, ""))

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
