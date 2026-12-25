# Función: calcular la zona de atención
def obtener_zona(frame):

    alto, ancho = frame.shape[:2]

   # Cuadrado centrado que ocupa 1/8 del área total del frame
    lado = int(((ancho * alto) / 8) ** 0.5)

    # Coordenadas de la zona (centrada)
    x1 = (ancho - lado) // 2
    y1 = (alto - lado) // 2

    x2 = x1 + lado
    y2 = y1 + lado

    return x1, y1, x2, y2


# Función: comprobar si una persona está dentro de la zona
def dentro_de_zona(centro, zona):

    x, y = centro
    x1, y1, x2, y2 = zona

    return (
        x1 <= x <= x2 and
        y1 <= y <= y2
    )