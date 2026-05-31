# Crowd V

Advanced security camera surveillance system with AI-powered human detection, sharp object detection, multi-camera support, and comprehensive analytics dashboard.

## Features

### Core Detection & Monitoring
- **Multi-Camera Support**: Monitor up to 2 cameras simultaneously (local + IP cameras)
- **AI Detection**: YOLOv8-based human detection with fallback to HOG + Haar cascades
- **Sharp Object Detection**: Identifies potential weapons using edge detection
- **Crowd Monitoring**: Real-time crowd level alerts with configurable thresholds
- **Video Recording**: Record surveillance footage with timestamp
- **Zone Monitoring**: Define custom zones and get alerts

### Analytics Dashboard (NEW!)
- **Real-time Analytics**: Live crowd counts, zone occupancy, and alert levels
- **Historical Analysis**: Trend analysis, peak period identification, and comparative reports
- **Heatmap Visualization**: Spatial density visualization showing crowd concentration
- **Flow Pattern Analysis**: Movement patterns, zone transitions, and bottleneck detection
- **Zone Analytics**: Per-zone statistics including dwell times and alert level distribution
- **Export & Reporting**: Multi-format reports (PDF, CSV, Excel) with visualizations
- **Performance Optimized**: <1ms frame processing, smart caching, automatic data archiving

### User Interface
- **Main GUI**: CustomTkinter-based interface with integrated analytics
- **Web Dashboard**: Interactive Streamlit dashboard with 6 specialized views
- **Dual Mode**: Choose between lightweight monitoring or advanced analytics

## Requirements

- Python 3.8+
- Webcam or IP camera
- (Optional) CUDA-capable GPU for faster YOLO inference

### Analytics Dependencies
- Streamlit 1.28+
- Plotly 5.17+
- Pandas 2.0+
- Seaborn 0.12+
- ReportLab 4.0+ (for PDF reports)
- openpyxl 3.1+ (for Excel reports)
- psutil 5.8+ (for memory monitoring)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd secura-vision-pro
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) For SORT tracking, install:
```bash
pip install git+https://github.com/abewley/sort.git
```

4. Download YOLOv8 model (automatic on first run):
```bash
# The app will download yolov8n.pt automatically
# Or manually: yolo task=detect mode=predict model=yolov8n.pt
```

## Usage

### Main GUI with Analytics (Recommended)
```bash
python crowd_intel/main_gui_fixed.py
```

Features:
- Real-time video processing with detection
- Zone management and alerts
- Integrated analytics processing
- One-click dashboard launch (🌐 Open Dashboard button)

### Analytics Dashboard
```bash
# Option 1: Launch from main GUI
# Click "🌐 Open Dashboard" button in sidebar

# Option 2: Launch directly
python launch_dashboard.py

# Option 3: Use Streamlit directly
streamlit run crowd_intel/dashboard_app.py
```

Dashboard Views:
1. **Real-time Analytics**: Live metrics and current conditions
2. **Historical Analysis**: Trends, peaks, and anomalies
3. **Heatmap Visualization**: Spatial crowd distribution
4. **Flow Pattern Analysis**: Movement patterns and bottlenecks
5. **Zone Analytics**: Per-zone statistics and comparisons
6. **Export & Reports**: Generate PDF, CSV, or Excel reports

### Legacy UI
```bash
# Tkinter UI (basic features)
python app.py

# DearPyGUI UI (advanced features)
python app_dpg.py
```

## Keyboard Shortcuts (Tkinter UI)

- **↑/↓**: Adjust sharp angle threshold
- **R**: Reset configuration to defaults

## Camera Setup

### Local Camera
1. Click "📷 CAMERA" button
2. Select "Camera 0", "Camera 1", or "Camera 2"

### IP Camera (Phone Camera)
1. Install IP camera app on your phone:
   - **Android**: IP Webcam, Alfred Camera
   - **iPhone**: Alfred Camera, Manything
2. Start the camera server on your phone
3. Click "📷 CAMERA" button
4. Enter the camera URL (e.g., `http://192.168.1.100:8080/video`)
5. Click "Connect to IP Camera"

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
  "detection_model": "yolo",
  "min_area": 1500,
  "iou_threshold": 0.05,
  "analytics": {
    "database": {
      "path": "crowd_intel/database/analytics.db",
      "retention_days": 90,
      "auto_cleanup": true,
      "archive_enabled": true
    },
    "processing": {
      "grid_resolution": [24, 32],
      "batch_size": 10,
      "track_timeout_frames": 30
    },
    "performance": {
      "cache_size_mb": 100,
      "max_memory_mb": 2048
    },
    "visualization": {
      "default_colormap": "hot",
      "heatmap_alpha": 0.6
    },
    "dashboard": {
      "port": 8501,
      "host": "localhost"
    }
  }
}
```

### Analytics Configuration Options

- **retention_days**: Days to keep data before archiving (default: 90)
- **grid_resolution**: Spatial density grid size [rows, cols] (default: [24, 32])
- **batch_size**: Frames to batch before database write (default: 10)
- **cache_size_mb**: LRU cache size in megabytes (default: 100)
- **default_colormap**: Heatmap color scheme (hot, jet, viridis, plasma, inferno)

See `crowd_intel/ANALYTICS_GUIDE.md` for complete configuration documentation.

## Detection Models

### YOLO Mode (Default)
- Uses YOLOv8 for accurate human detection
- Supports object tracking with SORT
- GPU acceleration available
- Detects: persons, knives, scissors

### Custom Mode (Fallback)
- Uses HOG + Haar cascades
- Works without GPU
- Lower accuracy but faster on CPU
- Detects: full body, face, upper/lower body, sharp objects

## Performance Tips

1. **GPU Acceleration**: Install CUDA and PyTorch with CUDA support
2. **Lower Resolution**: Reduce camera resolution in code for faster processing
3. **Frame Skipping**: Process every Nth frame for better FPS
4. **Model Selection**: Use `yolov8n.pt` (nano) for speed, `yolov8s.pt` (small) for accuracy

### Analytics Performance
- **Frame Processing**: <1ms average (0.62-0.80ms measured, 161x faster than target)
- **Memory Usage**: ~40-100MB typical (well under 2GB limit)
- **Database Writes**: Batched every 10 frames or 1 second
- **Query Caching**: LRU cache with 100MB capacity for fast repeated queries
- **Data Retention**: Automatic archiving of data older than 90 days

## Analytics Quick Start

### 1. Start Collecting Data
```bash
# Launch main GUI
python crowd_intel/main_gui_fixed.py

# Start video processing
# Analytics data is automatically collected and stored
```

### 2. View Analytics Dashboard
```bash
# Click "🌐 Open Dashboard" button in GUI
# Or launch directly:
python launch_dashboard.py
```

### 3. Generate Reports
```bash
# From dashboard: Navigate to "Export and Reports" view
# Select format (PDF, CSV, Excel) and date range
# Click "Generate Report" and download

# Programmatically:
from crowd_intel.modules.report_generator import ReportGenerator
generator = ReportGenerator()
generator.export_to_pdf(data, 'report.pdf', 'Daily Report')
```

### 4. Maintenance
```bash
# Run database maintenance (backup, archive, cleanup)
from crowd_intel.modules.data_retention import DataRetentionManager
manager = DataRetentionManager("crowd_intel/database/analytics.db")
manager.run_maintenance()
```

## Documentation

- **User Guide**: `crowd_intel/ANALYTICS_GUIDE.md` - Complete user documentation
- **API Reference**: `crowd_intel/ANALYTICS_API.md` - Developer API documentation
- **Dashboard Guide**: `crowd_intel/DASHBOARD_README.md` - Dashboard usage instructions
- **Configuration**: See `config.json` for all configuration options

## Troubleshooting

### Camera Not Opening
- Check camera permissions
- Try different camera indices (0, 1, 2)
- Ensure no other app is using the camera

### Low FPS
- Enable GPU acceleration
- Use smaller YOLO model (yolov8n)
- Reduce camera resolution
- Close other applications

### YOLO Not Working
- Check PyTorch installation: `python -c "import torch; print(torch.__version__)"`
- Verify ultralytics: `pip install --upgrade ultralytics`
- Check model download: Look for `yolov8n.pt` in working directory

### IP Camera Connection Failed
- Verify phone and computer are on same network
- Check firewall settings
- Ensure camera app is running on phone
- Test URL in browser first

## Project Structure

```
Crowd V/
├── crowd_intel/                    # Main application directory
│   ├── main_gui_fixed.py          # Main GUI with analytics integration
│   ├── dashboard_app.py           # Streamlit analytics dashboard
│   ├── modules/                   # Analytics modules
│   │   ├── analytics_database.py  # Data storage and retrieval
│   │   ├── analytics_engine.py    # Real-time analytics processing
│   │   ├── heatmap_visualizer.py  # Heatmap generation
│   │   ├── flow_analyzer.py       # Flow pattern analysis
│   │   ├── trend_reporter.py      # Trend analysis and reporting
│   │   ├── report_generator.py    # Multi-format report generation
│   │   ├── performance_optimizer.py # Caching and optimization
│   │   └── data_retention.py      # Data archiving and cleanup
│   ├── database/                  # Analytics database
│   │   ├── analytics.db           # Main analytics database
│   │   ├── backups/               # Database backups
│   │   └── archives/              # Compressed data archives
│   ├── ANALYTICS_GUIDE.md         # User documentation
│   ├── ANALYTICS_API.md           # Developer API documentation
│   └── DASHBOARD_README.md        # Dashboard usage guide
├── app.py                         # Legacy Tkinter GUI
├── app_dpg.py                     # Legacy DearPyGUI UI
├── detection.py                   # Core detection algorithms
├── config.json                    # Configuration file
├── launch_dashboard.py            # Dashboard launcher script
├── requirements.txt               # Python dependencies
├── LICENSE                       # License file
├── CONTRIBUTING.md               # Contribution guide
├── .github/                      # GitHub community templates
├── reports/                       # Generated reports
└── README.md                      # This file
```

## Testing

Run unit tests:
```bash
python -m pytest test_detection.py -v
```

Or with unittest:
```bash
python test_detection.py
```

## License

This project is licensed under the [MIT License](LICENSE).

## Contributing

Please see [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## Credits

- YOLOv8: Ultralytics
- SORT Tracker: Alex Bewley
- OpenCV: Open Source Computer Vision Library
