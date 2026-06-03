# 👁️ BegiLan: Interfaz Biomédica por Seguimiento Ocular

Bienvenidos a la suite de documentación técnica de **BegiLan**, un sistema avanzado de interacción humano-computadora (HCI) basado en visión artificial periférica (Edge Vision) para el seguimiento ocular pasivo. 

BegiLan está diseñado bajo el paradigma de Desarrollo de Aplicaciones Multiplataforma (DAM) y fundamentado en constantes biomédicas, permitiendo a los usuarios controlar completamente su sistema operativo —incluyendo el movimiento del cursor, ejecución de clics y la escritura mediante teclados virtuales— utilizando exclusivamente cámaras web RGB estándar, sin necesidad de hardware infrarrojo invasivo ni procesamiento en la nube.

---

## 📑 Índice de Contenidos Técnicos

La documentación está dividida en los siguientes tratados especializados:

1.  **[01. Arquitectura de Software y Enfoque DAM](01_ARQUITECTURA_Y_DAM.md)**
    *   Diseño Multiplataforma (Tauri / Electron).
    *   Túneles de comunicación asíncrona IPC y WebSockets.
    *   Separación entre motor inferencial Python y el HUD interactivo en React.

2.  **[02. Fundamentos Matemáticos y Visión Computacional](02_MATEMATICAS_Y_VISION_COMPUTACIONAL.md)**
    *   Estimación de profundidad basada en geometría estenopeica (Depth-from-Iris).
    *   Mallas topológicas densas (MediaPipe Face Mesh).
    *   Transformaciones afines y modelos de regresión polinomial para mapeo espacial.

3.  **[03. Filtros Estocásticos y Control del Sistema Operativo](03_FILTROS_ESTOCASTICOS_Y_CONTROL_OS.md)**
    *   Implementación de Filtros de Kalman bidimensionales para suavizado inercial.
    *   Heurísticas discretas: Eye Aspect Ratio (EAR) y Dwell Time.
    *   Interceptación de eventos de kernel (PyAutoGUI / Pynput).

4.  **[04. Arquitecturas MAML y Meta-Aprendizaje](04_MAML_Y_META_APRENDIZAJE.md)**
    *   Implementación de CNNs ligeras (BlazeGaze).
    *   Calibración ultra-rápida ($k \le 9$) mediante Model-Agnostic Meta-Learning.
    *   Ejecución en dispositivos de borde (Edge AI).

5.  **[05. Integración IoMT con Biosense-WiFi-Radar](05_INTEGRACION_BIOSENSE_IOMT.md)**
    *   Sinergia entre Edge Vision y Edge RF Sensing.
    *   Creación de un lazo de retroalimentación biológico para mitigar fatiga cognitiva y visual.

6.  **[06. Normativas Clínicas y Software Médico](06_NORMATIVAS_CLINICAS_Y_SOFTWARE_MEDICO.md)**
    *   Estándares regulatorios (IEC 62304, ISO 13485).
    *   Cumplimiento de privacidad GDPR/HIPAA y "Privacy by Design".
    *   Clasificación de riesgo de Software como Dispositivo Médico (SaMD).

7.  **[07. Requisitos de Hardware y Sistema](07_REQUISITOS_HARDWARE_Y_SISTEMA.md)**
    *   Especificaciones térmicas y de procesamiento (CPU/GPU).
    *   Óptica y exigencias para cámaras RGB (FPS, Lux, FOV).
    *   Compatibilidad multiplataforma y requisitos de memoria en Edge.

8.  **[08. Metodología de Testing y QA](08_METODOLOGIA_TESTING_Y_QA.md)**
    *   Pruebas de estrés y latencia End-to-End.
    *   Validación biométrica cruzada contra datasets oro (GazeCapture).
    *   Pipelines de CI/CD para Software Biomédico.

9.  **[09. Plan de Implementación Inicial (Root)](09_PLAN_IMPLEMENTACION_INICIAL.md)**
    *   Cronograma de desarrollo secuencial para programadores (Backend $\to$ FrontEnd).

10. **[10. Bibliografía y Referencias Clínico-Científicas](10_BIBLIOGRAFIA_Y_REFERENCIAS.md)**
    *   Corpus teórico y referencias de literatura biomédica y repositorios de software.

### 📎 Anexos y Documentación Histórica
*   **[Proyecto_BegiLan_investigacion.md](Proyecto_BegiLan_investigacion.md)**: Whitepaper científico fundacional de la investigación original.

---

## 🎯 Filosofía del Proyecto

El objetivo a largo plazo de *BegiLan* es democratizar el acceso a la tecnología asistencial, proveyendo un ecosistema de software de grado médico que corra localmente en hardware comercial. De esta forma, personas con ELA, parálisis cerebral o en rehabilitación neuromotora pueden recuperar el control de su vida digital mediante una interfaz invisible que respeta la privacidad al procesar todos los vectores de forma volátil sin almacenar imágenes de sus rostros.
