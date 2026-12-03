# Diagramas de flujo — PROYECTO_BANOS

Complemento de `docs/ARQUITECTURA.md`.

## 0. Qué flujo usar

El proyecto tiene **tres flujos** y no conviene mezclarlos en una sola figura:

| Flujo | Qué responde | Cuándo usarlo |
|---|---|---|
| **1. Principal (operación en tiempo real)** | ¿Cómo pasa un frame de video a una atención cobrada? | Diapositiva central y defensa del caso de uso. **Recomendado.** |
| **2. Registro de usuario** | ¿De dónde salen los embeddings que usa el reconocimiento? | Cuando te pregunten por la IA o por el alta de usuarios. |
| **3. Consulta y reportes** | ¿Cómo se obtienen los KPIs y los gráficos? | Para justificar la pantalla de actividad e historial. |

**Recomendación:** usa el **flujo 1 en versión ejecutiva** para la diapositiva y el **flujo 1 detallado** como anexo. Si el documento es extenso, agrega los flujos 2 y 3 al final.

---

## 1. Flujo principal (operación en tiempo real)

### 1.1 Versión ejecutiva (para diapositiva)

```mermaid
flowchart TD
    A([Frame de la cámara]) --> B[Detección de rostros<br/>SCRFD]
    B --> C[Tracking: asignar ID<br/>por centroides]
    C --> D[Acumular 5 embeddings<br/>ArcFace 512-d]
    D --> E[Reconocer contra la BD<br/>distancia coseno]
    E --> F{¿Está en la zona<br/>y sin cobro registrado?}
    F -- No --> G[Anotar identidad<br/>y mostrar frame]
    F -- Sí --> H[Registrar atención<br/>S/ 0.00 o S/ 2.50]
    H --> G
    G --> A
```

### 1.2 Versión detallada (para el documento)

```mermaid
flowchart TD
    A([Ciclo de la GUI<br/>cada 30 ms]) --> B[Camara.leer]
    B --> C{¿Frame válido?}
    C -- No --> Z([return None])
    C -- Sí --> D[obtener_zona +<br/>detectar_caras]
    D --> E{¿Rostros detectados?}
    E -- No --> Y[Eliminar personas perdidas<br/>+ dibujar ROI]
    E -- Sí --> F[Tomar siguiente rostro]
    F --> G[Calcular centro y<br/>dentro_de_zona]
    G --> H[Tracker.buscar_persona]
    H --> I{¿ID existente?}
    I -- No --> J[Crear persona<br/>con nuevo ID]
    I -- Sí --> K[Actualizar posición]
    J --> K
    K --> L{¿Ya reconocido?}
    L -- Sí --> R
    L -- No --> M{¿≥ 1 s de tracking?}
    M -- No --> R
    M -- Sí --> N{¿≥ 0.25 s desde<br/>el último embedding?}
    N -- No --> R
    N -- Sí --> O[Generar embedding<br/>obtener_embedding_rostro]
    O --> P{¿Embedding válido?}
    P -- No --> R
    P -- Sí --> Q[Acumular embedding]
    Q --> Q2{¿5 embeddings?}
    Q2 -- No --> R
    Q2 -- Sí --> Q3[Promediar y normalizar<br/>vector 512-d]
    Q3 --> Q4[Comparar con la BD<br/>reconocer_usuario]
    Q4 --> Q5{¿Distancia ≤ 0.40?}
    Q5 -- Sí --> Q6[Identidad = usuario]
    Q5 -- No --> Q7[Identidad = Desconocido]
    Q6 --> Q8[Marcar reconocido]
    Q7 --> Q8
    Q8 --> R{¿En zona Y reconocido<br/>Y atención no registrada?}
    R -- No --> S[Anotar rostro en el frame]
    R -- Sí --> T[Buscar cliente por rostro]
    T --> U[Determinar tipo y monto]
    U --> V[Registrar atención en SQLite]
    V --> W[Marcar atención_registrada]
    W --> S
    S --> X{¿Quedan rostros?}
    X -- Sí --> F
    X -- No --> Y
    Y --> Z2([return frame anotado])
```

### 1.3 Puntos clave para explicar

- El ciclo corre en un **hilo aparte** (`WorkerCamara`): `MainScreen.actualizar_camara()` solo consulta cada 30 ms el último frame con `after(30, ...)` y lo pinta, sin bloquear la interfaz.
- Si la cámara no entrega imagen (desconectada u ocupada), el worker pasa a estado `error` y la GUI muestra "Cámara no disponible" en lugar de un frame congelado.
- El **tracking** evita reprocesar a la misma persona: asigna un ID por cercanía de centroides (<100 px) y lo elimina a los 2 s sin verse.
- El reconocimiento **no ocurre en el primer frame**: espera 1 s de estabilización y acumula 5 embeddings separados por 0.25 s. Luego promedia y normaliza.
- El **umbral es 0.40** sobre distancia coseno (`1 - producto punto`). Si no hay coincidencia, la identidad es `"Desconocido"`.
- La atención se cobra **una sola vez por ID** gracias a `atencion_registrada`.
- Usuarios registrados pagan **S/ 0.00**; los casuales, **S/ 2.50** (monto decidido en `logica/atencion.py`).
- El frame se devuelve anotado y la GUI lo pinta; la lógica no dibuja la ventana.

---

## 2. Flujo de registro de usuario

```mermaid
flowchart TD
    A([Menú: Registrar usuario]) --> B[Ingresar nombre]
    B --> C[Seleccionar 10 fotos]
    C --> D{¿Nombre y exactamente<br/>10 fotos?}
    D -- No --> E[Mostrar aviso]
    E --> C
    D -- Sí --> F[Elegir usuarioN libre<br/>según BD y carpeta]
    F --> G[Crear carpeta<br/>rostros/usuarioN]
    G --> H[Copiar las 10 fotos]
    H --> I[Generar embeddings<br/>de las fotos]
    I --> J{¿Al menos uno válido?}
    J -- No --> K([Error: se elimina la carpeta])
    J -- Sí --> L[Promediar y normalizar<br/>vector 512-d]
    L --> M[INSERT en clientes<br/>con embedding]
    M --> N[Actualizar caché<br/>EMBEDDINGS_GUARDADOS]
    N --> O([Usuario registrado])
```

**Nota:** primero se generan los embeddings y solo si hay al menos uno válido se inserta el cliente. Si algo falla, se borra la carpeta recién creada para no dejar registros huérfanos.

---

## 3. Flujo de consulta y reportes

```mermaid
flowchart LR
    A([Menú]) --> B{Opción}
    B -- Actividad --> C[obtener_usuarios_hoy<br/>obtener_desconocidos_hoy<br/>obtener_recaudacion_hoy]
    C --> D[Actualizar tarjetas<br/>cada 5 s]
    D --> C
    B -- Usuarios --> E[obtener_clientes]
    E --> F[Tabla Treeview]
    B -- Historial --> G[obtener_recaudacion_por_dia<br/>obtener_usuarios_desconocidos_por_dia]
    G --> H[DataFrame → gráfico<br/>matplotlib]
```

**Nota:** el botón "Regresión Lineal" todavía no implementa el flujo (`print("Pendiente")`).

---

## 4. Cómo dibujarlo para la entrega

1. **Una sola idea por figura.** No mezcles el flujo principal con el de registro.
2. **Usa decisiones (rombos) solo donde el código realmente decide.** Los puntos de decisión reales son: frame válido, ID existente, ya reconocido, tiempos, embedding válido, 5 embeddings, umbral, en zona y sin cobro.
3. **Marca el ciclo** con una flecha de retorno al inicio; el `while` vive en el hilo del `WorkerCamara`, mientras la GUI solo consulta con `after(30 ms)`.
4. **Colores:** un color para el camino feliz, otro para los descartes (`return` tempranos) y otro para el cobro.
5. **Exportación:** pega el bloque Mermaid en <https://mermaid.live> y descarga PNG/SVG; o dibújalo en draw.io con la misma secuencia.

---

## 5. Fidelidad con el código

| Paso del diagrama | Dónde está en el código |
|---|---|
| Ciclo de captura y reconocimiento | `logica/worker_camara.py` → `WorkerCamara._bucle()` |
| Pintado cada 30 ms | `screens/main_screen.py` → `actualizar_camara()` |
| Captura | `camara/camara.py` → `leer()` |
| ROI y pertenencia | `logica/zona.py` → `obtener_zona()`, `dentro_de_zona()` |
| Detección | `reconocimiento/reconocimiento.py` → `detectar_caras()` |
| Tracking | `reconocimiento/tracking.py` → `Tracker` |
| Estabilización y 5 embeddings | `logica/reconocimiento.py` → `GestorReconocimiento.procesar()` |
| Embedding 512-d | `reconocimiento/reconocimiento.py` → `obtener_embedding_rostro()` |
| Comparación y umbral | `reconocimiento/reconocimiento.py` → `reconocer_usuario()` |
| Cobro | `logica/atencion.py` + `base_datos/atenciones.py` |
| Orquestación | `logica/sistema.py` → `procesar_frame()` |
