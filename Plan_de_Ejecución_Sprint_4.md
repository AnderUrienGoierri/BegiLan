# Plan de Ejecución: Sprint 4 (Integración del Ratón HMI y Precisión Biomédica)

Me parece una progresión excelente. Como ingeniero biomédico, te confirmo que el salto del "reconocimiento" a la "interacción directa con el sistema operativo" es el hito más complejo y emocionante en el desarrollo de software de accesibilidad (HMI - Human Machine Interface).

Para resolver los problemas de precisión y acoplar el control del ratón del sistema operativo, este es mi plan de ataque técnico:

## 1. Integración del Control del Ratón (PyAutoGUI)
*   **Librería OS:** Añadiremos `pyautogui` al proyecto, que nos permite enviar comandos físicos al nivel del kernel de Windows para mover el cursor del ratón real.
*   **Mapeo de Mirada a Pantalla:** Sustituiremos el sistema de "Arriba/Abajo" por un sistema cartesiano absoluto. Calcularemos la posición normalizada (0.0 a 1.0) del iris *dentro* del marco del ojo, y la multiplicaremos por la resolución real de tu monitor (ej: 1920x1080). 
*   **Filtro Inercial del Cursor:** Conectaremos el Filtro de Kalman directamente a las coordenadas del ratón de Windows, para que el puntero fluya por la pantalla suavemente sin vibrar, mitigando la baja resolución inherente a las webcams.

## 2. Refactorización de Precisión para la Mirada (Gaze Tracking)
*   **Problema actual:** El ratio simple fallaba porque los párpados no son líneas rectas perfectas y la perspectiva de la cámara deforma los ejes.
*   **Solución:** Extraeremos la caja delimitadora (Bounding Box) anatómica de todo el globo ocular (usando los 4 puntos cardinales del ojo). Relacionaremos la coordenada estabilizada por Kalman con esa caja exacta. Así, independientemente de cómo inclines la cabeza, el ratio será mucho más robusto.

## 3. Prevención de Falsos Positivos en la Lengua (Tongue Tracking)
*   **Problema actual:** Al abrir la boca para hacer el gesto Drag&Drop, el algoritmo de color confunde los tonos rosados oscuros de las encías o garganta con la lengua.
*   **Solución Biomédica:** 
    1. **Restricción Espectral Estricta:** Reduciré el margen HSV exclusivamente a tonos saturados de la mucosa lingual, ignorando la oscuridad (Value bajo).
    2. **Validación Topológica:** Para que se considere "Lengua Afuera", el centroide de la masa rosada detectada tendrá que sobrepasar geométricamente la línea del labio inferior (Punto anatómico 14 de MediaPipe). Si el rosa está "dentro" de la boca, será descartado.

## 4. Mapeo Funcional (Roadmap de Interacción)
Una vez implementado, así se comportará tu ordenador:
*   **Mover Ojos:** Moverá el ratón de Windows por la pantalla.
*   **Guiño Izquierdo:** Clic Izquierdo (`pyautogui.click()`).
*   **Guiño Derecho:** Clic Derecho (`pyautogui.click(button='right')`).
*   **Boca Abierta (Drag):** Mantendrá pulsado el botón izquierdo (`pyautogui.mouseDown()`). Al cerrar, lo soltará (`pyautogui.mouseUp()`).

## User Review Required

> [!IMPORTANT]
> Este es el paso definitivo para convertir tu webcam en un ratón asistivo real. 
> 1. Para esto, instalaré la librería `pyautogui` en tu entorno virtual. ¿Te parece bien?
> 2. Una advertencia de seguridad HMI: Al ceder el control del ratón a tus ojos, a veces puede ser difícil cerrarlo si pierdes el control. Programaré una función de seguridad (`pyautogui.FAILSAFE = True`) que detiene el programa si mueves el ratón físico a una esquina de la pantalla.
>
> ¿Apruebas este enfoque para comenzar la integración al sistema operativo?
