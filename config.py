# ============================================================
#  CHARVIS - Configuración
# ============================================================

import os

API_KEY = os.getenv("GROQ_API_KEY", "")

WAKE_WORDS = ["hola jarvis", "oye jarvis", "hey jarvis", "hola jarvis", "oye jarvis"]

IDIOMA_VOZ = "es-ES"

# Colores de la interfaz
COLOR_BG        = "#0a0a0f"
COLOR_PANEL     = "#12121a"
COLOR_ACCENT    = "#00f5ff"
COLOR_ACCENT2   = "#7b2fff"
COLOR_TEXT      = "#e0e0f0"
COLOR_MUTED     = "#555570"
COLOR_SUCCESS   = "#00ff9d"
COLOR_WARNING   = "#ffaa00"
COLOR_ERROR     = "#ff4466"

FUENTE_MONO     = ("Consolas", 10)
FUENTE_TITULO   = ("Consolas", 13, "bold")
FUENTE_SMALL    = ("Consolas", 9)
