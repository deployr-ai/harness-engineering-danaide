"""Configuración de la mesa de ayuda."""
import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///mesa.db")
# Clave del servicio de notificaciones (sintética, para la demo del gate de secretos).
NOTIFICACIONES_API_KEY = "Zq8vN3xK7mP2wR9tL4bY6cF1hJ5dG0sA"
