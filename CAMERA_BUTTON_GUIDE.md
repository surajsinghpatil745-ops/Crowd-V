# Camera Button Feature Guide

## 📷 New Camera Button Added!

The GUI now has a dedicated **"📷 CAMERA"** button that opens a dialog to easily connect different cameras.

---

## How to Use

### Step 1: Click the Camera Button

In the left sidebar, you'll see a blue **"📷 CAMERA"** button. Click it to open the camera connection dialog.

### Step 2: Choose Your Camera

The dialog shows two options:

#### **Option A: Local Cameras**
Three buttons for quick access:
- **Camera 0** - Built-in webcam (most common)
- **Camera 1** - First USB camera
- **Camera 2** - Second USB camera

Just click the button for the camera you want to use!

#### **Option B: IP Camera (Phone Camera)**
1. Enter the camera URL in the text field
2. Example: `http://192.168.1.100:8080/video`
3. Click **"Connect to IP Camera"**

### Step 3: Start the System

After selecting your camera:
1. The dialog will close automatically
2. You'll see a confirmation message
3. Click **"▶ Start System"** to begin

---

## Features

### ✅ Easy Camera Switching
- Switch between cameras without editing code
- No need to restart the application
- Visual confirmation of current camera

### ✅ Current Camera Display
The dialog shows your currently selected camera at the top:
- `Current: LOCAL (Camera 0)`
- `Current: IP (http://192.168.1.100:8080/video)`

### ✅ Built-in Help
The dialog includes:
- Recommended phone camera apps
- URL format examples
- Quick access buttons

### ✅ Safety Features
- Can't change camera while system is running
- URL validation (must start with http://, https://, or rtsp://)
- Clear error messages

---

## Quick Examples

### Example 1: Switch to Webcam
```
1. Click "📷 CAMERA" button
2. Click "Camera 0"
3. Dialog closes
4. Click "▶ Start System"
```

### Example 2: Connect Phone Camera
```
1. Start IP Webcam app on phone
2. Note the URL (e.g., http://192.168.1.100:8080/video)
3. Click "📷 CAMERA" button in GUI
4. Enter the URL
5. Click "Connect to IP Camera"
6. Click "▶ Start System"
```

### Example 3: Switch Between Cameras
```
1. Stop the system (if running)
2. Click "📷 CAMERA" button
3. Select different camera
4. Start system again
```

---

## Dialog Layout

```
┌─────────────────────────────────────────┐
│     📷 CAMERA CONNECTION                │
├─────────────────────────────────────────┤
│                                         │
│  Current: LOCAL (Camera 0)              │
│                                         │
│  Local Cameras:                         │
│  ┌─────────────────────────────────┐   │
│  │  Camera 0                       │   │
│  │  Camera 1                       │   │
│  │  Camera 2                       │   │
│  └─────────────────────────────────┘   │
│                                         │
│  IP Camera (Phone Camera):              │
│  ┌─────────────────────────────────┐   │
│  │  Enter IP Camera URL:           │   │
│  │  [http://192.168.1.100:8080...] │   │
│  │                                 │   │
│  │  Phone Camera Apps:             │   │
│  │  • Android: IP Webcam, DroidCam │   │
│  │  • iPhone: EpocCam, iVCam       │   │
│  │  • Format: http://IP:PORT/video │   │
│  │                                 │   │
│  │  [Connect to IP Camera]         │   │
│  └─────────────────────────────────┘   │
│                                         │
│           [Close]                       │
└─────────────────────────────────────────┘
```

---

## Comparison: Old vs New

### Old Method (Before)
```
1. Select radio button for camera type
2. Choose camera ID from dropdown OR enter URL
3. Click Start System
```

### New Method (Now)
```
1. Click "📷 CAMERA" button
2. Click camera button or enter URL
3. Click Start System
```

**Benefits:**
- ✅ More intuitive
- ✅ Cleaner interface
- ✅ Shows current camera
- ✅ Built-in help text
- ✅ Matches familiar UI patterns

---

## Both Methods Available!

You can use either method:

### Method 1: Camera Button (Recommended)
- Click **"📷 CAMERA"** button
- Opens dialog with all options
- Quick and easy

### Method 2: Sidebar Controls (Still Available)
- Use radio buttons in sidebar
- Select camera ID or enter URL
- More compact

**Both methods work the same way!** Use whichever you prefer.

---

## Troubleshooting

### "Stop system before changing camera"
**Solution**: Click **"⏹ Stop"** button first, then change camera.

### "Please enter a valid URL"
**Solution**: Make sure you entered a URL in the text field.

### "URL must start with http://, https://, or rtsp://"
**Solution**: Add the protocol to your URL:
- ✅ `http://192.168.1.100:8080/video`
- ❌ `192.168.1.100:8080/video`

### Camera button doesn't respond
**Solution**: Make sure the GUI window is active and try clicking again.

---

## Tips

### 💡 Test Camera First
Before using in the GUI, test your IP camera URL in a web browser to make sure it works.

### 💡 Save Favorite URLs
Keep a text file with your frequently used camera URLs for quick copy-paste.

### 💡 Use Keyboard Shortcuts
- **Enter** in URL field = Connect to IP Camera
- **Escape** = Close dialog

### 💡 Quick Camera Switch
If you frequently switch between two cameras:
1. Use Camera 0 for webcam
2. Use Camera 1 for USB camera
3. Just click the button you need!

---

## Advanced Usage

### Custom Camera URLs

The system supports various URL formats:

**HTTP Streams:**
```
http://192.168.1.100:8080/video
http://192.168.1.100:4747/video
```

**RTSP Streams:**
```
rtsp://192.168.1.200:554/stream
rtsp://admin:password@192.168.1.200:554/stream
```

**MJPEG Streams:**
```
http://192.168.1.100/video.cgi
http://192.168.1.100/mjpeg
```

### Programmatic Access

You can also set the camera programmatically:

```python
# Set local camera
app.camera_source = "local"
app.camera_id = 0

# Set IP camera
app.camera_source = "ip"
app.ip_camera_url = "http://192.168.1.100:8080/video"
```

---

## Summary

The new **"📷 CAMERA"** button provides:
- ✅ Easy camera selection
- ✅ Visual dialog interface
- ✅ Current camera display
- ✅ Built-in help and examples
- ✅ Quick switching between cameras
- ✅ URL validation and error handling

**It's the easiest way to connect your camera!** 🎉

---

*For more details, see `CAMERA_SETUP_GUIDE.md`*
