import sys
import cv2
import numpy as np
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLabel, QPushButton, QSlider, QFrame, QSizePolicy)
from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtGui import QImage, QPixmap
from datetime import datetime

class BegiLanWorker(QThread):
    # Señales para enviar datos al Hilo Principal (GUI)
    frame_ready = Signal(np.ndarray)
    telemetry_ready = Signal(dict)

    def __init__(self, detector, kalman_mouse, parent=None):
        super().__init__(parent)
        self.detector = detector
        self.kalman_mouse = kalman_mouse
        self.running = True
        self.hmi_active = False
        
        # Parámetros ajustables desde la UI
        self.ear_threshold = 0.20
        self.mar_threshold = 0.40
        self.cheek_threshold = 0.52
        self.eyebrow_up_threshold = 0.24
        self.eyebrow_down_threshold = 0.15

        # Estado/Debouncers de gestos
        self.cheek_puff_active = False
        self.eyebrow_up_active = False
        self.eyebrow_down_active = False

    def run(self):
        import pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.0

        def log_event(event_name, detail):
            timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            status = "[EJECUTANDO]" if self.hmi_active else "[IGNORADO]  "
            print(f"[{timestamp}] {status} {event_name.ljust(15)} | {detail}")
        
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        SCREEN_W, SCREEN_H = pyautogui.size()
        blink_l_active, blink_r_active, double_blink_active = False, False, False
        mouth_open_active = False

        if not cap.isOpened():
            self.telemetry_ready.emit({"error": "Cámara no disponible."})
            return

        while self.running:
            success, frame = cap.read()
            if not success:
                continue

            frame = cv2.resize(frame, (1280, 720))
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape

            results = self.detector.extract_mesh(frame)
            frame = self.detector.draw_annotations(frame, results.multi_face_landmarks)

            telemetry = {
                "gaze_dir": "Centro",
                "nx": 0.5,
                "ny": 0.5,
                "mouse_x": 0,
                "mouse_y": 0,
                "ear_l": 0.0,
                "ear_r": 0.0,
                "mar": 0.0,
                "tongue": "N/A",
                "cheek_puff": 0.0,
                "eyebrows": 0.0,
                "eyebrows_state": "Normal",
                "hmi_active": self.hmi_active
            }

            if results.multi_face_landmarks:
                l_crudo, r_crudo = self.detector.get_iris_centers(results.multi_face_landmarks, w, h)
                ear_l, ear_r = self.detector.calculate_ear(results.multi_face_landmarks, w, h)
                mar = self.detector.calculate_mar(results.multi_face_landmarks, w, h)
                tongue_detected, tongue_dir, frame = self.detector.detect_tongue(frame, results.multi_face_landmarks, w, h, mar)
                
                # Nuevos gestos
                cheek_puff = self.detector.calculate_cheek_puff(results.multi_face_landmarks, w, h)
                eyebrow_l, eyebrow_r = self.detector.calculate_eyebrow_elevation(results.multi_face_landmarks, w, h)
                avg_eyebrow = (eyebrow_l + eyebrow_r) / 2.0

                telemetry["ear_l"] = ear_l
                telemetry["ear_r"] = ear_r
                telemetry["mar"] = mar
                telemetry["tongue"] = tongue_dir if tongue_detected else "No detectada"
                telemetry["cheek_puff"] = cheek_puff
                telemetry["eyebrows"] = avg_eyebrow

                if l_crudo: cv2.circle(frame, l_crudo, 4, (255, 255, 0), -1)
                if r_crudo: cv2.circle(frame, r_crudo, 4, (255, 0, 255), -1)

                nx, ny = self.detector.calculate_gaze_normalized(results.multi_face_landmarks, l_crudo, r_crudo, w, h)
                telemetry["nx"] = nx
                telemetry["ny"] = ny

                gaze_dir = "Centro"
                if nx < 0.35: gaze_dir = "Izquierda"
                elif nx > 0.65: gaze_dir = "Derecha"
                elif ny < 0.35: gaze_dir = "Arriba"
                elif ny > 0.65: gaze_dir = "Abajo"
                telemetry["gaze_dir"] = gaze_dir

                raw_mouse_x = int(nx * SCREEN_W)
                raw_mouse_y = int(ny * SCREEN_H)

                smooth_mouse_x, smooth_mouse_y = self.kalman_mouse.update(raw_mouse_x, raw_mouse_y)
                
                if smooth_mouse_x is not None:
                    telemetry["mouse_x"] = smooth_mouse_x
                    telemetry["mouse_y"] = smooth_mouse_y

                    if self.hmi_active:
                        try:
                            pyautogui.moveTo(smooth_mouse_x, smooth_mouse_y)
                        except pyautogui.FailSafeException:
                            self.hmi_active = False
                            log_event("FAILSAFE", "El puntero tocó la esquina. Sistema HMI bloqueado por seguridad.")

                    # Lógica de parpadeos
                    if ear_l < self.ear_threshold and ear_r < self.ear_threshold:
                        if not double_blink_active:
                            if self.hmi_active: pyautogui.doubleClick()
                            log_event("DOBLE PARPADEO", "Ambos ojos cerrados. Acción: Doble Clic.")
                            double_blink_active = True
                    else:
                        double_blink_active = False
                        if ear_l < self.ear_threshold and not blink_l_active:
                            if self.hmi_active: pyautogui.click(button='left')
                            log_event("PARPADEO IZQ", "Ojo izquierdo cerrado. Acción: Clic Izquierdo.")
                            blink_l_active = True
                        elif ear_l >= self.ear_threshold:
                            blink_l_active = False

                        if ear_r < self.ear_threshold and not blink_r_active:
                            if self.hmi_active: pyautogui.click(button='right')
                            log_event("PARPADEO DER", "Ojo derecho cerrado. Acción: Clic Derecho.")
                            blink_r_active = True
                        elif ear_r >= self.ear_threshold:
                            blink_r_active = False

                    # Lógica de boca abierta (Arrastrar)
                    if mar > self.mar_threshold and not mouth_open_active:
                        if self.hmi_active: pyautogui.mouseDown()
                        log_event("BOCA ABIERTA", "Gestura detectada. Acción: Arrastrar (Drag/MouseDown).")
                        mouth_open_active = True
                    elif mar <= self.mar_threshold and mouth_open_active:
                        if self.hmi_active: pyautogui.mouseUp()
                        log_event("BOCA CERRADA", "Gestura terminada. Acción: Soltar (Drop/MouseUp).")
                        mouth_open_active = False

                # Lógica de inflamiento de mofletes (Pausar/Reanudar HMI)
                if cheek_puff > self.cheek_threshold:
                    if not self.cheek_puff_active:
                        self.hmi_active = not self.hmi_active
                        log_event("MOFLETES INFL", f"Mofletes inflados ({cheek_puff:.2f}). Acción: {'ACTIVAR' if self.hmi_active else 'DESACTIVAR'} HMI.")
                        self.cheek_puff_active = True
                else:
                    self.cheek_puff_active = False

                # Lógica de cejas (Scroll vertical)
                eyebrows_state = "Normal"
                if avg_eyebrow > self.eyebrow_up_threshold:
                    eyebrows_state = "Arriba"
                    if self.hmi_active:
                        pyautogui.scroll(60)
                    if not self.eyebrow_up_active:
                        log_event("CEJAS ARRIBA", f"Cejas elevadas ({avg_eyebrow:.2f}). Acción: Scroll Up.")
                        self.eyebrow_up_active = True
                else:
                    self.eyebrow_up_active = False

                if avg_eyebrow < self.eyebrow_down_threshold:
                    eyebrows_state = "Abajo"
                    if self.hmi_active:
                        pyautogui.scroll(-60)
                    if not self.eyebrow_down_active:
                        log_event("CEJAS ABAJO", f"Cejas fruncidas ({avg_eyebrow:.2f}). Acción: Scroll Down.")
                        self.eyebrow_down_active = True
                else:
                    self.eyebrow_down_active = False
                
                telemetry["eyebrows_state"] = eyebrows_state
                telemetry["hmi_active"] = self.hmi_active

            # Convertir formato BGR a RGB para PySide6
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.frame_ready.emit(frame_rgb)
            self.telemetry_ready.emit(telemetry)

        cap.release()

    def set_hmi_active(self, active):
        self.hmi_active = active

    def stop(self):
        self.running = False
        self.wait()


class BegiLanDashboard(QMainWindow):
    def __init__(self, detector, kalman_mouse):
        super().__init__()
        self.setWindowTitle("BegiLan - Clinical HMI Dashboard")
        self.resize(1100, 750)
        self.setStyleSheet("background-color: #1e1e2e; color: #cdd6f4;")

        # Layout Principal
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # Panel de Video (Izquierda)
        self.video_label = QLabel("Iniciando Cámara...")
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("background-color: #11111b; border: 2px solid #89b4fa; border-radius: 10px;")
        self.video_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        main_layout.addWidget(self.video_label, stretch=2)

        # Panel de Control (Derecha)
        control_panel = QFrame()
        control_layout = QVBoxLayout(control_panel)
        control_panel.setStyleSheet("background-color: #313244; border-radius: 10px; padding: 10px;")
        main_layout.addWidget(control_panel, stretch=1)

        # --- Controles ---
        title = QLabel("TELEMETRÍA Y CONTROL")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #a6e3a1;")
        title.setAlignment(Qt.AlignCenter)
        control_layout.addWidget(title)

        # Botón HMI
        self.btn_hmi = QPushButton("Activar HMI (Ratón OFF)")
        self.btn_hmi.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 12px; font-size: 15px; border-radius: 8px;")
        self.btn_hmi.clicked.connect(self.toggle_hmi)
        control_layout.addWidget(self.btn_hmi)
        
        self.hmi_status = False

        # Etiquetas de Telemetría
        self.lbl_gaze = QLabel("Mirada: Centro")
        self.lbl_ear = QLabel("EAR: L: 0.00 | R: 0.00")
        self.lbl_mar = QLabel("MAR (Boca): 0.00")
        self.lbl_eyebrows = QLabel("Cejas: Normal (0.00)")
        self.lbl_cheeks = QLabel("Mofletes: Normal (0.00)")
        self.lbl_tongue = QLabel("Lengua: N/A")
        
        for lbl in [self.lbl_gaze, self.lbl_ear, self.lbl_mar, self.lbl_eyebrows, self.lbl_cheeks, self.lbl_tongue]:
            lbl.setStyleSheet("font-size: 15px; padding: 4px; color: #cdd6f4;")
            control_layout.addWidget(lbl)
            
        # Separador para Calibración
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setStyleSheet("background-color: #585b70; margin-top: 10px; margin-bottom: 10px;")
        control_layout.addWidget(separator)

        calib_title = QLabel("CALIBRACIÓN DE UMBRALES")
        calib_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #89b4fa;")
        calib_title.setAlignment(Qt.AlignCenter)
        control_layout.addWidget(calib_title)

        # Inicializar Hilo de Trabajo
        self.worker = BegiLanWorker(detector, kalman_mouse)
        self.worker.frame_ready.connect(self.update_frame)
        self.worker.telemetry_ready.connect(self.update_telemetry)

        # 1. EAR (Blinks) Slider
        self.lbl_ear_thresh = QLabel(f"Umbral Ojos (EAR): {self.worker.ear_threshold:.2f}")
        self.lbl_ear_thresh.setStyleSheet("font-size: 12px; color: #a6adc8; margin-top: 5px;")
        control_layout.addWidget(self.lbl_ear_thresh)
        self.sld_ear = QSlider(Qt.Horizontal)
        self.sld_ear.setRange(10, 35)
        self.sld_ear.setValue(int(self.worker.ear_threshold * 100))
        self.sld_ear.valueChanged.connect(self.update_ear_thresh)
        control_layout.addWidget(self.sld_ear)

        # 2. MAR (Mouth) Slider
        self.lbl_mar_thresh = QLabel(f"Umbral Boca (MAR): {self.worker.mar_threshold:.2f}")
        self.lbl_mar_thresh.setStyleSheet("font-size: 12px; color: #a6adc8; margin-top: 5px;")
        control_layout.addWidget(self.lbl_mar_thresh)
        self.sld_mar = QSlider(Qt.Horizontal)
        self.sld_mar.setRange(20, 60)
        self.sld_mar.setValue(int(self.worker.mar_threshold * 100))
        self.sld_mar.valueChanged.connect(self.update_mar_thresh)
        control_layout.addWidget(self.sld_mar)

        # 3. Cheek Puff (Mofletes) Slider
        self.lbl_cheek_thresh = QLabel(f"Umbral Mofletes: {self.worker.cheek_threshold:.2f}")
        self.lbl_cheek_thresh.setStyleSheet("font-size: 12px; color: #a6adc8; margin-top: 5px;")
        control_layout.addWidget(self.lbl_cheek_thresh)
        self.sld_cheek = QSlider(Qt.Horizontal)
        self.sld_cheek.setRange(40, 65)
        self.sld_cheek.setValue(int(self.worker.cheek_threshold * 100))
        self.sld_cheek.valueChanged.connect(self.update_cheek_thresh)
        control_layout.addWidget(self.sld_cheek)

        # 4. Eyebrows Up (Cejas Arriba) Slider
        self.lbl_eyebrow_up_thresh = QLabel(f"Umbral Cejas Arriba: {self.worker.eyebrow_up_threshold:.2f}")
        self.lbl_eyebrow_up_thresh.setStyleSheet("font-size: 12px; color: #a6adc8; margin-top: 5px;")
        control_layout.addWidget(self.lbl_eyebrow_up_thresh)
        self.sld_eyebrow_up = QSlider(Qt.Horizontal)
        self.sld_eyebrow_up.setRange(20, 30)
        self.sld_eyebrow_up.setValue(int(self.worker.eyebrow_up_threshold * 100))
        self.sld_eyebrow_up.valueChanged.connect(self.update_eyebrow_up_thresh)
        control_layout.addWidget(self.sld_eyebrow_up)

        # 5. Eyebrows Down (Cejas Abajo) Slider
        self.lbl_eyebrow_down_thresh = QLabel(f"Umbral Cejas Abajo: {self.worker.eyebrow_down_threshold:.2f}")
        self.lbl_eyebrow_down_thresh.setStyleSheet("font-size: 12px; color: #a6adc8; margin-top: 5px;")
        control_layout.addWidget(self.lbl_eyebrow_down_thresh)
        self.sld_eyebrow_down = QSlider(Qt.Horizontal)
        self.sld_eyebrow_down.setRange(10, 20)
        self.sld_eyebrow_down.setValue(int(self.worker.eyebrow_down_threshold * 100))
        self.sld_eyebrow_down.valueChanged.connect(self.update_eyebrow_down_thresh)
        control_layout.addWidget(self.sld_eyebrow_down)

        control_layout.addStretch()
        
        # Botones de Ayuda y Salida
        self.btn_exit = QPushButton("Salir del Programa")
        self.btn_exit.setStyleSheet("background-color: #89b4fa; color: #11111b; font-weight: bold; padding: 10px; border-radius: 8px;")
        self.btn_exit.clicked.connect(self.close)
        control_layout.addWidget(self.btn_exit)

        # Iniciar Hilo
        self.worker.start()

    def update_ear_thresh(self, val):
        thresh = val / 100.0
        self.worker.ear_threshold = thresh
        self.lbl_ear_thresh.setText(f"Umbral Ojos (EAR): {thresh:.2f}")

    def update_mar_thresh(self, val):
        thresh = val / 100.0
        self.worker.mar_threshold = thresh
        self.lbl_mar_thresh.setText(f"Umbral Boca (MAR): {thresh:.2f}")

    def update_cheek_thresh(self, val):
        thresh = val / 100.0
        self.worker.cheek_threshold = thresh
        self.lbl_cheek_thresh.setText(f"Umbral Mofletes: {thresh:.2f}")

    def update_eyebrow_up_thresh(self, val):
        thresh = val / 100.0
        self.worker.eyebrow_up_threshold = thresh
        self.lbl_eyebrow_up_thresh.setText(f"Umbral Cejas Arriba: {thresh:.2f}")

    def update_eyebrow_down_thresh(self, val):
        thresh = val / 100.0
        self.worker.eyebrow_down_threshold = thresh
        self.lbl_eyebrow_down_thresh.setText(f"Umbral Cejas Abajo: {thresh:.2f}")

    def update_hmi_button_ui(self):
        if self.hmi_status:
            self.btn_hmi.setText("Desactivar HMI (Ratón ON)")
            self.btn_hmi.setStyleSheet("background-color: #a6e3a1; color: #11111b; font-weight: bold; padding: 12px; font-size: 15px; border-radius: 8px;")
        else:
            self.btn_hmi.setText("Activar HMI (Ratón OFF)")
            self.btn_hmi.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 12px; font-size: 15px; border-radius: 8px;")

    def toggle_hmi(self):
        self.hmi_status = not self.hmi_status
        self.worker.set_hmi_active(self.hmi_status)
        self.update_hmi_button_ui()
        
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        estado = "ACTIVADO" if self.hmi_status else "DESACTIVADO"
        print(f"[{timestamp}] [SYS-EVENT]   HMI_STATE       | Control de ratón maestro {estado}.")

    @Slot(np.ndarray)
    def update_frame(self, frame):
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        q_img = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(q_img)
        scaled_pixmap = pixmap.scaled(self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.video_label.setPixmap(scaled_pixmap)

    @Slot(dict)
    def update_telemetry(self, data):
        if "error" in data:
            self.lbl_gaze.setText(f"Error: {data['error']}")
            return

        # Sincronizar el estado del botón HMI si cambió desde el hilo de procesamiento
        if "hmi_active" in data and data["hmi_active"] != self.hmi_status:
            self.hmi_status = data["hmi_active"]
            self.update_hmi_button_ui()

        self.lbl_gaze.setText(f"Mirada: {data['gaze_dir']} (x: {data['nx']:.2f}, y: {data['ny']:.2f})")
        self.lbl_ear.setText(f"EAR: Izq: {data['ear_l']:.2f} | Der: {data['ear_r']:.2f}")
        self.lbl_mar.setText(f"MAR (Boca): {data['mar']:.2f}")
        
        # Cejas
        eb_state = data.get("eyebrows_state", "Normal")
        eb_val = data.get("eyebrows", 0.0)
        self.lbl_eyebrows.setText(f"Cejas: {eb_state} ({eb_val:.2f})")
        
        # Mofletes
        cp_val = data.get("cheek_puff", 0.0)
        cp_status = "Inflados" if cp_val > self.worker.cheek_threshold else "Normal"
        self.lbl_cheeks.setText(f"Mofletes: {cp_status} ({cp_val:.2f})")
        
        self.lbl_tongue.setText(f"Lengua: {data['tongue']}")

    def closeEvent(self, event):
        self.worker.stop()
        event.accept()

def launch_gui(detector, kalman_mouse):
    app = QApplication(sys.argv)
    window = BegiLanDashboard(detector, kalman_mouse)
    window.showMaximized()
    sys.exit(app.exec())
