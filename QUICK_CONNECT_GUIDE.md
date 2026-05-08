# ⚡ Quick Connect Feature Guide

## Overview

The **Quick Connect** feature allows you to save your favorite camera URLs and connect to them with just one click! No more typing URLs every time.

---

## 🎯 What is Quick Connect?

Quick Connect lets you:
- ✅ **Save camera URLs** with custom names
- ✅ **One-click connection** to saved cameras
- ✅ **Manage multiple cameras** easily
- ✅ **No typing required** - just click!

---

## 🚀 How to Use Quick Connect

### **Step 1: Open Camera Dialog**

Click the **"📷 CAMERA"** button in the left sidebar.

### **Step 2: See Your Saved Cameras**

At the top of the dialog, you'll see **"⚡ Quick Connect:"** section with green buttons for each saved camera:

```
⚡ Quick Connect:
┌────────────────────────────────────┐
│ 🔗 Phone Camera - Living Room     │
│ 🔗 Phone Camera - Bedroom          │
│ 🔗 Phone Camera - Office           │
└────────────────────────────────────┘
```

### **Step 3: Click to Connect**

Just **click any green button** to instantly connect to that camera!

That's it! The camera is now selected and ready to use. Just click **"▶ Start System"**.

---

## 💾 How to Save a New Camera

### **Method 1: Save Current Camera**

1. **Connect to a camera** first (enter URL and connect)
2. **Click "📷 CAMERA"** button again
3. **Click "➕ Save Current as Preset"** button
4. **Enter a name** (e.g., "Kitchen Camera")
5. **Click "Save"**
6. **Done!** Your camera is now in Quick Connect

### **Method 2: Edit Presets File**

You can also manually edit `camera_presets.json`:

```json
{
  "presets": [
    {
      "name": "My Phone Camera",
      "type": "ip",
      "url": "http://192.168.1.100:8080/video"
    },
    {
      "name": "Another Camera",
      "type": "ip",
      "url": "http://192.168.1.101:8080/video"
    }
  ]
}
```

---

## 📝 Example Workflow

### **First Time Setup:**

1. **Get your phone camera URL**
   - Open IP Webcam app
   - Start server
   - Note URL: `http://192.168.1.100:8080/video`

2. **Connect and save:**
   - Click "📷 CAMERA"
   - Enter URL: `http://192.168.1.100:8080/video`
   - Click "Connect to IP Camera"
   - Click "📷 CAMERA" again
   - Click "➕ Save Current as Preset"
   - Name it: "Living Room Camera"
   - Click "Save"

3. **Done!** Now it's saved forever.

### **Every Time After:**

1. Click "📷 CAMERA"
2. Click "🔗 Living Room Camera"
3. Click "▶ Start System"
4. **That's it!** 🎉

---

## 🎨 Dialog Preview with Quick Connect

```
┌──────────────────────────────────────────┐
│      📷 CAMERA CONNECTION                │
├──────────────────────────────────────────┤
│  Current: IP (http://192.168.1.100...)  │
│                                          │
│  ⚡ Quick Connect:                       │
│  ┌────────────────────────────────────┐ │
│  │ 🔗 Phone Camera - Living Room     │ │
│  │ 🔗 Phone Camera - Bedroom          │ │
│  │ 🔗 Phone Camera - Office           │ │
│  │ ➕ Save Current as Preset          │ │
│  └────────────────────────────────────┘ │
│                                          │
│  Local Cameras:                          │
│  [Camera 0] [Camera 1] [Camera 2]        │
│                                          │
│  IP Camera (Phone Camera):               │
│  Enter URL: [___________________]        │
│  [Connect to IP Camera]                  │
│                                          │
│  [Close]                                 │
└──────────────────────────────────────────┘
```

---

## 📂 Preset File Location

Your saved cameras are stored in:
```
camera_presets.json
```

This file is in the same folder as the main application.

---

## 🔧 Managing Presets

### **View All Presets**

Open `camera_presets.json` in any text editor to see all saved cameras.

### **Edit a Preset**

1. Open `camera_presets.json`
2. Find the preset you want to edit
3. Change the `name` or `url`
4. Save the file
5. Restart the GUI

### **Delete a Preset**

1. Open `camera_presets.json`
2. Remove the preset entry
3. Save the file
4. Restart the GUI

### **Example Preset File:**

```json
{
  "presets": [
    {
      "name": "Living Room - Day",
      "type": "ip",
      "url": "http://192.168.1.100:8080/video"
    },
    {
      "name": "Bedroom - Night",
      "type": "ip",
      "url": "http://192.168.1.101:8080/video"
    },
    {
      "name": "Office - Work Hours",
      "type": "ip",
      "url": "http://192.168.1.102:8080/video"
    },
    {
      "name": "Garage Camera",
      "type": "ip",
      "url": "http://192.168.1.103:8080/video"
    }
  ]
}
```

---

## 💡 Use Cases

### **Multiple Rooms**
Save a camera for each room:
- Living Room Camera
- Bedroom Camera
- Kitchen Camera
- Garage Camera

### **Multiple Phones**
Save cameras from different phones:
- iPhone Camera
- Android Camera
- Tablet Camera

### **Different Locations**
Save cameras from different places:
- Home Camera
- Office Camera
- Shop Camera

### **Different Times**
Save same camera with different settings:
- Day Camera (high quality)
- Night Camera (low quality for bandwidth)

---

## 🎯 Benefits

### **Before Quick Connect:**
```
1. Click "📷 CAMERA"
2. Type: http://192.168.1.100:8080/video
3. Click "Connect"
4. Click "▶ Start System"
```

### **After Quick Connect:**
```
1. Click "📷 CAMERA"
2. Click "🔗 Living Room Camera"
3. Click "▶ Start System"
```

**Saved:** 30 seconds every time! ⏱️

---

## 🔐 Security Tips

### **Don't Share Preset File**
The `camera_presets.json` file contains your camera URLs. Don't share it publicly!

### **Use Local IPs**
Use local network IPs (192.168.x.x) for security. Don't expose cameras to the internet.

### **Password Protection**
If your camera app supports it, enable password protection.

---

## 🆘 Troubleshooting

### **Preset doesn't appear**

**Check:**
1. Is `camera_presets.json` in the correct folder?
2. Is the JSON syntax correct?
3. Did you restart the GUI after editing?

### **Preset connects but no video**

**Check:**
1. Is the camera app running on your phone?
2. Is the URL still correct?
3. Did your phone's IP address change?

### **Can't save new preset**

**Check:**
1. Did you connect to an IP camera first?
2. Is the system stopped (not running)?
3. Do you have write permissions in the folder?

---

## 📱 Real-World Example

### **My Setup:**

I have 3 phones I use as cameras:

**camera_presets.json:**
```json
{
  "presets": [
    {
      "name": "📱 iPhone - Front Door",
      "type": "ip",
      "url": "http://192.168.1.100:8080/video"
    },
    {
      "name": "📱 Android - Backyard",
      "type": "ip",
      "url": "http://192.168.1.101:8080/video"
    },
    {
      "name": "📱 Old Phone - Garage",
      "type": "ip",
      "url": "http://192.168.1.102:8080/video"
    }
  ]
}
```

**My Workflow:**
1. Morning: Click "📱 iPhone - Front Door"
2. Afternoon: Click "📱 Android - Backyard"
3. Evening: Click "📱 Old Phone - Garage"

**Total time per switch:** 5 seconds! ⚡

---

## 🎓 Advanced Tips

### **Tip 1: Use Descriptive Names**
```
✅ "Living Room - Main View"
✅ "Kitchen - Over Sink"
❌ "Camera 1"
❌ "Phone"
```

### **Tip 2: Include Location**
```
✅ "Home - Front Door"
✅ "Office - Reception"
✅ "Shop - Cash Register"
```

### **Tip 3: Add Emojis**
```
✅ "🏠 Home Camera"
✅ "🏢 Office Camera"
✅ "🚗 Garage Camera"
```

### **Tip 4: Group by Purpose**
```
✅ "Security - Front"
✅ "Security - Back"
✅ "Monitor - Baby Room"
✅ "Monitor - Pet Area"
```

---

## 📊 Comparison

| Feature | Manual Entry | Quick Connect |
|---------|-------------|---------------|
| **Speed** | 30 seconds | 5 seconds |
| **Typing** | Required | None |
| **Errors** | Common | Rare |
| **Memory** | Need to remember URL | Just click |
| **Multiple Cameras** | Tedious | Easy |

---

## ✨ Summary

**Quick Connect makes camera switching:**
- ⚡ **Faster** - One click instead of typing
- 🎯 **Easier** - No need to remember URLs
- 🔒 **Safer** - No typing errors
- 📱 **Better** - Manage multiple cameras easily

**To use:**
1. Save your camera once
2. Click to connect anytime
3. That's it!

---

## 🎉 Get Started

1. **Click "📷 CAMERA"** button
2. **Connect to your phone camera**
3. **Click "➕ Save Current as Preset"**
4. **Give it a name**
5. **Done!** Now you have Quick Connect

**Next time:** Just click the green button! 🔗

---

*The GUI is running with Quick Connect enabled. Click "📷 CAMERA" to try it!*
