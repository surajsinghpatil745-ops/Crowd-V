# 🚀 Quick Start: Weapon Detection

## Run in 3 Steps

### Step 1: Activate Virtual Environment
```bash
cd crowd_intel
venv_gpu\Scripts\activate
```

### Step 2: Choose Your Interface

**Option A: Desktop Application**
```bash
python main_with_weapons.py
```

**Option B: Web Interface**
```bash
streamlit run frontend/app_with_weapons.py --server.port 8502
```

### Step 3: Start Monitoring
- Desktop: Window opens automatically
- Web: Open http://localhost:8502 and click "Start Monitoring"

---

## Keyboard Controls (Desktop)

| Key | Action |
|-----|--------|
| `q` | Quit application |
| `s` | Save screenshot |
| `a` | View all alerts |
| `w` | View weapon statistics |
| `+` | Process more frames (slower but smoother) |
| `-` | Skip more frames (faster but choppier) |
| `[` | Decrease display size |
| `]` | Increase display size |

---

## What You'll See

### Person Detection
- Green boxes around detected people
- Person count at bottom
- Crowd status: SAFE / WARNING / CRITICAL

### Weapon Detection (if model available)
- Color-coded boxes:
  - 🟡 Yellow: Low danger (scissors)
  - 🟠 Orange: Medium danger (knife)
  - 🔴 Red: High danger (sword)
  - 🟣 Magenta: Critical danger (gun/rifle)
- Flashing warning overlay
- Auto-screenshot saved

### Alerts
- Real-time alerts in console/web
- Alert history
- Statistics tracking

---

## Getting Weapons Model

### Quick Method
1. Go to https://universe.roboflow.com/
2. Search "weapon detection"
3. Download YOLOv8 format
4. Save to `models/weapon-detection.pt`
5. Update `config.json`:
```json
{
  "detection": {
    "model": "models/weapon-detection.pt"
  }
}
```

---

## Troubleshooting

### Camera not working?
- Check camera ID in sidebar (try 0, 1, 2)
- Make sure no other app is using camera
- Try different resolution

### Slow performance?
- Increase frame skip: Press `-` key
- Lower resolution in config.json
- Increase weapon check interval

### No weapons detected?
- You need a weapons-specific model
- See WEAPON_DETECTION_GUIDE.md
- Current model is for testing only

---

## File Locations

### Screenshots
`recordings/weapon_alerts/weapon_{type}_{timestamp}.jpg`

### Alert Logs
`database/weapon_alerts.log`

### Configuration
`config.json` and `.env`

---

## Next Steps

1. ✅ Test the system
2. ✅ Download weapons model
3. ✅ Configure thresholds
4. 🔨 Move to Phase 3: Zone Management

---

**Need Help?** See WEAPON_DETECTION_GUIDE.md for detailed instructions.
