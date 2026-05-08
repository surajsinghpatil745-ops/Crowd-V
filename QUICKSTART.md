# Quick Start Guide - Secura Vision Pro

Get up and running in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- Webcam or IP camera
- Windows/Linux/macOS

## Installation

### Option 1: Automated Setup (Recommended)

```bash
# Clone or download the project
cd secura-vision-pro

# Run setup script
python setup.py
```

### Option 2: Manual Setup

```bash
# Install dependencies
pip install -r requirements.txt

# (Optional) Install SORT tracker
pip install git+https://github.com/abewley/sort.git

# Create recordings directory
mkdir recordings
```

## Running the Application

### Tkinter UI (Lightweight)
```bash
python app.py
```

### DearPyGUI UI (Advanced Features)
```bash
python app_dpg.py
```

## First Time Setup

1. **Camera Selection**
   - Click the "📷 CAMERA" button
   - Select "Camera 0" (default webcam)
   - Click to confirm

2. **Adjust Settings**
   - Use ↑/↓ arrow keys to adjust sharp angle threshold
   - Press 'R' to reset to defaults

3. **Start Monitoring**
   - The feed will start automatically
   - Watch the analytics panel for detection stats

## Using IP Camera (Phone Camera)

1. **Install Camera App on Phone**
   - Android: "IP Webcam" from Play Store
   - iPhone: "Alfred Camera" from App Store

2. **Start Camera Server**
   - Open the app
   - Tap "Start Server"
   - Note the IP address (e.g., http://192.168.1.100:8080)

3. **Connect in Secura Vision**
   - Click "📷 CAMERA" button
   - Enter URL: `http://192.168.1.100:8080/video`
   - Click "Connect to IP Camera"

## Recording Video

1. Click "● RECORD" button to start
2. Recording saves to `recording_YYYYMMDD_HHMMSS.avi`
3. Click "● STOP RECORDING" to finish

## Understanding the Interface

### Detection Colors
- **Green**: Full body detected
- **Blue**: Face detected
- **Light Blue**: Upper body
- **Yellow**: Lower body
- **Red**: Sharp object detected

### Crowd Levels
- **Green** (≤3): Safe
- **Orange** (4-5): Caution
- **Red** (6-10): Warning
- **Pink** (11+): Critical

### Analytics Panel
- **Ring Meters**: Visual person count
- **Stats**: Detailed detection counts
- **Alert Log**: Recent events

## Troubleshooting

### Camera Not Working
```bash
# Test camera access
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Failed')"
```

### Low FPS
- Close other applications
- Use smaller YOLO model (yolov8n)
- Enable GPU if available

### YOLO Not Loading
```bash
# Reinstall ultralytics
pip install --upgrade ultralytics

# Test YOLO
python -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt'); print('YOLO OK')"
```

### Import Errors
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
```

## Configuration

Edit `config.json` to customize:

```json
{
  "sharp_angle_threshold": 35,
  "crowd_limits": {
    "safe": 3,
    "caution": 5,
    "warning": 10
  },
  "detection_model": "yolo"
}
```

## Keyboard Shortcuts

- **↑**: Increase sharp angle threshold
- **↓**: Decrease sharp angle threshold
- **R**: Reset configuration

## Performance Tips

1. **For Better Speed**:
   - Use `yolov8n.pt` (nano model)
   - Lower camera resolution
   - Enable GPU acceleration

2. **For Better Accuracy**:
   - Use `yolov8s.pt` (small model)
   - Higher camera resolution
   - Adjust detection thresholds

3. **For Multiple Cameras**:
   - Use GPU if available
   - Lower resolution per camera
   - Consider frame skipping

## Next Steps

- Read full [README.md](README.md) for detailed documentation
- Check [IMPROVEMENTS.md](IMPROVEMENTS.md) for advanced features
- Run tests: `python test_detection.py`

## Getting Help

- Check logs: `secura_vision.log`
- Review error messages in terminal
- Verify camera permissions
- Ensure network connectivity for IP cameras

## Common Use Cases

### Home Security
```json
{
  "crowd_limits": {"safe": 2, "caution": 3, "warning": 5},
  "sharp_angle_threshold": 30
}
```

### Office Monitoring
```json
{
  "crowd_limits": {"safe": 10, "caution": 20, "warning": 30},
  "sharp_angle_threshold": 35
}
```

### Event Security
```json
{
  "crowd_limits": {"safe": 50, "caution": 100, "warning": 150},
  "sharp_angle_threshold": 40
}
```

---

**Need more help?** See the full documentation in README.md
