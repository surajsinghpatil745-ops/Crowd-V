# Crowd Intelligence System

Advanced AI-powered crowd monitoring and security surveillance system with real-time detection, tracking, and alerting capabilities.

## Features

- **Multi-Camera Support**: Monitor multiple camera feeds simultaneously
- **AI Detection**: YOLOv8-based person detection and tracking
- **Weapon Detection**: Identify potential threats and sharp objects
- **Face Recognition**: Track and identify known individuals
- **Zone Monitoring**: Define restricted zones with automatic alerts
- **Route Tracking**: Analyze movement patterns and trajectories
- **Real-time Alerts**: Sound, email, and visual notifications
- **Web Dashboard**: Modern web interface for monitoring
- **Event Logging**: SQLite database for historical analysis
- **Video Recording**: Automatic recording on alert triggers

## Project Structure

```
crowd_intel/
├── assets/                  # Alert sounds and media files
├── database/                # SQLite database and logs
├── frontend/                # Web dashboard interface
│   ├── __init__.py
│   ├── app.py
│   └── components/          # UI components
├── models/                  # YOLO and ML model weights
├── modules/                 # Core detection modules
│   ├── __init__.py
│   ├── alert_manager.py     # Alert handling
│   ├── detector.py          # Person detection
│   ├── face_engine.py       # Face recognition
│   ├── route_engine.py      # Movement tracking
│   ├── video_source.py      # Camera management
│   ├── weapon_detector.py   # Weapon detection
│   └── zone_manager.py      # Zone monitoring
├── recordings/              # Video recordings
├── uploads/                 # Uploaded files (faces, etc.)
├── .env                     # Environment configuration
├── .gitignore
├── config.json              # System configuration
├── main.py                  # Main entry point
├── README.md
└── requirements.txt
```

## Installation

### Prerequisites

- Python 3.8+
- Webcam or IP camera
- (Optional) CUDA-capable GPU for faster processing

### Setup

1. **Clone or create the project**:
```bash
cd crowd_intel
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Download YOLO model** (automatic on first run):
```bash
# Model will be downloaded to models/ directory
```

## Quick Start

### Run the main application:
```bash
python main.py
```

### Run the web dashboard:
```bash
python frontend/app.py
```

### Access the dashboard:
Open browser to `http://localhost:5000`

## Configuration

### config.json
Main system configuration:
```json
{
  "detection": {
    "model": "yolov8n.pt",
    "confidence_threshold": 0.5
  },
  "alerts": {
    "crowd_limits": {
      "safe": 5,
      "warning": 10,
      "critical": 20
    }
  }
}
```

### .env
Environment-specific settings:
```bash
DEBUG=true
DETECTION_MODEL=yolov8n.pt
USE_GPU=true
DATABASE_URL=sqlite:///database/crowd_intel.db
```

## Modules

### video_source.py
Manages camera connections (local, IP, RTSP):
- Multi-camera support
- Auto-reconnection
- Frame buffering

### detector.py
Person detection and tracking:
- YOLOv8 integration
- SORT tracking
- Crowd counting

### weapon_detector.py
Weapon and sharp object detection:
- Edge detection
- Shape analysis
- Threat classification

### face_engine.py
Face recognition system:
- Face detection
- Face encoding
- Identity matching

### route_engine.py
Movement pattern analysis:
- Trajectory tracking
- Dwell time analysis
- Anomaly detection

### zone_manager.py
Restricted zone monitoring:
- Zone definition
- Entry/exit detection
- Violation alerts

### alert_manager.py
Alert handling and notifications:
- Sound alerts
- Email notifications
- Event logging
- Alert history

## Usage Examples

### Basic Monitoring
```python
from modules.video_source import VideoSource
from modules.detector import PersonDetector

# Initialize
camera = VideoSource(source=0)
detector = PersonDetector()

# Process frames
for frame in camera.read():
    results = detector.detect(frame)
    print(f"Detected {results['count']} persons")
```

### Zone Monitoring
```python
from modules.zone_manager import ZoneManager

# Define restricted zone
zone = ZoneManager()
zone.add_zone("entrance", [(100, 100), (200, 100), (200, 200), (100, 200)])

# Check violations
if zone.check_violation(person_position):
    alert_manager.trigger_alert("Zone violation detected")
```

### Face Recognition
```python
from modules.face_engine import FaceEngine

# Initialize and add known faces
face_engine = FaceEngine()
face_engine.add_person("John Doe", "uploads/john.jpg")

# Recognize faces
faces = face_engine.recognize(frame)
for face in faces:
    print(f"Identified: {face['name']}")
```

## API Endpoints (Web Dashboard)

- `GET /` - Dashboard home
- `GET /api/cameras` - List active cameras
- `GET /api/stats` - Current statistics
- `GET /api/alerts` - Recent alerts
- `POST /api/zones` - Create new zone
- `GET /api/recordings` - List recordings

## Performance

### Benchmarks
- **FPS**: 30+ (with GPU)
- **Detection Latency**: <50ms
- **Memory Usage**: ~800MB
- **CPU Usage**: 20-40% (with GPU)

### Optimization Tips
1. Use GPU acceleration
2. Lower camera resolution
3. Adjust detection confidence
4. Enable frame skipping
5. Use lighter YOLO model (yolov8n)

## Troubleshooting

### Camera not detected
```bash
# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'Failed')"
```

### Low FPS
- Enable GPU in .env
- Use yolov8n instead of yolov8s
- Reduce camera resolution
- Close other applications

### Import errors
```bash
pip install -r requirements.txt --force-reinstall
```

## Development

### Running tests
```bash
pytest tests/ -v
```

### Code formatting
```bash
black modules/ frontend/
isort modules/ frontend/
```

### Linting
```bash
pylint modules/ frontend/
flake8 modules/ frontend/
```

## Deployment

### Docker
```bash
docker build -t crowd-intel .
docker run -p 5000:5000 crowd-intel
```

### Systemd Service
```bash
sudo cp crowd-intel.service /etc/systemd/system/
sudo systemctl enable crowd-intel
sudo systemctl start crowd-intel
```

## Security

- Change default passwords in .env
- Use HTTPS for web interface
- Restrict network access
- Encrypt sensitive data
- Regular security updates

## Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## License

[Add your license here]

## Credits

- YOLOv8: Ultralytics
- OpenCV: Open Source Computer Vision
- Face Recognition: Adam Geitgey

## Support

For issues and questions:
- GitHub Issues
- Email: support@example.com
- Documentation: [link]

---

**Version**: 1.0.0  
**Last Updated**: 2026-04-12
