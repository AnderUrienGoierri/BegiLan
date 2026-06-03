# 12. Desarrollo y Resolución del Sprint 4: Integración OS y Estabilización

## 1. Resumen de la Fase
En esta fase (Sprint 4) se ha logrado la integración completa del modelo biométrico de detección facial y ocular (MediaPipe) con el sistema operativo anfitrión (Windows) utilizando `PyAutoGUI`. El objetivo principal ha sido convertir las coordenadas fisiológicas detectadas en comandos de Interfaz Humano-Máquina (HMI) confiables.

## 2. Retos Encontrados y Soluciones Matemáticas

### 2.1. Inestabilidad del Puntero (Jitter Biológico)
El ojo humano presenta microsacadas constantes y la estimación de la cámara web tiene ruido de cuantización. 
*   **Problema:** Al mapear directamente la posición de la pupila al cursor del sistema operativo, el cursor "temblaba" incontrolablemente.
*   **Solución:** Se ajustó la covarianza del Filtro de Kalman Bidimensional (2D). Se aumentó la variable `measurement_noise` (confianza menor en las lecturas crudas frame a frame) y se disminuyó `process_noise` (mayor confianza en el modelo inercial). Esto actúa como un sistema de amortiguación de masa-resorte, proporcionando un movimiento del cursor fluido y orgánico.

### 2.2. Errores de Dominio y Valores Not-a-Number (NaN)
*   **Problema:** Cuando el usuario parpadea o sale del campo de visión, las longitudes y distancias euclidianas pueden resultar en cero, provocando divisiones por cero en el cálculo de normalización de la mirada. Esto inyectaba valores `NaN` en el Filtro de Kalman, lo que causaba el fallo silencioso del seguimiento.
*   **Solución:** Se incorporó una validación estricta de estado: `if np.isnan(nx)` o `np.isnan(ny)`. El Filtro de Kalman también fue protegido para descartar vectores de medida corruptos o nulos sin perder su matriz de covarianza interna.

### 2.3. Mapeo del Rango Ocular
*   **Problema:** El centroide del iris no recorre el espacio de `0.0` a `1.0` dentro del bounding box del ojo, sino que se mantiene en un sub-rango (típicamente `0.3` a `0.7`). La calibración anterior forzaba un espacio estricto, dejando la telemetría "estancada" en el centro.
*   **Solución:** Se implementó una transformación lineal geométrica basada en límites blandos: `nx = (nx - 0.30) / 0.40`. Esta interpolación asegura que el espacio fisiológico del ojo se mapee de forma completa al espacio del monitor.

## 3. Manejo de Ventanas en OpenCV
Para garantizar la inmersión del dashboard, se combinó `cv2.WINDOW_NORMAL`, la propiedad `cv2.WND_PROP_FULLSCREEN` y una función de reescalado asíncrona `cv2.resizeWindow()`. Esto corrige el fallo donde la matriz de visualización colapsaba a dimensiones reducidas al inicializar el pipeline HD de la cámara.

## 4. Estado Actual del Sistema
Todo el backend de procesamiento, inferencia algorítmica y control háptico del OS está completo, encapsulado en la carpeta `src/backend`.

## 5. Próximos Pasos (Sprint 5)
El próximo desarrollo se centrará en el **Frontend**. Dado que OpenCV no es adecuado para interfaces gráficas interactivas complejas (Dashboard de configuraciones, perfiles de pacientes, calibración UI), se procederá a:
1. Desacoplar el visualizador OpenCV.
2. Exponer un flujo de datos (WebSocket o API local).
3. Construir una Interfaz de Usuario Moderna (Ej: React/Electron o PySide6) para uso clínico real.
