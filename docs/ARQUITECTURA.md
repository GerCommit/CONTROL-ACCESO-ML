# Arquitectura del sistema — PROYECTO_BANOS

**Sistema inteligente de control de acceso a servicios higiénicos mediante reconocimiento facial.**

Documento de arquitectura para presentación académica.

---

## 1. Enfoque arquitectónico

### 1.1 Lo que es (y lo que no es)

El sistema es una **aplicación de escritorio monolítica organizada en capas**. Todo corre en un único proceso de Python: la interfaz, el motor de visión y el acceso a datos. La base de datos es **SQLite embebido**, es decir, un archivo local (`sistema_banos.db`), no un servidor de base de datos en red.

Por tanto:

- **No** es un cliente-servidor físico: no hay API ni servidor remoto.
- **Sí** es un cliente-servidor **lógico** de 3 niveles, con despliegue monolítico.
- La separación es **lógica** (módulos y responsabilidades), no física.

> **Frase para la defensa:** "La arquitectura objetivo es cliente-servidor de 3 niveles; por alcance del proyecto se implementa como un monolito en capas, donde el cliente es la GUI, el servidor de aplicación es la lógica + motor de IA, y la capa de datos es el paquete `base_datos` sobre SQLite."

### 1.2 Mapeo a cliente-servidor

| Rol | Capa | Qué hace |
|---|---|---|
| **Cliente** | Capa 1 · Presentación | Captura la interacción del operador y muestra el video anotado. |
| **Servidor de aplicación** | Capa 2 · Lógica de negocio | Orquesta el caso de uso y aplica las reglas del negocio. |
| **Servicios técnicos** | Capa 3 · Motor de visión / IA | Detección, seguimiento, embeddings y reconocimiento. |
| **Servidor / capa de datos** | Capa 4 · Datos y persistencia | Traduce operaciones a SQL y almacena en SQLite + archivos. |

### 1.3 Las cuatro capas

1. **Presentación (Cliente)** — `main.py`, `screens/`
2. **Lógica de negocio (Servidor de aplicación)** — `logica/`
3. **Servicios técnicos / Motor de visión** — `reconocimiento/`, `camara/`, `generar_embedding.py`
4. **Datos y persistencia** — `base_datos/`, `config.py`, `sistema_banos.db`, `rostros/`

La persistencia **no** se dibuja como una quinta capa: es un recurso de la capa de datos.

---

## 2. Vista general

```mermaid
flowchart TB
    subgraph L1["CAPA 1 · PRESENTACIÓN — Cliente"]
        direction LR
        A1["main.py"]
        A2["main_screen"]
        A3["registro_screen"]
        A4["actividad_screen"]
        A5["historial_screen"]
    end

    subgraph L2["CAPA 2 · LÓGICA DE NEGOCIO — Servidor de aplicación"]
        direction LR
        B1["sistema"]
        B2["GestorReconocimiento"]
        B3["atencion"]
        B4["zona"]
        B5["historial"]
    end

    subgraph L3["CAPA 3 · SERVICIOS TÉCNICOS / MOTOR IA"]
        direction LR
        C1["reconocimiento"]
        C2["tracking"]
        C3["camara"]
        C4["generar_embedding"]
    end

    subgraph L4["CAPA 4 · DATOS Y PERSISTENCIA"]
        direction LR
        D1["conexion"]
        D2["clientes"]
        D3["atenciones"]
        D4[("sistema_banos.db")]
        D5[("rostros/")]
    end

    L1 -->|"usa"| L2
    L2 -->|"usa"| L3
    L2 -->|"usa"| L4
    L3 -->|"lee embeddings"| L4
```

```text
┌───────────────────────────────────────────────────────────────────┐
│ CAPA 1 · PRESENTACIÓN (Cliente)                     CustomTkinter │
│  main.py │ main_screen │ registro_screen │ actividad │ historial  │
└────────────────────────────────┬──────────────────────────────────┘
                                 │ usa
┌────────────────────────────────▼──────────────────────────────────┐
│ CAPA 2 · LÓGICA DE NEGOCIO (Servidor de aplicación)       Python  │
│  sistema │ GestorReconocimiento │ atencion │ zona │ historial     │
└───────────────┬──────────────────────────────────┬────────────────┘
                │ usa                              │ usa
┌───────────────▼──────────────────┐ ┌─────────────▼────────────────┐
│ CAPA 3 · SERVICIOS TÉCNICOS / IA │ │ CAPA 4 · DATOS Y PERSISTENCIA│
│ reconocimiento (SCRFD + ArcFace) │ │ conexion · clientes ·        │
│ tracking · camara · generar_emb. │ │ atenciones                   │
│                                  │ │ SQLite · rostros/            │
└──────────────────────────────────┘ └──────────────────────────────┘
```

---

## 3. Capa 1 · Presentación (Cliente)

> **Responsabilidad:** es la interfaz con el operador; captura sus acciones, muestra el video anotado y delega toda decisión a la capa de lógica.

| Módulo | Elementos clave | Responsabilidad | Entrada → Salida |
|---|---|---|---|
| `main.py` | `cargar_embeddings()`, `MainScreen()` | Arranque: precarga la caché de embeddings y lanza la GUI. | — → ventana activa |
| `screens/main_screen.py` | `MainScreen`, `actualizar_camara()`, `mostrar_*()`, `cerrar()` | Ventana principal, visor de video cada 30 ms, menú y navegación. | frame anotado → imagen en pantalla |
| `screens/registro_screen.py` | `RegistroScreen`, `seleccionar_fotos()`, `registrar_usuario()` | Alta: valida nombre + 10 fotos, las copia y dispara el registro. | nombre + 10 imágenes → usuario en BD |
| `screens/actividad_screen.py` | `ActividadScreen`, `actualizar_datos()` | Tarjetas de usuarios, desconocidos y monto del día (cada 5 s). | consultas → tarjetas |
| `screens/historial_screen.py` | `HistorialScreen`, `mostrar_*()` | Gráficos históricos con matplotlib. | DataFrame → gráfico |
| `screens/theme.py` | `COLORES`, `FUENTES`, `Encabezado`, `TarjetaNavegacion`, `TarjetaEstadistica`, `boton_primario()`, `boton_secundario()` | Paleta, tipografías y componentes visuales compartidos. | — → widgets consistentes |

- **Expone:** la ventana y sus pantallas.
- **Consume:** `Sistema`, servicios de datos.
- **Tecnología:** CustomTkinter, PIL, matplotlib.

**Qué decir:** "Esta capa no decide nada: solo pinta lo que la lógica le entrega y envía las acciones del operador."

**Estado:** la presentación delega en `logica/` (`Sistema`, `WorkerCamara`, `obtener_resumen_hoy`, `listar_clientes`, `registrar_usuario`); no importa `base_datos` ni `reconocimiento` directamente. Los estilos visuales están centralizados en `screens/theme.py`.

---

## 4. Capa 2 · Lógica de negocio (Servidor de aplicación)

> **Responsabilidad:** orquesta el caso de uso completo: convierte un frame de video en una atención registrada.

| Módulo | Elementos clave | Responsabilidad | Entrada → Salida |
|---|---|---|---|
| `logica/sistema.py` | `Sistema.procesar_frame()`, `cerrar()` | Pipeline: cámara → detección → tracking → reconocimiento → cobro → frame anotado. | frame → frame anotado + registro |
| `logica/worker_camara.py` | `WorkerCamara.iniciar()`, `detener()`, `obtener_estado()` | Ejecuta el pipeline en un hilo aparte y publica el último frame y el estado (`iniciando`/`activa`/`error`/`detenida`) para la GUI. | — → frame + estado |
| `logica/reconocimiento.py` | `GestorReconocimiento.procesar()` | Estabiliza 1 s, acumula 5 embeddings, promedia, normaliza y aplica umbral 0.40. | landmarks + frame → identidad |
| `logica/atencion.py` | `determinar_atencion(cliente)` | Regla: registrado S/0.00, casual S/2.50. | cliente → dict de atención |
| `logica/zona.py` | `obtener_zona(frame)`, `dentro_de_zona()` | Define el ROI (¼ inferior derecho) y evalúa pertenencia. | centro + frame → booleano |
| `logica/historial.py` | `obtener_recaudacion_por_dia()`, `obtener_usuarios_desconocidos_por_dia()` | Consultas agregadas para los gráficos. | SQL → DataFrame |

- **Expone:** `procesar_frame()` hacia la GUI.
- **Consume:** motor de visión y repositorios de datos.
- **Tecnología:** Python, NumPy, pandas.

**Qué decir:** "Aquí vive la regla del negocio: si la persona está en la zona, fue reconocida y aún no se le cobró, se registra la atención."

**Deuda:** `Sistema` mezcla orquestación con acceso directo a datos.

---

## 5. Capa 3 · Servicios técnicos / Motor de visión

> **Responsabilidad:** resuelve el problema de IA: detectar rostros, seguirlos y convertirlos en vectores comparables.

| Módulo | Elementos clave | Responsabilidad | Entrada → Salida |
|---|---|---|---|
| `reconocimiento/reconocimiento.py` | `FaceAnalysis("buffalo_m")`, SCRFD, ArcFace, `EMBEDDINGS_GUARDADOS`, `detectar_caras()`, `obtener_embedding_rostro()`, `reconocer_usuario()`, `cargar_embeddings()` | Detección, alineación, embedding 512-d, caché y distancia coseno. | frame / landmarks → rostros / identidad |
| `reconocimiento/tracking.py` | `Tracker`, `crear_persona()`, `buscar_persona()`, `actualizar_persona()`, `eliminar_personas_perdidas()` | Asigna ID por centroides (<100 px) y expira a los 2 s. | centro → ID de persona |
| `camara/camara.py` | `Camara.esta_abierta()`, `leer()`, `cerrar()` | Abre la webcam 1280×720 y entrega frames espejados; si falla la lectura devuelve `False`. | — → frame BGR |
| `generar_embedding.py` | `generar_embedding(usuario_rostro)` | Promedia los embeddings de las 10 fotos del registro. | usuario → vector 512-d |

- **Expone:** funciones de detección, embedding y reconocimiento.
- **Consume:** el modelo y la tabla `clientes` (solo lectura de embeddings).
- **Tecnología:** InsightFace, OpenCV, NumPy.

**Qué decir:** "Es una capa técnica reutilizable: si cambio InsightFace por otro modelo, la lógica y la interfaz no se tocan."

---

## 6. Capa 4 · Datos y persistencia

> **Responsabilidad:** único punto de acceso al almacenamiento; traduce operaciones del negocio a SQL y devuelve datos simples.

| Módulo | Elementos clave | Responsabilidad | Entrada → Salida |
|---|---|---|---|
| `config.py` | `RUTA_PROYECTO`, `RUTA_BD`, `RUTA_ROSTROS` | Calcula las rutas absolutas desde la ubicación del proyecto, para que la base y los rostros no dependan del directorio de ejecución. | — → rutas |
| `base_datos/conexion.py` | `conectar()` | Abre la conexión SQLite con `PRAGMA foreign_keys = ON` y `busy_timeout = 5000`. | — → conexión |
| `base_datos/clientes.py` | `crear_tabla_clientes()`, `registrar_cliente()`, `obtener_clientes()`, `obtener_cliente_por_rostro()`, `obtener_identificadores_rostro()`, `actualizar_embedding()`, `eliminar_cliente()` | CRUD de clientes; embedding como `BLOB`; índice único sobre `usuario_rostro`. | datos → filas |
| `base_datos/atenciones.py` | `crear_tabla_atenciones()`, `registrar_atencion()`, `obtener_recaudacion_hoy()`, `obtener_usuarios_hoy()`, `obtener_desconocidos_hoy()` | Inserta atenciones, calcula KPIs y mantiene índices por fecha y cliente. | atención → filas / agregados |
| `base_datos/__init__.py` | reexporta + `crear_tabla_*()` | Fachada del paquete y creación automática de tablas. | — → esquema listo |
| `sistema_banos.db` | tablas `clientes`, `atenciones` | Persistencia relacional. | — |
| `rostros/` | `usuarioN/foto1..10` | Fotos originales del alta. | — |

- **Expone:** funciones CRUD y de consulta.
- **Consume:** el archivo SQLite.
- **Tecnología:** SQLite, sqlite3.

**Qué decir:** "Toda la persistencia está encapsulada; la base es un archivo local y las consultas viven en un solo paquete."

**Deuda:** las tablas se crean como efecto secundario del `import`, lo que acopla el arranque al esquema.

---

## 7. Flujo principal

```mermaid
sequenceDiagram
    actor U as Usuario
    participant UI as main_screen
    participant SIS as Sistema
    participant REC as reconocimiento
    participant TRK as Tracker
    participant G as GestorReconocimiento
    participant BD as base_datos

    U->>UI: se coloca frente a la cámara
    loop cada 30 ms
        UI->>SIS: procesar_frame()
        SIS->>REC: detectar_caras(frame)
        REC-->>SIS: rostros + landmarks
        SIS->>TRK: buscar / crear persona
        SIS->>G: procesar(datos, frame, landmarks)
        G->>REC: obtener_embedding_rostro()
        G->>REC: reconocer_usuario(embedding, 0.40)
        REC-->>G: identidad / "Desconocido"
        alt en zona y atención no registrada
            SIS->>BD: obtener_cliente_por_rostro()
            SIS->>BD: registrar_atencion()
        end
        SIS-->>UI: frame anotado
    end
```

---

## 8. Modelo de datos

```mermaid
erDiagram
    CLIENTES ||--o{ ATENCIONES : "tiene"
    CLIENTES {
        INTEGER id PK
        TEXT nombre
        TEXT usuario_rostro
        BLOB embedding
        TEXT fecha_registro
    }
    ATENCIONES {
        INTEGER id PK
        INTEGER id_cliente FK
        TEXT fecha_hora
        REAL monto
    }
```

`id_cliente = NULL` indica un usuario casual (no registrado).

---

## 9. Reglas de dependencia: esperado vs. real

| Llamada | ¿Deseable? | En el código |
|---|---|---|
| Capa 1 → Capa 2 | Sí | `main_screen` → `Sistema` ✔ |
| Capa 2 → Capa 3 | Sí | `Sistema` → visión / tracker / cámara ✔ |
| Capa 2 → Capa 4 | Sí | `Sistema` → `registrar_atencion`; `historial` → `conectar` ✔ |
| Capa 3 → Capa 4 | Sí | `reconocimiento` lee embeddings ✔ |
| Capa 1 → Capa 4 | No | Resuelto: `actividad_screen` → `logica.actividad`; `main_screen` → `logica.usuarios` ✔ |
| Capa 1 → Capa 3 | No | Resuelto: `registro_screen` → `logica.registro` ✔ |

**Frase de defensa:** "La presentación solo habla con la capa de lógica. Los dos accesos directos que existían (datos e IA) se movieron a `logica.actividad`, `logica.usuarios` y `logica.registro`, por lo que la regla 1→2 se cumple."

---

## 10. Guion de presentación

| # | Diapositiva | Contenido |
|---|---|---|
| 1 | Arquitectura general | Las 4 capas, solo nombres de módulos y flechas. |
| 2 | Capa 1 · Presentación | Ficha + tabla de módulos. |
| 3 | Capa 2 · Lógica | Ficha + tabla de módulos. |
| 4 | Capa 3 · Motor IA | Ficha + tabla de módulos. |
| 5 | Capa 4 · Datos | Ficha + tabla + mini modelo ER. |
| 6 | Flujo principal | Diagrama de secuencia de `procesar_frame()`. |
| 7 | Cierre | "Monolito en capas, un proceso, SQLite embebido. Separación lógica, no física." |

**Consejos de dibujo:**

1. En la vista general, solo nombres de módulos; clases y funciones van en la ficha.
2. Un color por capa y una leyenda: flecha continua = dependencia; discontinua = acceso directo (deuda).
3. No dibujes SQLite como servidor remoto: es un archivo local.
4. Separa la vista general (una figura) de las fichas de detalle (una por capa).

---

## 11. Notas de alcance y deuda técnica

1. **SQLite embebido:** no hay servidor de base de datos; el archivo vive junto al proyecto.
2. **Caché de embeddings:** al arrancar, `cargar_embeddings()` actualiza el mismo diccionario `EMBEDDINGS_GUARDADOS` (clear/update); el reconocimiento compara en memoria y no consulta SQLite por frame. `agregar_embedding_cache()` añade un vector en caliente, por lo que un usuario registrado se reconoce sin reiniciar.
3. **`modelos/yolo11n.pt`:** está en el repositorio, pero el código no lo usa (trabaja con InsightFace `buffalo_m`). No debe aparecer en el diagrama.
4. **Precio centralizado:** `logica/atencion.py` define `PRECIO_CASUAL = 2.50` y `determinar_atencion()` devuelve el monto; `base_datos/atenciones.py` recibe `registrar_atencion(id_cliente, monto)` y ya no decide el precio.
5. **Funcionalidad pendiente:** el botón "Regresión Lineal" de `historial_screen.py` solo imprime `"Pendiente"`.
6. **Creación de tablas por import:** `base_datos/__init__.py` ejecuta `crear_tabla_clientes()` y `crear_tabla_atenciones()` como efecto secundario del import.

---

## 12. Archivos de arquitectura

| Archivo | Descripción |
|---|---|
| `docs/ARQUITECTURA.md` | Este documento. |
| `docs/arquitectura.drawio` | Diagrama editable para draw.io / diagrams.net. |
| `docs/arquitectura-capas.png` | Exportar desde draw.io (Archivo → Exportar como → PNG). |

> Los bloques Mermaid se renderizan en GitHub y en VS Code (extensión Markdown Preview Mermaid). Para exportarlos sueltos, pégalos en <https://mermaid.live>.
