import pandas as pd

from datetime import datetime
from base_datos.conexion import conectar


# ==========================================
# RECAUDACIÓN POR DÍA
# ==========================================

def obtener_recaudacion_por_dia():

    hoy = datetime.now().strftime(
        "%Y-%m-%d"
    )

    conexion = conectar()

    consulta = """
        SELECT
            DATE(fecha_hora) AS fecha,
            SUM(monto) AS recaudacion
        FROM atenciones
        WHERE DATE(fecha_hora) < ?
        GROUP BY DATE(fecha_hora)
        ORDER BY fecha
    """

    df = pd.read_sql_query(
        consulta,
        conexion,
        params=(hoy,)
    )

    conexion.close()

    return df

# ==========================================
# USUARIOS Y DESCONOCIDOS POR DÍA
# ==========================================

def obtener_usuarios_desconocidos_por_dia():

    hoy = datetime.now().strftime(
        "%Y-%m-%d"
    )

    conexion = conectar()

    consulta = """
        SELECT
            DATE(fecha_hora) AS fecha,

            SUM(
                CASE
                    WHEN id_cliente IS NOT NULL
                    THEN 1
                    ELSE 0
                END
            ) AS usuarios,

            SUM(
                CASE
                    WHEN id_cliente IS NULL
                    THEN 1
                    ELSE 0
                END
            ) AS desconocidos

        FROM atenciones

        WHERE DATE(fecha_hora) < ?

        GROUP BY DATE(fecha_hora)

        ORDER BY fecha
    """

    df = pd.read_sql_query(
        consulta,
        conexion,
        params=(hoy,)
    )

    conexion.close()

    return df