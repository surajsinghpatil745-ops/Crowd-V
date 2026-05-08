# 📦 Installing Face Recognition Library

## Overview

The face recognition library enables the system to identify Missing/Wanted/VIP persons. It requires some dependencies but is worth it for the functionality.

---

## 🪟 Windows Installation

### Method 1: Direct Installation (Recommended)

```bash
# 1. Activate virtual environment
cd crowd_intel
venv_gpu\Scripts\activate

# 2. Install face_recognition
pip install face-recognition
```

**This will automatically install:**
- dlib (face detection library)
- face_recognition_models
- numpy, pillow, etc.

### Method 2: If Method 1 Fails

Sometimes dlib needs to be installed separately:

```bash
# 1. Install cmake (required for dlib)
pip install cmake

# 2. Install dlib
pip install dlib

# 3. Install face_recognition
pip install face-recognition
```

### Method 3: Pre-built Wheels (If Method 2 Fails)

If you get compilation errors:

```bash
# Download pre-built dlib wheel from:
# https://github.com/z-mahmud22/Dlib_Windows_Python3.x

# Then install:
pip install dlib-19.24.0-cp312-cp312-win_amd64.whl
pip install face-recognition
```

---

## 🐧 Linux Installation

```bash
# 1. Install system dependencies
sudo apt-get update
sudo apt-get install build-essential cmake
sudo apt-get install libopenblas-dev liblapack-dev
sudo apt-get install libx11-dev libgtk-3-dev

# 2. Activate virtual environment
cd crowd_intel
source venv_gpu/bin/activate

# 3. Install face_recognition
pip install face-recognition
```

---

## 🍎 macOS Installation

```bash
# 1. Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Install cmake
brew install cmake

# 3. Activate virtual environment
cd crowd_intel
source venv_gpu/bin/activate

# 4. Install face_recognition
pip install face-recognition
```

---

## ✅ Verify Installation

After installation, test it:

```bash
python -c "import face_recognition; print('✓ face_recognition installed successfully')"
```

**Expected output:**
```
✓ face_recognition installed successfully
```

---

## 🧪 Test Face Recognition

Run the test script:

```bash
python test_complete_system.py
```

**Look for:**
```
2. Testing Face Recognition Engine...
   ✓ Face engine working
   ✓ Loaded 0 known faces
```

---

## 📸 Enroll Your First Face

Once installed, enroll faces:

```bash
# Interactive mode
python enroll_face.py

# Or command line
python enroll_face.py photo.jpg "John Doe" wanted "Description"
```

**Categories:**
- `missing` - Missing persons
- `wanted` - Wanted persons
- `vip` - VIP persons

---

## 🚀 Run Complete System

After installation:

```bash
python main_complete.py
```

**You should see:**
```
5. Face recognition engine...
  ✓ Loaded X known faces
```

**Controls:**
- Press `r` to toggle face recognition ON/OFF
- Press `f` to view face statistics

---

## 🐛 Troubleshooting

### Issue: "No module named 'dlib'"

**Solution:**
```bash
pip install cmake
pip install dlib
pip install face-recognition
```

### Issue: "Microsoft Visual C++ 14.0 is required"

**Solution (Windows):**
1. Download Visual Studio Build Tools
2. Install "Desktop development with C++"
3. Retry installation

**Or use pre-built wheels (Method 3 above)**

### Issue: "Could not find a version that satisfies the requirement"

**Solution:**
Check Python version:
```bash
python --version
```

Face recognition requires Python 3.7-3.11. If you have 3.12+, you may need to:
- Use pre-built wheels
- Or downgrade Python (not recommended)

### Issue: Installation takes forever

**Normal!** dlib compilation can take 5-15 minutes. Be patient.

### Issue: "ImportError: DLL load failed"

**Solution (Windows):**
Install Visual C++ Redistributable:
- Download from Microsoft website
- Install both x64 and x86 versions

---

## 📊 Installation Size

**Disk Space Required:**
- dlib: ~100 MB
- face_recognition: ~10 MB
- Models: ~100 MB
- **Total: ~210 MB**

**Installation Time:**
- Pre-built wheels: 1-2 minutes
- Compile from source: 10-20 minutes

---

## 🎯 After Installation

### 1. Enroll Faces
```bash
python enroll_face.py
```

### 2. Test Recognition
```bash
python main_complete.py
```

### 3. Check Statistics
Press `f` in the application to see:
- Known faces count
- Detection statistics
- Database info

---

## 📚 Additional Resources

### Official Documentation
- https://github.com/ageitgey/face_recognition
- https://face-recognition.readthedocs.io/

### Pre-built Wheels
- https://github.com/z-mahmud22/Dlib_Windows_Python3.x
- https://www.lfd.uci.edu/~gohlke/pythonlibs/

### Help & Support
- GitHub Issues: https://github.com/ageitgey/face_recognition/issues
- Stack Overflow: Tag `face-recognition`

---

## ✅ Success Checklist

- [ ] face_recognition installed
- [ ] Import test successful
- [ ] System test passed
- [ ] First face enrolled
- [ ] Recognition working in main app

---

## 🎉 Summary

**Installation Command:**
```bash
pip install face-recognition
```

**Test Command:**
```bash
python -c "import face_recognition; print('✓ Works!')"
```

**Enroll Face:**
```bash
python enroll_face.py
```

**Run System:**
```bash
python main_complete.py
```

---

**Once installed, face recognition will be automatically enabled in the complete system!** 🎭
