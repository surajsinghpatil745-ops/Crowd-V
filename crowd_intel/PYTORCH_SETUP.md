# PyTorch Installation Guide

## Current Installation Status

✅ **PyTorch Installed**: Version 2.11.0+cpu  
⚠️ **CUDA Support**: Not available (CPU-only version)  
📌 **Python Version**: 3.13.12

---

## Why CPU-Only?

You're running **Python 3.13**, which is very new. PyTorch's CUDA-enabled builds are currently only available for:
- Python 3.8
- Python 3.9
- Python 3.10
- Python 3.11
- Python 3.12

**Python 3.13 CUDA builds are not yet available from PyTorch.**

---

## Options for GPU Acceleration

### Option 1: Use Python 3.11 or 3.12 (Recommended)

This is the best option for GPU acceleration.

#### Steps:

1. **Install Python 3.11 or 3.12**
   ```bash
   # Download from python.org
   # https://www.python.org/downloads/
   ```

2. **Create new virtual environment**
   ```bash
   # Using Python 3.11
   py -3.11 -m venv venv_gpu
   venv_gpu\Scripts\activate
   
   # Or Python 3.12
   py -3.12 -m venv venv_gpu
   venv_gpu\Scripts\activate
   ```

3. **Install PyTorch with CUDA 12.1**
   ```bash
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
   ```

4. **Verify GPU support**
   ```bash
   python -c "import torch; print('CUDA:', torch.cuda.is_available())"
   ```

### Option 2: Use CPU Version (Current Setup)

Your current setup will work fine, just slower for inference.

**Performance Impact:**
- CPU: ~5-15 FPS
- GPU: ~30-60 FPS

**When CPU is acceptable:**
- Testing and development
- Single camera, low resolution
- Non-real-time processing

### Option 3: Wait for Python 3.13 CUDA Support

PyTorch will eventually release CUDA builds for Python 3.13. Check:
- https://pytorch.org/get-started/locally/
- https://download.pytorch.org/whl/cu121/

---

## Verifying Your Installation

### Check PyTorch Version
```bash
python -c "import torch; print(torch.__version__)"
```

**Current Output:**
```
2.11.0+cpu
```

### Check CUDA Availability
```bash
python -c "import torch; print('CUDA Available:', torch.cuda.is_available())"
```

**Current Output:**
```
CUDA Available: False
```

### Check GPU (if available)
```bash
python -c "import torch; print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A')"
```

---

## Installing CUDA-Enabled PyTorch (Python 3.11/3.12)

### For CUDA 12.1
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### For CUDA 11.8
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### For CPU Only
```bash
pip install torch torchvision
```

---

## Performance Comparison

### YOLOv8n Detection Speed

| Hardware | Resolution | FPS | Latency |
|----------|-----------|-----|---------|
| CPU (Intel i7) | 640x480 | 5-10 | 100-200ms |
| CPU (AMD Ryzen) | 640x480 | 8-15 | 66-125ms |
| GPU (GTX 1660) | 640x480 | 30-40 | 25-33ms |
| GPU (RTX 3060) | 640x480 | 50-70 | 14-20ms |
| GPU (RTX 4090) | 640x480 | 100+ | <10ms |

### Recommendations by Use Case

**Home Security (1-2 cameras)**
- CPU is acceptable
- 5-10 FPS sufficient

**Office Monitoring (2-4 cameras)**
- GPU recommended
- 20-30 FPS needed

**Event Security (4+ cameras)**
- GPU required
- 30+ FPS per camera

---

## Optimizing CPU Performance

If you're staying with CPU, optimize with these settings:

### 1. Use Smaller Model
```python
# In config.json
{
  "detection": {
    "model": "yolov8n.pt"  # Nano model (fastest)
  }
}
```

### 2. Lower Resolution
```python
# In config.json
{
  "cameras": {
    "default_resolution": [320, 240]  # Lower resolution
  }
}
```

### 3. Frame Skipping
```python
# Process every 2nd or 3rd frame
frame_skip = 2
if frame_count % frame_skip == 0:
    detect(frame)
```

### 4. Multi-threading
```python
import torch
torch.set_num_threads(4)  # Use 4 CPU cores
```

---

## Checking Your GPU

### Check if you have NVIDIA GPU
```bash
nvidia-smi
```

**If you see GPU info:**
- You have NVIDIA GPU
- Can use CUDA acceleration
- Need Python 3.11 or 3.12

**If command not found:**
- No NVIDIA GPU
- Stick with CPU version
- Or use AMD ROCm (advanced)

### Check CUDA Version
```bash
nvcc --version
```

**Recommended CUDA versions:**
- CUDA 12.1 (latest)
- CUDA 11.8 (stable)

---

## Installation Commands Summary

### Current Setup (Python 3.13 + CPU)
```bash
# Already installed
pip install torch torchvision
```

### Recommended Setup (Python 3.11/3.12 + GPU)
```bash
# Step 1: Install Python 3.11 or 3.12
# Download from python.org

# Step 2: Create virtual environment
py -3.11 -m venv venv_gpu
venv_gpu\Scripts\activate

# Step 3: Install dependencies
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt

# Step 4: Verify
python -c "import torch; print('CUDA:', torch.cuda.is_available())"
```

---

## Troubleshooting

### Issue: "CUDA not available" with GPU
```bash
# Check CUDA installation
nvidia-smi

# Reinstall PyTorch with correct CUDA version
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### Issue: "No module named torch"
```bash
# Reinstall PyTorch
pip install torch torchvision
```

### Issue: Slow performance
```bash
# Check if using GPU
python -c "import torch; print(torch.cuda.is_available())"

# If False, you're using CPU
# Consider switching to Python 3.11/3.12 for GPU support
```

---

## Configuration for CPU vs GPU

### Update .env file

**For CPU:**
```bash
USE_GPU=false
DETECTION_MODEL=yolov8n.pt  # Use nano model
```

**For GPU:**
```bash
USE_GPU=true
DETECTION_MODEL=yolov8s.pt  # Can use larger model
```

---

## Testing Your Setup

### Test 1: Import PyTorch
```python
import torch
print(f"PyTorch: {torch.__version__}")
print(f"CUDA: {torch.cuda.is_available()}")
```

### Test 2: Run YOLO Detection
```python
from ultralytics import YOLO
import torch

model = YOLO('yolov8n.pt')
print(f"Model device: {next(model.model.parameters()).device}")

# Force CPU
model.to('cpu')

# Or GPU (if available)
if torch.cuda.is_available():
    model.to('cuda')
```

### Test 3: Benchmark Speed
```python
import time
import cv2
from ultralytics import YOLO

model = YOLO('yolov8n.pt')
cap = cv2.VideoCapture(0)

start = time.time()
for i in range(30):
    ret, frame = cap.read()
    results = model(frame)
elapsed = time.time() - start

print(f"FPS: {30/elapsed:.2f}")
cap.release()
```

---

## Recommended Action

### For Development (Current Setup)
✅ Continue with Python 3.13 + CPU
- Good for testing
- No GPU needed
- Slower but functional

### For Production
⚠️ Switch to Python 3.11/3.12 + GPU
- Much faster (5-10x)
- Better for multiple cameras
- Required for real-time processing

---

## Summary

| Aspect | Current Setup | Recommended |
|--------|--------------|-------------|
| Python | 3.13.12 | 3.11 or 3.12 |
| PyTorch | 2.11.0+cpu | 2.x+cu121 |
| CUDA | Not available | CUDA 12.1 |
| Performance | 5-15 FPS | 30-60 FPS |
| Use Case | Development | Production |

---

## Next Steps

1. **For now**: Continue with CPU version for development
2. **For production**: Set up Python 3.11/3.12 environment with GPU
3. **Test**: Run the application and check FPS
4. **Optimize**: Adjust settings based on performance

---

**Status**: ✅ PyTorch installed (CPU version)  
**GPU Support**: ⚠️ Not available (Python 3.13 limitation)  
**Recommendation**: Use Python 3.11/3.12 for GPU acceleration

---

**Last Updated**: 2026-04-12
