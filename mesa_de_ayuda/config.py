"""Configuración por variables de entorno. No contiene secretos."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    env: str


def load_settings() -> Settings:
    return Settings(env=os.environ.get("MESA_DE_AYUDA_ENV", "development"))
