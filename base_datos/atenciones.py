from base_datos.conexion import conectar
from datetime import datetime


# Función: crear la tabla de atenciones
def crear_tabla_atenciones():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS atenciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_cliente INTEGER,
            fecha_hora TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            monto REAL NOT NULL,
            FOREIGN KEY (id_cliente) REFERENCES clientes(id)
        )
    """)

    # Índices para las consultas del panel y del historial.
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_atenciones_fecha_hora
        ON atenciones(fecha_hora)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_atenciones_id_cliente
        ON atenciones(id_cliente)
    """)

    conexion.commit()
    conexion.close()


# Función: registrar una atención
def registrar_atencion(id_cliente, monto):
    conexion = conectar()
    cursor = conexion.cursor()

    fecha_hora = datetime.now().strftime(
    "%Y-%m-%d %H:%M:%S"
    )
    cursor.execute("""
        INSERT INTO atenciones (
        id_cliente,
        fecha_hora,
        monto
        )
        VALUES (?, ?, ?)
    """, (
        id_cliente, 
        fecha_hora,
        monto
        )
    )

    conexion.commit()
    conexion.close()


# Función: obtener la recaudación del día
def obtener_recaudacion_hoy():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(monto), 0)
        FROM atenciones
        WHERE DATE(fecha_hora) = DATE('now', 'localtime')
    """)

    recaudacion = cursor.fetchone()[0]
    conexion.close()

    return recaudacion

# Función: obtener atenciones de usuarios registrados hoy
def obtener_usuarios_hoy():

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM atenciones
        WHERE id_cliente IS NOT NULL
        AND DATE(fecha_hora) = DATE('now', 'localtime')
    """)

    total = cursor.fetchone()[0]

    conexion.close()

    return total

# Función: obtener atenciones de usuarios casuales hoy
def obtener_desconocidos_hoy():

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM atenciones
        WHERE id_cliente IS NULL
        AND DATE(fecha_hora) = DATE('now', 'localtime')
    """)

    total = cursor.fetchone()[0]

    conexion.close()

    return total