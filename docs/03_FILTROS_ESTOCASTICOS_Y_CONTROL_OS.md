# 03. Filtros Estocásticos y Control del Sistema Operativo

Transformar un vector de visión en bruto en un cursor suave y útil es estrictamente un desafío de procesamiento de señales. El ruido inherente de la red neuronal y los microsacádicos (temblores musculares minúsculos) del ojo humano hacen que el cursor en bruto sea errático.

## 1. El Filtro de Kalman Bidimensional

Para estabilizar el movimiento sin inducir retrasos (lag) perceptibles —como sucedería con un simple promedio móvil— se integra un Estimador de Estado Lineal (Filtro de Kalman).

*   **Variables de Estado:** $X = [x, y, dx, dy]^T$. Modela posición y velocidad.
*   **Dinámica Predictiva:** Predice la posición en el fotograma $N+1$ basado en la inercia del movimiento previo.

![Tabla Filtro de Kalman](../assets/images/tabla1.png)

La eficacia de BegiLan recae en la calibración empírica de las matrices de covarianza (Q y R). Una Ganancia de Kalman ($K$) dinámica decidirá en tiempo real si el sistema confía más en el movimiento físico reportado por la cámara, o en su propia predicción inercial estocástica, creando una sensación de "fricción" y "peso" programable para el cursor.

## 2. Heurísticas Discretas y Lógicas de Clic

El seguimiento maneja el deslizamiento, pero las acciones discretas (clics de ratón) requieren triggers de gesticulación intencional: El **Eye Aspect Ratio (EAR)**.

El EAR mide analíticamente la apertura vertical del párpado normalizada a la anchura del ojo usando las distancias euclidianas entre 6 hitos faciales críticos:

![Ecuación EAR](../assets/images/2.png)

### Arquitectura de Lógica de Eventos

1.  **Parpadeo Voluntario Asimétrico:**
    *   Si EAR de Ojo Izquierdo cae al umbral $< 0.15$ durante $t \in [100\text{ms}, 400\text{ms}]$, se dispara `Event: Left Click`.
    *   Si EAR de Ojo Derecho cruza el umbral similarmente, se dispara `Event: Right Click`.
2.  **Guiño Sostenido (Drag & Drop):**
    *   Si el EAR se mantiene $< 0.15$ por más de $500\text{ms}$, el sistema dispara y mantiene pulsado `Event: Mouse Down`, liberando con el evento opuesto al abrir el ojo.
3.  **Dwell Time (Zona Neutra):**
    *   Para personas con severas limitaciones orbiculares, el clímax HCI es el *Dwell Time*. Si el Filtro de Kalman reporta que el cursor no ha salido de un radio concéntrico de $R$ píxeles durante $\sim 800\text{ms}$, se auto-ejecuta un Clic Izquierdo.

## 3. Operatividad del Sistema (Inyección PyAutoGUI)

Los tensores estabilizados deben salir de la caja de arena de Python. Para ello, BegiLan emplea inyección OS nativa usando librerías estándar C-bindings en Windows y POSIX en Linux, habitualmente encapsuladas por `pyautogui` o la interfaz `pynput.mouse.Controller`. Esto engaña al HAL (Hardware Abstraction Layer) haciéndole creer que hay un ratón USB físico conectado, logrando que el sistema funcione uniformemente sobre cualquier ventana (Browsers, IDEs, Videojuegos).
