import tkinter.ttk as ttk

import customtkinter as ctk


# ==========================================
# PALETA DE COLORES
# ==========================================

COLORES = {
    "fondo": "#F1F5F9",
    "superficie": "#FFFFFF",
    "superficie_alt": "#F8FAFC",
    "borde": "#E2E8F0",
    "texto": "#0F172A",
    "texto_suave": "#64748B",
    "texto_claro": "#94A3B8",

    "primario": "#0F766E",
    "primario_hover": "#115E59",
    "primario_suave": "#CCFBF1",

    "azul": "#1D4ED8",
    "azul_suave": "#DBEAFE",

    "ambar": "#B45309",
    "ambar_suave": "#FEF3C7",

    "violeta": "#6D28D9",
    "violeta_suave": "#EDE9FE",

    "verde": "#047857",
    "verde_suave": "#D1FAE5",

    "rojo": "#B91C1C",
    "rojo_suave": "#FEE2E2",
}


# ==========================================
# TIPOGRAFÍAS
# ==========================================

FAMILIA = "Segoe UI"

FUENTES = {
    "titulo": (FAMILIA, 20, "bold"),
    "subtitulo": (FAMILIA, 13, "bold"),
    "cuerpo": (FAMILIA, 13),
    "pequena": (FAMILIA, 11),
    "boton": (FAMILIA, 12, "bold"),
    "icono": (FAMILIA, 18, "bold"),
    "valor": (FAMILIA, 26, "bold"),
}


# ==========================================
# TEMA GLOBAL
# ==========================================

def aplicar_tema():

    ctk.set_appearance_mode("light")

    ctk.set_default_color_theme("blue")


# ==========================================
# BOTONES
# ==========================================

def boton_primario(parent, texto, comando, **kwargs):

    return ctk.CTkButton(
        parent,
        text=texto,
        command=comando,
        fg_color=COLORES["primario"],
        hover_color=COLORES["primario_hover"],
        text_color="#FFFFFF",
        font=FUENTES["boton"],
        corner_radius=10,
        height=36,
        **kwargs
    )


def boton_secundario(parent, texto, comando, **kwargs):

    return ctk.CTkButton(
        parent,
        text=texto,
        command=comando,
        fg_color=COLORES["superficie"],
        hover_color=COLORES["superficie_alt"],
        text_color=COLORES["texto"],
        border_width=1,
        border_color=COLORES["borde"],
        font=FUENTES["boton"],
        corner_radius=10,
        height=36,
        **kwargs
    )


# ==========================================
# ENCABEZADO DE PANTALLA
# ==========================================

class Encabezado(ctk.CTkFrame):

    def __init__(self, parent, titulo, subtitulo=None):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        textos = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        textos.pack(
            side="left",
            anchor="w"
        )

        ctk.CTkLabel(
            textos,
            text=titulo,
            font=FUENTES["titulo"],
            text_color=COLORES["texto"],
            anchor="w"
        ).pack(
            anchor="w"
        )

        if subtitulo:

            ctk.CTkLabel(
                textos,
                text=subtitulo,
                font=FUENTES["pequena"],
                text_color=COLORES["texto_suave"],
                anchor="w"
            ).pack(
                anchor="w"
            )

        # Zona derecha para estados o acciones
        self.derecha = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.derecha.pack(
            side="right",
            anchor="e"
        )


# ==========================================
# ETIQUETA DE ESTADO
# ==========================================

def etiqueta_estado(parent, texto, color, fondo):

    etiqueta = ctk.CTkLabel(
        parent,
        text=texto,
        font=FUENTES["pequena"],
        text_color=color,
        fg_color=fondo,
        corner_radius=10,
        padx=12,
        pady=5
    )

    return etiqueta


# ==========================================
# TARJETA DE ESTADÍSTICA
# ==========================================

class TarjetaEstadistica(ctk.CTkFrame):

    def __init__(
        self,
        parent,
        icono,
        titulo,
        color_icono,
        fondo_icono,
        **kwargs
    ):

        super().__init__(
            parent,
            fg_color=COLORES["superficie"],
            corner_radius=14,
            border_width=1,
            border_color=COLORES["borde"],
            **kwargs
        )

        contenido = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        contenido.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=12
        )

        superior = ctk.CTkFrame(
            contenido,
            fg_color="transparent"
        )

        superior.pack(
            fill="x"
        )

        icono_frame = ctk.CTkFrame(
            superior,
            width=32,
            height=32,
            fg_color=fondo_icono,
            corner_radius=9
        )

        icono_frame.pack(
            side="left"
        )

        icono_frame.pack_propagate(False)

        ctk.CTkLabel(
            icono_frame,
            text=icono,
            font=FUENTES["pequena"],
            text_color=color_icono
        ).pack(
            expand=True
        )

        ctk.CTkLabel(
            superior,
            text=titulo,
            font=FUENTES["pequena"],
            text_color=COLORES["texto_suave"],
            anchor="w"
        ).pack(
            side="left",
            padx=(8, 0)
        )

        self.valor = ctk.CTkLabel(
            contenido,
            text="0",
            font=FUENTES["valor"],
            text_color=COLORES["texto"],
            anchor="w"
        )

        self.valor.pack(
            fill="x",
            pady=(6, 0)
        )


# ==========================================
# TARJETA DE NAVEGACIÓN
# ==========================================

class TarjetaNavegacion(ctk.CTkFrame):

    def __init__(
        self,
        parent,
        icono,
        titulo,
        subtitulo,
        comando,
        color_icono,
        fondo_icono,
        **kwargs
    ):

        super().__init__(
            parent,
            fg_color=COLORES["superficie"],
            corner_radius=14,
            border_width=1,
            border_color=COLORES["borde"],
            **kwargs
        )

        self._comando = comando
        self._color_normal = COLORES["superficie"]
        self._color_hover = "#F0FDFA"

        contenido = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        contenido.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=12
        )

        icono_frame = ctk.CTkFrame(
            contenido,
            width=40,
            height=40,
            fg_color=fondo_icono,
            corner_radius=11
        )

        icono_frame.pack(
            side="left"
        )

        icono_frame.pack_propagate(False)

        ctk.CTkLabel(
            icono_frame,
            text=icono,
            font=FUENTES["icono"],
            text_color=color_icono
        ).pack(
            expand=True
        )

        textos = ctk.CTkFrame(
            contenido,
            fg_color="transparent"
        )

        textos.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(10, 0)
        )

        ctk.CTkLabel(
            textos,
            text=titulo,
            font=FUENTES["subtitulo"],
            text_color=COLORES["texto"],
            anchor="w"
        ).pack(
            fill="x"
        )

        ctk.CTkLabel(
            textos,
            text=subtitulo,
            font=FUENTES["pequena"],
            text_color=COLORES["texto_suave"],
            anchor="w",
            justify="left",
            wraplength=180
        ).pack(
            fill="x",
            pady=(2, 0)
        )

        self._enlazar_widgets(self)

    # --------------------------------------
    # EVENTOS
    # --------------------------------------

    def _enlazar_widgets(self, widget):

        try:

            widget.configure(cursor="hand2")

        except Exception:

            pass

        widget.bind("<Button-1>", self._al_click)

        widget.bind("<Enter>", self._al_entrar)

        widget.bind("<Leave>", self._al_salir)

        for hijo in widget.winfo_children():

            self._enlazar_widgets(hijo)

    def _al_click(self, evento=None):

        self._comando()

    def _al_entrar(self, evento=None):

        self.configure(
            fg_color=self._color_hover
        )

    def _al_salir(self, evento=None):

        self.configure(
            fg_color=self._color_normal
        )


# ==========================================
# ESTILO DE TABLA
# ==========================================

def configurar_estilo_tabla():

    estilo = ttk.Style()

    try:

        estilo.theme_use("clam")

    except Exception:

        pass

    estilo.configure(
        "Treeview",
        background=COLORES["superficie"],
        fieldbackground=COLORES["superficie"],
        foreground=COLORES["texto"],
        rowheight=30,
        borderwidth=0,
        font=FUENTES["cuerpo"]
    )

    estilo.configure(
        "Treeview.Heading",
        background=COLORES["superficie_alt"],
        foreground=COLORES["texto_suave"],
        relief="flat",
        padding=(8, 8),
        font=FUENTES["pequena"]
    )

    estilo.map(
        "Treeview",
        background=[("selected", COLORES["primario_suave"])],
        foreground=[("selected", COLORES["texto"])]
    )

    estilo.map(
        "Treeview.Heading",
        background=[("active", COLORES["superficie_alt"])]
    )

    estilo.configure(
        "Vertical.TScrollbar",
        background=COLORES["borde"],
        troughcolor=COLORES["superficie_alt"],
        borderwidth=0,
        arrowsize=12
    )


# ==========================================
# TARJETA BASE
# ==========================================

def tarjeta(parent, **kwargs):

    return ctk.CTkFrame(
        parent,
        fg_color=COLORES["superficie"],
        corner_radius=14,
        border_width=1,
        border_color=COLORES["borde"],
        **kwargs
    )
