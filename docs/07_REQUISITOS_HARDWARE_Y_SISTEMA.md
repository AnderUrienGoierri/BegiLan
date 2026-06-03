# 07. Requisitos de Hardware y Sistema

La meta principal de **BegiLan** es operar sin *hardware infrarrojo* especializado (Eye-trackers Tobii comerciales). Esta sección estipula los requisitos de ingeniería para que la aplicación funcione eficientemente en Hardware Cotidiano (COTS).

## 1. Óptica y Captura RGB (Webcams)

Para que el modelo "Depth-from-Iris" funcione matemáticamente con estabilidad sub-milimétrica:
*   **Resolución Mínima:** 720p (1280x720). A resoluciones más bajas, el diámetro del iris (que idealmente debe tener unos $\sim 10-15$ píxeles de diámetro en el encuadre) se pixela, causando ruido en el Filtro de Kalman.
*   **Frecuencia de Refresco (FPS):** Mínimo 30 FPS. Óptimo 60 FPS. (Un parpadeo rápido humano dura entre 100-150 ms; a 30 FPS solo capturaremos de 3 a 4 *frames* del evento. Si la latencia de captura sube, podríamos omitir clics).
*   **Iluminación:** Se requiere luz ambiental estándar ($> 150 \text{ lux}$). Los sensores RGB en baja luz bajan artificialmente el framerate para aumentar la exposición, lo cual es perjudicial para la lógica predictiva del cursor.
*   **Lentes Autófoco:** Preferentemente desactivadas. El "Focus Hunting" (caza de enfoque) de cámaras web baratas causa fluctuaciones de zoom (Scaling) que rompen la ecuación de la Regresión Polinomial en tiempo real.

## 2. Requisitos de Cómputo (Edge Computing)

El motor Python de BegiLan está optimizado para Edge AI, pero extrae tensores densos:

*   **CPU:** Procesador Quad-Core (e.g., Intel Core i3 de 8ª Generación o equivalente ARM Cortex). Las rutinas vectorizadas de OpenCV utilizan paralelismo SIMD intensivamente.
*   **NPU / Acelerador (Opcional):** Los modelos MediaPipe o TFLite pueden derivar cálculos matriciales a las NPUs modernas (como Apple Neural Engine o NPUs de Snapdragon), reduciendo el consumo eléctrico de $\sim 15\text{W}$ a menos de $3\text{W}$, crucial para portátiles y tablets para pacientes en silla de ruedas donde la vida de batería es esencial.
*   **Memoria RAM:** Consumo nominal $\sim 150\text{MB}$ para el backend Python y $\sim 80\text{MB}$ para el frontend compilado en Tauri. (Mínimo del sistema recomendado: 4GB RAM).

## 3. Compatibilidad Multiplataforma (OS)

*   **Windows 10/11:** Soportado al $100\%$ vía `pyautogui` para la inyección nativa del ratón utilizando APIs de kernel de Win32.
*   **macOS / Linux:** Requiere permisos explícitos de Accesibilidad (Accessibility Settings) a nivel del sistema operativo. Sin la aprobación de estos permisos en la configuración de seguridad, el OS bloqueará la inyección programática del cursor del ratón y clics sintéticos simulados por el Filtro de Kalman.
