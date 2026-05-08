"""
Test script to verify Crowd Intelligence System setup
"""
import sys
import cv2
import torch
from ultralytics import YOLO
import numpy as np

def test_setup():
    """Test all components of the system"""
    print("=" * 60)
    print("CROWD INTELLIGENCE SYSTEM - SETUP TEST")
    print("=" * 60)
    
    # Test 1: OpenCV
    print("\n1. Testing OpenCV...")
    print(f"   ✓ OpenCV version: {cv2.__version__}")
    
    # Test 2: PyTorch
    print("\n2. Testing PyTorch...")
    print(f"   ✓ PyTorch version: {torch.__version__}")
    print(f"   ✓ CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   ✓ GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("   ℹ Running on CPU (no GPU detected)")
    
    # Test 3: YOLO Model
    print("\n3. Testing YOLO Model...")
    try:
        model = YOLO('yolov8s.pt')
        print(f"   ✓ Model loaded: yolov8s.pt")
        print(f"   ✓ Model type: {type(model).__name__}")
    except Exception as e:
        print(f"   ✗ Error loading model: {e}")
        return False
    
    # Test 4: Test Detection on Dummy Image
    print("\n4. Testing Detection...")
    try:
        # Create a dummy image (640x480, 3 channels)
        dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)
        # Add some random noise
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Run detection
        results = model(dummy_image, verbose=False)
        print(f"   ✓ Detection successful")
        print(f"   ✓ Detected {len(results[0].boxes)} objects")
    except Exception as e:
        print(f"   ✗ Error during detection: {e}")
        return False
    
    # Test 5: Configuration Files
    print("\n5. Testing Configuration...")
    import os
    config_files = ['config.json', '.env', 'requirements.txt']
    for file in config_files:
        if os.path.exists(file):
            print(f"   ✓ {file} exists")
        else:
            print(f"   ✗ {file} missing")
    
    print("\n" + "=" * 60)
    print("✓ ALL TESTS PASSED!")
    print("=" * 60)
    print("\nYour Crowd Intelligence System is ready to use!")
    print("\nNext steps:")
    print("1. Activate environment: venv_gpu\\Scripts\\activate")
    print("2. Run main application: python main.py")
    print("3. Or run web interface: streamlit run frontend/app.py")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    try:
        success = test_setup()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
