# 🚀 Quick Start Guide

## Crowd Intelligence System

### Prerequisites
✅ Python 3.12 installed  
✅ Virtual environment created (`venv_gpu`)  
✅ All dependencies installed  
✅ YOLO model downloaded (`yolov8s.pt`)

---

## 🎯 Running the Application

### Option 1: Desktop Application (OpenCV)

**Best for**: Testing, development, single camera monitoring

```bash
# 1. Navigate to project directory
cd crowd_intel

# 2. Activate virtual environment
venv_gpu\Scripts\activate

# 3. Run the application
python main.py
```

**Controls:**
- `q` - Quit application
- `s` - Save screenshot
- `a` - View alerts

---

### Option 2: Web Interface (Streamlit)

**Best for**: Remote monitoring, multiple users, better UI

```bash
# 1. Navigate to project directory
cd crowd_intel

# 2. Activate virtual environment
venv_gpu\Scripts\activate

# 3. Run web interface
streamlit run frontend/app.py
```

**Access**: Opens automatically in browser at `http://localhost:8501`

---

## 📹 Camera Setup

### Using Webcam
- Default camera ID: `0`
- Change in `.env`: `DEFAULT_CAMERA=0`

### Using External Camera
- USB Camera: Usually ID `1` or `2`
- IP Camera: Use RTSP URL instead of ID

### Using Video File
```python
# In main.py, change:
video_source = VideoSource("path/to/video.mp4", resolution)
```

---

## ⚙️ Configuration

### Edit `config.json`

```json
{
  "detection": {
    "model": "yolov8s.pt",           // Model file
    "confidence_threshold": 0.5,      // Detection confidence
    "use_gpu": false                  // GPU usage
  },
  "cameras": {
    "default_resolution": [640, 480], // Camera resolution
    "fps": 30                         // Target FPS
  },
  "alerts": {
    "crowd_limits": {
      "safe": 5,        // Safe: 0-5 persons
      "warning": 10,    // Warning: 6-10 persons
      "critical": 20    // Critical: 11+ persons
    }
  }
}
```

### Edit `.env`

```bash
# Camera
DEFAULT_CAMERA=0

# Detection
DETECTION_MODEL=yolov8s.pt
CONFIDENCE_THRESHOLD=0.5
USE_GPU=false

# Alerts
ENABLE_SOUND_ALERTS=true
ENABLE_EMAIL_ALERTS=false
```

---

## 🧪 Testing

### Test Installation
```bash
python test_setup.py
```

### Test Detection Only
```python
from modules.detector import PersonDetector
import cv2

detector = PersonDetector()
detector.load_model()

# Test with webcam
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
detections, annotated = detector.detect(frame)
print(f"Detected {len(detections)} persons")
```

---

## 📊 Features

### ✅ Implemented
- Real-time person detection
- Crowd counting
- Alert system (3 levels)
- Live video display
- FPS monitoring
- Screenshot capture
- Alert logging
- Web interface
- Desktop application

### 🚧 To Be Implemented
- Zone monitoring
- Weapon detection
- Face recognition
- Path tracking
- Email notifications
- Sound alerts
- Database storage
- Multi-camera support

---

## 🎨 Customization

### Change Detection Model

**Faster (lower accuracy):**
```json
"model": "yolov8n.pt"  // Nano - 6 MB
```

**Better accuracy (slower):**
```json
"model": "yolov8m.pt"  // Medium - 52 MB
"model": "yolov8l.pt"  // Large - 87 MB
```

### Adjust Crowd Limits

For smaller spaces:
```json
"crowd_limits": {
  "safe": 3,
  "warning": 5,
  "critical": 8
}
```

For larger spaces:
```json
"crowd_limits": {
  "safe": 20,
  "warning": 50,
  "critical": 100
}
```

### Change Resolution

Lower resolution (faster):
```json
"default_resolution": [320, 240]
```

Higher resolution (better quality):
```json
"default_resolution": [1280, 720]
```

---

## 🐛 Troubleshooting

### Camera Not Working
```bash
# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Failed')"
```

### Low FPS
- Reduce resolution in `config.json`
- Use smaller model (`yolov8n.pt`)
- Lower confidence threshold
- Close other applications

### Detection Not Working
```bash
# Verify model
python -c "from ultralytics import YOLO; YOLO('yolov8s.pt')"
```

### Web Interface Not Loading
```bash
# Check if port is available
netstat -an | findstr 8501

# Use different port
streamlit run frontend/app.py --server.port 8502
```

---

## 📈 Performance Tips

### For Better Speed
1. Use `yolov8n.pt` (nano model)
2. Lower resolution: `[320, 240]`
3. Increase confidence threshold: `0.6`
4. Reduce FPS: `15`

### For Better Accuracy
1. Use `yolov8m.pt` or `yolov8l.pt`
2. Higher resolution: `[1280, 720]`
3. Lower confidence threshold: `0.3`
4. Better lighting conditions

---

## 📝 Examples

### Example 1: Monitor Store Entrance
```json
{
  "cameras": {"default_resolution": [640, 480]},
  "alerts": {
    "crowd_limits": {"safe": 5, "warning": 10, "critical": 15}
  }
}
```

### Example 2: Monitor Large Hall
```json
{
  "cameras": {"default_resolution": [1280, 720]},
  "alerts": {
    "crowd_limits": {"safe": 50, "warning": 100, "critical": 150}
  }
}
```

### Example 3: High-Speed Monitoring
```json
{
  "detection": {"model": "yolov8n.pt"},
  "cameras": {"default_resolution": [320, 240], "fps": 60}
}
```

---

## 🆘 Support

### Check Logs
```bash
# Alert logs
type database\alerts.log

# Application logs (if running)
# Check console output
```

### Re-run Setup Test
```bash
python test_setup.py
```

### Verify Installation
```bash
pip list | findstr "opencv torch ultralytics"
```

---

## 🎓 Next Steps

1. **Test with your camera**: Run `python main.py`
2. **Adjust settings**: Edit `config.json` for your needs
3. **Try web interface**: Run `streamlit run frontend/app.py`
4. **Monitor alerts**: Check `database/alerts.log`
5. **Customize**: Modify code in `modules/` folder

---

**Ready to start? Run:**
```bash
cd crowd_intel
venv_gpu\Scripts\activate
python main.py
```

**Or for web interface:**
```bash
streamlit run frontend/app.py
```

---

**Enjoy your Crowd Intelligence System! 👥🎥**
