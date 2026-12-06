"""
schemas/wishlist.py

Schemas Pydantic para criação, atualização e representação de listas de
desejos. `WishlistResponse` aninha a lista de itens (`WishlistItemResponse`)
diretamente na resposta, já que o Pydantic consegue serializar
relacionamentos ORM aninhados automaticamente a partir de
`from_attributes=True` (o SQLAlchemy expõe `wishlist.items` como uma
lista de objetos `WishlistItem`, e o Pydantic valida cada um deles
contra `WishlistItemResponse`).
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.wishlist_item import WishlistItemResponse


class WishlistBase(BaseModel):
    """Campos compartilhados entre criação e atualização de uma wishlist."""

    name: str = Field(
        ..., min_length=1, max_length=200, description="Nome da lista de desejos."
    )
    description: Optional[str] = Field(
        default=None, description="Texto descritivo livre sobre a lista."
    )


class WishlistCreate(WishlistBase):
    """Payload esperado no corpo de um POST /api/wishlists."""

    pass


class WishlistUpdate(BaseModel):
    """
    Payload esperado no corpo de um PUT /api/wishlists/<id>.

    Todos os campos são opcionais, permitindo atualizações parciais.
    """

    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None


class WishlistResponse(WishlistBase):
    """
    Representação completa de uma wishlist retornada pela API, incluindo
    os itens que ela contém.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int = Field(..., description="ID do usuário dono desta wishlist.")
    created_at: datetime
    updated_at: datetime
    items: List[WishlistItemResponse] = Field(
        default_factory=list, description="Itens pertencentes a esta wishlist."
    )


class WishlistListResponse(BaseModel):
    """Resposta retornada por um GET de listagem de wishlists."""

    wishlists: List[WishlistResponse]
    count: int = Field(..., description="Quantidade total de wishlists retornadas.")
