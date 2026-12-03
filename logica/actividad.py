from base_datos import (
    obtener_usuarios_hoy,
    obtener_desconocidos_hoy,
    obtener_recaudacion_hoy
)


# ==========================================
# RESUMEN DEL DÍA
# ==========================================

def obtener_resumen_hoy():

    return {
        "usuarios": obtener_usuarios_hoy(),
        "desconocidos": obtener_desconocidos_hoy(),
        "monto": obtener_recaudacion_hoy()
    }
