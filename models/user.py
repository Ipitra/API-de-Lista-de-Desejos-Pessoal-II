"""
models/user.py

Modelo ORM do SQLAlchemy que representa uma conta de usuário.

A senha nunca é armazenada em texto plano: `set_password` gera um hash
(via Werkzeug, já usado internamente pelo próprio Flask) e `check_password`
verifica uma senha em texto plano contra esse hash no momento do login.
"""

from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


class User(db.Model):
    """Representa uma conta de usuário dona de zero ou mais wishlists."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    # Nome de usuário único, usado para login.
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)

    # Hash da senha (nunca a senha em texto plano).
    password_hash = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    # Um usuário pode ter várias listas de desejos. `cascade` garante
    # que, ao apagar o usuário, todas as suas wishlists (e, por
    # cascata, os itens delas) sejam removidas também.
    wishlists = db.relationship(
        "Wishlist",
        back_populates="owner",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def set_password(self, password: str) -> None:
        """Gera e armazena o hash da senha informada."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verifica se a senha em texto plano corresponde ao hash salvo."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:  # pragma: no cover - apenas para debug
        return f"<User id={self.id} username={self.username!r}>"
