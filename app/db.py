from sqlalchemy import create_engine, text

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL)


def comprobar() -> int:
    with engine.connect() as conexion:
        return conexion.execute(text("SELECT 1")).scalar_one()
