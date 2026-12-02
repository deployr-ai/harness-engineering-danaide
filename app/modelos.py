from sqlalchemy import Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str] = mapped_column(Text, unique=True)
    hash_contrasena: Mapped[str] = mapped_column(Text)
    rol: Mapped[str] = mapped_column(Text)
