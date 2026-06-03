# Plan de Ejecución Sprint 5: Desarrollo de Interfaz de Usuario (Frontend / Dashboard Clínico)

## 1. Objetivos del Sprint
Transicionar de una interfaz nativa de visualización algorítmica y de depuración (OpenCV) a una Interfaz Gráfica de Usuario (GUI) robusta, moderna y profesional, adecuada para entornos clínicos, biomédicos y usuarios finales. 

## 2. Tecnologías Propuestas
Para mantener el desarrollo integrado, rápido y sin problemas de latencia al comunicarse con el backend de procesamiento pesado:
*   **Framework UI:** **PySide6 (Qt para Python)** o **CustomTkinter**. PySide6 es el estándar en la industria de la salud por su fluidez, control multihilo y capacidad para renderizar video con aceleración de hardware.
*   **Arquitectura:** MVC (Modelo-Vista-Controlador). El backend actual (visión, filtros) funcionará como un "Thread/Worker" en paralelo, emitiendo el video y la telemetría a la interfaz gráfica principal sin bloquear el flujo del ratón.

## 3. Tareas Técnicas y Funcionalidades

### Tarea 1: Refactorización y Desacoplamiento (Multihilo)
*   Modificar `main.py` para separar la adquisición de video/cálculo de IA del renderizado.
*   El bucle infinito de la cámara se ejecutará en un hilo en segundo plano, publicando el fotograma actual procesado y el estado HMI.

### Tarea 2: Diseño del Dashboard Principal
*   **Panel de Monitoreo:** Un área que renderice el video del paciente en tiempo real (mostrando o no la malla facial según se desee).
*   **Métricas y Telemetría:** Indicadores claros que muestren la posición del cursor (X, Y), EAR (parpadeos), MAR (boca) y el log de comandos HMI en vivo.
*   **Barra de Control Rápido:** Botones de gran tamaño (diseño accesible): Iniciar/Detener HMI, Ocultar Cámara, Botón de Ayuda, Salir.

### Tarea 3: Panel de Calibración en Tiempo Real
*   **Sliders de Sensibilidad:** Controles en la UI para ajustar los parámetros del Filtro de Kalman sobre la marcha (suavidad del ratón).
*   **Ajuste de Umbrales:** Controladores para configurar el umbral de Parpadeo (Clic) y Boca Abierta (Arrastrar), personalizando el software a la fisiología de cada paciente.

### Tarea 4: Persistencia y Perfiles
*   Elaborar un módulo que exporte e importe la configuración de calibración de un paciente a un archivo `config.json`.

## 4. Criterios de Aceptación y Calidad (QA)
*   **0 Errores de Bloqueo:** El flujo de la interfaz no debe atascar el flujo de inferencia de la IA.
*   **Diseño Premium (Wow-Factor):** La aplicación debe tener modo oscuro (Dark Mode), colores médicos profesionales (Azules/Cian/Esmeralda) y bordes redondeados, distanciándose totalmente del look de "script de terminal".
*   La latencia del cursor debe seguir siendo inferior a los 50 milisegundos a pesar del frontend.
