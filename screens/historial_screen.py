import customtkinter as ctk
import matplotlib.pyplot as plt

from logica.historial import (
    obtener_recaudacion_por_dia,
    obtener_usuarios_desconocidos_por_dia
)


class HistorialScreen(ctk.CTkFrame):

    def __init__(self, parent, volver):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        self.df_recaudacion = (
            obtener_recaudacion_por_dia()
        )

        self.df_usuarios = (
            obtener_usuarios_desconocidos_por_dia()
        )

        ctk.CTkLabel(
            self,
            text="HISTORIAL",
            font=("Arial", 22, "bold")
        ).pack(
            pady=(10, 20)
        )

        ctk.CTkButton(
            self,
            text="Recaudación por día",
            command=self.mostrar_recaudacion
        ).pack(
            pady=5
        )

        ctk.CTkButton(
            self,
            text="Usuarios vs Desconocidos",
            command=self.mostrar_usuarios_desconocidos
        ).pack(
            pady=5
        )

        ctk.CTkButton(
            self,
            text="Regresión Lineal",
            command=self.mostrar_regresion
        ).pack(
            pady=5
        )

        ctk.CTkButton(
            self,
            text="Volver",
            command=volver
        ).pack(
            pady=20
        )

    def mostrar_recaudacion(self):

        plt.figure(figsize=(8, 4))

        plt.bar(
            self.df_recaudacion["fecha"],
            self.df_recaudacion["recaudacion"]
        )

        plt.title(
            "Recaudación por día"
        )

        plt.xlabel(
            "Fecha"
        )

        plt.ylabel(
            "Monto (S/)"
        )

        plt.xticks(
            rotation=45
        )

        plt.tight_layout()

        plt.show()

    def mostrar_usuarios_desconocidos(self):

        plt.figure(figsize=(8, 4))

        plt.plot(
            self.df_usuarios["fecha"],
            self.df_usuarios["usuarios"],
            color="blue",
            marker="o",
            label="Usuarios"
        )

        plt.plot(
            self.df_usuarios["fecha"],
            self.df_usuarios["desconocidos"],
            color="gold",
            marker="o",
            label="Desconocidos"
        )

        plt.title(
            "Usuarios vs Desconocidos por día"
        )

        plt.xlabel(
            "Fecha"
        )

        plt.ylabel(
            "Cantidad de ingresos"
        )

        plt.legend()

        plt.xticks(
            rotation=45
        )

        plt.grid(True)

        plt.tight_layout()

        plt.show()

    def mostrar_regresion(self):
        print("Pendiente")