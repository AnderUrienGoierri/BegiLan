# 02. Fundamentos Matemáticos y Visión Computacional

Este tratado documenta la tubería (pipeline) algorítmica utilizada por **BegiLan** para traducir el espectro RGB bidimensional en un modelo de control de vector de mirada.

## 1. Extracción Topológica (Face Mesh)

BegiLan aprovecha los grafos de aprendizaje automático (Machine Learning) encapsulados por Google MediaPipe. Específicamente, el pipeline de `mp.solutions.face_mesh` con `refine_landmarks=True`.
*   Esto entrega una topología tridimensional de 478 hitos.
*   Puntos clave incluyen la circunferencia de la pupila y las escleróticas de ambos ojos, esenciales para modelar la relación iris-cámara.

## 2. La Constante Antropométrica (Depth-from-Iris)

El pilar del mapeo espacial de BegiLan recae en un descubrimiento biomédico: el diámetro horizontal del iris adulto humano se mantiene constante en $11.7 \pm 0.5 \text{ mm}$.

Utilizando el Modelo de Cámara Estenopeica (Pinhole Camera):
1.  Se estima el diámetro del iris en píxeles ($d_{pixel}$) midiendo la distancia Euclidiana entre los hitos opuestos del iris en el array de MediaPipe.
2.  Se calcula la profundidad ($Z$ métrica) de la persona respecto a la cámara.
3.  Se resuelve un problema "Perspectiva de n-Puntos" (PnP) iterativo para obtener la matriz de rotación y el vector de traslación del cráneo (Euler angles: Pitch, Yaw, Roll).

## 3. Calibración y Mapeo: Regresión Polinomial

El desplazamiento entre la lente óptica de la webcam y el plano real del monitor crea una disparidad que debe calibrarse localmente por cada usuario y por cada sesión.

El sistema asume que la coordenada del cursor del ratón en la pantalla $(X_{pantalla}, Y_{pantalla})$ es una función matemática no lineal del centro normalizado del iris de los ojos capturados $(x_{ojo}, y_{ojo})$.

Se utiliza el siguiente modelo de Ecuaciones de Regresión de Segundo Grado:

![Regresión Polinomial](../assets/images/1.png)

### Fase de Calibración Analítica
*   Se presentan puntos focales en la pantalla (usualmente 9 puntos en cuadrícula).
*   El usuario dirige la mirada al punto.
*   Se acumulan matrices de datos de entrada y matrices objetivo de salida.
*   Los coeficientes matriciales $a_0 \dots a_5$ y $b_0 \dots b_5$ se derivan calculando la Pseudoinversa de Moore-Penrose (OLS) minimizando el error cuadrático medio (MSE).
