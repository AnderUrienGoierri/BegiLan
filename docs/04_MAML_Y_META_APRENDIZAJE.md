# 04. MAML y Meta-Aprendizaje

Para llevar BegiLan de ser un prototipo a un software con grado médico y usabilidad real, hay que trascender la simple regresión polinomial. Aquí documentamos el Roadmap de Integración con redes neuronales paramétricamente ligeras.

## 1. Desafíos de la Regresión Clásica
La regresión polinomial (descrita en el Doc 02) sufre de *Deriva Espacial*. Si el usuario calibra el sistema sentado erguido, pero transcurrida media hora su cabeza se ladea 10 grados, el modelo asume que el iris se ha desplazado hacia el borde de la pantalla, destruyendo la precisión de la calibración.

## 2. Model-Agnostic Meta-Learning (MAML)

Tomando inspiración teórica de arquitecturas como WEBEYETRACK y BlazeGaze, BegiLan debe implementar un algoritmo híbrido basado en MAML (Aprendizaje Meta-Agnóstico).

MAML está diseñado específicamente para el problema de *Few-Shot Learning* (Aprendizaje con muy pocos ejemplos).

1.  **Red Base (Backbone):** Utilizaremos una Red Neuronal Convolucional (CNN) extremadamente pequeña (ej. $< 1\text{MB}$ de tensores) entrenada sobre decenas de miles de miradas (GazeCapture Dataset).
2.  **Codificador Congelado:** Durante la calibración local del usuario, las capas convolucionales profundas de la red *se congelan*. No aprenden.
3.  **Descenso de Gradiente Ultrarrápido:** El usuario solo mira un máximo de $k \le 9$ puntos en su pantalla. La última capa (el regresor MLP denso final) usa esos 9 vectores de error para calcular un descenso de gradiente explosivamente veloz y reajustar los pesos de *solo esa última capa*.

## 3. Comparativa de Arquitecturas y Elección

Para asegurar el éxito computacional, BegiLan desecha arquitecturas acopladas a la web estricta a favor del procesamiento tenso a nivel núcleo.

![Tabla de Arquitecturas](../assets/images/tabla2.png)

### Beneficios Obtenidos en BegiLan
Al aplicar meta-aprendizaje de pocos disparos, no solo la calibración toma apenas 3 segundos, sino que la red neuronal internaliza intrínsecamente la topografía craneal única del usuario, su distancia interpupilar, e incluso cómo la refracción de los cristales de sus gafas (si usa) distorsionan la entrada óptica. La red se convierte literalmente en *su red neuronal* en menos de diez fotogramas, reduciendo drásticamente la barrera de adopción tecnológica y fatiga.
