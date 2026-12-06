"""
schemas/wishlist_item.py

Schemas Pydantic responsáveis por:
  * validar o corpo das requisições que criam/atualizam itens
    (WishlistItemCreate, WishlistItemUpdate);
  * serializar objetos ORM `WishlistItem` de volta para JSON
    (WishlistItemResponse), usando `from_attributes=True` para que o
    Pydantic consiga ler diretamente os atributos do modelo SQLAlchemy
    -- inclusive quando aninhado dentro de um `WishlistResponse`
    (ver schemas/wishlist.py);
  * moldar a resposta de listagem (WishlistItemListResponse).
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class WishlistItemBase(BaseModel):
    """Campos compartilhados entre criação e atualização de um item."""

    name: str = Field(
        ..., min_length=1, max_length=200, description="Nome do item desejado."
    )
    description: Optional[str] = Field(
        default=None, description="Texto descritivo livre sobre o item."
    )
    link: Optional[str] = Field(
        default=None,
        max_length=500,
        description="URL onde o item pode ser encontrado/comprado.",
    )
    # Anulável, espelhando a coluna `sort_order` do modelo ORM: um item
    # pode ser criado sem uma posição definida na lista.
    sort_order: Optional[int] = Field(
        default=None, description="Posição do item na lista (para ordenação)."
    )
    purchased: bool = Field(
        default=False, description="Indica se o item já foi comprado."
    )


class WishlistItemCreate(WishlistItemBase):
    """Payload esperado no corpo de um POST .../wishlists/<id>/items."""

    pass


class WishlistItemUpdate(BaseModel):
    """
    Payload esperado no corpo de um PUT .../wishlists/<id>/items/<item_id>.

    Todos os campos são opcionais, permitindo atualizações parciais: o
    cliente envia apenas os campos que deseja alterar.
    """

    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    link: Optional[str] = Field(default=None, max_length=500)
    sort_order: Optional[int] = None
    purchased: Optional[bool] = None


class WishlistItemResponse(WishlistItemBase):
    """Representação de um item retornada nas respostas da API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    wishlist_id: int = Field(
        ..., description="ID da wishlist à qual este item pertence."
    )
    created_at: datetime
    updated_at: datetime


class WishlistItemListResponse(BaseModel):
    """Resposta retornada por um GET de listagem de itens."""

    items: List[WishlistItemResponse]
    count: int = Field(..., description="Quantidade total de itens retornados.")
