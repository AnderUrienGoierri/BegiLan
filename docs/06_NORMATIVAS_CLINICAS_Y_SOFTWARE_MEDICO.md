# 06. Normativas Clínicas y Software Médico

El desarrollo de software en el dominio biomédico e IoMT requiere adherirse a regulaciones internacionales estrictas para garantizar la seguridad del paciente y la integridad de los datos, dado que BegiLan se posiciona como una herramienta de soporte asistencial para personas con parálisis o ELA.

## 1. Regulación como Dispositivo Médico (SaMD)

BegiLan recae en la categoría de **Software as a Medical Device (SaMD)**.

*   **Clasificación de Riesgo (FDA / MDR Europea):** Al ser una interfaz hombre-máquina que no administra energía al cuerpo ni toma decisiones de vida o muerte de forma autónoma (como un marcapasos), BegiLan entra típicamente en una categoría de **Riesgo Bajo/Clase I**. Su propósito es paliativo y asistencial (comunicación aumentativa).
*   **Norma IEC 62304 (Ciclo de Vida de Software Médico):** La arquitectura dividida (Backend Python local + Frontend React) facilita cumplir con la norma al aislar los "Sistemas de Riesgo" (el control del cursor del kernel) de la Interfaz Visual, lo que permite auditar y testear el backend inferencial de forma independiente.

## 2. ISO 13485: Sistema de Gestión de Calidad

Cualquier producto de grado médico debe trazarse. En la práctica de desarrollo DAM, esto implica:
1.  **Trazabilidad de Requisitos:** Cada *commit* y *Pull Request* en el repositorio debe estar ligado a un requisito fisiológico documentado en esta suite.
2.  **Gestión de Riesgos (ISO 14971):** Se debe documentar qué sucede si el sistema falla. Ejemplo: ¿Qué ocurre si la cámara se bloquea y el Filtro de Kalman proyecta un cursor fuera de pantalla infinitamente? (Solución: Implementar un *Watchdog* que reinicie el hook del SO si no se detecta la malla facial por $> 2000$ ms).

## 3. Privacidad y Seguridad (HIPAA & RGPD)

El escaneo constante de la fisionomía craneal es extremadamente sensible a nivel de privacidad (Datos Biométricos Especialmente Protegidos).

### Principio "Privacy by Design" (Privacidad desde el Diseño)
*   **Procesamiento Volátil:** BegiLan procesa el fotograma de la cámara RGB, extrae las coordenadas tensoriales y **destruye el fotograma en la memoria RAM** antes del siguiente pulso del reloj. Nunca se guarda una imagen del usuario en el disco duro.
*   **Independencia de la Nube:** A diferencia de asistentes comerciales, la red neuronal (BlazeGaze / MediaPipe) corre inferencia de forma 100% nativa. El sistema *no requiere acceso a Internet* para funcionar. Esto hace imposible que un ataque MITM (Man-in-the-Middle) intercepte los datos biométricos.
*   **Encriptación Local:** Si es necesario almacenar configuraciones de usuario (MAML weights calibrados o preferencias de Kalman), estos se guardan en el archivo de configuración del sistema (`%APPDATA%` o `~/.config`) bajo encriptación en reposo (AES-256).
