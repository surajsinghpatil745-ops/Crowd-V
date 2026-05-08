# 🔫 Getting Weapons Detection Model

## Overview

The system currently uses a general YOLO model (yolov8n.pt) which doesn't include weapon classes. For real weapon detection, you need a weapons-specific model.

---

## 🎯 Quick Start

### Option 1: Roboflow Universe (Recommended)

**Best for:** Ready-to-use models, no training required

1. **Visit Roboflow Universe**
   - Go to: https://universe.roboflow.com/
   - Search: "weapon detection" or "gun detection"

2. **Choose a Dataset**
   Popular options:
   - "Weapon Detection" by various authors
   - "Gun Detection" datasets
   - "Knife Detection" datasets

3. **Export Model**
   - Click "Download Dataset"
   - Select format: **YOLOv8**
   - Download the model file (.pt)

4. **Install in System**
   ```bash
   # Copy model to models directory
   cp weapon-detection.pt crowd_intel/models/
   
   # Update config.json
   # Change "model": "yolov8n.pt" to "model": "models/weapon-detection.pt"
   ```

---

## 📦 Option 2: Pre-trained Models from GitHub

### Popular Repositories

#### 1. Weapon Detection YOLOv8
```bash
# Search GitHub for:
# "yolov8 weapon detection"
# "gun detection yolo"
# "knife detection model"

# Example repositories:
# - https://github.com/search?q=yolov8+weapon+detection
# - Look for .pt files in releases
```

#### 2. Download and Install
```bash
# Download .pt file
# Place in models directory
mv weapon-yolov8.pt crowd_intel/models/

# Update config
# Edit config.json: "model": "models/weapon-yolov8.pt"
```

---

## 🏋️ Option 3: Train Your Own Model

### Why Train Your Own?
- Custom weapon types
- Specific to your environment
- Better accuracy for your use case

### Requirements
- 500+ labeled images
- GPU recommended (but not required)
- 2-4 hours training time

### Step-by-Step Training

#### 1. Collect Images
```bash
# Gather images of:
# - Guns (pistols, rifles)
# - Knives
# - Other weapons you want to detect

# Aim for:
# - 500-1000 images minimum
# - Various angles and lighting
# - Different backgrounds
```

#### 2. Label Images

**Using Roboflow:**
1. Create account at https://roboflow.com/
2. Create new project
3. Upload images
4. Draw bounding boxes around weapons
5. Label classes: gun, knife, rifle, etc.

**Using LabelImg:**
```bash
pip install labelImg
labelImg
```

#### 3. Export Dataset
```bash
# From Roboflow:
# - Export as YOLOv8 format
# - Download dataset.zip
# - Extract to crowd_intel/datasets/weapons/
```

#### 4. Train Model
```bash
cd crowd_intel

# Install ultralytics if not already
pip install ultralytics

# Train
yolo train data=datasets/weapons/data.yaml model=yolov8n.pt epochs=100 imgsz=640

# Model will be saved to:
# runs/detect/train/weights/best.pt
```

#### 5. Use Trained Model
```bash
# Copy to models directory
cp runs/detect/train/weights/best.pt models/weapon-custom.pt

# Update config.json
# "model": "models/weapon-custom.pt"
```

---

## 🔧 Configuration

### Update config.json

```json
{
  "detection": {
    "model": "models/weapon-detection.pt",
    "confidence_threshold": 0.5,
    "use_gpu": false
  }
}
```

### Model-Specific Settings

**For weapons detection:**
- `confidence_threshold`: 0.5-0.7 (higher = fewer false positives)
- `use_gpu`: true (if you have NVIDIA GPU)

---

## 📊 Recommended Models

### 1. General Weapons (Gun + Knife)
- **Classes**: gun, knife, rifle
- **Use Case**: General security
- **Accuracy**: 85-90%
- **Source**: Roboflow Universe

### 2. Firearms Only
- **Classes**: pistol, rifle, shotgun
- **Use Case**: High-security areas
- **Accuracy**: 90-95%
- **Source**: Custom training

### 3. Sharp Objects
- **Classes**: knife, sword, scissors
- **Use Case**: Schools, airports
- **Accuracy**: 80-85%
- **Source**: Roboflow Universe

---

## 🧪 Testing Your Model

### Test Script

```python
from modules.weapon_detector import WeaponDetector
import cv2

# Initialize with your model
detector = WeaponDetector(model_path="models/weapon-detection.pt")
detector.load_model()

# Test on image
image = cv2.imread("test_weapon.jpg")
detections, annotated = detector.detect(image, return_annotated=True)

print(f"Detected {len(detections)} weapons")
for det in detections:
    print(f"  - {det['class_name']}: {det['confidence']:.2%}")

# Save result
cv2.imwrite("result.jpg", annotated)
```

### Run Complete System

```bash
python main_complete.py
```

**Test with:**
- Images of weapons
- Videos containing weapons
- Live camera (if safe)

---

## 📈 Model Performance

### Expected Accuracy

| Model Type | Precision | Recall | mAP |
|------------|-----------|--------|-----|
| Pre-trained (Roboflow) | 85-90% | 80-85% | 85% |
| Custom (500 images) | 80-85% | 75-80% | 80% |
| Custom (1000+ images) | 90-95% | 85-90% | 90% |

### Factors Affecting Accuracy
- Image quality
- Lighting conditions
- Weapon size in frame
- Background complexity
- Training data quality

---

## 🎯 Quick Links

### Roboflow Universe
- Main: https://universe.roboflow.com/
- Search: https://universe.roboflow.com/search?q=weapon
- Gun Detection: https://universe.roboflow.com/search?q=gun
- Knife Detection: https://universe.roboflow.com/search?q=knife

### GitHub Repositories
- Search: https://github.com/search?q=yolov8+weapon+detection
- YOLOv8: https://github.com/ultralytics/ultralytics

### Training Resources
- Roboflow Docs: https://docs.roboflow.com/
- YOLOv8 Training: https://docs.ultralytics.com/modes/train/
- LabelImg: https://github.com/heartexlabs/labelImg

---

## 🐛 Troubleshooting

### Issue: Model not loading

**Check:**
```bash
# Verify file exists
ls -la models/weapon-detection.pt

# Check file size (should be 5-50 MB)
# If 0 bytes, download failed
```

### Issue: No detections

**Solutions:**
1. Lower confidence threshold (0.3-0.4)
2. Check if model has correct classes
3. Verify image quality
4. Test with known weapon images

### Issue: Too many false positives

**Solutions:**
1. Increase confidence threshold (0.6-0.7)
2. Use better trained model
3. Add more training data
4. Filter by weapon size

---

## 📋 Model Checklist

- [ ] Model downloaded/trained
- [ ] Model placed in `models/` directory
- [ ] `config.json` updated with model path
- [ ] Model tested with test images
- [ ] Confidence threshold adjusted
- [ ] System tested with live camera

---

## 🎉 Example Workflow

### Complete Setup

```bash
# 1. Download model from Roboflow
# (Download weapon-detection.pt)

# 2. Install in system
cd crowd_intel
mkdir -p models
mv ~/Downloads/weapon-detection.pt models/

# 3. Update config
# Edit config.json:
# "model": "models/weapon-detection.pt"

# 4. Test
python main_complete.py

# 5. Verify
# Point camera at weapon image
# Should see detection box and alert
```

---

## 📊 Model Comparison

### General YOLO (Current)
- ✅ Fast
- ✅ Detects people
- ❌ No weapon classes
- ❌ Can't detect weapons

### Weapons-Specific Model
- ✅ Detects weapons
- ✅ Multiple weapon types
- ✅ Good accuracy
- ⚠️ Slightly slower
- ⚠️ Requires download/training

---

## 🎯 Recommended Approach

### For Testing
1. Use Roboflow Universe
2. Download pre-trained model
3. Test with images first
4. Deploy if accuracy is good

### For Production
1. Collect your own images
2. Train custom model
3. Fine-tune on your environment
4. Continuous improvement

---

## ✅ Success Criteria

**Your model is ready when:**
- ✅ Detects weapons in test images
- ✅ Accuracy >80%
- ✅ False positives <10%
- ✅ Works in your environment
- ✅ Performance is acceptable

---

## 🎉 Summary

**Quick Start:**
1. Visit https://universe.roboflow.com/
2. Search "weapon detection"
3. Download YOLOv8 model
4. Place in `models/` directory
5. Update `config.json`
6. Run `python main_complete.py`

**For Best Results:**
- Train custom model on your data
- Use 1000+ labeled images
- Fine-tune for your environment
- Test thoroughly before deployment

---

**Once you have a weapons model, the system will detect real weapons!** 🔫
