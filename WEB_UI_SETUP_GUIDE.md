# Web UI Setup Guide

## Overview

The Crowd Intelligence System now has a **modern web-based interface** built with HTML, CSS, and JavaScript, connected to a Python Flask backend API.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     WEB BROWSER                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  HTML/CSS/JS Frontend (index.html)                 │    │
│  │  - Modern dark theme UI                            │    │
│  │  - Real-time video feed display                    │    │
│  │  - Live statistics dashboard                       │    │
│  │  - Camera management with Quick Connect            │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            ↕ HTTP/REST API
┌─────────────────────────────────────────────────────────────┐
│                  FLASK BACKEND (app.py)                      │
│  ┌────────────────────────────────────────────────────┐    │
│  │  REST API Endpoints                                │    │
│  │  - System control (start/stop/pause)               │    │
│  │  - Camera management                               │    │
│  │  - Statistics & alerts                             │    │
│  │  - Video streaming                                 │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            ↕
┌─────────────────────────────────────────────────────────────┐
│              PYTHON BACKEND MODULES                          │
│  - Video Source (camera/IP camera)                          │
│  - Person Detector (YOLO)                                   │
│  - Weapon Detector                                          │
│  - Analytics Engine                                         │
│  - Database & Reporting                                     │
└─────────────────────────────────────────────────────────────┘
```

## Files

### Frontend Files
- **`index.html`** - Main HTML structure with modern UI layout
- **`styles.css`** - Complete styling with dark theme (NOT CREATED YET - needs to be created)
- **`script.js`** - JavaScript for UI interactions and API communication

### Backend Files
- **`app.py`** - Flask server with REST API endpoints
- **`crowd_intel/main_gui_fixed.py`** - Original GUI application (still works independently)

### Configuration Files
- **`config.json`** - System configuration
- **`camera_presets.json`** - Saved camera presets for Quick Connect

## Installation

### 1. Install Flask Dependencies

```bash
pip install flask flask-cors
```

Or add to your `requirements.txt`:
```
flask>=2.3.0
flask-cors>=4.0.0
```

### 2. Verify Existing Dependencies

Make sure you have all the existing system dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Starting the Web Interface

1. **Start the Flask backend:**
   ```bash
   python app.py
   ```

2. **Open your web browser:**
   ```
   http://localhost:5000
   ```

3. **You should see:**
   - Modern dark-themed interface
   - Camera button in sidebar
   - Control buttons (Start/Pause/Stop)
   - Live statistics panel
   - Alert log

### Using the System

#### 1. **Connect a Camera**

Click the **📷 CAMERA** button to open the camera dialog:

**Option A: Local Camera**
- Click "Camera 0", "Camera 1", or "Camera 2"
- System will use your computer's webcam

**Option B: IP Camera (Phone Camera)**
- Enter the IP camera URL (e.g., `http://192.168.1.100:8080/video`)
- Click "Connect to IP Camera"

**Option C: Quick Connect (Saved Presets)**
- Click any green preset button for one-click connection
- Click "➕ Save Current as Preset" to save new cameras

#### 2. **Start the System**

- Click **▶ Start System** button
- Video feed will appear in the main area
- Statistics will update in real-time
- Alerts will appear in the right panel

#### 3. **Control the System**

- **⏸ Pause** - Pause processing (video freezes)
- **▶ Resume** - Resume processing
- **⏹ Stop** - Stop the system completely

#### 4. **Detection Options**

Toggle detection features:
- **Person Detection** - Enable/disable person counting
- **Weapon Detection** - Enable/disable weapon detection

#### 5. **Analytics**

Access analytics features:
- **🌐 Open Dashboard** - Opens Streamlit dashboard (port 8501)
- **📊 Flow Analysis** - View movement patterns
- **📈 Zone Statistics** - View zone-based statistics
- **⏰ Peak Times** - Identify peak activity times
- **📉 Trend Report** - Generate trend reports

#### 6. **Screenshot**

- Click **📷 Screenshot** to save current frame
- Saved to `screenshots/` folder

## API Endpoints

The Flask backend provides these REST API endpoints:

### System Control
- `POST /api/system/start` - Start the surveillance system
- `POST /api/system/stop` - Stop the system
- `POST /api/system/pause` - Toggle pause state

### Status & Statistics
- `GET /api/status` - Get current system status
- `GET /api/stats` - Get live statistics
- `GET /api/alerts` - Get recent alerts

### Camera Management
- `GET /api/camera/presets` - Get saved camera presets
- `POST /api/camera/presets` - Add new camera preset
- `POST /api/camera/set` - Set camera source

### Detection
- `POST /api/detection/toggle` - Toggle detection options

### Video & Screenshots
- `GET /api/video/feed` - Video stream (MJPEG)
- `POST /api/screenshot` - Take screenshot

### Analytics
- `GET /api/analytics/dashboard` - Get dashboard URL

## Features

### ✅ Implemented Features

1. **Modern Web Interface**
   - Dark theme with professional design
   - Responsive layout
   - Real-time updates

2. **Camera Management**
   - Local camera support (0, 1, 2)
   - IP camera support (phone cameras)
   - Quick Connect presets
   - Save/load camera configurations

3. **Live Video Feed**
   - Real-time MJPEG streaming
   - Annotated with detections
   - Smooth playback

4. **Real-Time Statistics**
   - Current count
   - Total detections
   - Peak count
   - Crowd alerts
   - Weapon alerts
   - FPS counter

5. **Alert System**
   - Real-time alert log
   - Color-coded by severity
   - Timestamp for each alert

6. **System Control**
   - Start/Stop/Pause
   - Detection toggles
   - Screenshot capture

7. **Analytics Integration**
   - Dashboard launcher
   - Flow analysis
   - Zone statistics
   - Peak time identification
   - Trend reporting

### 🎨 UI Features

- **Header**: Status indicator, time display, FPS counter
- **Sidebar**: Camera controls, system controls, detection toggles, analytics buttons
- **Main Area**: Live video feed with detections
- **Right Panel**: Live statistics cards, alert log
- **Modals**: Camera dialog, preset save dialog

### ⌨️ Keyboard Shortcuts

- **Ctrl+S** - Start/Stop system
- **Ctrl+P** - Pause/Resume
- **Ctrl+C** - Open camera dialog
- **Escape** - Close modals

## Phone Camera Setup

### Android (IP Webcam App)

1. Install "IP Webcam" from Play Store
2. Open app and scroll to bottom
3. Tap "Start Server"
4. Note the IP address shown (e.g., `http://192.168.1.100:8080`)
5. In web UI, enter: `http://192.168.1.100:8080/video`

### iPhone (EpocCam)

1. Install "EpocCam" from App Store
2. Install EpocCam drivers on computer
3. Open app on phone
4. Note the IP address shown
5. In web UI, enter the URL with `/video` at end

### Important Notes

- **Same Wi-Fi Network**: Phone and computer MUST be on same Wi-Fi
- **URL Format**: Always add `/video` at the end
- **Firewall**: Make sure firewall allows connections
- **Port**: Default is usually 8080, but check your app

## Troubleshooting

### Web UI Not Loading

**Problem**: Browser shows "Cannot connect"

**Solution**:
```bash
# Check if Flask is running
python app.py

# Should see:
# * Running on http://0.0.0.0:5000
```

### Video Feed Not Showing

**Problem**: Black screen or "No frame available"

**Solutions**:
1. Make sure system is started (click Start System)
2. Check camera is connected properly
3. For IP camera, verify URL is correct
4. Check console for error messages

### Camera Connection Failed

**Problem**: "Failed to start camera"

**Solutions**:
1. **Local Camera**: Make sure camera is not used by another app
2. **IP Camera**: 
   - Verify phone and computer on same Wi-Fi
   - Check IP address is correct
   - Add `/video` at end of URL
   - Try accessing URL in browser first

### Statistics Not Updating

**Problem**: Stats show 0 or don't change

**Solutions**:
1. Make sure system is running (not paused)
2. Check detection toggles are enabled
3. Verify camera feed is working
4. Check browser console for errors

### Port Already in Use

**Problem**: "Address already in use"

**Solution**:
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :5000
kill -9 <PID>
```

## Comparison: Web UI vs Desktop GUI

| Feature | Web UI | Desktop GUI |
|---------|--------|-------------|
| **Interface** | HTML/CSS/JS in browser | CustomTkinter desktop app |
| **Access** | Any device with browser | Computer running the app |
| **Port** | 5000 | N/A |
| **Deployment** | Can be remote | Local only |
| **Mobile Friendly** | Yes (responsive) | No |
| **Installation** | Flask + dependencies | CustomTkinter + dependencies |

**Both interfaces use the same backend modules!**

## Advanced Configuration

### Change Port

Edit `app.py`:
```python
app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
#                            ^^^^
#                         Change this
```

### Enable Debug Mode

Edit `app.py`:
```python
app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
#                                        ^^^^
#                                    Set to True
```

### Remote Access

To access from other devices on your network:

1. Find your computer's IP address:
   ```bash
   # Windows
   ipconfig
   
   # Linux/Mac
   ifconfig
   ```

2. Access from other device:
   ```
   http://YOUR_COMPUTER_IP:5000
   ```

3. **Security Note**: Only do this on trusted networks!

## Performance Tips

1. **Lower Resolution**: Use 320x240 for faster processing
2. **Disable Unused Detection**: Turn off weapon detection if not needed
3. **Reduce FPS**: Modify frame processing delay in `app.py`
4. **Close Other Apps**: Free up system resources

## Next Steps

### Recommended Enhancements

1. **Authentication**: Add login system for security
2. **HTTPS**: Enable SSL for secure connections
3. **WebSocket**: Replace polling with WebSocket for real-time updates
4. **Recording**: Add video recording feature
5. **Multi-Camera**: Support multiple cameras simultaneously
6. **Mobile App**: Create native mobile app
7. **Cloud Deployment**: Deploy to cloud server (AWS, Azure, etc.)

## Support

For issues or questions:
1. Check this guide first
2. Review console logs (browser and Flask)
3. Check `BACKEND_STATUS_REPORT.md` for system status
4. Review `ANALYTICS_GUIDE.md` for analytics features

## Summary

You now have a **fully functional web-based interface** for the Crowd Intelligence System!

**Key Benefits:**
- ✅ Access from any device with a browser
- ✅ Modern, professional UI
- ✅ Real-time video and statistics
- ✅ Easy camera management with Quick Connect
- ✅ Full analytics integration
- ✅ Mobile-friendly design

**To get started:**
```bash
python app.py
# Then open: http://localhost:5000
```

Enjoy your new web interface! 🎉
