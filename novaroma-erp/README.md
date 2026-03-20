# NovaRoma ERP

**Sistema ERP Financeiro para Pequenas e Médias Empresas Brasileiras**

Plataforma completa de gestão empresarial desenvolvida em Python (FastAPI) com interface web moderna, inspirada no sistema SIC7. Centraliza clientes, vendas, financeiro, fiscal e relatórios em uma interface intuitiva.

---

## 📋 Funcionalidades

- **Gestão de Clientes** — Cadastro completo com CPF/CNPJ, endereço e limite de crédito
- **Controle de Vendas** — Registro de vendas com itens, CFOP, natureza de operação e controle de status
- **Módulo Financeiro** — Contas a pagar/receber, fluxo de caixa, bancos, formas de pagamento, centros de custo
- **Fiscal** — NF-e, MDF-e, naturezas de operação, estrutura preparada para SEFAZ
- **Relatórios** — Faturamento, financeiro, ranking de clientes, exportação Excel/CSV
- **Dashboard** — KPIs em tempo real: faturamento, saldo, contas a vencer, despesas

---

## 🖥️ Interface Visual (inspirada no SIC7)

- **Sidebar escuro** (#1a1a2e) com submenus: Comercial, Financeiro, Fiscal
- **Header azul** (#1565C0) com título da página
- **Tabelas** com listagem zebrada e filtros por status (Liberado/Bloqueado/Todos)
- **Toggle switches** para campos: Bloqueado, Baixa Direto
- **Botões** PLANILHA (verde) e CSV (azul) para exportação
- **Modais** para criação e edição de registros
- **Badges de status** coloridos: verde (Liberado/Ativo), vermelho (Bloqueado), amarelo (Pendente)

---

## ⚙️ Requisitos

- Python 3.11+
- pip (gerenciador de pacotes Python)

---

## 🚀 Instalação e Execução

### 1. Clonar o repositório

```bash
git clone https://github.com/sodliv/Jemaj---NovaRoma.git
cd Jemaj---NovaRoma/novaroma-erp
```

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar variáveis de ambiente (opcional)

```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

### 4. Executar o servidor

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Acessar o sistema

- **Interface Web:** http://localhost:8000
- **Documentação API:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

> **Nota:** Na primeira execução, o sistema cria automaticamente o banco de dados SQLite e popula dados iniciais de exemplo.

---

## 🐳 Execução com Docker

```bash
docker-compose up --build
```

Acesse em: http://localhost:8000

---

## 📁 Estrutura do Projeto

```
novaroma-erp/
├── backend/
│   └── app/
│       ├── main.py              # FastAPI — entry point, CORS, startup
│       ├── core/
│       │   ├── config.py        # Configurações (pydantic-settings)
│       │   ├── database.py      # SQLAlchemy async
│       │   └── security.py      # JWT, bcrypt
│       ├── models/              # SQLAlchemy ORM models
│       │   ├── cliente.py
│       │   ├── venda.py
│       │   ├── produto.py
│       │   ├── financeiro.py    # Banco, Categoria, ContaPagar, ContaReceber...
│       │   └── fiscal.py        # NotaFiscal, NaturezaOperacao
│       ├── schemas/             # Pydantic schemas (Create/Update/Response)
│       ├── services/            # Regras de negócio
│       │   ├── cliente_service.py
│       │   ├── venda_service.py
│       │   ├── financeiro_service.py
│       │   ├── fiscal_service.py
│       │   └── relatorio_service.py
│       └── routers/             # FastAPI routers (endpoints)
│           ├── clientes.py
│           ├── vendas.py
│           ├── financeiro.py
│           ├── fiscal.py
│           └── relatorios.py
├── frontend/
│   ├── index.html               # SPA principal com sidebar
│   ├── css/style.css            # Estilos completos
│   ├── js/
│   │   ├── app.js               # Core: navegação, API calls, utilitários
│   │   ├── clientes.js
│   │   ├── vendas.js
│   │   ├── financeiro.js
│   │   └── relatorios.js
│   └── pages/                   # Páginas HTML carregadas dinamicamente
│       ├── dashboard.html
│       ├── clientes.html
│       ├── vendas.html
│       ├── financeiro.html
│       ├── fiscal.html
│       └── relatorios.html
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## 🔌 Endpoints da API

### Clientes
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/v1/clientes` | Lista clientes |
| POST | `/api/v1/clientes` | Cria cliente |
| GET | `/api/v1/clientes/{id}` | Detalhe do cliente |
| PUT | `/api/v1/clientes/{id}` | Atualiza cliente |
| DELETE | `/api/v1/clientes/{id}` | Remove cliente |
| GET | `/api/v1/clientes/{id}/historico` | Histórico de transações |

### Vendas
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/v1/vendas` | Lista vendas |
| POST | `/api/v1/vendas` | Cria venda |
| PUT | `/api/v1/vendas/{id}/status` | Altera status da venda |

### Financeiro
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET/POST | `/api/v1/financeiro/bancos` | Bancos |
| GET/POST | `/api/v1/financeiro/categorias` | Categorias |
| GET/POST | `/api/v1/financeiro/formas-pagamento` | Formas de pagamento |
| GET/POST | `/api/v1/financeiro/contas-pagar` | Contas a pagar |
| PUT | `/api/v1/financeiro/contas-pagar/{id}/baixa` | Baixar conta |
| GET/POST | `/api/v1/financeiro/contas-receber` | Contas a receber |
| GET | `/api/v1/financeiro/fluxo-caixa` | Fluxo de caixa |
| GET | `/api/v1/financeiro/saldo-bancos` | Saldo total |

### Fiscal
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET/POST | `/api/v1/fiscal/notas-fiscais` | Notas fiscais |
| POST | `/api/v1/fiscal/notas-fiscais/{id}/emitir` | Emitir NF-e |
| POST | `/api/v1/fiscal/notas-fiscais/{id}/cancelar` | Cancelar NF-e |
| GET/POST | `/api/v1/fiscal/naturezas-operacao` | Naturezas de operação |
| GET | `/api/v1/fiscal/consultar-fornecedor/{cnpj}` | Consulta Receita Federal |

### Relatórios
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/v1/relatorios/dashboard` | KPIs do dashboard |
| GET | `/api/v1/relatorios/vendas` | Relatório de vendas |
| GET | `/api/v1/relatorios/financeiro` | Relatório financeiro |
| GET | `/api/v1/relatorios/clientes` | Ranking de clientes |
| GET | `/api/v1/relatorios/exportar/excel` | Exportar Excel |
| GET | `/api/v1/relatorios/exportar/csv` | Exportar CSV |

---

## 🌱 Dados Iniciais (Seed)

Na primeira execução, o sistema insere automaticamente:
- **3 bancos:** Bradesco, Itaú, Caixa Econômica Federal
- **7 categorias:** Vendas, Serviços, Compras, Despesas Operacionais, Salários, Aluguel, Impostos
- **6 formas de pagamento:** Dinheiro, PIX, Cartão Débito, Cartão Crédito, Boleto, Transferência
- **3 centros de custo:** Administrativo, Comercial, Operacional
- **3 naturezas de operação:** Venda (5102), Devolução de Compra (1201), Compra para Revenda (1102)
- **5 produtos de exemplo**
- **3 clientes de exemplo**
- **Lançamentos financeiros dos últimos 30 dias** (para popular o dashboard)

---

## 🔒 Segurança

- Tokens JWT para autenticação (estrutura pronta para multiusuário)
- Hash bcrypt para senhas
- CORS configurado (ajuste `allow_origins` para produção)
- Validação de CPF/CNPJ nos schemas Pydantic

---

## 🚀 Melhorias Futuras

- [ ] **Autenticação** com múltiplos usuários e perfis de acesso (admin, operador, vendedor)
- [ ] **Módulo de Estoque** completo (entradas, saídas, inventário, alertas)
- [ ] **Integração real com SEFAZ** para emissão de NF-e via webservice
- [ ] **Integração com Receita Federal** para consulta de NF-e de fornecedores
- [ ] **Módulo Multiempresa** — gerenciar múltiplas CNPJs em uma instalação
- [ ] **App Mobile** (React Native ou Flutter)
- [ ] **Integração bancária** (OFX / Open Banking)
- [ ] **Módulo de RH** e folha de pagamento
- [ ] **PostgreSQL** para ambiente de produção
- [ ] **Alembic** para migrações de banco de dados
- [ ] **Testes automatizados** (pytest + httpx)
- [ ] **Deploy** em Docker Swarm / Kubernetes

---

## 📝 Licença

MIT License — use livremente para fins comerciais e não comerciais.

---

**Desenvolvido para o projeto NovaRoma ERP** 🚀
