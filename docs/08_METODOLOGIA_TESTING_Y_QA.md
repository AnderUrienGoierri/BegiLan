# 08. Metodología de Testing y Quality Assurance (QA)

En sistemas biomédicos de interacción y control, un "bug" no es solo una molestia, sino la imposibilidad de que el usuario logre comunicarse. Por tanto, se documenta la arquitectura de QA necesaria para validar matemáticamente **BegiLan**.

## 1. Benchmarking de Precisión contra Datasets "Oro"

En lugar de calibraciones empíricas aisladas, el modelo central (MAML y Regresión) debe validarse contra conjuntos de datos de investigación clínica masivos:
*   **Dataset Objetivo:** `GazeCapture` (MIT / University of Georgia). Contiene más de 2 millones de fotogramas de miradas con coordenadas precisas anotadas por crowdsourcing.
*   **Métrica de Éxito:** El *Point-of-Gaze Error* (Error de Punto de Mirada) promedio debe estar matemáticamente acotado bajo los **2.5 cm**. Esto garantiza que un usuario promedio sea capaz de accionar botones de interfaz web medianos sin asistencia.

## 2. Pruebas de Estrés y Latencia End-to-End

El sistema se dividirá para simular y rastrear cuellos de botella:
*   **Latencia Fotónica (Cam-to-App):** El tiempo desde que la fotónica cambia en el sensor hasta que OpenCV lee el array de NumPy (Límite: $< 15\text{ms}$).
*   **Tiempo de Inferencia (App-to-Tensor):** El tiempo de cálculo de la topología 3D de 478 puntos de MediaPipe (Límite objetivo en CPU de gama media: $< 10\text{ms}$).
*   **Latencia de Filtro (Tensor-to-OS):** Cálculo matricial de actualización predictiva de Kalman e inyección en el kernel Win32 (Límite: $< 1\text{ms}$).

> **Presupuesto Total de Tiempo en Vivo:** El *Motion-to-Photon latency* total desde que el usuario rota el iris hasta que el cursor del sistema operativo dibuja el movimiento en pantalla debe ser estrictamente menor a **50 milisegundos**. Superar este umbral causará un efecto conocido como "Gaze-Slip" (deslizamiento de mirada) y cinetosis neurológica en el usuario a lo largo de varias horas de uso.

## 3. Pruebas Unitarias Aisladas (Unit Testing)

Todo el backend estará protegido por bibliotecas como `pytest`:
*   *Test 1 (EAR de Párpados):* Pasar vectores de ojos geométricamente cerrados y verificar que el algoritmo matemático calcula `EAR < 0.15` y despacha el evento de clic de inmediato sin falsos negativos.
*   *Test 2 (Estabilidad Inercial):* Pasar vectores fluctuantes ruidosos intencionalmente al Filtro de Kalman. Verificar que la matriz resultante no experimenta saltos mayores a $10\text{px}$ entre fotogramas consecutivos.
*   *Test 3 (Memoria Leaky):* Ejecutar el script inferencial en un bucle ciego sobre un video pregrabado de 24 horas (`cv2.VideoCapture('patient_24h.mp4')`) para asegurar que el consumo de RAM no se desvía, garantizando la destrucción volátil por recolector de basura (Garbage Collection).
