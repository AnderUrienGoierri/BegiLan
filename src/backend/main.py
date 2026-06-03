import os
import sys
import threading
import warnings
import traceback

# --- 1. Filtro Profesional de Stderr a nivel de Sistema Operativo ---
# Intercepta los logs C++ de las librerías dinámicas (DLL/SO) para limpiar
# advertencias inofensivas de MediaPipe sin enmascarar errores de Python.
def setup_biomedical_logger():
    try:
        fd_out, fd_in = os.pipe()
        original_stderr_fd = os.dup(sys.stderr.fileno())
        os.dup2(fd_in, sys.stderr.fileno())
        
        def stderr_reader():
            with os.fdopen(fd_out, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    # Filtro exacto de señales inofensivas de MediaPipe/TF-Lite
                    if "inference_feedback_manager" in line or "absl::InitializeLog" in line:
                        continue
                    # Cualquier otra cosa nativa pasa a la consola.
                    os.write(original_stderr_fd, line.encode('utf-8', errors='ignore'))
                    
        reader_thread = threading.Thread(target=stderr_reader, daemon=True)
        reader_thread.start()

        # Evitar que el hilo demonio muera antes de imprimir una excepción de Python
        def custom_excepthook(exc_type, exc_value, exc_traceback):
            lines = traceback.format_exception(exc_type, exc_value, exc_traceback)
            os.write(original_stderr_fd, "".join(lines).encode('utf-8', errors='ignore'))
            sys.__excepthook__(exc_type, exc_value, exc_traceback)

        sys.excepthook = custom_excepthook

    except Exception as e:
        pass

setup_biomedical_logger()

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.vision import FaceMeshDetector
from core.filters import KalmanFilter2D

# Importar la Interfaz Clínica Avanzada (Sprint 5)
from gui import launch_gui

def main():
    print("[INFO] Inicializando Motor BegiLan Fase 5 (Frontend UI Multihilo)...")
    
    # Inicialización del Backend Analítico
    detector = FaceMeshDetector(max_faces=1)
    
    # Filtro Dinámico de Kalman inicializado con parámetros base.
    # El archivo filters.py ahora se auto-ajusta (Aceleración de Puntero)
    kalman_mouse = KalmanFilter2D(process_noise=1e-5, measurement_noise=15.0)

    # Lanzar la aplicación con la arquitectura Multihilo MVC
    launch_gui(detector, kalman_mouse)

if __name__ == "__main__":
    main()
