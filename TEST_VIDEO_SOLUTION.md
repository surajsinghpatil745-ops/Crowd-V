# Camera Not Available - Solutions

## Problem

The error `videoio(MSMF): can't grab frame. Error: -1072873821` means:
- **Camera 0 is not available** on your system, OR
- **Camera is being used by another application**

## Solutions

### Solution 1: Check if Camera is Being Used

**Close these applications if running:**
- Zoom, Teams, Skype (video conferencing)
- OBS Studio (streaming software)
- Other camera applications
- The desktop GUI (`crowd_intel/main_gui_fixed.py`)

### Solution 2: Try Different Camera IDs

Your system might have cameras on different IDs:

1. In the web UI, click **📷 CAMERA**
2. Try **Camera 1** or **Camera 2** instead of Camera 0
3. Click **▶ Start System**

### Solution 3: Use Phone Camera (IP Camera)

This is the **RECOMMENDED** solution if you don't have a working webcam:

**Android (IP Webcam):**
1. Install "IP Webcam" from Play Store
2. Open app, scroll down, tap "Start Server"
3. Note the IP address (e.g., `http://192.168.1.100:8080`)
4. In web UI:
   - Click **📷 CAMERA**
   - Enter: `http://YOUR_PHONE_IP:8080/video`
   - Click "Connect to IP Camera"
   - Click **▶ Start System**

**iPhone (EpocCam):**
1. Install "EpocCam" from App Store
2. Install EpocCam drivers on computer
3. Open app on phone
4. Note the IP address
5. Enter URL in web UI with `/video` at end

### Solution 4: Use Test Video File

Create a test video file for demonstration:

```python
# Create test_video.py
import cv2
import numpy as np

# Create a test video
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter('test_video.avi', fourcc, 20.0, (640, 480))

for i in range(100):
    # Create a frame with moving circle
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    x = int(320 + 200 * np.sin(i * 0.1))
    y = int(240 + 150 * np.cos(i * 0.1))
    cv2.circle(frame, (x, y), 30, (0, 255, 0), -1)
    cv2.putText(frame, f'Frame {i}', (50, 50), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    out.write(frame)

out.release()
print("Test video created: test_video.avi")
```

Then modify `app.py` to use the video file instead of camera.

### Solution 5: Check Camera Permissions

**Windows:**
1. Open **Settings** > **Privacy** > **Camera**
2. Make sure "Allow apps to access your camera" is **ON**
3. Make sure "Allow desktop apps to access your camera" is **ON**

### Solution 6: Use Virtual Camera

Install OBS Studio with Virtual Camera:
1. Install OBS Studio
2. Set up a scene (can be screen capture, image, etc.)
3. Start Virtual Camera
4. Use that as Camera 0

## Quick Test

To check which cameras are available:

```python
import cv2

for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        print(f"Camera {i}: Available")
        cap.release()
    else:
        print(f"Camera {i}: Not available")
```

## Recommended Next Step

**Use your phone as an IP camera** - this is the easiest and most reliable solution!

1. Install IP Webcam (Android) or EpocCam (iPhone)
2. Start the app
3. Note the IP address
4. In web UI, enter: `http://YOUR_IP:8080/video`
5. Start system

This will work perfectly and you'll see real-time detection!
