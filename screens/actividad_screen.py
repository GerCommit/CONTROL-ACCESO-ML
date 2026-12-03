import customtkinter as ctk

from datetime import datetime

from logica.actividad import obtener_resumen_hoy
from screens import theme


class ActividadScreen(ctk.CTkFrame):

    def __init__(self, parent, volver):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        self._after_id = None

        # =========================
        # ENCABEZADO
        # =========================

        encabezado = theme.Encabezado(
            self,
            "Actividad de hoy",
            "Resumen del servicio en tiempo real."
        )

        encabezado.pack(
            fill="x",
            pady=(0, 10)
        )

        self.etiqueta_hora = theme.etiqueta_estado(
            encabezado.derecha,
            "Actualizando...",
            theme.COLORES["primario"],
            theme.COLORES["primario_suave"]
        )

        self.etiqueta_hora.pack()

        # =========================
        # TARJETAS
        # =========================

        fila = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        fila.pack(
            fill="x"
        )

        fila.grid_rowconfigure(
            0,
            minsize=108
        )

        tarjeta_usuarios = theme.TarjetaEstadistica(
            fila,
            "U",
            "Usuarios registrados",
            theme.COLORES["primario"],
            theme.COLORES["primario_suave"]
        )

        tarjeta_desconocidos = theme.TarjetaEstadistica(
            fila,
            "?",
            "Usuarios casuales",
            theme.COLORES["ambar"],
            theme.COLORES["ambar_suave"]
        )

        tarjeta_monto = theme.TarjetaEstadistica(
            fila,
            "S/",
            "Recaudación del día",
            theme.COLORES["verde"],
            theme.COLORES["verde_suave"]
        )

        tarjetas = [
            tarjeta_usuarios,
            tarjeta_desconocidos,
            tarjeta_monto
        ]

        for columna, tarjeta in enumerate(tarjetas):

            fila.grid_columnconfigure(
                columna,
                weight=1,
                uniform="actividad"
            )

            tarjeta.grid(
                row=0,
                column=columna,
                sticky="nsew",
                padx=(0, 6) if columna < len(tarjetas) - 1 else 0
            )

        self.label_usuarios = tarjeta_usuarios.valor
        self.label_desconocidos = tarjeta_desconocidos.valor
        self.label_monto = tarjeta_monto.valor

        # =========================
        # PIE
        # =========================

        pie = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        pie.pack(
            fill="x",
            pady=(10, 0)
        )

        theme.boton_secundario(
            pie,
            "Volver al menú",
            volver
        ).pack(
            side="left"
        )

        ctk.CTkLabel(
            pie,
            text="Los datos se actualizan automáticamente cada 5 segundos.",
            font=theme.FUENTES["pequena"],
            text_color=theme.COLORES["texto_suave"]
        ).pack(
            side="left",
            padx=(12, 0)
        )

        self.actualizar_datos()

    # =========================
    # ACTUALIZAR DATOS
    # =========================

    def actualizar_datos(self):

        try:

            resumen = obtener_resumen_hoy()

            usuarios = resumen["usuarios"]

            desconocidos = resumen["desconocidos"]

            monto = resumen["monto"]

            self.label_usuarios.configure(
                text=str(usuarios)
            )

            self.label_desconocidos.configure(
                text=str(desconocidos)
            )

            self.label_monto.configure(
                text=f"S/ {monto:.2f}"
            )

            self.etiqueta_hora.configure(
                text=f"Actualizado {datetime.now().strftime('%H:%M:%S')}"
            )

        except Exception as error:

            self.etiqueta_hora.configure(
                text="No se pudo actualizar"
            )

            print(
                "ERROR AL ACTUALIZAR ACTIVIDAD:",
                error
            )

        finally:

            if self.winfo_exists():

                self._after_id = self.after(
                    5000,
                    self.actualizar_datos
                )

    # =========================
    # CERRAR PANTALLA
    # =========================

    def destroy(self):

        if self._after_id is not None:

            try:

                self.after_cancel(
                    self._after_id
                )

            except Exception:

                pass

            self._after_id = None

        super().destroy()
