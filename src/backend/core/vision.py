import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import cv2
import mediapipe as mp
import numpy as np

class FaceMeshDetector:
    def __init__(self, max_faces=1, min_detection_confidence=0.7, min_tracking_confidence=0.7):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=max_faces,
            refine_landmarks=True,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils

        # Iris
        self.LEFT_IRIS = [474, 475, 476, 477] 
        self.RIGHT_IRIS = [469, 470, 471, 472]
        
        # Párpados
        self.L_EYE_HORIZ = [33, 133]
        self.L_EYE_VERT_1 = [160, 144]
        self.L_EYE_VERT_2 = [158, 153]

        self.R_EYE_HORIZ = [362, 263]
        self.R_EYE_VERT_1 = [385, 380]
        self.R_EYE_VERT_2 = [387, 373]
        
        # Boca
        self.MOUTH_HORIZ = [78, 308]
        self.MOUTH_VERT = [13, 14]
        self.MOUTH_OUTER = [61, 291, 0, 17]
        
        # Mejillas / Rostro
        self.CHEEKS = [116, 345]
        self.FACE_WIDTH = [234, 454]

    def extract_mesh(self, frame):
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_rgb.flags.writeable = False
        results = self.face_mesh.process(frame_rgb)
        frame_rgb.flags.writeable = True
        return results

    def _get_pt(self, landmarks, idx, w, h):
        return [landmarks[0].landmark[idx].x * w, landmarks[0].landmark[idx].y * h]

    def _euclidean(self, p1, p2):
        return np.linalg.norm(np.array(p1) - np.array(p2))

    def get_iris_centers(self, landmarks, frame_width, frame_height):
        left_center, right_center = None, None
        if landmarks:
            l_pts = np.array([[int(landmarks[0].landmark[i].x * frame_width), 
                               int(landmarks[0].landmark[i].y * frame_height)] for i in self.LEFT_IRIS])
            (cx, cy), _ = cv2.minEnclosingCircle(l_pts)
            left_center = (int(cx), int(cy))

            r_pts = np.array([[int(landmarks[0].landmark[i].x * frame_width), 
                               int(landmarks[0].landmark[i].y * frame_height)] for i in self.RIGHT_IRIS])
            (cx, cy), _ = cv2.minEnclosingCircle(r_pts)
            right_center = (int(cx), int(cy))
        return left_center, right_center

    def calculate_ear(self, landmarks, w, h):
        if not landmarks: return 0.0, 0.0
        
        l_h = self._euclidean(self._get_pt(landmarks, self.L_EYE_HORIZ[0], w, h), self._get_pt(landmarks, self.L_EYE_HORIZ[1], w, h))
        l_v1 = self._euclidean(self._get_pt(landmarks, self.L_EYE_VERT_1[0], w, h), self._get_pt(landmarks, self.L_EYE_VERT_1[1], w, h))
        l_v2 = self._euclidean(self._get_pt(landmarks, self.L_EYE_VERT_2[0], w, h), self._get_pt(landmarks, self.L_EYE_VERT_2[1], w, h))
        ear_l = (l_v1 + l_v2) / (2.0 * l_h) if l_h > 0 else 0

        r_h = self._euclidean(self._get_pt(landmarks, self.R_EYE_HORIZ[0], w, h), self._get_pt(landmarks, self.R_EYE_HORIZ[1], w, h))
        r_v1 = self._euclidean(self._get_pt(landmarks, self.R_EYE_VERT_1[0], w, h), self._get_pt(landmarks, self.R_EYE_VERT_1[1], w, h))
        r_v2 = self._euclidean(self._get_pt(landmarks, self.R_EYE_VERT_2[0], w, h), self._get_pt(landmarks, self.R_EYE_VERT_2[1], w, h))
        ear_r = (r_v1 + r_v2) / (2.0 * r_h) if r_h > 0 else 0
        
        return ear_l, ear_r

    def calculate_mar(self, landmarks, w, h):
        if not landmarks: return 0.0
        h_dist = self._euclidean(self._get_pt(landmarks, self.MOUTH_HORIZ[0], w, h), self._get_pt(landmarks, self.MOUTH_HORIZ[1], w, h))
        v_dist = self._euclidean(self._get_pt(landmarks, self.MOUTH_VERT[0], w, h), self._get_pt(landmarks, self.MOUTH_VERT[1], w, h))
        return v_dist / h_dist if h_dist > 0 else 0.0

    def calculate_cheek_puff(self, landmarks, w, h):
        if not landmarks: return 0.0
        cheeks = self._euclidean(self._get_pt(landmarks, self.CHEEKS[0], w, h), self._get_pt(landmarks, self.CHEEKS[1], w, h))
        face = self._euclidean(self._get_pt(landmarks, self.FACE_WIDTH[0], w, h), self._get_pt(landmarks, self.FACE_WIDTH[1], w, h))
        return cheeks / face if face > 0 else 0.0

    def calculate_eyebrow_elevation(self, landmarks, w, h):
        if not landmarks: return 0.0, 0.0
        
        # Ceja Izquierda (105) a Ojo Izquierdo (159)
        left_brow = self._get_pt(landmarks, 105, w, h)
        left_eye = self._get_pt(landmarks, 159, w, h)
        dist_l = self._euclidean(left_brow, left_eye)

        # Ceja Derecha (336) a Ojo Derecho (386)
        right_brow = self._get_pt(landmarks, 336, w, h)
        right_eye = self._get_pt(landmarks, 386, w, h)
        dist_r = self._euclidean(right_brow, right_eye)

        # Normalizar por el ancho del rostro
        face_width = self._euclidean(self._get_pt(landmarks, self.FACE_WIDTH[0], w, h), self._get_pt(landmarks, self.FACE_WIDTH[1], w, h))

        if face_width > 0:
            return dist_l / face_width, dist_r / face_width
        return 0.0, 0.0


    def calculate_gaze_normalized(self, landmarks, iris_center_L, iris_center_R, w, h):
        """ 
        Promedia las coordenadas normalizadas (0.0 a 1.0) de ambos ojos para el doble de precisión.
        """
        if not landmarks: return 0.5, 0.5
        
        nx_R, ny_R = 0.5, 0.5
        if iris_center_R:
            p_ext_R = self._get_pt(landmarks, 33, w, h)
            p_int_R = self._get_pt(landmarks, 133, w, h)
            p_up_R = self._get_pt(landmarks, 159, w, h)
            p_down_R = self._get_pt(landmarks, 145, w, h)
            
            h_len_R = max(p_ext_R[0], p_int_R[0]) - min(p_ext_R[0], p_int_R[0])
            v_len_R = max(p_up_R[1], p_down_R[1]) - min(p_up_R[1], p_down_R[1])
            
            if h_len_R > 0 and v_len_R > 0:
                nx_R = (iris_center_R[0] - min(p_ext_R[0], p_int_R[0])) / h_len_R
                ny_R = (iris_center_R[1] - min(p_up_R[1], p_down_R[1])) / v_len_R

        nx_L, ny_L = 0.5, 0.5
        if iris_center_L:
            p_ext_L = self._get_pt(landmarks, 263, w, h)
            p_int_L = self._get_pt(landmarks, 362, w, h)
            p_up_L = self._get_pt(landmarks, 386, w, h)
            p_down_L = self._get_pt(landmarks, 374, w, h)
            
            h_len_L = max(p_ext_L[0], p_int_L[0]) - min(p_ext_L[0], p_int_L[0])
            v_len_L = max(p_up_L[1], p_down_L[1]) - min(p_up_L[1], p_down_L[1])
            
            if h_len_L > 0 and v_len_L > 0:
                nx_L = (iris_center_L[0] - min(p_ext_L[0], p_int_L[0])) / h_len_L
                ny_L = (iris_center_L[1] - min(p_up_L[1], p_down_L[1])) / v_len_L
                
        # Promedio estocástico de ambos ojos
        nx = (nx_L + nx_R) / 2.0
        ny = (ny_L + ny_R) / 2.0
        
        # Normalización ajustada para la telemetría y el cursor
        # Rango típico de la pupila es 0.3 a 0.7, mapeamos eso a 0.0 - 1.0
        nx = (nx - 0.30) / 0.40
        ny = (ny - 0.30) / 0.40 
        
        # Evitar valores NaN por divisiones por cero o ruido
        if np.isnan(nx): nx = 0.5
        if np.isnan(ny): ny = 0.5
        
        nx = max(0.0, min(1.0, nx))
        ny = max(0.0, min(1.0, ny))
        return nx, ny

    def detect_tongue(self, frame, landmarks, w, h, mar):
        if not landmarks or mar < 0.15: 
            return False, "", frame
            
        mouth_pts = np.array([[int(landmarks[0].landmark[i].x * w), int(landmarks[0].landmark[i].y * h)] for i in self.MOUTH_OUTER])
        lower_lip_y = int(landmarks[0].landmark[14].y * h) # Validación Anatómica

        x_min = np.min(mouth_pts[:, 0]) - 15
        x_max = np.max(mouth_pts[:, 0]) + 15
        y_min = np.min(mouth_pts[:, 1]) - 5
        y_max = np.max(mouth_pts[:, 1]) + 70 
        
        x_min, x_max = max(0, x_min), min(w, x_max)
        y_min, y_max = max(0, y_min), min(h, y_max)
        
        roi = frame[y_min:y_max, x_min:x_max]
        if roi.size == 0: return False, "", frame
        
        roi_hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        # Rango más restrictivo para evitar encías
        mask_pink = cv2.inRange(roi_hsv, np.array([130, 60, 80]), np.array([179, 255, 255]))
        mask_red = cv2.inRange(roi_hsv, np.array([0, 60, 80]), np.array([10, 255, 255]))
        tongue_mask = mask_pink | mask_red
        
        kernel = np.ones((5,5), np.uint8)
        tongue_mask = cv2.erode(tongue_mask, kernel, iterations=1)
        tongue_mask = cv2.dilate(tongue_mask, kernel, iterations=3)
        
        contours, _ = cv2.findContours(tongue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest_contour)
            
            if area > 150: # Aumento de seguridad geométrica
                M = cv2.moments(largest_contour)
                if M['m00'] != 0:
                    cx = int(M['m10']/M['m00'])
                    cy = int(M['m01']/M['m00'])
                    
                    # Convertir cy del ROI a absoluto de la imagen
                    abs_cy = y_min + cy
                    
                    # VALIDACIÓN BIOMÉDICA: ¿El centroide rebasa el labio inferior?
                    if abs_cy >= lower_lip_y - 10: 
                        cv2.drawContours(roi, [largest_contour], -1, (0, 255, 0), 2)
                        cv2.circle(roi, (cx, cy), 4, (255, 0, 0), -1)
                        
                        box_center_x = (x_max - x_min) // 2
                        box_center_y = (y_max - y_min) // 2
                        
                        dir_tongue = "Centro"
                        offset = 15
                        
                        if cx < box_center_x - offset: dir_tongue = "Izquierda"
                        elif cx > box_center_x + offset: dir_tongue = "Derecha"
                        elif cy > box_center_y + offset: dir_tongue = "Abajo"
                        elif cy < box_center_y - offset: dir_tongue = "Arriba"
                        
                        frame[y_min:y_max, x_min:x_max] = roi
                        return True, dir_tongue, frame
                    
        return False, "", frame

    def draw_annotations(self, frame, landmarks):
        if not landmarks: return frame
        gray_spec = self.mp_draw.DrawingSpec(color=(150, 150, 150), thickness=1, circle_radius=0)
        for face_landmarks in landmarks:
            self.mp_draw.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=self.mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=gray_spec
            )
        return frame
