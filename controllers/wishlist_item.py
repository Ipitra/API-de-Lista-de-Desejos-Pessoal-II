"""
controllers/wishlist_item.py

Blueprint Flask com o CRUD completo de itens de lista de desejos
(`WishlistItem`), aninhado sob uma wishlist específica:

    /api/wishlists/<wishlist_id>/items[...]

Toda rota exige um JWT válido. O controle de acesso é feito em duas
camadas:
  1. a wishlist referenciada em `wishlist_id` precisa pertencer ao
     usuário autenticado (senão a rota já responde 404 como se a
     wishlist não existisse);
  2. o item, quando aplicável, precisa pertencer a essa mesma wishlist.

Isso garante que um usuário só consiga gerenciar itens que fazem parte
de uma wishlist que ele próprio possui.
"""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from spectree import Response

from extensions import JWT_SECURITY, api, db
from models.wishlist import Wishlist
from models.wishlist_item import WishlistItem
from schemas.common import ErrorResponse, MessageResponse
from schemas.wishlist_item import (
    WishlistItemCreate,
    WishlistItemListResponse,
    WishlistItemResponse,
    WishlistItemUpdate,
)

wishlist_item_bp = Blueprint(
    "wishlist_item",
    __name__,
    url_prefix="/api/wishlists/<int:wishlist_id>/items",
)


def _current_user_id() -> int:
    """Extrai o id do usuário autenticado a partir do JWT da requisição."""
    return int(get_jwt_identity())


def _get_owned_wishlist_or_none(wishlist_id: int):
    """Busca a wishlist "pai", restrita ao usuário autenticado."""
    return (
        db.session.query(Wishlist)
        .filter_by(id=wishlist_id, user_id=_current_user_id())
        .first()
    )


def _get_owned_item_or_none(wishlist_id: int, item_id: int):
    """
    Busca um item pelo id, garantindo que ele pertence à wishlist
    informada E que essa wishlist pertence ao usuário autenticado.
    """
    return (
        db.session.query(WishlistItem)
        .join(Wishlist, WishlistItem.wishlist_id == Wishlist.id)
        .filter(
            WishlistItem.id == item_id,
            WishlistItem.wishlist_id == wishlist_id,
            Wishlist.user_id == _current_user_id(),
        )
        .first()
    )


@wishlist_item_bp.post("")
@jwt_required()
@api.validate(
    json=WishlistItemCreate,
    resp=Response(HTTP_201=WishlistItemResponse, HTTP_404=ErrorResponse),
    security=JWT_SECURITY,
    tags=["wishlist-items"],
)
def create_item(wishlist_id: int):
    """Cria um novo item dentro de uma wishlist do usuário autenticado."""
    wishlist = _get_owned_wishlist_or_none(wishlist_id)
    if wishlist is None:
        error = ErrorResponse(error="Lista de desejos não encontrada.")
        return jsonify(error.model_dump()), 404

    payload: WishlistItemCreate = request.context.json
    item = WishlistItem(
        name=payload.name,
        description=payload.description,
        link=payload.link,
        sort_order=payload.sort_order,
        purchased=payload.purchased,
        wishlist_id=wishlist.id,
    )
    db.session.add(item)
    db.session.commit()

    response = WishlistItemResponse.model_validate(item)
    return jsonify(response.model_dump(mode="json")), 201


@wishlist_item_bp.get("")
@jwt_required()
@api.validate(
    resp=Response(HTTP_200=WishlistItemListResponse, HTTP_404=ErrorResponse),
    security=JWT_SECURITY,
    tags=["wishlist-items"],
)
def list_items(wishlist_id: int):
    """Lista os itens de uma wishlist do usuário autenticado."""
    wishlist = _get_owned_wishlist_or_none(wishlist_id)
    if wishlist is None:
        error = ErrorResponse(error="Lista de desejos não encontrada.")
        return jsonify(error.model_dump()), 404

    items = (
        db.session.query(WishlistItem)
        .filter_by(wishlist_id=wishlist_id)
        .order_by(WishlistItem.sort_order.asc(), WishlistItem.id.asc())
        .all()
    )
    out = [WishlistItemResponse.model_validate(i) for i in items]
    response = WishlistItemListResponse(items=out, count=len(out))
    return jsonify(response.model_dump(mode="json")), 200


@wishlist_item_bp.get("/<int:item_id>")
@jwt_required()
@api.validate(
    resp=Response(HTTP_200=WishlistItemResponse, HTTP_404=ErrorResponse),
    security=JWT_SECURITY,
    tags=["wishlist-items"],
)
def get_item(wishlist_id: int, item_id: int):
    """Retorna um único item, validando que ele pertence ao usuário."""
    item = _get_owned_item_or_none(wishlist_id, item_id)
    if item is None:
        error = ErrorResponse(error="Item não encontrado.")
        return jsonify(error.model_dump()), 404

    response = WishlistItemResponse.model_validate(item)
    return jsonify(response.model_dump(mode="json")), 200


@wishlist_item_bp.put("/<int:item_id>")
@jwt_required()
@api.validate(
    json=WishlistItemUpdate,
    resp=Response(HTTP_200=WishlistItemResponse, HTTP_404=ErrorResponse),
    security=JWT_SECURITY,
    tags=["wishlist-items"],
)
def update_item(wishlist_id: int, item_id: int):
    """Atualiza (parcialmente) um item existente do usuário autenticado."""
    item = _get_owned_item_or_none(wishlist_id, item_id)
    if item is None:
        error = ErrorResponse(error="Item não encontrado.")
        return jsonify(error.model_dump()), 404

    payload: WishlistItemUpdate = request.context.json
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(item, field, value)

    db.session.commit()

    response = WishlistItemResponse.model_validate(item)
    return jsonify(response.model_dump(mode="json")), 200


@wishlist_item_bp.delete("/<int:item_id>")
@jwt_required()
@api.validate(
    resp=Response(HTTP_200=MessageResponse, HTTP_404=ErrorResponse),
    security=JWT_SECURITY,
    tags=["wishlist-items"],
)
def delete_item(wishlist_id: int, item_id: int):
    """Remove um item, validando que ele pertence ao usuário autenticado."""
    item = _get_owned_item_or_none(wishlist_id, item_id)
    if item is None:
        error = ErrorResponse(error="Item não encontrado.")
        return jsonify(error.model_dump()), 404

    db.session.delete(item)
    db.session.commit()

    response = MessageResponse(msg="Item removido com sucesso.")
    return jsonify(response.model_dump()), 200
