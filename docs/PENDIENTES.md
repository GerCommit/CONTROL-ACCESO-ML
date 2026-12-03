# Pendientes y estado del proyecto

> Documento de traspaso para retomar el trabajo otro día.
> Última actualización: 2026-11-13.
> No hay commits realizados: los cambios están en el árbol de trabajo.

---

## 1. Cómo retomar

La sesión de OpenCode se guarda automáticamente en el servicio en segundo plano:

- Abrir la lista de sesiones: `/sessions` o **Ctrl+X** y luego **L**.
- Abrir sesiones y proyectos recientes: **Ctrl+O**.
- Renombrar la sesión para encontrarla: **Ctrl+R**.
- Exportar la conversación a un archivo: **Ctrl+X** y luego **X** (abre el transcript en el editor; guardarlo como `.md`).

Este archivo es la fuente de verdad si la sesión se compacta o se pierde el contexto.

---

## 2. Estado actual

- **Bloque A terminado:** rutas absolutas, integridad de la base, `.gitignore`.
- **Bloque B terminado:** cámara y reconocimiento en hilo aparte, estado de cámara y pantalla de error.
- **Sin commit** (a pedido del usuario).
- Ventana: **1280x900**; video: **1280x630**; panel inferior: **250 px**.
- Base: 1 cliente, 82 atenciones, **8 atenciones huérfanas** (`id_cliente` inexistente).
- Respaldo de la base: `C:\Users\GERARDO\AppData\Local\Temp\opencode\sistema_banos_backup.db`
- `rostros/` no existe todavía en disco, aunque la base referencia `usuario1`.

### Archivos principales tocados

| Archivo | Estado |
|---|---|
| `config.py` | nuevo: `RUTA_PROYECTO`, `RUTA_BD`, `RUTA_ROSTROS` |
| `base_datos/conexion.py` | ruta absoluta + `foreign_keys`, `busy_timeout` |
| `base_datos/clientes.py` | índice único de `usuario_rostro`, `obtener_identificadores_rostro()` |
| `base_datos/atenciones.py` | índices por fecha y cliente |
| `logica/registro.py` | `usuarioN` libre según base y carpeta |
| `logica/worker_camara.py` | nuevo: hilo de captura y reconocimiento |
| `camara/camara.py` | lectura segura, `esta_abierta()`, cierre protegido |
| `screens/main_screen.py` | consulta al worker, chip de estado, pantalla de error |
| `screens/theme.py` | nuevo: tema y componentes |
| `screens/*_screen.py` | rediseño de pantallas |
| `docs/ARQUITECTURA.md`, `docs/FLUJOS.md` | actualizados |
| `README.md` | árbol de archivos actualizado |
| `.gitignore` | `rostros/`, `*.db-wal`, `*.db-shm` |

---

## 3. Siguiente: Bloque C (recomendado)

Ordenado por impacto. Todos son verificables con cámara simulada.

### C1. Evitar cobros duplicados al perder el tracking
- **Problema:** `atencion_registrada` vive en la persona del tracker y el tracker la elimina a los 2 s sin verla. Si la detección falla o la persona gira, vuelve con un ID nuevo y se le cobra otra vez.
- **Propuesta:** cooldown por `usuario_rostro` (por ejemplo 10 minutos) y registrar el último cobro en memoria o en base.
- **Criterio de aceptación:** dos entradas de la misma persona en menos del cooldown generan una sola atención.

### C2. Reintentar reconocimiento cuando sale "Desconocido"
- **Problema:** `GestorReconocimiento` marca `reconocido = True` también cuando no hubo coincidencia; nunca vuelve a intentar.
- **Propuesta:** separar `procesado` de `reconocido`, reintentar cada N segundos mientras la persona siga en escena y finalizar como desconocido solo tras varios intentos.
- **Criterio de aceptación:** un usuario registrado mal enfocado al inicio termina reconocido sin salir y volver a entrar.

### C3. Un error de base no debe tumbar la cámara
- **Problema:** cualquier excepción de `Sistema.procesar_frame()` detiene el `WorkerCamara` (incluida una escritura SQLite fallida).
- **Propuesta:** aislar captura, visión y persistencia; reintentar la escritura; mostrar un aviso sin detener el video.
- **Criterio de aceptación:** simular `database is locked` y comprobar que el video sigue activo.

### C4. Resolver las 8 atenciones huérfanas
- **Problema:** hay filas de `atenciones` con `id_cliente` que ya no existe; además `foreign_keys=ON` impedirá borrar clientes con historial.
- **Decisión pendiente:** convertir `id_cliente` a `NULL`, conservar el nombre histórico o bloquear el borrado.
- **Propuesta técnica:** definir `ON DELETE SET NULL` (requiere migración de tabla en SQLite) y limpiar una sola vez los datos existentes.
- **Criterio de aceptación:** `PRAGMA foreign_key_check` sin filas y los reportes siguen cuadrando.

---

## 4. Bloque D (UX)

1. **Registro en hilo aparte** con progreso real por foto, cancelación y validación previa (una cara por foto, indicar cuáles fallaron).
2. **Gráficos embebidos** en un `CTkToplevel` con `FigureCanvasTkAgg`; hoy `plt.show()` bloquea la app hasta cerrar la ventana.
3. **Botón "Reintentar"** en la pantalla de error de cámara (hoy hay que reiniciar la aplicación).
4. **Chip del menú según el estado real** de la cámara ("Sistema activo" es estático).
5. **`CTkImage`** en vez de `ImageTk.PhotoImage` para el video (aviso de CustomTkinter y nitidez en HighDPI).
6. **Eliminar / renombrar usuarios** desde la UI (existe `eliminar_cliente()` en la base, sin pantalla).
7. **Regresión lineal**: implementar la proyección con `numpy.polyfit` o retirar la tarjeta "Pendiente".
8. **Corregir la zona:** el código usa el cuarto derecho de toda la altura; la documentación dice "¼ inferior derecho".

---

## 5. Bloque E (robustez y limpieza)

1. **WAL** (`journal_mode=WAL`, `synchronous=NORMAL`) para lectura y escritura simultáneas.
2. **Logging a archivo** con rotación, en vez de `print`.
3. **Respaldo automático** de la base al iniciar, con retención de N días.
4. **Config centralizada:** índice de cámara, resolución, 30 ms, umbral 0.40, 5 embeddings, 2 s del tracker y precio.
5. **Caché de clientes** en memoria para no consultar la base dos veces por rostro y por frame.
6. **Vectorizar** `reconocer_usuario()` con una matriz de embeddings.
7. **Abrir la cámara en el worker**, no en el constructor de `Sistema`, para mostrar la ventana antes.
8. **Reconectar cámara** sin reiniciar la aplicación.
9. **Tests en el repositorio** (`tests/` con pytest): regla de cobro, `usuarioN`, índice único, estados del worker, fechas.
10. **Reducir `requirements.txt`**: hoy incluye TensorFlow, Flask, Ultralytics, DeepFace, Torch, MediaPipe, etc. que no se importan.
11. **Sacar `modelos/yolo11n.pt` (5.6 MB)** del repositorio: está versionado y no se usa.
12. **Borrar `interfaz/`**: solo contiene `__pycache__` viejo.
13. **Actualizar los `.drawio`** con `screens/theme.py` y `WorkerCamara`.
14. **Privacidad:** documentar consentimiento, retención y borrado de fotos biométricas; valorar cifrado.

---

## 6. Comandos útiles (PowerShell)

```powershell
# Ejecutar la aplicación
.\.venv\Scripts\python.exe main.py

# Verificar que todo compila
.\.venv\Scripts\python.exe -m compileall -q config.py generar_embedding.py base_datos logica reconocimiento screens camara

# Estado de la base
.\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('sistema_banos.db'); print(c.execute('SELECT COUNT(*) FROM clientes').fetchone(), c.execute('SELECT COUNT(*) FROM atenciones').fetchone()); c.close()"

# Respaldo manual de la base
Copy-Item sistema_banos.db "C:\Users\GERARDO\AppData\Local\Temp\opencode\sistema_banos_backup.db" -Force

# Ver cambios pendientes
git status --short
git diff --stat
```

Los tests usados durante el desarrollo están en `C:\Users\GERARDO\AppData\Local\Temp\opencode\`
(`test_worker_camara.py`, `test_ui_camara.py`, `test_screens.py`, `test_responsividad.py`,
`test_camara_real.py`, `verificar_bloque_a.py`). Conviene moverlos a `tests/` si se van a conservar.

---

## 7. Decisiones tomadas

- No hacer commit hasta que el usuario lo pida.
- Rutas absolutas calculadas desde `config.py`; no depender del directorio de ejecución.
- Mantener el esquema `usuarioN` (sin UUID), pero eligiendo el número según base y carpeta.
- No cambiar el tamaño de ventana ni el del video.
- La cámara debe mostrar un estado de error claro en vez de un frame congelado.
- Los cambios de esquema son aditivos (índices); no se borraron datos.
