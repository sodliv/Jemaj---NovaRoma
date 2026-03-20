"""
Aplicação principal FastAPI — NovaRoma ERP
Configura CORS, routers, startup e servida de arquivos estáticos
"""
import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import create_tables, AsyncSessionLocal
from app.routers import clientes, vendas, financeiro, fiscal, relatorios


async def seed_dados_iniciais():
    """
    Popula o banco com dados iniciais na primeira execução.
    Cria bancos, categorias, formas de pagamento, centros de custo,
    naturezas de operação, produtos, clientes e lançamentos de exemplo.
    """
    from app.models.financeiro import (
        Banco, CategoriaFinanceira, CentroCusto, FormaPagamento,
        Lancamento, ContaPagar, ContaReceber, TipoLancamento, StatusConta
    )
    from app.models.fiscal import NaturezaOperacao
    from app.models.produto import Produto
    from app.models.cliente import Cliente, TipoPessoa
    from sqlalchemy import select, func
    from datetime import datetime, timedelta
    import random

    async with AsyncSessionLocal() as db:
        # Verifica se já existe dados (evita seed duplicado)
        result = await db.execute(select(func.count(Banco.id)))
        if result.scalar() > 0:
            return  # Dados já foram inseridos

        # === BANCOS ===
        bancos_dados = [
            {"nome": "Bradesco", "agencia": "0001", "conta": "12345-6", "saldo_inicial": 15000.00, "saldo_atual": 15000.00},
            {"nome": "Itaú", "agencia": "0023", "conta": "98765-4", "saldo_inicial": 8500.00, "saldo_atual": 8500.00},
            {"nome": "Caixa Econômica Federal", "agencia": "1234", "conta": "11111-0", "saldo_inicial": 5000.00, "saldo_atual": 5000.00},
        ]
        bancos = []
        for bd in bancos_dados:
            b = Banco(**bd)
            db.add(b)
            bancos.append(b)
        await db.flush()

        # === CATEGORIAS FINANCEIRAS ===
        categorias_dados = [
            {"nome": "Vendas de Produtos", "tipo": "RECEITA"},
            {"nome": "Prestação de Serviços", "tipo": "RECEITA"},
            {"nome": "Compras de Mercadoria", "tipo": "DESPESA"},
            {"nome": "Despesas Operacionais", "tipo": "DESPESA"},
            {"nome": "Salários e Encargos", "tipo": "DESPESA"},
            {"nome": "Aluguel", "tipo": "DESPESA"},
            {"nome": "Impostos e Taxas", "tipo": "DESPESA"},
        ]
        for cd in categorias_dados:
            db.add(CategoriaFinanceira(**cd))
        await db.flush()

        # === FORMAS DE PAGAMENTO ===
        fps_dados = [
            {"nome": "Dinheiro", "tipo": "DINHEIRO", "prazo_dias": 0, "baixa_direto": True},
            {"nome": "PIX", "tipo": "PIX", "prazo_dias": 0, "baixa_direto": True},
            {"nome": "Cartão Débito", "tipo": "DEBITO", "prazo_dias": 1},
            {"nome": "Cartão Crédito", "tipo": "CREDITO", "prazo_dias": 30},
            {"nome": "Boleto Bancário", "tipo": "BOLETO", "prazo_dias": 3},
            {"nome": "Transferência Bancária", "tipo": "TRANSFERENCIA", "prazo_dias": 1, "baixa_direto": True},
        ]
        for fp in fps_dados:
            db.add(FormaPagamento(**fp))
        await db.flush()

        # === CENTROS DE CUSTO ===
        cc_dados = [
            {"nome": "Administrativo", "descricao": "Despesas administrativas gerais"},
            {"nome": "Comercial", "descricao": "Despesas do setor comercial e vendas"},
            {"nome": "Operacional", "descricao": "Despesas operacionais de produção"},
        ]
        for cc in cc_dados:
            db.add(CentroCusto(**cc))
        await db.flush()

        # === NATUREZAS DE OPERAÇÃO ===
        naturezas_dados = [
            {"descricao": "VENDA DE MERCADORIA", "cfop": "5102", "tipo_nf": "SAIDA", "financeiro": True, "fin_nfe": "1", "pdv": True},
            {"descricao": "DEVOLUÇÃO DE COMPRA", "cfop": "1201", "tipo_nf": "ENTRADA", "financeiro": True, "fin_nfe": "4", "devolucao": True},
            {"descricao": "COMPRA PARA REVENDA", "cfop": "1102", "tipo_nf": "ENTRADA", "financeiro": True, "fin_nfe": "1"},
        ]
        for n in naturezas_dados:
            db.add(NaturezaOperacao(**n))
        await db.flush()

        # === PRODUTOS ===
        produtos_dados = [
            {"codigo": "PROD001", "descricao": "Notebook Dell Inspiron 15", "unidade": "UN", "ncm": "84713012", "preco_custo": 2800.00, "preco_venda": 3999.90, "margem_lucro": 42.85, "estoque_atual": 15, "estoque_minimo": 3},
            {"codigo": "PROD002", "descricao": "Mouse Logitech MX Master 3", "unidade": "UN", "ncm": "84716021", "preco_custo": 180.00, "preco_venda": 299.90, "margem_lucro": 66.61, "estoque_atual": 50, "estoque_minimo": 10},
            {"codigo": "PROD003", "descricao": "Teclado Mecânico HyperX", "unidade": "UN", "ncm": "84716021", "preco_custo": 250.00, "preco_venda": 399.90, "margem_lucro": 59.96, "estoque_atual": 30, "estoque_minimo": 5},
            {"codigo": "PROD004", "descricao": "Monitor Samsung 27\" Full HD", "unidade": "UN", "ncm": "85285100", "preco_custo": 900.00, "preco_venda": 1399.90, "margem_lucro": 55.54, "estoque_atual": 12, "estoque_minimo": 2},
            {"codigo": "PROD005", "descricao": "Headset Gamer Razer BlackShark", "unidade": "UN", "ncm": "85183000", "preco_custo": 300.00, "preco_venda": 499.90, "margem_lucro": 66.63, "estoque_atual": 25, "estoque_minimo": 5},
        ]
        from app.models.produto import Produto
        for pd in produtos_dados:
            db.add(Produto(**pd))
        await db.flush()

        # === CLIENTES ===
        clientes_dados = [
            {
                "nome": "Tech Solutions Ltda", "cpf_cnpj": "12.345.678/0001-90",
                "tipo_pessoa": TipoPessoa.JURIDICA, "email": "contato@techsolutions.com",
                "telefone": "(11) 3456-7890", "celular": "(11) 99876-5432",
                "cep": "01310-100", "logradouro": "Av. Paulista", "numero": "1000",
                "bairro": "Bela Vista", "cidade": "São Paulo", "estado": "SP",
                "limite_credito": 50000.00
            },
            {
                "nome": "João Silva Santos", "cpf_cnpj": "123.456.789-09",
                "tipo_pessoa": TipoPessoa.FISICA, "email": "joao.silva@email.com",
                "celular": "(21) 98765-4321",
                "cidade": "Rio de Janeiro", "estado": "RJ",
                "limite_credito": 5000.00
            },
            {
                "nome": "Comércio Belo Horizonte ME", "cpf_cnpj": "98.765.432/0001-10",
                "tipo_pessoa": TipoPessoa.JURIDICA, "email": "bh@comercio.com.br",
                "telefone": "(31) 3300-1234",
                "cidade": "Belo Horizonte", "estado": "MG",
                "limite_credito": 20000.00
            },
        ]
        clientes_criados = []
        for cd in clientes_dados:
            c = Cliente(**cd)
            db.add(c)
            clientes_criados.append(c)
        await db.flush()

        # === LANÇAMENTOS DOS ÚLTIMOS 30 DIAS ===
        hoje = datetime.now()
        descricoes_entrada = [
            "Recebimento de vendas", "PIX recebido", "Transferência cliente",
            "Pagamento boleto cliente", "Serviços prestados"
        ]
        descricoes_saida = [
            "Pagamento fornecedor", "Conta de energia", "Aluguel mensal",
            "Salários", "Material de escritório", "Impostos", "Internet/Telefone"
        ]
        banco_id = bancos[0].id  # Usa o Bradesco como padrão

        for i in range(30):
            data = hoje - timedelta(days=i)
            # Lançamento de entrada (receita)
            if random.random() > 0.3:
                db.add(Lancamento(
                    tipo=TipoLancamento.ENTRADA,
                    descricao=random.choice(descricoes_entrada),
                    valor=round(random.uniform(500, 8000), 2),
                    data_lancamento=data,
                    banco_id=banco_id,
                ))
            # Lançamento de saída (despesa)
            if random.random() > 0.4:
                db.add(Lancamento(
                    tipo=TipoLancamento.SAIDA,
                    descricao=random.choice(descricoes_saida),
                    valor=round(random.uniform(100, 3000), 2),
                    data_lancamento=data,
                    banco_id=banco_id,
                ))

        await db.commit()
        print("✅ Dados iniciais inseridos com sucesso!")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação — startup e shutdown."""
    # Startup
    print(f"🚀 Iniciando {settings.APP_NAME} v{settings.VERSION}")
    await create_tables()
    await seed_dados_iniciais()
    yield
    # Shutdown
    print("👋 Encerrando a aplicação...")


# ===== CRIAÇÃO DA APLICAÇÃO =====
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="ERP Financeiro para pequenas e médias empresas brasileiras",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ===== CORS =====
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== ROUTERS =====
app.include_router(clientes.router, prefix="/api/v1")
app.include_router(vendas.router, prefix="/api/v1")
app.include_router(financeiro.router, prefix="/api/v1")
app.include_router(fiscal.router, prefix="/api/v1")
app.include_router(relatorios.router, prefix="/api/v1")

# ===== ARQUIVOS ESTÁTICOS DO FRONTEND =====
frontend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/", include_in_schema=False)
async def root():
    """Serve a página principal do frontend."""
    index_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse({"message": f"{settings.APP_NAME} v{settings.VERSION} está rodando!", "docs": "/docs"})


# ===== HANDLER DE EXCEÇÕES =====
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Captura erros não tratados e retorna resposta JSON padronizada."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Erro interno: {str(exc)}"}
    )
