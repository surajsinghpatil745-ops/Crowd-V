"""
Setup script for Secura Vision Pro
"""
import os
import sys
import subprocess

def check_python_version():
    """Check if Python version is 3.8+"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_requirements():
    """Install required packages"""
    print("\nInstalling requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully")
    except subprocess.CalledProcessError:
        print("✗ Failed to install requirements")
        sys.exit(1)

def install_sort_tracker():
    """Install SORT tracker (optional)"""
    print("\nInstalling SORT tracker (optional)...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install",
            "git+https://github.com/abewley/sort.git"
        ])
        print("✓ SORT tracker installed successfully")
    except subprocess.CalledProcessError:
        print("⚠ SORT tracker installation failed (optional, continuing...)")

def create_directories():
    """Create necessary directories"""
    print("\nCreating directories...")
    dirs = ['recordings']
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"✓ Created {d}/")

def download_yolo_model():
    """Download YOLO model"""
    print("\nDownloading YOLOv8 model...")
    try:
        from ultralytics import YOLO
        model = YOLO('yolov8n.pt')
        print("✓ YOLOv8 model downloaded successfully")
    except Exception as e:
        print(f"⚠ YOLO model download failed: {e}")
        print("  (Model will be downloaded on first run)")

def check_cuda():
    """Check CUDA availability"""
    print("\nChecking GPU support...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✓ CUDA available: {torch.cuda.get_device_name(0)}")
        else:
            print("⚠ CUDA not available (CPU mode will be used)")
    except ImportError:
        print("⚠ PyTorch not installed (required for YOLO)")

def main():
    print("=" * 60)
    print("Secura Vision Pro - Setup")
    print("=" * 60)
    
    check_python_version()
    install_requirements()
    install_sort_tracker()
    create_directories()
    download_yolo_model()
    check_cuda()
    
    print("\n" + "=" * 60)
    print("Setup completed!")
    print("=" * 60)
    print("\nTo run the application:")
    print("  python app.py          # Tkinter UI")
    print("  python app_dpg.py      # DearPyGUI UI")
    print("\nFor help, see README.md")

if __name__ == '__main__':
    main()
