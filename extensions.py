"""
extensions.py

Instâncias de extensões compartilhadas entre toda a aplicação.

Criamos os objetos aqui (sem vinculá-los a nenhuma app Flask ainda) para
evitar importação circular: `models/` importa `db` daqui, `controllers/`
importa `api`/`jwt` daqui, e é só dentro de `factory.py` que efetivamente
chamamos `db.init_app(app)`, `migrate.init_app(app, db)`,
`jwt.init_app(app)` e `api.register(app)`.
"""

from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from spectree import SecurityScheme, SpecTree

# ORM.
db = SQLAlchemy()

# Migrações de banco de dados (Alembic por baixo dos panos).
migrate = Migrate()

# Autenticação via JSON Web Tokens.
jwt = JWTManager()

# Esquema de segurança "bearer_auth", documentado no OpenAPI gerado pelo
# spectree: permite marcar endpoints protegidos com `security=[...]` no
# decorator `@api.validate(...)` e testá-los diretamente pelo Swagger UI
# (usando o botão "Authorize" para informar o JWT).
_bearer_auth_scheme = SecurityScheme(
    name="bearer_auth",
    data={
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    },
)

# Instância do SpecTree responsável por gerar a documentação OpenAPI
# (Swagger UI em /apidoc/swagger e Redoc em /apidoc/redoc) a partir dos
# schemas Pydantic usados nos decorators @api.validate(...).
api = SpecTree(
    "flask",
    title="Wishlist API",
    version="2.0.0",
    security_schemes=[_bearer_auth_scheme],
)

# Nome do security scheme, reutilizado pelos controllers ao marcar
# rotas protegidas (evita repetir a string "bearer_auth" por toda a
# aplicação).
JWT_SECURITY = [{"bearer_auth": []}]
