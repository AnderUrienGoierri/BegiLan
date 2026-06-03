# 09. Plan de Implementación Inicial (Cronograma DAM)

Este documento es el roadmap estricto de programación para el Ingeniero de Software Biomédico (Tú), dividiendo el desarrollo del ecosistema completo en hitos lógicos (Sprints).

---

## Sprint 1: Arquitectura Base del Backend Python (Adquisición)
**Meta:** Demostrar la extracción confiable de tensores 3D en la memoria volátil a un mínimo de 30 FPS.
*   Inicializar entorno virtual Python (e.g., `uv` o `venv`).
*   Script con Bucle de Cámara: `cv2.VideoCapture(0)`.
*   Instanciar y configurar el objeto `MediaPipe Face Mesh` (con `refine_landmarks=True`).
*   Extraer en bruto las coordenadas $x, y$ de ambos iris y renderizarlas visualmente en la ventana debug de OpenCV para confirmar calibración de luz ambiental.

## Sprint 2: Filtrado Estocástico y Algoritmo EAR (Lógica Central)
**Meta:** Programar el "Cerebro Físico" del seguimiento y la gesticulación sin mover el ratón del SO aún.
*   Implementar cálculo matemático iterativo del diámetro del iris (Pinhole distance) y cálculo vectorial del EAR (Párpados).
*   Configurar el bucle del Filtro de Kalman sobre las coordenadas del Iris para observar estabilización inercial de la trayectoria trazada.
*   Loguear en consola local la detección confiable y separada de guiños izquierdos y guiños derechos mediante el colapso del vector EAR.

## Sprint 3: Secuestro del OS e IPC Sockets
**Meta:** Lograr que la computadora sea conducida primariamente con los ojos (Prueba de Concepto - PoC).
*   Enrutamiento de eventos `EAR < 0.15` a llamadas estáticas de `pyautogui.click()`.
*   Integrar un algoritmo simplificado de regresión polinomial (Calibración rígida preliminar de 4 esquinas).
*   Creación de un Web Socket Server en Python asíncrono para emitir telemetría al aire.

## Sprint 4: Interfaz de Usuario y HUD Multiplataforma (DAM Frontend)
**Meta:** Proveer la consola clínica al usuario y herramientas de configuración visuales.
*   Inicializar repositorio Tauri (`npm create tauri-app@latest`).
*   Codificar el componente de Calibración interactiva en React (Pantalla completa, el usuario sigue la bola roja de la esquina).
*   Crear la vista de osciloscopio React conectada vía WebSocket local a Python para visualizar la gráfica paramétrica EAR en tiempo real y permitir al usuario ajustar visualmente su umbral de disparo.
*   Construir el empaquetado inicial (El ejecutable `BegiLan.exe` u homólogo POSIX).

## Sprint 5: Meta-Aprendizaje (MAML) e Integración Biosense (Post-MVP)
**Meta:** Escalado Clínico.
*   Reemplazar la regresión polinomial dura por la carga local de modelos PyTorch/TensorFlow (BlazeGaze).
*   Desarrollar el script de retropropagación rápida (Backpropagation over 9-points) localmente.
*   Unificar los sockets LAN de BegiLan con el chip SoC de Biosense-WiFi-Radar.
