# 11. Arquitectura HMI para Control OS (Human-Machine Interface)

## 1. Introducción
Este documento detalla la integración de nivel 4 en el proyecto **BegiLan**: la traducción de métricas biométricas topológicas (Gaze, MAR, EAR) en eventos físicos del sistema operativo Windows, actuando como un puente (Driver HMI) para suplantar funciones de ratón y teclado mediante `PyAutoGUI`.

## 2. Paradigma de Gaze Tracking Normalizado
En los modelos anteriores, la dirección de la pupila se estimaba con ratios lineales simples. En la arquitectura actual, aplicamos un "Bounding Box" topológico sobre el globo ocular:

1. **Marco Espacial:** Extraemos el punto cardinal Izquierdo (33), Derecho (133), Superior (159) e Inferior (145).
2. **Normalización (0.0 a 1.0):** Se interpola la posición estabilizada por Kalman del Iris sobre la longitud de esta caja.
3. **Escalado Euclidiano:** Las coordenadas normalizadas $N_x, N_y$ se multiplican por la resolución absoluta de la pantalla (e.g. $1920 \times 1080$), lo que desplaza el cursor físicamente al vector exacto.

## 3. Prevención de Falsos Positivos de Lengua
El método de Segmentación HSV se vuelve estricto:
- **Restricción de Valor (Brightness) y Saturación:** Evita confundir la sombra bucal interna con tonos rosados.
- **Validación Anatómica:** El centroide extraído por OpenCV ($C_y$) debe superar el eje coordenado $y$ correspondiente al Labio Inferior (Landmark 14). Si $C_y < Labio_{14}$, la "lengua" se descarta biológicamente por estar retraída en la boca.

## 4. Diseño del Dashboard HMI
Se han implementado pseudo-botones interactivos directamente sobre el plano de OpenCV utilizando el método `cv2.setMouseCallback()`. Esto evita depender de frameworks GUI pesados como Tkinter en esta fase experimental, manteniendo los FPS por encima de 25 en todo momento.

- **BOTÓN MODO HMI:** Alterna la delegación de control (Inactivo / Ratón / Puntero Virtual).
- **MECANISMO FAILSAFE:** Por motivos de bioseguridad del paciente, lanzar el ratón físico a cualquier esquina de la pantalla detendrá de emergencia los bucles asíncronos gracias a `pyautogui.FAILSAFE`.
