import os

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://mesa:mesa@localhost:5432/mesa",
)
TOKEN_SECRETO = os.environ.get("TOKEN_SECRETO", "mesa-ayuda-secreto-sintetico")
TOKEN_HORAS = int(os.environ.get("TOKEN_HORAS", "8"))
