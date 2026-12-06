"""
controllers/auth.py

Blueprint Flask com os endpoints públicos de registro e login de
usuários. Estas são as únicas rotas da API que NÃO exigem um JWT
válido -- são elas, afinal, que emitem esse token.
"""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token
from spectree import Response

from extensions import api, db
from models.user import User
from schemas.auth import TokenResponse, UserLogin, UserRegister, UserResponse
from schemas.common import ErrorResponse, SuccessResponse

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
@api.validate(
    json=UserRegister,
    resp=Response(HTTP_201=SuccessResponse, HTTP_409=ErrorResponse),
    tags=["auth"],
)
def register():
    """Registra um novo usuário, fazendo o hash da senha recebida."""
    payload: UserRegister = request.context.json

    already_exists = (
        db.session.query(User).filter_by(username=payload.username).first()
        is not None
    )
    if already_exists:
        error = ErrorResponse(error="Nome de usuário já está em uso.")
        return jsonify(error.model_dump()), 409

    user = User(username=payload.username)
    user.set_password(payload.password)

    db.session.add(user)
    db.session.commit()

    response = SuccessResponse(id=user.id, msg="Usuário registrado com sucesso.")
    return jsonify(response.model_dump()), 201


@auth_bp.post("/login")
@api.validate(
    json=UserLogin,
    resp=Response(HTTP_200=TokenResponse, HTTP_401=ErrorResponse),
    tags=["auth"],
)
def login():
    """Autentica um usuário e retorna um JWT de acesso em caso de sucesso."""
    payload: UserLogin = request.context.json

    user = db.session.query(User).filter_by(username=payload.username).first()
    if user is None or not user.check_password(payload.password):
        error = ErrorResponse(error="Nome de usuário ou senha inválidos.")
        return jsonify(error.model_dump()), 401

    # A identidade do token precisa ser um valor serializável (string);
    # convertemos de volta para int ao ler `get_jwt_identity()`.
    access_token = create_access_token(identity=str(user.id))

    response = TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
    )
    return jsonify(response.model_dump(mode="json")), 200
