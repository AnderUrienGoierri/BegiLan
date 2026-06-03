import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import cv2
import time
import sys
import pyautogui
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.vision import FaceMeshDetector
from core.filters import KalmanFilter2D

# PyAutoGUI Configuración de Seguridad
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.0  # Para evitar lags en el procesamiento del CV2

# Estado Global del HMI
HMI_ACTIVE = False
SHOW_HELP = False

# Dimensiones de Pantalla del OS
SCREEN_W, SCREEN_H = pyautogui.size()

# Callbacks de UI (Dashboard de OpenCV)
def mouse_callback(event, x, y, flags, param):
    global HMI_ACTIVE, SHOW_HELP
    if event == cv2.EVENT_LBUTTONDOWN:
        # Botón Toggle HMI
        if 500 <= x <= 700 and 20 <= y <= 70:
            HMI_ACTIVE = not HMI_ACTIVE
            print(f"[UI] Modo HMI {'ACTIVADO' if HMI_ACTIVE else 'DESACTIVADO'}")
        
        # Botón Help
        elif 720 <= x <= 820 and 20 <= y <= 70:
            SHOW_HELP = not SHOW_HELP
            
        # Botón Exit
        elif 840 <= x <= 940 and 20 <= y <= 70:
            os._exit(0)

def main():
    global HMI_ACTIVE, SHOW_HELP
    print("[INFO] Motor BegiLan Fase 4 (HMI PyAutoGUI)...")
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    cv2.namedWindow("BegiLan - Dashboard HMI", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("BegiLan - Dashboard HMI", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    cv2.setMouseCallback("BegiLan - Dashboard HMI", mouse_callback)

    detector = FaceMeshDetector(max_faces=1)
    # Filtro inercial exclusivo para el cursor (Ratón). Fuerte suavizado para evitar vibraciones.
    kalman_mouse = KalmanFilter2D(process_noise=1e-5, measurement_noise=1.5)

    EAR_THRESHOLD = 0.20
    MAR_THRESHOLD = 0.40

    blink_l_active, blink_r_active, double_blink_active = False, False, False
    mouth_open_active = False
    
    prev_time = 0

    if not cap.isOpened():
        print("[ERROR] Cámara no disponible.")
        return

    try:
        while True:
            success, frame = cap.read()
            if not success: continue

            # Forzar resolución HD (1280x720) por si la webcam arranca en baja resolución
            frame = cv2.resize(frame, (1280, 720))
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape

            results = detector.extract_mesh(frame)
            frame = detector.draw_annotations(frame, results.multi_face_landmarks)

            if results.multi_face_landmarks:
                l_crudo, r_crudo = detector.get_iris_centers(results.multi_face_landmarks, w, h)
                ear_l, ear_r = detector.calculate_ear(results.multi_face_landmarks, w, h)
                mar = detector.calculate_mar(results.multi_face_landmarks, w, h)
                tongue_detected, tongue_dir, frame = detector.detect_tongue(frame, results.multi_face_landmarks, w, h, mar)

                # --- RENDERIZADO DE IRIS ---
                if l_crudo: cv2.circle(frame, l_crudo, 4, (255, 255, 0), -1) # Cian
                if r_crudo: cv2.circle(frame, r_crudo, 4, (255, 0, 255), -1) # Magenta

                # 1. Movimiento del Ratón (Gaze Mapping Absoluto) Promediando ambos ojos
                nx, ny = detector.calculate_gaze_normalized(results.multi_face_landmarks, l_crudo, r_crudo, w, h)
                
                # Clasificación de la Dirección de la Mirada (HMI Telemetry)
                # nx y ny están mapeados de 0.0 a 1.0. 
                # nx: 0.0 (Izquierda), 1.0 (Derecha)
                # ny: 0.0 (Arriba), 1.0 (Abajo)
                gaze_dir = "Centro"
                if nx < 0.35:
                    gaze_dir = "Izquierda"
                elif nx > 0.65:
                    gaze_dir = "Derecha"
                elif ny < 0.35:
                    gaze_dir = "Arriba"
                elif ny > 0.65:
                    gaze_dir = "Abajo"

                # Mapeo a pantalla OS
                raw_mouse_x = int(nx * SCREEN_W)
                raw_mouse_y = int(ny * SCREEN_H)
                
                # Suavizado Kalman para el puntero
                smooth_mouse_x, smooth_mouse_y = kalman_mouse.update(raw_mouse_x, raw_mouse_y)
                
                if HMI_ACTIVE and smooth_mouse_x is not None:
                    try:
                        pyautogui.moveTo(smooth_mouse_x, smooth_mouse_y)
                    except pyautogui.FailSafeException:
                        print("[SEGURIDAD] FailSafe activado. El puntero tocó la esquina.")
                        HMI_ACTIVE = False

                # 2. Clics (Parpadeos)
                if ear_l < EAR_THRESHOLD and ear_r < EAR_THRESHOLD:
                    if not double_blink_active:
                        if HMI_ACTIVE: pyautogui.doubleClick()
                        double_blink_active = True
                else:
                    double_blink_active = False
                    if ear_l < EAR_THRESHOLD and not blink_l_active:
                        if HMI_ACTIVE: pyautogui.click(button='left')
                        blink_l_active = True
                    elif ear_l >= EAR_THRESHOLD:
                        blink_l_active = False

                    if ear_r < EAR_THRESHOLD and not blink_r_active:
                        if HMI_ACTIVE: pyautogui.click(button='right')
                        blink_r_active = True
                    elif ear_r >= EAR_THRESHOLD:
                        blink_r_active = False

                # 3. Drag & Drop (Boca Abierta)
                if mar > MAR_THRESHOLD and not mouth_open_active:
                    if HMI_ACTIVE: pyautogui.mouseDown()
                    mouth_open_active = True
                elif mar <= MAR_THRESHOLD and mouth_open_active:
                    if HMI_ACTIVE: pyautogui.mouseUp()
                    mouth_open_active = False

                # Telemetría Visual en el Dashboard
                if smooth_mouse_x is not None:
                    cv2.putText(frame, f"Mouse OS: ({smooth_mouse_x}, {smooth_mouse_y})", (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                
                # Mostrar la dirección de la mirada de forma explícita en el Dashboard
                cv2.putText(frame, f"MIRADA: {gaze_dir} (x: {nx:.2f}, y: {ny:.2f})", (30, 120), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 255, 0), 2)
                
                if tongue_detected:
                    cv2.putText(frame, f"LENGUA: {tongue_dir}", (30, 160), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 0, 255), 2)

            # --- RENDERIZADO DEL DASHBOARD ---
            cv2.rectangle(frame, (500, 20), (700, 70), (0, 255, 0) if HMI_ACTIVE else (0, 0, 255), -1)
            cv2.putText(frame, "ON" if HMI_ACTIVE else "OFF", (570, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

            cv2.rectangle(frame, (720, 20), (820, 70), (200, 100, 0), -1)
            cv2.putText(frame, "HELP", (740, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            cv2.rectangle(frame, (840, 20), (940, 70), (0, 0, 255), -1)
            cv2.putText(frame, "EXIT", (860, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            if SHOW_HELP:
                help_text = [
                    "--- MANUAL HMI ---",
                    "- Mirada: Mueve el Puntero del OS",
                    "- Ojo Izq: Clic Izquierdo",
                    "- Ojo Der: Clic Derecho",
                    "- Ambos Ojos: Doble Clic",
                    "- Boca Abierta: Arrastrar (Drag)",
                    "- Mofletes: Scroll",
                    "- Lengua: Direccional (Log)",
                    "Nota: Failsafe Activo (Esquinas cancelan)"
                ]
                y_offset = 120
                cv2.rectangle(frame, (680, 100), (1200, 360), (30, 30, 30), -1)
                for line in help_text:
                    cv2.putText(frame, line, (700, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 255, 200), 1)
                    y_offset += 25

            curr_time = time.time()
            fps = 1 / (curr_time - prev_time)
            prev_time = curr_time
            cv2.putText(frame, f"FPS: {int(fps)}", (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

            cv2.imshow("BegiLan - Dashboard HMI", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("\n[INFO] Deteniendo...")
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
