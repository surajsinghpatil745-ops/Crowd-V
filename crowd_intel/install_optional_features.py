"""
Optional Features Installation Script
Helps install face recognition and download weapons models
"""
import subprocess
import sys
import os
from pathlib import Path


def print_banner():
    """Print banner"""
    print("=" * 70)
    print("OPTIONAL FEATURES INSTALLATION")
    print("=" * 70)
    print()


def check_face_recognition():
    """Check if face_recognition is installed"""
    try:
        import face_recognition
        return True
    except ImportError:
        return False


def install_face_recognition():
    """Install face_recognition library"""
    print("\n" + "=" * 70)
    print("INSTALLING FACE RECOGNITION")
    print("=" * 70)
    print()
    print("This will install:")
    print("  - dlib (face detection library)")
    print("  - face_recognition")
    print("  - Required dependencies")
    print()
    print("⚠️  This may take 10-20 minutes on first install")
    print("⚠️  Requires ~210 MB disk space")
    print()
    
    response = input("Continue? (y/n): ").strip().lower()
    
    if response != 'y':
        print("Installation cancelled")
        return False
    
    print("\nInstalling face_recognition...")
    print("(This may take a while, please be patient)")
    print()
    
    try:
        # Try direct installation
        subprocess.check_call([sys.executable, "-m", "pip", "install", "face-recognition"])
        
        print("\n✅ face_recognition installed successfully!")
        
        # Verify
        import face_recognition
        print("✅ Import test successful")
        
        return True
        
    except subprocess.CalledProcessError:
        print("\n❌ Installation failed")
        print()
        print("Try manual installation:")
        print("  1. pip install cmake")
        print("  2. pip install dlib")
        print("  3. pip install face-recognition")
        print()
        print("See INSTALL_FACE_RECOGNITION.md for detailed instructions")
        return False


def download_weapons_model():
    """Guide user to download weapons model"""
    print("\n" + "=" * 70)
    print("WEAPONS MODEL DOWNLOAD")
    print("=" * 70)
    print()
    print("The system needs a weapons-specific YOLO model for real weapon detection.")
    print()
    print("Options:")
    print()
    print("1. Roboflow Universe (Recommended)")
    print("   - Visit: https://universe.roboflow.com/")
    print("   - Search: 'weapon detection'")
    print("   - Download YOLOv8 format model")
    print()
    print("2. GitHub Repositories")
    print("   - Search: 'yolov8 weapon detection'")
    print("   - Download .pt file from releases")
    print()
    print("3. Train Your Own")
    print("   - Collect 500+ weapon images")
    print("   - Label with Roboflow")
    print("   - Train with: yolo train data=data.yaml model=yolov8n.pt")
    print()
    print("After downloading:")
    print("  1. Place model in: models/weapon-detection.pt")
    print("  2. Update config.json: 'model': 'models/weapon-detection.pt'")
    print()
    print("See GET_WEAPONS_MODEL.md for detailed instructions")
    print()
    
    # Create models directory
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    print(f"✅ Created models directory: {models_dir.absolute()}")
    print()
    
    input("Press Enter to continue...")


def test_system():
    """Test the complete system"""
    print("\n" + "=" * 70)
    print("TESTING SYSTEM")
    print("=" * 70)
    print()
    
    print("Running system test...")
    print()
    
    try:
        subprocess.check_call([sys.executable, "test_complete_system.py"])
        print("\n✅ System test completed")
        return True
    except subprocess.CalledProcessError:
        print("\n❌ System test failed")
        return False


def main():
    """Main menu"""
    print_banner()
    
    print("This script helps you install optional features:")
    print()
    print("1. Face Recognition Library")
    print("   - Enables Missing/Wanted/VIP person identification")
    print("   - Requires: ~210 MB, 10-20 min install time")
    print()
    print("2. Weapons Detection Model")
    print("   - Enables real weapon detection (guns, knives)")
    print("   - Requires: Download from Roboflow or GitHub")
    print()
    
    # Check current status
    face_installed = check_face_recognition()
    
    print("Current Status:")
    print(f"  Face Recognition: {'✅ Installed' if face_installed else '❌ Not installed'}")
    print(f"  Weapons Model: ⚠️  Check models/ directory")
    print()
    
    while True:
        print("-" * 70)
        print("Options:")
        print("  1. Install Face Recognition")
        print("  2. Download Weapons Model (guide)")
        print("  3. Test System")
        print("  4. Exit")
        print("-" * 70)
        
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == "1":
            if face_installed:
                print("\n✅ Face recognition is already installed")
            else:
                install_face_recognition()
                face_installed = check_face_recognition()
        
        elif choice == "2":
            download_weapons_model()
        
        elif choice == "3":
            test_system()
        
        elif choice == "4":
            print("\nGoodbye!")
            break
        
        else:
            print("Invalid option. Please try again.")
    
    print()
    print("=" * 70)
    print("INSTALLATION COMPLETE")
    print("=" * 70)
    print()
    print("Next steps:")
    print("  1. Enroll faces: python enroll_face.py")
    print("  2. Run system: python main_complete.py")
    print()
    print("Documentation:")
    print("  - INSTALL_FACE_RECOGNITION.md")
    print("  - GET_WEAPONS_MODEL.md")
    print("  - COMPLETE_SYSTEM_GUIDE.md")
    print()


if __name__ == "__main__":
    main()
