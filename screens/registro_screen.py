import customtkinter as ctk

from tkinter import filedialog, messagebox

from logica.registro import registrar_usuario as registrar_usuario_sistema
from screens import theme


class RegistroScreen(ctk.CTkFrame):

    def __init__(self, parent, volver):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        self.fotos = []

        # =========================
        # ENCABEZADO
        # =========================

        encabezado = theme.Encabezado(
            self,
            "Registrar usuario",
            "Da de alta un rostro nuevo en el sistema."
        )

        encabezado.pack(
            fill="x",
            pady=(0, 6)
        )

        theme.etiqueta_estado(
            encabezado.derecha,
            "Nuevo registro",
            theme.COLORES["azul"],
            theme.COLORES["azul_suave"]
        ).pack()

        # =========================
        # FORMULARIO
        # =========================

        contenedor = theme.tarjeta(
            self
        )

        contenedor.pack(
            fill="x"
        )

        formulario = ctk.CTkFrame(
            contenedor,
            fg_color="transparent"
        )

        formulario.pack(
            fill="x",
            padx=14,
            pady=8
        )

        formulario.grid_columnconfigure(0, weight=1)
        formulario.grid_columnconfigure(1, weight=1)

        # Nombre
        ctk.CTkLabel(
            formulario,
            text="Nombre del usuario",
            font=theme.FUENTES["pequena"],
            text_color=theme.COLORES["texto_suave"],
            anchor="w"
        ).grid(
            row=0,
            column=0,
            sticky="w"
        )

        self.nombre_entry = ctk.CTkEntry(
            formulario,
            height=36,
            corner_radius=9,
            placeholder_text="Ej. Juan Pérez",
            font=theme.FUENTES["cuerpo"],
            fg_color=theme.COLORES["superficie_alt"],
            border_color=theme.COLORES["borde"],
            text_color=theme.COLORES["texto"]
        )

        self.nombre_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, 10),
            pady=(2, 0)
        )

        # Fotografías
        ctk.CTkLabel(
            formulario,
            text="Fotografías (10)",
            font=theme.FUENTES["pequena"],
            text_color=theme.COLORES["texto_suave"],
            anchor="w"
        ).grid(
            row=0,
            column=1,
            sticky="w"
        )

        fila_fotos = ctk.CTkFrame(
            formulario,
            fg_color="transparent"
        )

        fila_fotos.grid(
            row=1,
            column=1,
            sticky="ew",
            pady=(2, 0)
        )

        self.boton_fotos = theme.boton_secundario(
            fila_fotos,
            "Seleccionar fotos",
            self.seleccionar_fotos
        )

        self.boton_fotos.pack(
            side="left"
        )

        self.contador = ctk.CTkLabel(
            fila_fotos,
            text="0 / 10",
            font=theme.FUENTES["subtitulo"],
            text_color=theme.COLORES["texto"],
            anchor="w"
        )

        self.contador.pack(
            side="left",
            padx=(10, 0)
        )

        # Progreso
        self.progreso = ctk.CTkProgressBar(
            formulario,
            height=8,
            corner_radius=4,
            progress_color=theme.COLORES["primario"],
            fg_color=theme.COLORES["borde"]
        )

        self.progreso.set(0)

        self.progreso.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(8, 2)
        )

        self.ayuda = ctk.CTkLabel(
            formulario,
            text="Selecciona exactamente 10 fotos del rostro.",
            font=theme.FUENTES["pequena"],
            text_color=theme.COLORES["texto_suave"],
            anchor="w"
        )

        self.ayuda.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="w"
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
            pady=(6, 0)
        )

        self.boton_registrar = theme.boton_primario(
            pie,
            "Registrar usuario",
            self.registrar_usuario
        )

        self.boton_registrar.pack(
            side="left"
        )

        self.boton_volver = theme.boton_secundario(
            pie,
            "Volver al menú",
            volver
        )

        self.boton_volver.pack(
            side="left",
            padx=(8, 0)
        )

        self.estado = ctk.CTkLabel(
            pie,
            text="",
            font=theme.FUENTES["pequena"],
            text_color=theme.COLORES["primario"],
            anchor="w"
        )

        self.estado.pack(
            side="left",
            padx=(12, 0)
        )

    # =========================
    # SELECCIONAR FOTOS
    # =========================

    def seleccionar_fotos(self):

        fotos = filedialog.askopenfilenames(
            title="Seleccionar fotografías",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png")
            ]
        )

        self.fotos = list(fotos)

        self.actualizar_estado_fotos()

    # =========================
    # ESTADO DE LAS FOTOS
    # =========================

    def actualizar_estado_fotos(self):

        cantidad = len(self.fotos)

        self.contador.configure(
            text=f"{cantidad} / 10"
        )

        self.progreso.set(
            min(cantidad / 10, 1)
        )

        if cantidad == 10:

            self.ayuda.configure(
                text="✓ 10 fotos listas para registrar.",
                text_color=theme.COLORES["verde"]
            )

        elif cantidad == 0:

            self.ayuda.configure(
                text="Selecciona exactamente 10 fotos del rostro.",
                text_color=theme.COLORES["texto_suave"]
            )

        else:

            faltan = 10 - cantidad

            self.ayuda.configure(
                text=f"Faltan {faltan} fotos para completar el registro.",
                text_color=theme.COLORES["ambar"]
            )

    # =========================
    # REGISTRAR USUARIO
    # =========================

    def registrar_usuario(self):

        nombre = self.nombre_entry.get().strip()

        if not nombre:

            messagebox.showwarning(
                "Aviso",
                "Ingrese el nombre del usuario."
            )

            self.nombre_entry.focus_set()

            return

        if len(self.fotos) != 10:

            messagebox.showwarning(
                "Aviso",
                "Debe seleccionar exactamente 10 fotos."
            )

            return

        # =========================
        # REGISTRAR EN EL SISTEMA
        # =========================

        self.boton_registrar.configure(
            state="disabled",
            text="Registrando..."
        )

        self.estado.configure(
            text="Generando reconocimiento facial..."
        )

        self.update_idletasks()

        try:

            usuario_rostro = registrar_usuario_sistema(
                nombre,
                self.fotos
            )

        except ValueError as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

            return

        except Exception as error:

            messagebox.showerror(
                "Error",
                "No se pudo registrar el usuario: "
                + str(error)
            )

            return

        finally:

            self.boton_registrar.configure(
                state="normal",
                text="Registrar usuario"
            )

            self.estado.configure(
                text=""
            )

        # =========================
        # MENSAJE
        # =========================

        messagebox.showinfo(
            "Registro exitoso",
            "Usuario registrado correctamente.\n\n"
            f"Nombre: {nombre}\n"
            f"Carpeta: {usuario_rostro}\n"
            "Fotos: 10"
        )

        # =========================
        # LIMPIAR
        # =========================

        self.nombre_entry.delete(
            0,
            "end"
        )

        self.fotos = []

        self.actualizar_estado_fotos()
