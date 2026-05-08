# 🔫 Weapon Detection System - Complete Guide

## ✅ What's Implemented

The weapon detection system is now fully integrated into your Crowd Intelligence System!

### Features
- ✅ Real-time weapon detection (guns, knives, rifles, etc.)
- ✅ 4-level danger classification
- ✅ Automatic screenshot on weapon detection
- ✅ Weapon-specific alerts with cooldown
- ✅ Visual warnings on video feed
- ✅ Statistics tracking
- ✅ Alert logging to database

---

## 🎯 How It Works

### 1. Detection Pipeline
```
Camera Feed → Person Detection → Weapon Detection → Alert System
                                        ↓
                                  Screenshot Save
                                        ↓
                                  Alert Manager
```

### 2. Danger Levels
| Level | Type | Color | Alert |
|-------|------|-------|-------|
| 1 | Scissors | Yellow | ⚠️ Low |
| 2 | Knife | Orange | ⚠️⚠️ Medium |
| 3 | Sword | Red | 🚨 High |
| 4 | Gun/Rifle/Pistol | Magenta | 🚨🚨 Critical |

### 3. Alert System
- **Cooldown**: 5 seconds between alerts for same weapon type
- **Auto-screenshot**: Saves image when weapon detected
- **Priority**: Weapon alerts have highest priority
- **Logging**: All detections logged to `database/weapon_alerts.log`

---

## 🚀 Running the System

### Option 1: Desktop Application with Weapons
```bash
cd crowd_intel
venv_gpu\Scripts\python main_with_weapons.py
```

**Keyboard Controls:**
- `q` - Quit
- `s` - Save screenshot
- `a` - View all alerts (crowd + weapon)
- `w` - View weapon statistics
- `+/-` - Adjust processing speed
- `[/]` - Adjust display size

### Option 2: Web Interface (Coming Soon)
The Streamlit interface will be updated to include weapon detection.

---

## ⚙️ Configuration

### config.json
```json
{
  "detection": {
    "model": "yolov8n.pt",
    "confidence_threshold": 0.5,
    "use_gpu": false
  },
  "weapon_detection": {
    "enabled": true,
    "check_interval": 5,
    "danger_levels": {
      "knife": 2,
      "gun": 4,
      "rifle": 4,
      "pistol": 4,
      "sword": 3,
      "scissors": 1
    },
    "alert_cooldown": 5,
    "auto_screenshot": true
  }
}
```

### .env
```bash
# Weapon Detection
WEAPON_DETECTION_ENABLED=true
WEAPON_ALERT_SOUND=assets/weapon_alert.wav
AUTO_SCREENSHOT_WEAPONS=true
```

---

## 📊 Output Files

### Screenshots
- **Location**: `recordings/weapon_alerts/`
- **Format**: `weapon_{type}_{timestamp}.jpg`
- **Example**: `weapon_gun_20260413_143022.jpg`

### Alert Logs
- **Location**: `database/weapon_alerts.log`
- **Format**: JSON (one alert per line)
- **Example**:
```json
{
  "id": 1713024622000,
  "type": "weapon",
  "message": "🚨🚨 WEAPON DETECTED: GUN (Confidence: 87%)",
  "level": 2,
  "data": {
    "class_name": "gun",
    "confidence": 0.87,
    "danger_level": 4,
    "bbox": [120, 150, 200, 250],
    "screenshot": "recordings/weapon_alerts/weapon_gun_20260413_143022.jpg"
  },
  "timestamp": "2026-04-13T14:30:22.000000",
  "acknowledged": false
}
```

---

## 🎓 Important Notes

### Current Limitation
⚠️ **The system currently uses the general YOLOv8 model**, which is trained on COCO dataset (80 common objects). This dataset does NOT include weapon classes.

**What this means:**
- The weapon detector is fully implemented and working
- However, it won't detect actual weapons with the current model
- You need a **weapons-specific YOLO model** for real weapon detection

### Getting a Weapons Model

#### Option 1: Download Pre-trained Model (Recommended)
1. Visit [Roboflow Universe](https://universe.roboflow.com/)
2. Search for "weapon detection"
3. Choose a dataset (e.g., "Gun Detection", "Weapon Detection")
4. Export as **YOLOv8 format**
5. Download the `.pt` model file
6. Place in `crowd_intel/models/` directory
7. Update config.json: `"model": "models/weapon-detection.pt"`

**Popular Datasets:**
- [Gun Detection Dataset](https://universe.roboflow.com/search?q=gun%20detection)
- [Knife Detection Dataset](https://universe.roboflow.com/search?q=knife%20detection)
- [Weapons Dataset](https://universe.roboflow.com/search?q=weapons)

#### Option 2: Train Your Own Model
```bash
# 1. Collect images of weapons
# 2. Annotate using Roboflow or LabelImg
# 3. Create dataset.yaml:
#    train: path/to/train/images
#    val: path/to/val/images
#    nc: 3  # number of classes
#    names: ['gun', 'knife', 'rifle']

# 4. Train the model
yolo train data=dataset.yaml model=yolov8n.pt epochs=100 imgsz=640

# 5. Use the trained model
# The best model will be saved as runs/detect/train/weights/best.pt
```

#### Option 3: Use GitHub Models
Search GitHub for:
- "yolov8 weapon detection"
- "gun detection yolo"
- "knife detection model"

Many researchers share pre-trained models!

---

## 🧪 Testing the System

### Test with Current Model
Even without a weapons-specific model, you can test the system:

```bash
cd crowd_intel
venv_gpu\Scripts\python main_with_weapons.py
```

The system will:
- ✅ Initialize all components
- ✅ Show the camera feed
- ✅ Detect persons
- ✅ Run weapon detection (but won't find weapons without proper model)
- ✅ Display alerts when configured

### Test with Weapons Model
Once you have a weapons-specific model:

1. Place model in `models/` directory
2. Update `config.json`:
```json
{
  "detection": {
    "model": "models/weapon-yolov8.pt"
  }
}
```
3. Run the application
4. Point camera at weapon images/objects
5. System will detect and alert!

---

## 📈 Performance Optimization

### For Better Performance
```python
# In main_with_weapons.py, adjust these settings:

self.skip_frames = 2              # Process every 2nd frame
self.weapon_check_interval = 5    # Check weapons every 5 frames
self.display_scale = 2.0          # Display size
```

### Recommended Settings by Hardware

| Hardware | skip_frames | weapon_check_interval | Resolution |
|----------|-------------|----------------------|------------|
| High-end PC | 1 | 3 | 640x480 |
| Mid-range PC | 2 | 5 | 320x240 |
| Low-end PC | 3 | 10 | 320x240 |

---

## 🔧 Troubleshooting

### Issue: No weapons detected
**Solution**: You need a weapons-specific YOLO model. See "Getting a Weapons Model" above.

### Issue: Too many false positives
**Solution**: Increase confidence threshold in config.json:
```json
{
  "detection": {
    "confidence_threshold": 0.7  // Increase from 0.5
  }
}
```

### Issue: System is slow
**Solution**: 
1. Increase `skip_frames` (process fewer frames)
2. Increase `weapon_check_interval` (check weapons less often)
3. Reduce camera resolution in config.json

### Issue: Screenshots not saving
**Solution**: Check that `recordings/weapon_alerts/` directory exists and is writable.

---

## 📋 Next Steps

### Immediate
- [ ] Download a weapons-specific YOLO model
- [ ] Test with weapon images
- [ ] Configure alert thresholds
- [ ] Set up sound alerts (optional)

### Future Enhancements
- [ ] Add email/SMS alerts for weapon detection
- [ ] Integrate with security camera system
- [ ] Add weapon tracking (track weapon movement)
- [ ] Create weapon detection heatmap
- [ ] Add automatic incident reporting
- [ ] Integrate with access control system

---

## 🎯 Integration with Other Features

The weapon detection system works alongside:
- ✅ Person detection & counting
- ✅ Crowd level monitoring
- ✅ Alert system
- 🔨 Zone management (coming next)
- 🔨 Face recognition (future)
- 🔨 Route engine (future)

---

## 📞 Support

### Files Created
1. `modules/weapon_detector.py` - Weapon detection logic
2. `modules/alert_manager.py` - Updated with WeaponAlertManager
3. `main_with_weapons.py` - Integrated application
4. `WEAPON_DETECTION_GUIDE.md` - This guide

### Key Classes
- `WeaponDetector` - Detects weapons in frames
- `WeaponAlertManager` - Manages weapon alerts
- `WeaponAlert` - Represents a weapon detection alert

### Example Usage
```python
from modules.weapon_detector import WeaponDetector
from modules.alert_manager import WeaponAlertManager

# Initialize
detector = WeaponDetector("models/weapon-yolov8.pt", confidence=0.6)
detector.load_model()

alert_manager = WeaponAlertManager()

# Detect in frame
detections, annotated_frame = detector.detect(frame)

# Create alerts
if detections:
    screenshot = detector.save_screenshot(annotated_frame, detections[0])
    alerts = alert_manager.check_weapon_detection(detections, screenshot)
```

---

## ✅ Summary

**Status**: ✅ Weapon Detection System Fully Implemented

**What Works:**
- Detection pipeline ✓
- Alert system ✓
- Screenshot capture ✓
- Statistics tracking ✓
- Visual warnings ✓
- Integrated application ✓

**What's Needed:**
- Weapons-specific YOLO model (download from Roboflow)

**Ready to Use:**
- Run `main_with_weapons.py` to test the system
- Download a weapons model for real detection
- Configure alerts and thresholds as needed

---

**🎉 Weapon Detection System Complete!**

Next Phase: Zone Management (4-color categorization)
