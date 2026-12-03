import cv2


# Clase: gestiona la cámara del sistema
class Camara:

    # Método: inicializa la cámara
    def __init__(self, indice=0):

        self.camara = cv2.VideoCapture(indice)

        self.camara.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            1280
        )

        self.camara.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            720
        )

    # Método: indica si la cámara se abrió correctamente
    def esta_abierta(self):

        return self.camara.isOpened()

    # Método: obtiene un frame de la cámara
    def leer(self):

        if not self.camara.isOpened():

            return False, None

        try:

            ret, frame = self.camara.read()

        except cv2.error:

            return False, None

        if not ret or frame is None:

            return False, None

        frame = cv2.flip(frame, 1)

        return True, frame

    # Método: muestra las dimensiones de la cámara
    def mostrar_dimensiones(self):

        print(
            "Ancho:",
            self.camara.get(
                cv2.CAP_PROP_FRAME_WIDTH
            )
        )

        print(
            "Alto:",
            self.camara.get(
                cv2.CAP_PROP_FRAME_HEIGHT
            )
        )

    # Método: libera la cámara
    def cerrar(self):

        try:

            self.camara.release()

        except Exception:

            pass
