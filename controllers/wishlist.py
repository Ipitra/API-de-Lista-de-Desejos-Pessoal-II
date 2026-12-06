"""
controllers/wishlist.py

Blueprint Flask com o CRUD completo de listas de desejos (`Wishlist`).

Toda rota exige um JWT válido (`@jwt_required()`) e todas as consultas
já filtram por `user_id == <usuário autenticado>`, de forma que um
usuário nunca consegue ler, alterar ou apagar a wishlist de outra
pessoa -- mesmo que adivinhe o id de um recurso alheio, a query
simplesmente não encontra nada e a rota responde 404.
"""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from spectree import Response

from extensions import JWT_SECURITY, api, db
from models.wishlist import Wishlist
from schemas.common import ErrorResponse, MessageResponse
from schemas.wishlist import (
    WishlistCreate,
    WishlistListResponse,
    WishlistResponse,
    WishlistUpdate,
)

wishlist_bp = Blueprint("wishlist", __name__, url_prefix="/api/wishlists")


def _current_user_id() -> int:
    """Extrai o id do usuário autenticado a partir do JWT da requisição."""
    return int(get_jwt_identity())


def _get_owned_wishlist_or_none(wishlist_id: int):
    """Busca uma wishlist pelo id, restrita ao usuário autenticado."""
    return (
        db.session.query(Wishlist)
        .filter_by(id=wishlist_id, user_id=_current_user_id())
        .first()
    )


@wishlist_bp.post("")
@jwt_required()
@api.validate(
    json=WishlistCreate,
    resp=Response(HTTP_201=WishlistResponse),
    security=JWT_SECURITY,
    tags=["wishlists"],
)
def create_wishlist():
    """Cria uma nova wishlist, associada automaticamente ao usuário logado."""
    payload: WishlistCreate = request.context.json

    wishlist = Wishlist(
        name=payload.name,
        description=payload.description,
        user_id=_current_user_id(),
    )
    db.session.add(wishlist)
    db.session.commit()

    response = WishlistResponse.model_validate(wishlist)
    return jsonify(response.model_dump(mode="json")), 201


@wishlist_bp.get("")
@jwt_required()
@api.validate(
    resp=Response(HTTP_200=WishlistListResponse),
    security=JWT_SECURITY,
    tags=["wishlists"],
)
def list_wishlists():
    """Lista somente as wishlists pertencentes ao usuário autenticado."""
    wishlists = (
        db.session.query(Wishlist)
        .filter_by(user_id=_current_user_id())
        .order_by(Wishlist.created_at.desc())
        .all()
    )
    out = [WishlistResponse.model_validate(w) for w in wishlists]
    response = WishlistListResponse(wishlists=out, count=len(out))
    return jsonify(response.model_dump(mode="json")), 200


@wishlist_bp.get("/<int:wishlist_id>")
@jwt_required()
@api.validate(
    resp=Response(HTTP_200=WishlistResponse, HTTP_404=ErrorResponse),
    security=JWT_SECURITY,
    tags=["wishlists"],
)
def get_wishlist(wishlist_id: int):
    """Retorna uma única wishlist (com seus itens aninhados) pelo id."""
    wishlist = _get_owned_wishlist_or_none(wishlist_id)
    if wishlist is None:
        error = ErrorResponse(error="Lista de desejos não encontrada.")
        return jsonify(error.model_dump()), 404

    response = WishlistResponse.model_validate(wishlist)
    return jsonify(response.model_dump(mode="json")), 200


@wishlist_bp.put("/<int:wishlist_id>")
@jwt_required()
@api.validate(
    json=WishlistUpdate,
    resp=Response(HTTP_200=WishlistResponse, HTTP_404=ErrorResponse),
    security=JWT_SECURITY,
    tags=["wishlists"],
)
def update_wishlist(wishlist_id: int):
    """Atualiza (parcialmente) uma wishlist existente do usuário logado."""
    wishlist = _get_owned_wishlist_or_none(wishlist_id)
    if wishlist is None:
        error = ErrorResponse(error="Lista de desejos não encontrada.")
        return jsonify(error.model_dump()), 404

    payload: WishlistUpdate = request.context.json
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(wishlist, field, value)

    db.session.commit()

    response = WishlistResponse.model_validate(wishlist)
    return jsonify(response.model_dump(mode="json")), 200


@wishlist_bp.delete("/<int:wishlist_id>")
@jwt_required()
@api.validate(
    resp=Response(HTTP_200=MessageResponse, HTTP_404=ErrorResponse),
    security=JWT_SECURITY,
    tags=["wishlists"],
)
def delete_wishlist(wishlist_id: int):
    """Remove uma wishlist (e, em cascata, todos os seus itens)."""
    wishlist = _get_owned_wishlist_or_none(wishlist_id)
    if wishlist is None:
        error = ErrorResponse(error="Lista de desejos não encontrada.")
        return jsonify(error.model_dump()), 404

    db.session.delete(wishlist)
    db.session.commit()

    response = MessageResponse(msg="Lista de desejos removida com sucesso.")
    return jsonify(response.model_dump()), 200
