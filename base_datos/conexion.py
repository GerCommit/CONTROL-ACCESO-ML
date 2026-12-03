import sqlite3

from config import RUTA_BD


# Función: conectar con la base de datos
def conectar():

    conexion = sqlite3.connect(
        str(RUTA_BD)
    )

    # SQLite no aplica las claves foráneas por defecto.
    conexion.execute(
        "PRAGMA foreign_keys = ON"
    )

    # Espera hasta 5 segundos si la base está ocupada.
    conexion.execute(
        "PRAGMA busy_timeout = 5000"
    )

    return conexion
