import numpy as np
import cv2

class KalmanFilter2D:
    """
    Filtro Estocástico bidimensional para suavizar la trayectoria biológica del ojo.
    Modela la cinemática en un vector de estado 4D: [x, y, v_x, v_y]
    """
    def __init__(self, dt=1.0, process_noise=1e-5, measurement_noise=1e-2):
        self.dt = dt
        
        # El filtro de Kalman en OpenCV requiere dimensiones explícitas
        # 4 estados dinámicos (x, y, dx, dy) y 2 variables de medición (x, y)
        self.kf = cv2.KalmanFilter(4, 2)
        
        # Matriz de Medición H (Solo observamos posición, no velocidad)
        self.kf.measurementMatrix = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ], np.float32)

        # Matriz de Transición de Estado F (Modelo Inercial Newtoniano)
        self.kf.transitionMatrix = np.array([
            [1, 0, self.dt, 0],
            [0, 1, 0, self.dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], np.float32)
        
        # Matriz de Ruido del Proceso (Q) - Cuánto "temblor" biológico intrínseco asumimos
        self.kf.processNoiseCov = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], np.float32) * process_noise
        
        # Matriz de Ruido de Medida (R) - Cuánta desconfianza tenemos en el fotograma actual
        self.kf.measurementNoiseCov = np.array([
            [1, 0],
            [0, 1]
        ], np.float32) * measurement_noise
        
        self.initialized = False

    def update(self, current_x, current_y):
        """
        Ingresa una nueva coordenada cruda y devuelve la coordenada predicha estabilizada.
        """
        if current_x is None or current_y is None:
            return None, None
            
        measurement = np.array([[current_x], [current_y]], dtype=np.float32)
        
        if not self.initialized:
            # Inicialización forzosa en la primera lectura
            self.kf.statePre = np.array([[current_x], [current_y], [0.0], [0.0]], dtype=np.float32)
            self.kf.statePost = np.array([[current_x], [current_y], [0.0], [0.0]], dtype=np.float32)
            self.initialized = True
            return int(current_x), int(current_y)
            
        # 1. Paso Predictivo (Basado en la inercia)
        self.kf.predict()
        
        # 2. Paso de Corrección (Ajustando con la lectura de la cámara)
        estimated = self.kf.correct(measurement)
        
        return int(estimated[0][0]), int(estimated[1][0])
