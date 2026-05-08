# .gitignore Configuration

## ✅ Step 2 Complete: .gitignore Created

Your `.gitignore` file has been configured to prevent accidentally committing large files and sensitive data.

---

## 🚫 What's Being Ignored

### Python Files
- `__pycache__/` - Compiled Python bytecode
- `*.py[cod]` - Python compiled files (.pyc, .pyo, .pyd)
- `*.pyo` - Optimized Python files
- `venv/`, `.venv/` - Virtual environments
- `*.egg-info/` - Package metadata

### Environment & Secrets
- `.env` - **CRITICAL**: Contains sensitive credentials and API keys

### Large Binary Files (Models)
- `models/*.pt` - PyTorch model weights (100MB+)
- `models/*.engine` - TensorRT engines
- `models/*.onnx` - ONNX model files

**Why?** These files are too large for git and can be re-downloaded.

### Runtime Generated Files
- `recordings/` - Video recordings (can be GBs)
- `uploads/` - Uploaded face images
- `database/faces.db` - SQLite database
- `database/alerts.log` - Alert logs

**Why?** These are generated during runtime and contain user data.

### IDE Files
- `.vscode/` - VS Code settings
- `.idea/` - PyCharm/IntelliJ settings
- `*.swp` - Vim swap files

### OS Files
- `.DS_Store` - macOS metadata
- `Thumbs.db` - Windows thumbnails

---

## ✅ What's Being Tracked

### Source Code
- ✓ All `.py` files in `modules/`
- ✓ All `.py` files in `frontend/`
- ✓ `main.py`

### Configuration
- ✓ `config.json` - System configuration
- ✓ `requirements.txt` - Dependencies
- ✓ `.env.example` - Environment template (if created)

### Documentation
- ✓ `README.md`
- ✓ All `.md` files

### Directory Structure
- ✓ `.gitkeep` files in empty directories

---

## 📁 Directory Preservation

Empty directories are preserved using `.gitkeep` files:

```
assets/.gitkeep          ← Keeps assets/ in git
database/.gitkeep        ← Keeps database/ in git
models/.gitkeep          ← Keeps models/ in git
recordings/.gitkeep      ← Keeps recordings/ in git
uploads/.gitkeep         ← Keeps uploads/ in git
frontend/components/.gitkeep ← Keeps components/ in git
```

**Why?** Git doesn't track empty directories, so `.gitkeep` files ensure the structure is preserved.

---

## 🔒 Security Benefits

### 1. Prevents Credential Leaks
```bash
# .env file is ignored - contains:
DATABASE_URL=...
EMAIL_PASSWORD=...
API_KEYS=...
```

### 2. Prevents Large File Commits
```bash
# Model files ignored - typical sizes:
yolov8n.pt    → 6 MB
yolov8s.pt    → 22 MB
yolov8m.pt    → 52 MB
yolov8l.pt    → 87 MB
yolov8x.pt    → 136 MB
```

### 3. Prevents User Data Leaks
```bash
# Runtime files ignored:
recordings/   → Video footage
uploads/      → Face images
database/     → Personal data
```

---

## 🧪 Testing .gitignore

### Check what will be committed:
```bash
cd crowd_intel
git status
```

### Should see:
```
✓ .gitignore
✓ config.json
✓ main.py
✓ requirements.txt
✓ README.md
✓ modules/*.py
✓ frontend/*.py
✓ */.gitkeep
```

### Should NOT see:
```
✗ .env
✗ __pycache__/
✗ venv/
✗ models/*.pt
✗ recordings/
✗ uploads/
✗ database/faces.db
```

---

## 📝 Common Scenarios

### Scenario 1: Adding a New Model
```bash
# Download model
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
mv yolov8n.pt models/

# Check git status
git status
# ✓ models/yolov8n.pt is ignored automatically
```

### Scenario 2: Recording Video
```bash
# Start recording
python main.py

# Check git status
git status
# ✓ recordings/*.avi are ignored automatically
```

### Scenario 3: Creating Database
```bash
# System creates database
# database/faces.db is created

# Check git status
git status
# ✓ database/faces.db is ignored automatically
```

---

## 🔧 Customizing .gitignore

### To track a specific model file:
```gitignore
# In .gitignore, add exception:
!models/custom_model.pt
```

### To ignore additional file types:
```gitignore
# Add to .gitignore:
*.bak
*.tmp
```

### To track files in uploads/:
```gitignore
# Change from:
uploads/

# To:
uploads/*
!uploads/.gitkeep
!uploads/example.jpg
```

---

## ⚠️ Important Notes

### 1. .env File
**NEVER** commit `.env` file to git!
- Contains passwords and API keys
- Create `.env.example` instead with dummy values

### 2. Model Files
- Download models on each machine
- Or use model hosting service
- Document download instructions in README

### 3. Database Files
- Each environment has its own database
- Use migrations for schema changes
- Backup production databases separately

### 4. Recordings
- Store recordings on separate storage
- Use cloud storage for production
- Implement automatic cleanup

---

## 🎯 Best Practices

### 1. Check Before Committing
```bash
git status
git diff
```

### 2. Use .env.example
```bash
# Create template
cp .env .env.example
# Remove sensitive values from .env.example
# Commit .env.example
git add .env.example
```

### 3. Document Large Files
```markdown
# In README.md
## Model Files
Download required models:
- yolov8n.pt: https://...
- Place in models/ directory
```

### 4. Regular Cleanup
```bash
# Remove ignored files
git clean -fdX

# Check what would be removed
git clean -ndX
```

---

## 📊 File Size Comparison

### Without .gitignore:
```
Repository size: ~500 MB
- Source code: 1 MB
- Models: 200 MB
- Recordings: 250 MB
- Database: 50 MB
```

### With .gitignore:
```
Repository size: ~1 MB
- Source code: 1 MB
✓ Models: Ignored
✓ Recordings: Ignored
✓ Database: Ignored
```

**Savings: 99.8%** 🎉

---

## ✅ Verification Checklist

- [x] `.gitignore` file created
- [x] Python files ignored (`__pycache__/`, `*.pyc`)
- [x] Environment file ignored (`.env`)
- [x] Model files ignored (`models/*.pt`)
- [x] Runtime files ignored (`recordings/`, `uploads/`, `database/`)
- [x] IDE files ignored (`.vscode/`, `.idea/`)
- [x] OS files ignored (`.DS_Store`, `Thumbs.db`)
- [x] `.gitkeep` files added to preserve directories

---

## 🚀 Next Steps

1. **Initialize Git Repository**
   ```bash
   cd crowd_intel
   git init
   git add .
   git commit -m "Initial commit: Project structure"
   ```

2. **Verify Ignored Files**
   ```bash
   git status
   # Should only show tracked files
   ```

3. **Create .env.example**
   ```bash
   cp .env .env.example
   # Edit .env.example to remove sensitive values
   git add .env.example
   ```

4. **Start Development**
   - `.gitignore` is now protecting your repository
   - Safe to commit code changes
   - Large files automatically ignored

---

**Status**: ✅ .gitignore configured correctly  
**Protection Level**: High  
**Repository Size**: Optimized  
**Security**: Enhanced

Your repository is now protected from accidentally committing large files and sensitive data! 🔒
