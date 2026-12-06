"""
factory.py

Implementa o padrão de fábrica (application factory) do Flask: uma
função `create_app()` responsável por criar a instância `Flask`,
carregar sua configuração e inicializar TODAS as extensões da
aplicação -- SQLAlchemy, Flask-Migrate, Flask-JWT-Extended e SpecTree
-- além de registrar os blueprints (auth, wishlist, wishlist_item).

Diferente da primeira versão do projeto, as tabelas do banco NÃO são
criadas automaticamente aqui: agora que o esquema evoluiu para suportar
múltiplos usuários e relacionamentos entre tabelas, a criação/evolução
do schema é responsabilidade do Flask-Migrate (veja o README para os
comandos `flask db init/migrate/upgrade`).
"""

from flask import Flask, jsonify

from config import Config
from extensions import api, db, jwt, migrate


def create_app(config_class: type = Config) -> Flask:
    """Cria e configura uma instância da aplicação Flask.

    Args:
        config_class: classe de configuração a ser usada (por padrão,
            `config.Config`). Testes podem passar `TestingConfig` para
            usar um banco SQLite em memória.

    Returns:
        Uma instância `Flask` totalmente configurada, com extensões
        inicializadas e blueprints registrados.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # --- Inicialização de extensões -----------------------------------
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # O SpecTree precisa ser registrado na app para expor a
    # documentação OpenAPI (Swagger UI em /apidoc/swagger,
    # Redoc em /apidoc/redoc), já com o esquema de segurança "bearer_auth"
    # (definido em extensions.py) disponível para marcar rotas
    # protegidas por JWT.
    api.register(app)

    _register_jwt_error_handlers(app)

    # --- Registro de blueprints -----------------------------------------
    # Importados aqui dentro (e não no topo do arquivo) para evitar
    # importação circular: os controllers importam `db`/`api`/`jwt` de
    # `extensions.py`, que por sua vez não depende de `factory.py`. A
    # importação dos controllers também garante que todos os modelos
    # (User, Wishlist, WishlistItem) sejam registrados no metadata do
    # SQLAlchemy antes de qualquer comando do Flask-Migrate rodar.
    from controllers.auth import auth_bp
    from controllers.wishlist import wishlist_bp
    from controllers.wishlist_item import wishlist_item_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(wishlist_bp)
    app.register_blueprint(wishlist_item_bp)

    return app


def _register_jwt_error_handlers(app: Flask) -> None:
    """
    Customiza as respostas de erro do Flask-JWT-Extended para o mesmo
    formato `ErrorResponse` usado pelo resto da API, em vez do JSON
    padrão da extensão -- mantendo a documentação/consistência das
    respostas de erro em toda a aplicação.
    """
    from schemas.common import ErrorResponse

    @jwt.unauthorized_loader
    def _missing_token(reason: str):
        # Nenhum token foi enviado na requisição.
        error = ErrorResponse(error=f"Autenticação necessária: {reason}")
        return jsonify(error.model_dump()), 401

    @jwt.invalid_token_loader
    def _invalid_token(reason: str):
        # O token enviado é malformado ou possui assinatura inválida.
        error = ErrorResponse(error=f"Token inválido: {reason}")
        return jsonify(error.model_dump()), 422

    @jwt.expired_token_loader
    def _expired_token(jwt_header: dict, jwt_payload: dict):
        error = ErrorResponse(error="Token expirado.")
        return jsonify(error.model_dump()), 401
