# Plan de Ejecución: Sprint 3 (Gestos Avanzados e Interfaz Humano-Máquina)

El objetivo de este Sprint es dotar a BegiLan de un repertorio gestual completo para sustituir al ratón y teclado tradicional, aplicando técnicas de visión por computador biomédicas y ratios topológicas.

## Propuesta Técnica de Gestos

### 1. Dirección de la Mirada (Gaze Tracking: Arriba, Abajo, Izq, Der)
El seguimiento de la pupila actual (Kalman) nos da la posición geométrica. Ahora calcularemos el vector de mirada relativo.
*   **Matemáticas:** Mediremos la distancia de la pupila hacia el canto interno (punto 133) frente al canto externo (punto 33). Esto nos dará un ratio horizontal (0.0 a 1.0). Haremos lo mismo en el eje vertical (puntos 159 a 145).
*   **HMI:** Esto sustituirá el movimiento continuo del puntero del ratón en la pantalla.

### 2. Parpadeo Simultáneo (Doble Clic)
*   **Matemáticas:** Integración lógica condicional `(EAR_L < umbral) AND (EAR_R < umbral)`. 
*   **HMI:** Equivaldrá a una acción global, como un "doble clic" o "cerrar ventana".

### 3. Apertura de la Boca (MAR - Mouth Aspect Ratio)
*   **Matemáticas:** Distancia euclidiana vertical del labio interno (puntos 13 a 14) dividida por la distancia horizontal (puntos 78 a 308).
*   **HMI:** Un gesto de activación temporal (ej: Modo de arrastre "Drag & Drop", o abrir el teclado en pantalla).

### 4. Mofletes Inflados (Cheek Puff Ratio)
*   **Matemáticas:** Calcularemos la expansión de la superficie malar (mejillas). Compararemos la distancia euclidiana entre el centro de las mejillas (puntos 116 y 345) frente a la anchura craneal fija (trago izquierdo 234 a derecho 454).
*   **HMI:** Podría mapearse como "Scroll Abajo / Arriba".

### 5. Sacar la Lengua (Algoritmo Híbrido Colorimétrico)
*   **Reto:** MediaPipe FaceMesh *no* contiene puntos clave en la lengua, solo en los labios.
*   **Solución Biomédica:** Cuando la boca esté abierta (MAR alto), extraeremos la Región de Interés (ROI) de la imagen real dentro de los labios. Pasaremos esa región al espacio de color **HSV** y analizaremos si el área es predominante en tonos rojos/rosados (Lengua) frente a tonos oscuros (Boca abierta vacía). 
*   **HMI:** Gesto especial de emergencia o de control maestro.

## User Review Required

> [!IMPORTANT]
> Este Sprint requiere matemáticas bastante densas y extracción de píxeles (para la lengua). 
> 
> ¿Te parece correcta la forma de abordar "Sacar la Lengua" mediante color (HSV) cuando la boca esté abierta, dado que la red neuronal no la mapea directamente?
> 
> Confírmame si el enfoque de los 5 gestos cumple tus expectativas clínicas y tecnológicas para comenzar el desarrollo.
