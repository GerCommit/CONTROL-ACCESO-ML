import os
import shutil

from base_datos import (
    registrar_cliente,
    obtener_identificadores_rostro
)

from config import RUTA_ROSTROS


# ==========================================
# CARPETA DE ROSTROS
# ==========================================

CARPETA_ROSTROS = str(RUTA_ROSTROS)


# ==========================================
# SIGUIENTE IDENTIFICADOR DE ROSTRO
# ==========================================

def _siguiente_usuario_rostro(existentes):

    numero = 1

    while True:

        usuario_rostro = f"usuario{numero}"

        ruta = os.path.join(
            CARPETA_ROSTROS,
            usuario_rostro
        )

        if (
            usuario_rostro not in existentes
            and not os.path.exists(ruta)
        ):

            return usuario_rostro

        numero += 1


# ==========================================
# REGISTRAR UN USUARIO
# ==========================================

def registrar_usuario(nombre, fotos):

    if not os.path.exists(CARPETA_ROSTROS):

        os.makedirs(CARPETA_ROSTROS)

    usuario_rostro = _siguiente_usuario_rostro(
        obtener_identificadores_rostro()
    )

    carpeta_usuario = os.path.join(
        CARPETA_ROSTROS,
        usuario_rostro
    )

    os.makedirs(carpeta_usuario)

    try:

        for i, foto in enumerate(
            fotos,
            start=1
        ):

            extension = os.path.splitext(
                foto
            )[1]

            destino = os.path.join(
                carpeta_usuario,
                f"foto{i}{extension}"
            )

            shutil.copy2(
                foto,
                destino
            )

        # Importación tardía para no cargar InsightFace
        # al importar este módulo.
        from generar_embedding import generar_embedding
        from reconocimiento.reconocimiento import agregar_embedding_cache

        embedding = generar_embedding(
            usuario_rostro
        )

        registrar_cliente(
            nombre,
            usuario_rostro,
            embedding.tobytes()
        )

        agregar_embedding_cache(
            usuario_rostro,
            embedding
        )

        return usuario_rostro

    except Exception:

        # Si algo falla, no dejamos carpetas huérfanas.
        shutil.rmtree(
            carpeta_usuario,
            ignore_errors=True
        )

        raise
