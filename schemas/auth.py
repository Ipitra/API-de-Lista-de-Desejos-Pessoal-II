"""
schemas/auth.py

Schemas Pydantic para registro, login e representação de usuários.

`UserResponse` deliberadamente NÃO inclui `password_hash` (nem qualquer
outro dado sensível) -- apenas os campos seguros para expor via API.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserRegister(BaseModel):
    """Payload esperado no corpo de um POST /api/auth/register."""

    username: str = Field(
        ..., min_length=3, max_length=80, description="Nome de usuário único."
    )
    password: str = Field(
        ...,
        min_length=8,
        description="Senha em texto plano; nunca é armazenada diretamente.",
    )


class UserLogin(BaseModel):
    """Payload esperado no corpo de um POST /api/auth/login."""

    username: str = Field(..., min_length=3, max_length=80)
    password: str = Field(..., min_length=8)


class UserResponse(BaseModel):
    """
    Representação segura de um usuário, retornada pela API.

    `from_attributes=True` permite construir este schema diretamente a
    partir de uma instância ORM `User` (ex.: `UserResponse.model_validate(user)`).
    Note que `password_hash` não aparece aqui -- é omitido de propósito.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    created_at: datetime


class TokenResponse(BaseModel):
    """Resposta retornada por um login bem-sucedido."""

    access_token: str = Field(..., description="JSON Web Token de acesso.")
    token_type: str = Field(
        default="bearer", description="Tipo do token (sempre 'bearer')."
    )
    user: UserResponse
