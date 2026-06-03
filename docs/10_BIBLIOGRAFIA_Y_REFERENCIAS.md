# 10. Bibliografía y Referencias Clínico-Científicas

Todo desarrollo biomédico de software de soporte asistencial o de interfaces cerebrales/oculares requiere estricta validación en la literatura científica y referencias a bases matemáticas reproducibles. Esta sección unifica el conocimiento extraído para fundamentar la programación y el diseño de la arquitectura de **BegiLan**.

---

## 1. Referencias Matemáticas y Algorítmicas de Visión Computacional

*   **Lugares Geométricos y Mapeo Pinhole (Depth-from-Iris):**
    *   *Kartynnik, Y., Ablavatski, A., Grishchenko, I., & Grundmann, M. (2019).* "Real-time Facial Surface Geometry from Monocular Video on Mobile GPUs". *CVPR Workshop on Computer Vision for Augmented and Virtual Reality*. Presenta las bases del MediaPipe Face Mesh y la antropometría constante del diámetro del iris humano ($\sim11.7\text{mm}$).
*   **Estimación de Posición y Orientación Craneal (PnP / Procrustes):**
    *   *Lepetit, V., Moreno-Noguer, F., & Fua, P. (2009).* "EPnP: An Accurate O(n) Solution to the PnP Problem". *International Journal of Computer Vision*. Base matemática para el desacoplamiento de la pose de cabeza (Head Pose Estimation) de la rotación intrínseca ocular.
*   **Gestos Oculares e Interfaces HMI (Eye Aspect Ratio):**
    *   *Soukupová, T., & Čech, J. (2016).* "Real-Time Eye Blink Detection using Facial Landmarks". *21st Computer Vision Winter Workshop (CVWW)*. Documento seminal que establece y formaliza la métrica matemática EAR usada para la detección programática de parpadeos y control dicotómico.

## 2. Control de Sistemas, Estimadores de Estado y Filtrado de Señal

*   **Filtros Estocásticos Recursivos (Suavizado de Cursor):**
    *   *Kalman, R. E. (1960).* "A New Approach to Linear Filtering and Prediction Problems". *Journal of Basic Engineering*. Fundamento axiomático de las matrices predictivas y las covarianzas del ruido usadas en el paso de actualización de la cámara web, crítico para contrarrestar la inestabilidad fotónica periférica.
    *   *Welch, G., & Bishop, G. (1995).* "An Introduction to the Kalman Filter". Universidad de Carolina del Norte (UNC). Manual técnico para la calibración empírica de parámetros inerciales ($Q$ y $R$) sobre trayectorias del cursor en GUI.

## 3. Marcos de Inteligencia Artificial (Deep Learning y MAML)

*   **Meta-Aprendizaje Cognitivo (Few-Shot Calibration):**
    *   *Finn, C., Abbeel, P., & Levine, S. (2017).* "Model-Agnostic Meta-Learning for Fast Adaptation of Deep Networks". *ICML*. Piedra angular matemática que justifica cómo una red CNN pequeña (como la propuesta para la arquitectura BlazeGaze en BegiLan) puede sobreentrenar únicamente su regresor multicapa con $\le 9$ observaciones para una persona particular.
*   **Evolución del Tracking Ocular Basado en Navegador vs Nativo:**
    *   *Papoutsaki, P., et al. (2016).* "WebGazer: Scalable Webcam Eye Tracking Using User Interactions". *IJCAI*. Demuestra las capacidades pasivas intrínsecas (click-heuristics) y sus limitaciones arquitectónicas confinadas en Sandbox JS frente a arquitecturas IPC como las de BegiLan.

## 4. Repositorios Arquitectónicos Estudiados (Código Abierto)

El diseño de la aplicación y el "scaffolding" del backend ha internalizado patrones de optimización de los siguientes ecosistemas Open Source:

*   **Google MediaPipe (Iris/Holistic):** Framework C++ base de inferencia cruzada con *bindings* en Python que habilitan el parseo continuo del feed RGB (Apache 2.0).
*   **WebEyeTrack / BlazeGaze:** Referencia para los tensores de predicción neuronal desacoplados del sistema de coordenadas y la codificación MAML sobre descensos de gradiente veloces.
*   **Eye Canvas Pro:** Repositorio en GitHub referente para las lógicas de interceptación a nivel de Sistema Operativo usando bibliotecas `pyautogui` para controlar interfaces gráficas globales, minimizando latencias en arquitecturas Python concurrentes.

## 5. Normativas de Diseño de Software Biomédico e IoMT

*   **GDPR / RGPD (General Data Protection Regulation):**
    *   *Artículo 5(1)(c) y (e).* Principios fundacionales de "Minimización de Datos" y "Limitación de Almacenamiento" ("Privacy by Design"). El backend implementado justifica estas normativas procesando inferencias vectoriales en Memoria de Acceso Aleatorio (RAM) volátil y destruyendo los fotogramas RGB inmediatamente tras el ciclo $t$.
*   **Estándar HL7 FHIR (Interoperabilidad Clínica Futura):**
    *   Guía de integración biométrica. Base conceptual teórica para empaquetar los eventos de estrés reportados por la sub-red (Biosense-WiFi-Radar) como `Observation Resources` en una arquitectura hospitalaria local.
