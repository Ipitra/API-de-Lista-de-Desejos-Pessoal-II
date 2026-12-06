"""
models/wishlist_item.py

Modelo ORM do SQLAlchemy que representa um único item dentro de uma
lista de desejos (`Wishlist`) específica.
"""

from datetime import datetime, timezone

from extensions import db


class WishlistItem(db.Model):
    """Representa um item pertencente a exatamente uma `Wishlist`."""

    __tablename__ = "wishlist_items"

    id = db.Column(db.Integer, primary_key=True)

    # Nome do item (obrigatório).
    name = db.Column(db.String(200), nullable=False)

    # Texto descritivo livre sobre o item (opcional).
    description = db.Column(db.Text, nullable=True)

    # Link/URL onde o item pode ser encontrado ou comprado (opcional).
    link = db.Column(db.String(500), nullable=True)

    # Posição do item na lista, usada para ordenação customizada.
    # Campo anulável: um item pode ser criado sem posição definida.
    sort_order = db.Column(db.Integer, nullable=True)

    # Indica se o item já foi comprado. `server_default` garante que o
    # próprio banco de dados aplique o valor padrão (0/False) em nível
    # de esquema, além do `default` aplicado pelo SQLAlchemy no insert.
    purchased = db.Column(
        db.Boolean, nullable=False, default=False, server_default=db.text("0")
    )

    # Chave estrangeira que vincula o item à lista de desejos à qual
    # pertence. Todo item pertence a exatamente uma wishlist.
    wishlist_id = db.Column(
        db.Integer,
        db.ForeignKey("wishlists.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Metadados de auditoria simples.
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Lado "muitos" do relacionamento Wishlist (1) -> WishlistItem (N).
    wishlist = db.relationship("Wishlist", back_populates="items")

    def __repr__(self) -> str:  # pragma: no cover - apenas para debug
        return (
            f"<WishlistItem id={self.id} name={self.name!r} "
            f"wishlist_id={self.wishlist_id}>"
        )
