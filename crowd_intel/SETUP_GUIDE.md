# Crowd Intelligence System - Setup Guide

## ✅ Project Structure Created Successfully!

Your project skeleton is now complete and matches the required structure exactly.

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Navigate to Project
```bash
cd crowd_intel
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Verify Installation
```bash
python main.py
```

You should see: `Crowd Intelligence System - Starting...`

---

## 📁 What's Been Created

### ✓ All Directories
- `assets/` - For alert sounds (add .wav files here)
- `database/` - SQLite database will be created here
- `frontend/` - Web dashboard code
- `frontend/components/` - UI components
- `models/` - YOLO models (auto-downloaded)
- `modules/` - Core detection modules
- `recordings/` - Video recordings saved here
- `uploads/` - Face images and uploads

### ✓ All Configuration Files
- `.env` - Environment variables (edit this!)
- `.gitignore` - Git ignore rules
- `config.json` - System configuration
- `requirements.txt` - Python dependencies

### ✓ All Module Files
- `modules/video_source.py` - Camera management
- `modules/detector.py` - Person detection
- `modules/zone_manager.py` - Zone monitoring
- `modules/weapon_detector.py` - Weapon detection
- `modules/face_engine.py` - Face recognition
- `modules/route_engine.py` - Movement tracking
- `modules/alert_manager.py` - Alert handling

### ✓ Application Files
- `main.py` - Main entry point
- `frontend/app.py` - Web dashboard
- `README.md` - Full documentation

---

## 🔧 Configuration

### 1. Edit .env File
```bash
# Open in your editor
notepad .env  # Windows
nano .env     # Linux
```

Key settings to configure:
```bash
DEBUG=true
DETECTION_MODEL=yolov8n.pt
USE_GPU=true  # Set to false if no GPU
DEFAULT_CAMERA=0  # Your camera index
```

### 2. Edit config.json
```json
{
  "alerts": {
    "crowd_limits": {
      "safe": 5,      # Adjust for your use case
      "warning": 10,
      "critical": 20
    }
  }
}
```

---

## 📦 Installing Dependencies

### Core Dependencies (Required)
```bash
pip install opencv-python numpy pillow ultralytics torch
```

### Optional Dependencies
```bash
# Face recognition (optional)
pip install face-recognition dlib

# Web dashboard (optional)
pip install flask streamlit

# All at once
pip install -r requirements.txt
```

### GPU Support (Recommended)
```bash
# CUDA 11.8
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

---

## 🎯 Development Roadmap

### Phase 1: Core Functionality (Week 1)
1. **Implement video_source.py**
   - Camera connection
   - Frame reading
   - Multi-camera support

2. **Implement detector.py**
   - YOLO integration
   - Person detection
   - Tracking

3. **Implement alert_manager.py**
   - Sound alerts
   - Logging
   - Database storage

### Phase 2: Advanced Features (Week 2)
4. **Implement weapon_detector.py**
   - Sharp object detection
   - Threat classification

5. **Implement zone_manager.py**
   - Zone definition
   - Violation detection

6. **Implement route_engine.py**
   - Movement tracking
   - Pattern analysis

### Phase 3: Recognition (Week 3)
7. **Implement face_engine.py**
   - Face detection
   - Face recognition
   - Identity matching

### Phase 4: Interface (Week 4)
8. **Implement frontend/app.py**
   - Web dashboard
   - Live feed display
   - Statistics panel

---

## 💻 Module Implementation Templates

### video_source.py Template
```python
import cv2

class VideoSource:
    def __init__(self, source=0):
        self.cap = cv2.VideoCapture(source)
        
    def read(self):
        ret, frame = self.cap.read()
        return frame if ret else None
        
    def release(self):
        self.cap.release()
```

### detector.py Template
```python
from ultralytics import YOLO

class PersonDetector:
    def __init__(self, model_path='yolov8n.pt'):
        self.model = YOLO(model_path)
        
    def detect(self, frame):
        results = self.model(frame)
        return results
```

### alert_manager.py Template
```python
import winsound
import logging

class AlertManager:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def trigger_alert(self, message):
        self.logger.warning(message)
        winsound.Beep(1000, 300)
```

---

## 🧪 Testing Your Setup

### Test 1: Camera Access
```python
import cv2
cap = cv2.VideoCapture(0)
print("Camera OK" if cap.isOpened() else "Camera Failed")
cap.release()
```

### Test 2: YOLO Model
```python
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
print("YOLO OK")
```

### Test 3: Module Imports
```python
import modules
print("Modules OK")
```

---

## 📊 Project Statistics

- **Total Files**: 16
- **Python Modules**: 8
- **Configuration Files**: 4
- **Documentation Files**: 4
- **Directories**: 8

---

## 🔍 Verification Checklist

Run these commands to verify everything:

```bash
# 1. Check structure
tree /F /A

# 2. Verify Python syntax
python -m py_compile modules/*.py

# 3. Check imports
python -c "import modules; print('OK')"

# 4. Test main
python main.py

# 5. Check dependencies
pip list | grep -E "opencv|torch|ultralytics"
```

---

## 🐛 Troubleshooting

### Issue: Camera not found
```bash
# List available cameras
python -c "import cv2; [print(f'Camera {i}: {cv2.VideoCapture(i).isOpened()}') for i in range(5)]"
```

### Issue: YOLO model not downloading
```bash
# Manual download
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

### Issue: Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: GPU not detected
```bash
# Check CUDA
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
```

---

## 📚 Additional Resources

### Documentation
- Full README: `README.md`
- Structure Verification: `PROJECT_STRUCTURE.md`
- This Guide: `SETUP_GUIDE.md`

### External Resources
- [YOLOv8 Docs](https://docs.ultralytics.com/)
- [OpenCV Docs](https://docs.opencv.org/)
- [Flask Docs](https://flask.palletsprojects.com/)

---

## 🎉 You're Ready!

Your project structure is complete and ready for development. Start by implementing the core modules in the order suggested above.

### Next Commands:
```bash
# Start coding
code .  # Open in VS Code

# Or
python main.py  # Run the application
```

---

**Status**: ✅ Setup Complete  
**Date**: 2026-04-12  
**Version**: 1.0.0

Happy Coding! 🚀
