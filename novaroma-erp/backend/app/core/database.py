"""
Configuração do banco de dados assíncrono com SQLAlchemy
Usa aiosqlite para operações não-bloqueantes
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings

# Motor assíncrono do banco de dados
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,  # Mude para True para debug de queries SQL
    future=True,
)

# Fábrica de sessões assíncronas
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# Base declarativa para os models
Base = declarative_base()


async def get_db():
    """
    Dependency injection para obter uma sessão do banco de dados.
    Garante que a sessão seja fechada corretamente após o uso.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_tables():
    """
    Cria todas as tabelas no banco de dados.
    Deve ser chamado no startup da aplicação.
    """
    # Importa todos os models para registrá-los no metadata
    from app.models import cliente, venda, produto, financeiro, fiscal  # noqa: F401
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
