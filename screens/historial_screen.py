import customtkinter as ctk
import matplotlib.pyplot as plt

from tkinter import messagebox

from logica.historial import (
    obtener_recaudacion_por_dia,
    obtener_usuarios_desconocidos_por_dia
)

from screens import theme


class HistorialScreen(ctk.CTkFrame):

    def __init__(self, parent, volver):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        # =========================
        # DATOS
        # =========================

        self.df_recaudacion = (
            obtener_recaudacion_por_dia()
        )

        self.df_usuarios = (
            obtener_usuarios_desconocidos_por_dia()
        )

        # =========================
        # ENCABEZADO
        # =========================

        encabezado = theme.Encabezado(
            self,
            "Historial y reportes",
            "Analiza la recaudación y el flujo de usuarios."
        )

        encabezado.pack(
            fill="x",
            pady=(0, 10)
        )

        theme.etiqueta_estado(
            encabezado.derecha,
            f"{len(self.df_recaudacion)} días con datos",
            theme.COLORES["ambar"],
            theme.COLORES["ambar_suave"]
        ).pack()

        # =========================
        # REPORTES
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
            minsize=96
        )

        reportes = [
            (
                "R",
                "Recaudación por día",
                "Ingresos diarios del servicio",
                self.mostrar_recaudacion,
                theme.COLORES["verde"],
                theme.COLORES["verde_suave"]
            ),
            (
                "U",
                "Usuarios vs desconocidos",
                "Comparativa de ingresos por día",
                self.mostrar_usuarios_desconocidos,
                theme.COLORES["azul"],
                theme.COLORES["azul_suave"]
            ),
            (
                "T",
                "Tendencia lineal",
                "Proyección de la recaudación",
                self.mostrar_regresion,
                theme.COLORES["ambar"],
                theme.COLORES["ambar_suave"]
            )
        ]

        for columna, reporte in enumerate(reportes):

            fila.grid_columnconfigure(
                columna,
                weight=1,
                uniform="historial"
            )

            icono, titulo, subtitulo, comando, color, fondo = reporte

            tarjeta = theme.TarjetaNavegacion(
                fila,
                icono,
                titulo,
                subtitulo,
                comando,
                color,
                fondo
            )

            tarjeta.grid(
                row=0,
                column=columna,
                sticky="nsew",
                padx=(0, 6) if columna < len(reportes) - 1 else 0
            )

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
            text="Los gráficos se abren en una ventana aparte.",
            font=theme.FUENTES["pequena"],
            text_color=theme.COLORES["texto_suave"]
        ).pack(
            side="left",
            padx=(12, 0)
        )

    # =========================
    # FIGURA BASE
    # =========================

    def preparar_figura(self, titulo):

        plt.close("all")

        figura = plt.figure(
            figsize=(8, 4.2)
        )

        figura.patch.set_facecolor(
            theme.COLORES["superficie"]
        )

        eje = figura.add_subplot(111)

        eje.set_facecolor(
            theme.COLORES["superficie_alt"]
        )

        eje.set_title(
            titulo,
            fontsize=14,
            fontweight="bold",
            color=theme.COLORES["texto"],
            pad=14
        )

        for lado in ("top", "right"):

            eje.spines[lado].set_visible(False)

        for lado in ("left", "bottom"):

            eje.spines[lado].set_color(
                theme.COLORES["borde"]
            )

        eje.tick_params(
            colors=theme.COLORES["texto_suave"],
            labelsize=9
        )

        eje.grid(
            axis="y",
            color=theme.COLORES["borde"],
            linestyle="--",
            linewidth=0.8
        )

        eje.set_axisbelow(True)

        return figura, eje

    # =========================
    # RECAUDACIÓN
    # =========================

    def mostrar_recaudacion(self):

        if self.df_recaudacion.empty:

            messagebox.showinfo(
                "Sin datos",
                "Todavía no hay atenciones de días anteriores para graficar."
            )

            return

        figura, eje = self.preparar_figura(
            "Recaudación por día"
        )

        eje.bar(
            self.df_recaudacion["fecha"],
            self.df_recaudacion["recaudacion"],
            color=theme.COLORES["primario"],
            width=0.6,
            edgecolor="#FFFFFF"
        )

        eje.set_xlabel(
            "Fecha",
            color=theme.COLORES["texto_suave"],
            fontsize=10
        )

        eje.set_ylabel(
            "Monto (S/)",
            color=theme.COLORES["texto_suave"],
            fontsize=10
        )

        plt.setp(
            eje.get_xticklabels(),
            rotation=45,
            ha="right"
        )

        figura.tight_layout()

        plt.show()

    # =========================
    # USUARIOS Y DESCONOCIDOS
    # =========================

    def mostrar_usuarios_desconocidos(self):

        if self.df_usuarios.empty:

            messagebox.showinfo(
                "Sin datos",
                "Todavía no hay atenciones de días anteriores para graficar."
            )

            return

        figura, eje = self.preparar_figura(
            "Usuarios vs desconocidos por día"
        )

        eje.plot(
            self.df_usuarios["fecha"],
            self.df_usuarios["usuarios"],
            color=theme.COLORES["azul"],
            marker="o",
            markersize=4,
            linewidth=2,
            label="Usuarios"
        )

        eje.plot(
            self.df_usuarios["fecha"],
            self.df_usuarios["desconocidos"],
            color=theme.COLORES["ambar"],
            marker="o",
            markersize=4,
            linewidth=2,
            label="Desconocidos"
        )

        eje.set_xlabel(
            "Fecha",
            color=theme.COLORES["texto_suave"],
            fontsize=10
        )

        eje.set_ylabel(
            "Cantidad de ingresos",
            color=theme.COLORES["texto_suave"],
            fontsize=10
        )

        eje.legend(
            frameon=False,
            fontsize=9
        )

        plt.setp(
            eje.get_xticklabels(),
            rotation=45,
            ha="right"
        )

        figura.tight_layout()

        plt.show()

    # =========================
    # REGRESIÓN LINEAL
    # =========================

    def mostrar_regresion(self):

        messagebox.showinfo(
            "Pendiente",
            "La regresión lineal todavía no está implementada."
        )
