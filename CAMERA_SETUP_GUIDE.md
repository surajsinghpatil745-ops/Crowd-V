# Camera Setup Guide

## Overview

The Crowd Intelligence System now supports both local cameras and phone/IP cameras. You can easily switch between them using the camera selection interface in the GUI.

---

## Camera Options

### 1. Local Camera (Webcam)
Use your computer's built-in webcam or USB camera.

### 2. Phone/IP Camera
Use your smartphone as a wireless camera or connect to any IP camera.

---

## Setup Instructions

### Option 1: Local Camera (Webcam)

#### Steps:
1. **Launch the GUI**:
   ```bash
   python crowd_intel/main_gui_fixed.py
   ```

2. **Select Camera Type**:
   - In the left sidebar, under "Camera Source"
   - Select **"Local Camera"** radio button

3. **Choose Camera ID**:
   - Use the dropdown to select camera ID (0, 1, or 2)
   - **Camera 0**: Usually the built-in webcam
   - **Camera 1**: First external USB camera
   - **Camera 2**: Second external USB camera

4. **Start System**:
   - Click **"▶ Start System"** button
   - The camera will initialize and video will display

#### Troubleshooting:
- **Camera not found**: Try different camera IDs (0, 1, 2)
- **Permission denied**: Check camera permissions in system settings
- **Already in use**: Close other apps using the camera

---

### Option 2: Phone Camera (IP Camera)

#### Recommended Apps:

**For Android:**
- **IP Webcam** (Recommended) - Free
  - Download: [Google Play Store](https://play.google.com/store/apps/details?id=com.pas.webcam)
  - Features: Multiple resolutions, audio support, motion detection
  
- **DroidCam** - Free/Paid
  - Download: [Google Play Store](https://play.google.com/store/apps/details?id=com.dev47apps.droidcam)
  - Features: HD quality, USB connection option

**For iPhone:**
- **EpocCam** - Free/Paid
  - Download: [App Store](https://apps.apple.com/app/epoccam-webcam-for-computer/id435355256)
  - Features: HD quality, wireless/USB connection
  
- **iVCam** - Free/Paid
  - Download: [App Store](https://apps.apple.com/app/ivcam-webcam/id1164464478)
  - Features: Low latency, multiple resolutions

#### Setup Steps:

##### Step 1: Install Camera App on Phone
1. Download and install one of the recommended apps
2. Open the app on your phone

##### Step 2: Connect Phone to Same Network
1. Ensure your phone and computer are on the **same Wi-Fi network**
2. Note your phone's IP address (shown in the app)

##### Step 3: Start Camera Server on Phone
1. Open the camera app
2. Click **"Start Server"** or similar button
3. The app will display a URL like:
   - `http://192.168.1.100:8080/video`
   - `http://192.168.1.100:4747/video`

##### Step 4: Configure GUI
1. **Launch the GUI**:
   ```bash
   python crowd_intel/main_gui_fixed.py
   ```

2. **Select Camera Type**:
   - In the left sidebar, under "Camera Source"
   - Select **"Phone/IP Camera"** radio button

3. **Enter Camera URL**:
   - In the "Camera URL" field, enter the URL from your phone
   - Example: `http://192.168.1.100:8080/video`
   - Make sure to include `http://` and the full path

4. **Start System**:
   - Click **"▶ Start System"** button
   - The system will connect to your phone camera
   - Video will display in the main area

---

## Common IP Camera URLs

### IP Webcam (Android)
```
http://[PHONE_IP]:8080/video
```
Example: `http://192.168.1.100:8080/video`

### DroidCam (Android)
```
http://[PHONE_IP]:4747/video
```
Example: `http://192.168.1.100:4747/video`

### Generic IP Camera (RTSP)
```
rtsp://[CAMERA_IP]:[PORT]/stream
```
Example: `rtsp://192.168.1.200:554/stream`

### Generic IP Camera (HTTP)
```
http://[CAMERA_IP]/video.cgi
```
Example: `http://192.168.1.200/video.cgi`

---

## Finding Your Phone's IP Address

### Android:
1. Open **Settings**
2. Go to **Wi-Fi**
3. Tap on connected network
4. Look for **IP Address**

### iPhone:
1. Open **Settings**
2. Go to **Wi-Fi**
3. Tap the (i) icon next to connected network
4. Look for **IP Address**

### In Camera App:
Most camera apps display the IP address and URL directly in the app interface.

---

## Troubleshooting

### Connection Issues

#### "Failed to start camera"
**Possible Causes:**
- Wrong URL format
- Phone and computer on different networks
- Camera server not started on phone
- Firewall blocking connection

**Solutions:**
1. Verify URL format: `http://IP:PORT/video`
2. Check both devices are on same Wi-Fi
3. Ensure camera app is running on phone
4. Test URL in web browser first
5. Disable firewall temporarily to test

#### "No video feed"
**Possible Causes:**
- Network latency
- Low bandwidth
- Camera app crashed

**Solutions:**
1. Move phone closer to Wi-Fi router
2. Reduce video quality in camera app
3. Restart camera app on phone
4. Check network speed

#### "Connection timeout"
**Possible Causes:**
- Phone went to sleep
- Network disconnected
- IP address changed

**Solutions:**
1. Keep phone screen on
2. Disable phone sleep mode
3. Use static IP address
4. Reconnect to Wi-Fi

### Performance Issues

#### Low FPS
**Solutions:**
- Reduce resolution in camera app
- Move closer to Wi-Fi router
- Close other apps on phone
- Use 5GHz Wi-Fi if available

#### High Latency
**Solutions:**
- Use wired connection if possible
- Reduce video quality
- Close bandwidth-heavy apps
- Upgrade Wi-Fi router

---

## Testing Camera Connection

### Test in Web Browser First
Before using in the GUI, test the camera URL in a web browser:

1. Open your web browser
2. Enter the camera URL: `http://192.168.1.100:8080/video`
3. You should see the video feed
4. If it works in browser, it will work in the GUI

### Test with VLC Media Player
1. Open VLC Media Player
2. Go to **Media** → **Open Network Stream**
3. Enter the camera URL
4. Click **Play**
5. If video plays, the URL is correct

---

## Best Practices

### For Stable Connection:
1. ✅ Use 5GHz Wi-Fi for better performance
2. ✅ Keep phone plugged in to prevent battery drain
3. ✅ Disable phone sleep mode
4. ✅ Use static IP address for phone
5. ✅ Position phone with good Wi-Fi signal
6. ✅ Close unnecessary apps on phone

### For Better Quality:
1. ✅ Use highest resolution supported by network
2. ✅ Ensure good lighting conditions
3. ✅ Mount phone securely
4. ✅ Use landscape orientation
5. ✅ Clean phone camera lens

### For Security:
1. ✅ Use password protection in camera app
2. ✅ Only use on trusted networks
3. ✅ Disable camera server when not in use
4. ✅ Don't expose camera to internet without VPN

---

## Advanced Configuration

### Using RTSP Streams
For professional IP cameras with RTSP support:

```python
# In config.json, you can set default camera:
{
  "cameras": {
    "default_source": "rtsp://192.168.1.200:554/stream",
    "default_resolution": [640, 480]
  }
}
```

### Multiple Camera Support
The system supports multiple cameras through the `MultiVideoSource` class:

```python
from modules.video_source import MultiVideoSource

multi_source = MultiVideoSource()
multi_source.add_source("camera1", 0)  # Local camera
multi_source.add_source("camera2", "http://192.168.1.100:8080/video")  # Phone
```

---

## Example Setups

### Setup 1: Single Webcam
```
Camera Type: Local Camera
Camera ID: 0
```

### Setup 2: USB Camera
```
Camera Type: Local Camera
Camera ID: 1
```

### Setup 3: Android Phone (IP Webcam)
```
Camera Type: Phone/IP Camera
Camera URL: http://192.168.1.100:8080/video
```

### Setup 4: iPhone (EpocCam)
```
Camera Type: Phone/IP Camera
Camera URL: http://192.168.1.101:8080/video
```

### Setup 5: IP Security Camera
```
Camera Type: Phone/IP Camera
Camera URL: rtsp://192.168.1.200:554/stream
```

---

## FAQ

### Q: Can I use multiple cameras at once?
**A:** The current GUI supports one camera at a time. For multiple cameras, you can use the `MultiVideoSource` class programmatically.

### Q: Does it work with 4G/5G connection?
**A:** It's recommended to use Wi-Fi for stability. 4G/5G may work but can be unreliable due to latency and data usage.

### Q: Can I use a USB-connected phone?
**A:** Some apps like DroidCam support USB connection. Check the app documentation for USB setup.

### Q: What's the maximum resolution supported?
**A:** The system can handle up to 1920x1080 (Full HD), but 640x480 or 1280x720 is recommended for real-time processing.

### Q: Can I record from the phone camera?
**A:** Yes, the recording feature works with both local and IP cameras.

### Q: Is there a delay with IP cameras?
**A:** There's typically 100-500ms latency depending on network conditions. This is normal for IP cameras.

---

## Support

If you encounter issues:

1. **Check Network**: Ensure both devices are on same network
2. **Test URL**: Try the URL in a web browser first
3. **Check Logs**: Review console output for error messages
4. **Restart**: Restart both the camera app and the GUI
5. **Update**: Ensure camera app is up to date

For more help, see:
- `README.md` - General system documentation
- `crowd_intel/ANALYTICS_GUIDE.md` - Analytics features
- Camera app documentation

---

*Last Updated: May 2, 2026*
