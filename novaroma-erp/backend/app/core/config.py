"""
Configurações gerais do sistema NovaRoma ERP
Usa pydantic-settings para carregar variáveis de ambiente
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Banco de dados
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./novaroma.db",
        description="URL de conexão com o banco de dados"
    )

    # Segurança JWT
    SECRET_KEY: str = Field(
        default="novaroma-secret-key-mude-em-producao-2024",
        description="Chave secreta para geração de tokens JWT"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # Informações do sistema
    APP_NAME: str = "NovaRoma ERP"
    VERSION: str = "1.0.0"

    # Dados da empresa
    EMPRESA_NOME: str = "Minha Empresa Ltda"
    EMPRESA_CNPJ: str = "00.000.000/0001-00"
    EMPRESA_IE: str = "000000000000"
    EMPRESA_ENDERECO: str = "Rua Exemplo, 123 - Centro - São Paulo/SP"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


# Instância global de configurações
settings = Settings()
