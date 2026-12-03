from pathlib import Path


# ==========================================
# RUTAS DEL PROYECTO
# ==========================================

# Se calculan desde la ubicación de este archivo para que la
# aplicación use siempre la misma base y la misma carpeta de
# rostros, sin importar desde qué directorio se ejecute.
RUTA_PROYECTO = Path(__file__).resolve().parent

RUTA_BD = RUTA_PROYECTO / "sistema_banos.db"

RUTA_ROSTROS = RUTA_PROYECTO / "rostros"
