"""
models/__init__.py

Torna `models` um pacote Python e reexporta os modelos ORM para que
outros módulos possam simplesmente fazer:

    from models import User, Wishlist, WishlistItem

Importar todos os modelos aqui também garante que eles sejam
registrados no metadata do SQLAlchemy (e, por consequência, detectados
pelo Flask-Migrate ao gerar migrações) assim que este pacote for
importado uma única vez em qualquer lugar da aplicação.
"""

from models.user import User
from models.wishlist import Wishlist
from models.wishlist_item import WishlistItem

__all__ = ["User", "Wishlist", "WishlistItem"]
