# 🚀 QUICK REFERENCE GUIDE

**Crowd Intelligence System - Quick Commands**

---

## ⚡ QUICK START

### Run Modern GUI (Recommended)
```bash
cd crowd_intel
venv_gpu\Scripts\activate
python main_gui_fixed.py
```
**Then click**: "▶ Start System" button

---

## 🎮 ALL APPLICATIONS

### 1. Modern GUI ✅ (Best Experience)
```bash
python main_gui_fixed.py
```
- Dark theme interface
- Real-time camera feed
- Live statistics
- Detection toggles
- Screenshot button

### 2. Complete CLI System
```bash
python main_complete.py
```
- All features integrated
- Keyboard controls (q/s/a/w/z/f/t/r/l)
- Console output

### 3. Fast Performance
```bash
python main_fast.py
```
- Optimized for speed
- Frame skipping
- Adjustable performance

### 4. Web Dashboard
```bash
streamlit run frontend/app.py
```
- Browser interface (http://localhost:8501)
- Remote access
- Live updates

### 5. Basic Detection
```bash
python main.py
```
- Simple person detection
- Minimal features

### 6. Demo Mode
```bash
python demo.py
```
- No camera required
- Simulated data

---

## 🧪 TESTING

### Run All Tests
```bash
python test_all_applications.py
```
**Expected**: 100% pass rate

### Test System Setup
```bash
python test_setup.py
```

### Test Complete System
```bash
python test_complete_system.py
```

---

## ⚙️ OPTIONAL FEATURES

### Install Face Recognition
```bash
python install_face_recognition.py
```
**Then enroll faces**:
```bash
python enroll_face.py
```

### Download Weapons Model
```bash
python download_weapons_model.py
```
**Follow instructions** to download from Roboflow

---

## 🎛️ CONFIGURATION

### Change YOLO Model
Edit `config.json`:
```json
{
  "detection": {
    "model": "yolov8n.pt"  // or yolov8s.pt, yolov8m.pt
  }
}
```

### Enable/Disable Zones
```json
{
  "zones": {
    "enabled": true  // or false
  }
}
```

### Enable GPU
```json
{
  "detection": {
    "use_gpu": true  // requires CUDA
  }
}
```

### Change Resolution
```json
{
  "cameras": {
    "default_resolution": [640, 480]  // or [320, 240]
  }
}
```

---

## ⌨️ KEYBOARD CONTROLS

### Main Applications
| Key | Action |
|-----|--------|
| `q` | Quit |
| `s` | Screenshot |
| `a` | View alerts |
| `w` | Weapon stats |
| `z` | Zone stats |
| `f` | Face stats |
| `t` | Toggle zones |
| `r` | Toggle face recognition |
| `l` | Toggle legend |
| `+/-` | Adjust speed |
| `[/]` | Adjust display size |

---

## 📁 IMPORTANT FILES

### Configuration
- `config.json` - System settings
- `.env` - Environment variables

### Applications
- `main_gui_fixed.py` - Modern GUI ✅
- `main_complete.py` - Complete system
- `main_fast.py` - Fast performance

### Testing
- `test_all_applications.py` - Full test suite
- `test_complete_system.py` - System test

### Installation
- `install_face_recognition.py` - Face recognition
- `download_weapons_model.py` - Weapons model

### Documentation
- `SYSTEM_STATUS_REPORT.md` - Complete status
- `TASKS_COMPLETED.md` - Task completion
- `COMPLETE_SYSTEM_GUIDE.md` - User guide
- `README.md` - Project overview

---

## 🔧 TROUBLESHOOTING

### Camera Not Working
```bash
# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'Failed')"
```

### Low FPS
1. Use `yolov8n.pt` (fastest model)
2. Lower resolution to 320x240
3. Use `main_fast.py`

### Import Errors
```bash
pip install -r requirements.txt --force-reinstall
```

### GUI Not Displaying
1. Check if window is minimized
2. Try Alt+Tab to switch
3. Check other monitors

---

## 📊 SYSTEM STATUS

### Test Results
```
Total Tests: 6
Passed: 6 ✓
Failed: 0 ✗
Success Rate: 100.0%
```

### Features Status
- ✅ Person Detection
- ✅ Crowd Counting
- ✅ Weapon Detection Framework
- ✅ Zone Management
- ✅ Alert System
- ✅ Modern GUI
- ✅ Web Dashboard
- ⚠️ Face Recognition (optional)
- ⚠️ Weapons Model (optional)

---

## 🎯 COMMON TASKS

### Take Screenshot
**GUI**: Click "📷 Screenshot" button  
**CLI**: Press `s` key

### View Statistics
**GUI**: Check right panel  
**CLI**: Press `a` for alerts, `w` for weapons, `z` for zones

### Change Detection Settings
**GUI**: Use toggle switches  
**CLI**: Press `t` (zones), `r` (face recognition)

### Stop System
**GUI**: Click "⏹ Stop" button  
**CLI**: Press `q` key

---

## 📞 HELP

### Documentation
- All guides in `crowd_intel/` directory
- 25+ documentation files
- Comprehensive troubleshooting

### Test System
```bash
python test_all_applications.py
```

### Check Status
```bash
# View system status report
cat SYSTEM_STATUS_REPORT.md
```

---

## ✅ QUICK CHECKLIST

Before running:
- [ ] Virtual environment activated
- [ ] In `crowd_intel/` directory
- [ ] Camera connected
- [ ] Dependencies installed

To run:
- [ ] `python main_gui_fixed.py`
- [ ] Click "▶ Start System"
- [ ] Camera feed appears
- [ ] Statistics update

---

## 🎉 SUCCESS INDICATORS

You'll know it's working when you see:
- ✅ GUI window opens
- ✅ "System Ready" status
- ✅ Click Start button
- ✅ Camera feed appears
- ✅ Green boxes around people
- ✅ Statistics updating
- ✅ FPS counter showing

---

**🚀 Ready to go! Run the system now!**

```bash
python main_gui_fixed.py
```

---

*Quick Reference Guide*  
*Version: 1.0.0*  
*Last Updated: April 29, 2026*
