"""Configuración de la mesa de ayuda."""
import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///mesa.db")
NOTIFICACIONES_API_KEY = os.environ.get("NOTIFICACIONES_API_KEY", "")
