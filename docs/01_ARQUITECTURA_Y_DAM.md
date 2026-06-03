# 01. Arquitectura de Software y Enfoque DAM

El ecosistema **BegiLan** se construye sobre el paradigma de Desarrollo de Aplicaciones Multiplataforma (DAM). Dado que el objetivo es controlar el sistema operativo subyacente y, a la vez, proveer un HUD de usuario fluido y moderno, se requiere una arquitectura híbrida que no comprometa ni el rendimiento algorítmico ni la interfaz de usuario.

## 1. Patrón Arquitectónico Backend-Frontend Desacoplado

La naturaleza del procesamiento visual continuo exige que el motor de inferencia opere sin bloqueos (non-blocking) impuestos por el DOM del navegador. Por ende, la aplicación sigue una arquitectura de Micro-Demonios locales.

### 1.1 El Demonio Python (Backend)
*   **Lenguaje:** Python 3.10+
*   **Responsabilidad:** Adquisición de la webcam (`OpenCV`), inferencia de redes neuronales (`MediaPipe`, `TensorFlow/ONNX`), cálculo de tensores matemáticos, y el control directo de las llamadas al sistema (movimiento de ratón, clicks a través de `pyautogui`).
*   **Beneficio:** Evita las severas penalizaciones de rendimiento de ejecutar WebAssembly en el navegador web para tareas densas en GPU. Se ejecuta silenciosamente en segundo plano (System Tray).

### 1.2 La Capa de Presentación (Frontend)
*   **Lenguaje:** React.js / TypeScript compilado bajo **Tauri** (o alternativamente Electron).
*   **Responsabilidad:** Renderizar la consola de calibración, el dashboard de ajustes de sensibilidad del Filtro de Kalman, y dibujar teclados virtuales superpuestos en la pantalla (GazeBoard).
*   **Beneficio:** Tauri permite generar binarios extremadamente ligeros y de rápida carga aprovechando el motor WebView nativo del sistema operativo anfitrión.

## 2. Comunicación Interprocesos (IPC) Asíncrona

Para que el Dashboard (Frontend) pueda mostrar métricas de telemetría biomédica en tiempo real (por ejemplo, el osciloscopio del *Eye Aspect Ratio*) sin estrangular el procesador, se emplean túneles de comunicación de baja latencia.

### Protocolos Sugeridos
1.  **WebSockets (localhost):** El Demonio Python levanta un servidor asíncrono WebSocket (`websockets` library) y la aplicación React se subscribe como cliente. La latencia típica oscila en $\sim 2-5$ ms localmente.
2.  **ZeroMQ / Sockets de Dominio UNIX:** Para casos donde se requiera máxima compresión de tensores y mínima sobrecarga de red en dispositivos extremadamente limitados.

El esquema de mensajes utilizará serialización JSON para configuraciones y buffers binarios para métricas continuas.
