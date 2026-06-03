# Plan de Ejecución: Sprint 1 (Arquitectura Base del Backend)

Siguiendo el roadmap definido en `09_PLAN_IMPLEMENTACION_INICIAL.md`, procederé a codificar el **Sprint 1**, enfocado en la cimentación del motor de inferencia en Python.

## Objetivo del Sprint
Establecer un entorno de desarrollo profesional e implementar un *script* robusto capaz de conectarse a la webcam, adquirir fotogramas en tiempo real ($> 30\text{ FPS}$) y extraer las coordenadas tridimensionales del iris utilizando la malla facial topológica (Face Mesh) de Google MediaPipe.

## Propuesta de Cambios y Arquitectura

### 1. Entorno Virtual y Dependencias
Dado que estamos en Windows, utilizaré las herramientas nativas o `uv` (si está disponible) para asegurar un entorno aislado. Se creará un archivo `requirements.txt` en el backend.
Dependencias críticas:
*   `opencv-python`: Adquisición de hardware de video (Webcam) y dibujado (debug).
*   `mediapipe`: Inferencia neuronal C++ encapsulada para extraer el Face Mesh (478 hitos topológicos).
*   `numpy`: Manejo de las matrices tensoriales y cálculos algebraicos veloces en memoria RAM.

### 2. Estructura de Directorios (Backend)
Voy a popular la carpeta `src/backend/` de la siguiente manera:
*   **[NEW] `src/backend/requirements.txt`**: Control de versiones de librerías.
*   **[NEW] `src/backend/core/`**: Directorio para los módulos del núcleo matemático.
*   **[NEW] `src/backend/core/vision.py`**: Clase orientada a objetos (`FaceMeshDetector`) que encapsula la lógica de inicialización de MediaPipe, minimizando el consumo de CPU.
*   **[NEW] `src/backend/main.py`**: El punto de entrada (Entry Point) que inicializa la cámara, inyecta los fotogramas al detector y renderiza un *overlay* (dibujando la topología de los ojos sobre el video para validación visual).

## User Review Required

> [!IMPORTANT]
> Revisa este plan de ataque para el Sprint 1. ¿Prefieres que utilice alguna herramienta de gestión de entornos específica (como `conda`, `uv`, o el estándar `venv` de Python)?
> Una vez apruebes el plan, ejecutaré los comandos en tu terminal para instalar las librerías, crearé los scripts orientados a objetos, y dejaré el código listo para que puedas ejecutar el archivo `main.py` y ver tu rostro trackeado en tiempo real.
