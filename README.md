# BegiLan: Biomedical Human-Machine Interface (HMI) for Hands-Free OS Control

[![Python Version](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/downloads/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-FaceMesh-green.svg)](https://google.github.io/mediapipe/solutions/face_mesh.html)
[![OpenCV](https://img.shields.io/badge/OpenCV-Enabled-orange.svg)](https://opencv.org/)
[![FDA-Compliant Design](https://img.shields.io/badge/Design-Medical_Device-red.svg)](#)

BegiLan is an advanced, high-precision biomedical Human-Machine Interface (HMI) designed to restore digital autonomy to individuals with severe motor disabilities (such as Amyotrophic Lateral Sclerosis (ALS), tetraplegia, or advanced neuromuscular disorders). By utilizing high-speed topology estimation and computer vision, BegiLan translates involuntary and voluntary facial/ocular movements into system-level OS commands, effectively replacing a hardware mouse and keyboard.

---

## 🌟 Key Features

### 1. Dual-Iris Gaze Mapping (Cursor Control)
- **Mathematical Modeling**: Computes the coordinates of the user's gaze by tracking both pupils relative to the anatomical bounding box of the eyes.
- **Dual-Eye Averaging**: Averages the coordinate output of both eyes to double the precision and reduce optical noise.
- **Sensitivity Expansion**: Linearly scales the restricted biological range of the iris (the pupil physically moves only ~30% of the eye's width) to map to the full width and height of the desktop screen ($1920 \times 1080$ or custom).

### 2. Stochastic Jitter Suppression (2D Kalman Filter)
- **Nystagmus & Camera Noise Filtering**: Integrates a Newtonian linear estimator modeling a 4D state vector $[x, y, v_x, v_y]^T$.
- **High-Dampening Tuning**: Configured with strict covariance matrices (`process_noise=1e-5`, `measurement_noise=1.5`) to eliminate pixel jitter when looking at a fixed point, maintaining mouse stability without sacrificing user-friendly latency.

### 3. Integrated Facial Gesture Interface (Mouse Events)
- **Left Click**: Triggered by a voluntary left-eye blink (Eye Aspect Ratio, `EAR_L < ear_threshold`).
- **Right Click**: Triggered by a voluntary right-eye blink (`EAR_R < ear_threshold`).
- **Double Click**: Coordinated double-eye blink.
- **Drag & Drop / Drag Hold**: Triggered by mouth opening (Mouth Aspect Ratio, `MAR > mar_threshold`). Simulates holding down the left mouse button, releasing it immediately when the mouth closes.

### 4. Advanced Clinical Gestures (Navigation & Pause)
- **Scroll Up/Down**: Triggered by raising or lowering/furrowing your eyebrows (`avg_eyebrow` relative to upper and lower thresholds).
- **HMI Toggle (Pause/Resume)**: Triggered by puffing your cheeks (`cheek_puff > cheek_threshold`). Offers a hands-free method to pause the pointer mapping for eye rest.

### 5. Hybrid Color-Landmark Tongue Gesture Sensor
- **HSV Space Segmentation**: Isolates the pink/red mucocutaneous tones of the tongue, ignoring dark intraoral shadows.
- **Anatomical Boundary Validation**: Eliminates false positives (gums, teeth, throat) by verifying that the tongue centroid geometrically crosses below the coordinate of the lower lip boundary (MediaPipe Landmark 14).
- **Directional Gesturing**: Detects if the tongue points Left, Right, Up, Down, or Center, enabling secondary directional actions.

### 6. PySide6 Clinical HMI Dashboard & Failsafe
- **Real-Time Calibration**: Features clinical sliders for EAR, MAR, Cheek Puff, and Eyebrow thresholds, allowing dynamic calibration tailored to the patient's physiology.
- **Emergency Release**: Built-in failsafe (`pyautogui.FAILSAFE = True`) that instantly disconnects eye-control if a physical mouse is dragged to any screen corner.

---

## 📂 Repository Structure

```
BegiLan/
├── README.md                           # General documentation and startup guide
├── .gitignore                          # Standard git excludes
├── docs/                               # Scientific and technical specification papers
│   ├── 00_INDEX.md                     # Documentation Index
│   ├── 01_ARQUITECTURA_Y_DAM.md        # System Architecture & Technical Specifications
│   ├── 02_MATEMATICAS_Y_VISION_COMPUTACIONAL.md  # Computer Vision & Anthropometry
│   ├── 03_FILTROS_ESTOCASTICOS_Y_CONTROL_OS.md   # Signal Processing & Kalman Filter
│   ├── 04_MAML_Y_META_APRENDIZAJE.md   # Few-Shot Learning & Adaptability (Theoretical)
│   ├── 05_INTEGRACION_BIOSENSE_IOMT.md # Telemedicine & Clinical IoMT Integration
│   ├── 06_NORMATIVAS_CLINICAS_Y_SOFTWARE_MEDICO.md # Compliance: IEC 62304 / ISO 14971
│   ├── 07_REQUISITOS_HARDWARE_Y_SISTEMA.md       # Hardware Requirements
│   ├── 08_METODOLOGIA_TESTING_Y_QA.md  # Quality Assurance & Testing Benchmarks
│   ├── 09_PLAN_IMPLEMENTACION_INICIAL.md         # Roadmaps and Initial Sprints
│   ├── 10_BIBLIOGRAFIA_Y_REFERENCIAS.md # Literature & Clinical Citations
│   └── 11_HMI_Mouse_Integration.md     # PyAutoGUI HMI Integration
└── src/
    └── backend/
        ├── main.py                     # Execution engine and worker runner
        ├── gui.py                      # PySide6 Clinical HMI Dashboard UI
        ├── requirements.txt            # System dependencies
        └── core/
            ├── vision.py               # Biometric tracking algorithms (MediaPipe/HSV)
            └── filters.py              # 2D Kalman Filter
```

---

## 🚀 Installation & Execution

### 1. Prerequisites
- Python 3.10.x
- A standard HD USB webcam (30 FPS, 720p or 1080p recommended)

### 2. Installation
Clone the repository and install the dependencies in a virtual environment:

```powershell
# Navigate to the backend directory
cd src/backend

# Create the virtual environment
python -m venv venv310

# Activate the virtual environment
.\venv310\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### 3. Execution
Run the execution engine from the root folder using the launcher batch script:

```powershell
.\run_begilan.bat
```

*(Alternatively, activate your environment and run `python src/backend/main.py`)*

### 4. Interactive Testing & Calibration Workflow
1. When the dashboard window opens, you will see a real-time mirror-like camera feed. Your irises, eyebrows, mouth, and cheeks will be tracked.
2. The control panel on the right displays real-time telemetry metrics: EAR, MAR, Gaze Direction, Eyebrow elevation, Cheek puff, and Tongue status.
3. Click the **"Activar HMI"** button to start OS control (or puff your cheeks).
4. Move your eyes to control the mouse cursor.
5. **Calibrate Gestures:** Use the sliders in the **"CALIBRACIÓN DE UMBRALES"** panel to adjust sensitivities:
   * **EAR (Ojos):** Adjust for winking trigger (lower values = harder wink required).
   * **MAR (Boca):** Adjust for mouth drag-and-drop trigger (higher values = wider mouth required).
   * **Mofletes (Cheeks):** Adjust for HMI pause/resume trigger (higher values = harder puff required).
   * **Cejas (Eyebrows):** Adjust for scroll-up (upper threshold) and scroll-down (lower threshold).
6. **Failsafe**: If you lose control or need to stop, drag your hand mouse quickly to any corner of the screen to automatically lock the HMI driver.

---

## 🔬 Scientific and Regulatory Background
The development of BegiLan is backed by academic research in Human-Computer Interaction (HCI) and complies with software standards for medical devices:
- **IEC 62304**: Medical Device Software – Software Life Cycle Processes (Class A/B).
- **ISO 14971**: Application of Risk Management to Medical Devices.
- **Anthropometric Scaling**: Modeled around the human adult iris diameter constant ($11.7 \pm 0.5 \text{ mm}$) to estimate physical depth.
- **Stochastic Control**: Leverages Moore-Penrose matrix pseudoinverses and Kalman state estimations to optimize trajectory smoothing.
