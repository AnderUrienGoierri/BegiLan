# Plan de Ejecución: Sprint 2 (Filtro Estocástico y EAR)

¡Excelente observación sobre la colorimetría del HUD! Tienes toda la razón, en ingeniería clínica el código de colores debe ser unívoco (sin superposiciones visuales) para evitar fatiga cognitiva en las pruebas de calibración. 

El Sprint 1 ha finalizado. Procedemos a diseñar el **Sprint 2**, donde pasaremos del simple "seguimiento" a la "inteligencia biomédica": programaremos el Filtro de Kalman para estabilizar el temblor natural del ojo y mediremos la apertura del párpado (EAR) para detectar clics intencionales.

## Propuesta de Cambios (Sprint 2)

### 1. Refactorización Colorimétrica (HUD Profesional)
-   **Iris Izquierdo:** Trazado en Cian (`#00FFFF`), con su respectiva telemetría HUD en el mismo color.
-   **Iris Derecho:** Trazado en Magenta (`#FF00FF`), también sincronizado cromáticamente en el HUD.
-   Eliminaremos el estilo por defecto de MediaPipe que dibujaba un ojo verde y otro rojo, reemplazándolo por una topología translúcida más sutil en escala de grises para que los marcadores del iris resalten puramente.

### 2. Implementación de Heurísticas Discretas (EAR)
-   **Matemáticas:** En `vision.py`, codificaré el método `calculate_ear()` empleando distancias Euclidianas entre los 6 hitos topológicos verticales y horizontales de cada párpado.
-   **Detección de Guiños:** En `main.py`, estableceremos un umbral empírico (ej. `EAR < 0.20`) para detectar parpadeos asimétricos y loguear en la consola: `[EVENTO] Clic Izquierdo` o `[EVENTO] Clic Derecho`.

### 3. Filtro de Kalman (Estabilización 2D)
-   **[NEW] `src/backend/core/filters.py`**: Crearé una nueva clase `KalmanFilter2D` basada en las ecuaciones matemáticas que definimos en nuestra documentación técnica (usando `numpy`).
-   La clase predecirá el movimiento inercial y filtrará los microsacádicos (ruido biológico) para que la señal del iris fluya con "gravedad" artificial, devolviendo un cursor pre-procesado mucho más estable.

## User Review Required

> [!IMPORTANT]
> Por favor revisa este plan para el Sprint 2.
> ¿Estás de acuerdo con el esquema de colores Cian/Magenta para el debug visual? 
> En cuanto apruebes, me pongo a escribir los algoritmos de filtrado matricial y la lógica euclidiana del párpado.
