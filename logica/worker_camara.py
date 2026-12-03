import threading
import time


# ==========================================
# WORKER DE CÁMARA
# ==========================================

class WorkerCamara:
    """
    Ejecuta la captura y el reconocimiento en un hilo aparte.

    La interfaz solo consulta el último frame disponible; así el
    procesamiento pesado (detección, embeddings) no bloquea a Tk.
    """

    ESTADO_INICIANDO = "iniciando"
    ESTADO_ACTIVA = "activa"
    ESTADO_ERROR = "error"
    ESTADO_DETENIDA = "detenida"

    def __init__(
        self,
        sistema,
        intervalo=0.03,
        max_fallos=15
    ):

        self.sistema = sistema
        self.intervalo = intervalo
        self.max_fallos = max_fallos

        self._candado = threading.Lock()

        self._hilo = None
        self._activo = False

        self._frame = None
        self._contador = 0
        self._estado = self.ESTADO_INICIANDO
        self._mensaje = ""

    # ==========================================
    # INICIAR / DETENER
    # ==========================================

    def iniciar(self):

        if (
            self._hilo is not None
            and self._hilo.is_alive()
        ):
            return

        self._activo = True
        self._estado = self.ESTADO_INICIANDO
        self._mensaje = ""

        self._hilo = threading.Thread(
            target=self._bucle,
            name="camara",
            daemon=True
        )

        self._hilo.start()

    def detener(self, tiempo_maximo=3):

        self._activo = False

        hilo = self._hilo

        if hilo is not None and hilo.is_alive():

            hilo.join(timeout=tiempo_maximo)

        terminado = not (
            hilo is not None
            and hilo.is_alive()
        )

        self._hilo = None

        with self._candado:

            self._frame = None

            if self._estado != self.ESTADO_ERROR:

                self._estado = self.ESTADO_DETENIDA

        return terminado

    # ==========================================
    # BUCLE DEL HILO
    # ==========================================

    def _bucle(self):

        fallos = 0

        while self._activo:

            inicio = time.monotonic()

            try:

                frame = self.sistema.procesar_frame()

            except Exception as error:

                if self._activo:

                    self._marcar_error(
                        "Error al procesar la imagen de la "
                        f"cámara: {error}"
                    )

                break

            if frame is None:

                fallos += 1

                if fallos >= self.max_fallos:

                    self._marcar_error(
                        "No se recibe imagen de la cámara. "
                        "Verifica que esté conectada y que "
                        "ninguna otra aplicación la esté usando."
                    )

                    break

            else:

                fallos = 0

                self._guardar_frame(frame)

            if not self._activo:
                break

            # Mantiene el ritmo sin penalizar el procesamiento.
            transcurrido = time.monotonic() - inicio

            if transcurrido < self.intervalo:

                time.sleep(
                    self.intervalo - transcurrido
                )

        self._marcar_estado_final()

    def _guardar_frame(self, frame):

        with self._candado:

            self._frame = frame
            self._contador += 1
            self._estado = self.ESTADO_ACTIVA
            self._mensaje = ""

    def _marcar_error(self, mensaje):

        with self._candado:

            self._frame = None
            self._estado = self.ESTADO_ERROR
            self._mensaje = mensaje

        self._activo = False

    def _marcar_estado_final(self):

        with self._candado:

            if self._estado != self.ESTADO_ERROR:

                self._estado = self.ESTADO_DETENIDA

    # ==========================================
    # CONSULTA DESDE LA INTERFAZ
    # ==========================================

    def obtener_estado(self):

        with self._candado:

            return (
                self._frame,
                self._contador,
                self._estado,
                self._mensaje
            )
