"""
models/wishlist.py

Modelo ORM do SQLAlchemy que representa uma lista de desejos nomeada,
pertencente a um único usuário (`User`) e contendo zero ou mais itens
(`WishlistItem`).
"""

from datetime import datetime, timezone

from extensions import db


class Wishlist(db.Model):
    """Representa uma lista de desejos nomeada (ex.: "Aniversário")."""

    __tablename__ = "wishlists"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)

    # Chave estrangeira que estabelece o proprietário da lista. Toda
    # wishlist pertence a exatamente um usuário.
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Lado "muitos" do relacionamento User (1) -> Wishlist (N).
    owner = db.relationship("User", back_populates="wishlists")

    # Lado "um" do relacionamento Wishlist (1) -> WishlistItem (N).
    # `cascade="all, delete-orphan"` garante que apagar a wishlist
    # também apaga todos os seus itens.
    items = db.relationship(
        "WishlistItem",
        back_populates="wishlist",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="WishlistItem.sort_order, WishlistItem.id",
    )

    def __repr__(self) -> str:  # pragma: no cover - apenas para debug
        return f"<Wishlist id={self.id} name={self.name!r} user_id={self.user_id}>"
