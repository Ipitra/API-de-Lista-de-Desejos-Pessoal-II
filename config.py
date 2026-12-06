"""
config.py

Configurações centralizadas da aplicação Flask.

Valores sensíveis (URI do banco, segredo do JWT, etc.) são carregados de
variáveis de ambiente -- lidas de um arquivo `.env` na raiz do projeto
via `python-dotenv` -- em vez de ficarem hardcoded no código-fonte.
"""

import os
from datetime import timedelta

from dotenv import load_dotenv

# Diretório raiz do projeto, usado para montar caminhos absolutos
# (arquivo .env e banco SQLite).
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Carrega as variáveis definidas em `.env` para `os.environ`. Se o
# arquivo não existir (ex.: ambiente de produção que já injeta as
# variáveis diretamente), esta chamada simplesmente não faz nada.
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Configuração padrão da aplicação, lida a partir do ambiente."""

    # --- Banco de dados -------------------------------------------------
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'wishlist.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Flask ------------------------------------------------------------
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # --- Flask-JWT-Extended ------------------------------------------------
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-jwt-secret-change-me")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        seconds=int(os.environ.get("JWT_ACCESS_TOKEN_EXPIRES_SECONDS", 3600))
    )
    # Os tokens são enviados no cabeçalho Authorization: Bearer <token>.
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_TYPE = "Bearer"

    # --- SpecTree / documentação --------------------------------------------
    API_TITLE = "Wishlist API"
    API_VERSION = "2.0.0"


class TestingConfig(Config):
    """Configuração usada em testes automatizados: banco em memória."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "testing-jwt-secret"
