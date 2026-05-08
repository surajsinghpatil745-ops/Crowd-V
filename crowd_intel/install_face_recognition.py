"""
Face Recognition Installation Script
Installs face_recognition library with all dependencies
"""

import subprocess
import sys
import os

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(text)
    print("="*70 + "\n")

def run_command(cmd, description):
    """Run a command and handle errors"""
    print(f"→ {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"  ✓ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Error: {e}")
        if e.stderr:
            print(f"  Details: {e.stderr}")
        return False

def main():
    """Main installation function"""
    
    print_header("FACE RECOGNITION INSTALLATION")
    
    print("This will install:")
    print("  - dlib (C++ library for machine learning)")
    print("  - face_recognition (face detection and recognition)")
    print("  - face_recognition_models (pre-trained models)")
    print("\nNote: This may take 5-10 minutes and requires ~100MB download")
    print()
    
    response = input("Continue with installation? (y/n): ")
    if response.lower() != 'y':
        print("\nInstallation cancelled.")
        return
    
    print_header("INSTALLING DEPENDENCIES")
    
    # Check if we're in a virtual environment
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: Not in a virtual environment!")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("\nInstallation cancelled.")
            return
    
    # Install CMake (required for dlib)
    print("\n1. Installing CMake...")
    if not run_command("pip install cmake", "CMake installation"):
        print("\n✗ Failed to install CMake")
        return
    
    # Install dlib
    print("\n2. Installing dlib...")
    print("   (This may take several minutes...)")
    if not run_command("pip install dlib", "dlib installation"):
        print("\n✗ Failed to install dlib")
        print("\nTroubleshooting:")
        print("  - Make sure you have Visual Studio Build Tools installed")
        print("  - Or download pre-built wheel from: https://github.com/z-mahmud22/Dlib_Windows_Python3.x")
        return
    
    # Install face_recognition
    print("\n3. Installing face_recognition...")
    if not run_command("pip install face-recognition", "face_recognition installation"):
        print("\n✗ Failed to install face_recognition")
        return
    
    # Test installation
    print_header("TESTING INSTALLATION")
    
    try:
        import face_recognition
        print("✓ face_recognition imported successfully")
        print(f"  Version: {face_recognition.__version__ if hasattr(face_recognition, '__version__') else 'Unknown'}")
        
        import dlib
        print("✓ dlib imported successfully")
        
        print_header("INSTALLATION COMPLETE")
        print("✓ Face recognition is now ready to use!")
        print("\nNext steps:")
        print("  1. Run: python enroll_face.py")
        print("  2. Enroll faces for recognition")
        print("  3. Run: python main_complete.py")
        
    except ImportError as e:
        print(f"✗ Import test failed: {e}")
        print("\nPlease check the error messages above.")

if __name__ == "__main__":
    main()
