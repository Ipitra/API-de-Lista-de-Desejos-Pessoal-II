"""
schemas/common.py

Schemas Pydantic genéricos, reutilizáveis por qualquer controller da
aplicação (não apenas o de wishlist items). Mantê-los separados evita
duplicação caso a API cresça com novos recursos no futuro.
"""

from pydantic import BaseModel, Field


class MessageResponse(BaseModel):
    """Resposta simples usada para confirmações (ex.: exclusão de item)."""

    msg: str = Field(..., description="Mensagem legível descrevendo o resultado.")


class SuccessResponse(BaseModel):
    """
    Esquema de sucesso genérico, reutilizável por qualquer endpoint de
    criação da API (não apenas o de wishlist items). Carrega o `id` do
    recurso afetado e uma mensagem legível confirmando o resultado --
    exatamente o formato retornado por um POST bem-sucedido.
    """

    id: int = Field(..., description="ID do recurso recém-criado/afetado.")
    msg: str = Field(..., description="Mensagem legível confirmando o resultado.")


class ErrorResponse(BaseModel):
    """Corpo de resposta padrão para erros (ex.: 404, 400)."""

    error: str = Field(..., description="Descrição curta do erro ocorrido.")
