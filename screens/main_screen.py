import customtkinter as ctk
import cv2
import tkinter.ttk as ttk

from PIL import Image, ImageTk

from screens.historial_screen import HistorialScreen
from screens.registro_screen import RegistroScreen
from screens.actividad_screen import ActividadScreen
from screens import theme

from logica.sistema import Sistema
from logica.usuarios import listar_clientes
from logica.worker_camara import WorkerCamara


class MainScreen(ctk.CTk):

    def __init__(self):
        theme.aplicar_tema()

        super().__init__(
            fg_color=theme.COLORES["fondo"]
        )

        # =========================
        # VENTANA
        # =========================

        self.title("Sistema de Baños")
        self.geometry("1280x900")
        self.resizable(False, False)

        self.protocol(
            "WM_DELETE_WINDOW",
            self.cerrar
        )

        # =========================
        # SISTEMA CENTRAL
        # =========================

        self.sistema = Sistema()

        self.worker_camara = WorkerCamara(
            self.sistema
        )

        self.after_id = None

        self.ultimo_frame_pintado = 0

        self.estado_camara_actual = None

        self._cerrando = False

        # =========================
        # CONFIGURACIÓN
        # =========================

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)

        self.grid_columnconfigure(
            0,
            weight=1
        )

        # =========================
        # CÁMARA
        # =========================

        self.camara_frame = ctk.CTkFrame(
            self,
            width=1280,
            height=630,
            fg_color="#000000",
            corner_radius=0
        )

        self.camara_frame.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.camara_frame.pack_propagate(False)
        self.camara_frame.grid_propagate(False)

        self.label_camara = ctk.CTkLabel(
            self.camara_frame,
            text="Iniciando cámara...",
            font=("Segoe UI", 22, "bold"),
            text_color="#94A3B8"
        )

        self.label_camara.pack(
            fill="both",
            expand=True
        )

        self.crear_overlays_camara()

        # =========================
        # PANEL INFERIOR
        # =========================

        self.panel = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.panel.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=14,
            pady=(8, 12)
        )

        self.contenido_panel = ctk.CTkFrame(
            self.panel,
            fg_color="transparent"
        )

        self.contenido_panel.pack(
            fill="both",
            expand=True
        )

        # =========================
        # MENÚ
        # =========================

        self.mostrar_menu()

        # =========================
        # INICIAR CÁMARA
        # =========================

        self.worker_camara.iniciar()

        self.actualizar_camara()

    # =========================
    # OVERLAYS DE LA CÁMARA
    # =========================

    def crear_overlays_camara(self):

        marca = ctk.CTkFrame(
            self.camara_frame,
            fg_color="#0F172A",
            corner_radius=12
        )

        marca.place(
            x=22,
            y=22
        )

        ctk.CTkLabel(
            marca,
            text="SISTEMA DE BAÑOS",
            font=("Segoe UI", 15, "bold"),
            text_color="#FFFFFF",
            anchor="w"
        ).pack(
            padx=16,
            pady=(8, 0),
            anchor="w"
        )

        ctk.CTkLabel(
            marca,
            text="Reconocimiento facial · Control de acceso",
            font=("Segoe UI", 11),
            text_color="#CBD5E1",
            anchor="w"
        ).pack(
            padx=16,
            pady=(0, 8),
            anchor="w"
        )

        estado = ctk.CTkFrame(
            self.camara_frame,
            fg_color="#0F172A",
            corner_radius=20
        )

        estado.place(
            relx=1.0,
            x=-22,
            y=22,
            anchor="ne"
        )

        self.etiqueta_estado_camara = ctk.CTkLabel(
            estado,
            text="●  INICIANDO",
            font=("Segoe UI", 11, "bold"),
            text_color="#FCD34D"
        )

        self.etiqueta_estado_camara.pack(
            padx=16,
            pady=6
        )

        self.crear_pantalla_error_camara()

    # =========================
    # PANTALLA DE ERROR DE CÁMARA
    # =========================

    def crear_pantalla_error_camara(self):

        self.pantalla_error_camara = ctk.CTkFrame(
            self.camara_frame,
            fg_color="#0B1120",
            corner_radius=0
        )

        contenido = ctk.CTkFrame(
            self.pantalla_error_camara,
            fg_color="transparent"
        )

        contenido.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        ctk.CTkLabel(
            contenido,
            text="⚠",
            font=("Segoe UI", 44, "bold"),
            text_color="#F87171"
        ).pack()

        ctk.CTkLabel(
            contenido,
            text="Cámara no disponible",
            font=("Segoe UI", 22, "bold"),
            text_color="#F8FAFC"
        ).pack(
            pady=(6, 0)
        )

        self.mensaje_error_camara = ctk.CTkLabel(
            contenido,
            text="",
            font=("Segoe UI", 13),
            text_color="#94A3B8",
            wraplength=520,
            justify="center"
        )

        self.mensaje_error_camara.pack(
            pady=(6, 0)
        )

        ctk.CTkLabel(
            contenido,
            text=(
                "Conecta la cámara y vuelve a abrir la "
                "aplicación para reanudar el servicio."
            ),
            font=("Segoe UI", 11),
            text_color="#64748B"
        ).pack(
            pady=(10, 0)
        )

    # =========================
    # ACTUALIZAR CÁMARA
    # =========================

    def actualizar_camara(self):

        (
            frame,
            contador,
            estado,
            mensaje
        ) = self.worker_camara.obtener_estado()

        self.actualizar_estado_camara(
            estado,
            mensaje
        )

        if (
            frame is not None
            and contador != self.ultimo_frame_pintado
        ):

            self.ultimo_frame_pintado = contador

            self.pintar_frame(frame)

        self.after_id = self.after(
            30,
            self.actualizar_camara
        )

    def pintar_frame(self, frame):

        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        imagen = Image.fromarray(
            frame
        )

        imagen = imagen.resize(
            (1280, 630)
        )

        imagen = ImageTk.PhotoImage(
            imagen
        )

        self.label_camara.configure(
            image=imagen,
            text=""
        )

        self.label_camara.image = imagen

    def actualizar_estado_camara(self, estado, mensaje):

        if estado == self.estado_camara_actual:

            return

        self.estado_camara_actual = estado

        estilos = {
            WorkerCamara.ESTADO_INICIANDO: (
                "●  INICIANDO",
                "#FCD34D"
            ),
            WorkerCamara.ESTADO_ACTIVA: (
                "●  EN VIVO",
                "#34D399"
            ),
            WorkerCamara.ESTADO_ERROR: (
                "●  SIN CÁMARA",
                "#F87171"
            ),
            WorkerCamara.ESTADO_DETENIDA: (
                "●  DETENIDA",
                "#94A3B8"
            )
        }

        texto, color = estilos.get(
            estado,
            ("●  INICIANDO", "#FCD34D")
        )

        self.etiqueta_estado_camara.configure(
            text=texto,
            text_color=color
        )

        if estado == WorkerCamara.ESTADO_ERROR:

            self.mensaje_error_camara.configure(
                text=mensaje
            )

            self.pantalla_error_camara.place(
                relx=0,
                rely=0,
                relwidth=1,
                relheight=1
            )

        else:

            self.pantalla_error_camara.place_forget()

    # =========================
    # LIMPIAR CONTENIDO
    # =========================

    def limpiar_panel(self):

        for widget in self.contenido_panel.winfo_children():

            widget.destroy()

    # =========================
    # MENÚ
    # =========================

    def mostrar_menu(self):

        self.limpiar_panel()

        encabezado = theme.Encabezado(
            self.contenido_panel,
            "Panel de control",
            "Selecciona una opción para gestionar el servicio."
        )

        encabezado.pack(
            fill="x",
            pady=(0, 10)
        )

        theme.etiqueta_estado(
            encabezado.derecha,
            "● Sistema activo",
            theme.COLORES["verde"],
            theme.COLORES["verde_suave"]
        ).pack()

        fila = ctk.CTkFrame(
            self.contenido_panel,
            fg_color="transparent"
        )

        fila.pack(
            fill="x"
        )

        opciones = [
            (
                "A",
                "Actividad",
                "Usuarios, desconocidos y monto",
                self.mostrar_actividad,
                theme.COLORES["primario"],
                theme.COLORES["primario_suave"]
            ),
            (
                "+",
                "Registrar usuario",
                "Da de alta un rostro nuevo",
                self.mostrar_registro,
                theme.COLORES["azul"],
                theme.COLORES["azul_suave"]
            ),
            (
                "U",
                "Lista usuarios",
                "Consulta los usuarios registrados",
                self.mostrar_usuarios,
                theme.COLORES["violeta"],
                theme.COLORES["violeta_suave"]
            ),
            (
                "H",
                "Historial",
                "Reportes y gráficos del servicio",
                self.mostrar_historial,
                theme.COLORES["ambar"],
                theme.COLORES["ambar_suave"]
            )
        ]

        for columna in range(len(opciones)):

            fila.grid_columnconfigure(
                columna,
                weight=1,
                uniform="menu"
            )

        for columna, opcion in enumerate(opciones):

            icono, titulo, subtitulo, comando, color, fondo = opcion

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
                padx=5
            )

        ctk.CTkLabel(
            self.contenido_panel,
            text=(
                "La cámara procesa el video en vivo. "
                "La zona azul marca el área de atención."
            ),
            font=theme.FUENTES["pequena"],
            text_color=theme.COLORES["texto_suave"],
            anchor="w"
        ).pack(
            anchor="w",
            pady=(10, 0)
        )

    # =========================
    # ACTIVIDAD
    # =========================

    def mostrar_actividad(self):

        self.limpiar_panel()

        pantalla = ActividadScreen(
            self.contenido_panel,
            volver=self.mostrar_menu
        )

        pantalla.pack(
            fill="both",
            expand=True
        )

    # =========================
    # REGISTRO
    # =========================

    def mostrar_registro(self):

        self.limpiar_panel()

        pantalla = RegistroScreen(
            self.contenido_panel,
            volver=self.mostrar_menu
        )

        pantalla.pack(
            fill="both",
            expand=True
        )

    # =========================
    # LISTA DE USUARIOS
    # =========================

    def mostrar_usuarios(self):

        self.limpiar_panel()

        clientes = listar_clientes()

        encabezado = theme.Encabezado(
            self.contenido_panel,
            "Usuarios registrados",
            "Consulta los rostros dados de alta en el sistema."
        )

        encabezado.pack(
            fill="x",
            pady=(0, 8)
        )

        theme.etiqueta_estado(
            encabezado.derecha,
            f"Total: {len(clientes)}",
            theme.COLORES["violeta"],
            theme.COLORES["violeta_suave"]
        ).pack()

        contenedor = theme.tarjeta(
            self.contenido_panel
        )

        contenedor.pack(
            fill="both",
            expand=True
        )

        theme.configurar_estilo_tabla()

        tabla_frame = ctk.CTkFrame(
            contenedor,
            fg_color="transparent"
        )

        tabla_frame.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8
        )

        tabla = ttk.Treeview(
            tabla_frame,
            columns=(
                "id",
                "nombre",
                "fecha"
            ),
            show="headings",
            height=2
        )

        scrollbar = ctk.CTkScrollbar(
            tabla_frame,
            command=tabla.yview,
            width=14,
            height=10,
            fg_color=theme.COLORES["superficie_alt"],
            button_color=theme.COLORES["borde"],
            button_hover_color=theme.COLORES["texto_claro"]
        )

        tabla.configure(
            yscrollcommand=scrollbar.set
        )

        tabla.heading(
            "id",
            text="ID"
        )

        tabla.heading(
            "nombre",
            text="Nombre"
        )

        tabla.heading(
            "fecha",
            text="Fecha de registro"
        )

        tabla.column(
            "id",
            width=80,
            anchor="center"
        )

        tabla.column(
            "nombre",
            width=320,
            anchor="center"
        )

        tabla.column(
            "fecha",
            width=220,
            anchor="center"
        )

        tabla.tag_configure(
            "par",
            background=theme.COLORES["superficie_alt"]
        )

        tabla.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        for indice, cliente in enumerate(clientes):

            tabla.insert(
                "",
                "end",
                values=(
                    cliente[0],
                    cliente[1],
                    cliente[4]
                ),
                tags=("par",) if indice % 2 == 0 else ()
            )

        pie = ctk.CTkFrame(
            self.contenido_panel,
            fg_color="transparent"
        )

        pie.pack(
            fill="x",
            pady=(8, 0)
        )

        theme.boton_secundario(
            pie,
            "Volver al menú",
            self.mostrar_menu
        ).pack(
            side="left"
        )

    # =========================
    # HISTORIAL
    # =========================

    def mostrar_historial(self):

        self.limpiar_panel()

        pantalla = HistorialScreen(
            self.contenido_panel,
            volver=self.mostrar_menu
        )

        pantalla.pack(
            fill="both",
            expand=True
        )

    # =========================
    # CERRAR APLICACIÓN
    # =========================

    def cerrar(self):

        if self._cerrando:

            return

        self._cerrando = True

        if self.after_id is not None:

            self.after_cancel(
                self.after_id
            )

            self.after_id = None

        # Primero se detiene el hilo y luego se libera la cámara,
        # para no cerrarla mientras el hilo todavía la está leyendo.
        terminado = self.worker_camara.detener()

        if terminado:

            self.sistema.cerrar()

        self.destroy()


if __name__ == "__main__":

    app = MainScreen()

    app.mainloop()
