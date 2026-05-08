"""
Comprehensive Test Suite for All Applications
Tests all components and applications
"""

import sys
import time
import subprocess
from pathlib import Path
import json

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(text)
    print("="*70 + "\n")

def print_test(name, status, details=""):
    """Print test result"""
    symbol = "✓" if status else "✗"
    color = "PASS" if status else "FAIL"
    print(f"{symbol} {name}: {color}")
    if details:
        print(f"  {details}")

def test_imports():
    """Test all module imports"""
    print_header("TEST 1: MODULE IMPORTS")
    
    modules = [
        ("cv2", "OpenCV"),
        ("numpy", "NumPy"),
        ("PIL", "Pillow"),
        ("ultralytics", "Ultralytics YOLO"),
        ("torch", "PyTorch"),
        ("flask", "Flask"),
        ("streamlit", "Streamlit"),
        ("sqlalchemy", "SQLAlchemy"),
        ("customtkinter", "CustomTkinter"),
    ]
    
    results = []
    for module, name in modules:
        try:
            __import__(module)
            print_test(name, True)
            results.append(True)
        except ImportError as e:
            print_test(name, False, str(e))
            results.append(False)
    
    # Optional modules
    print("\nOptional Modules:")
    try:
        import face_recognition
        print_test("Face Recognition", True)
    except ImportError:
        print_test("Face Recognition", False, "Not installed (optional)")
    
    return all(results)

def test_project_structure():
    """Test project structure"""
    print_header("TEST 2: PROJECT STRUCTURE")
    
    required_dirs = [
        "modules",
        "frontend",
        "database",
        "models",
        "recordings",
        "screenshots",
        "uploads",
    ]
    
    required_files = [
        "config.json",
        ".env",
        "requirements.txt",
        "modules/__init__.py",
        "modules/video_source.py",
        "modules/detector.py",
        "modules/weapon_detector.py",
        "modules/zone_manager.py",
        "modules/face_engine.py",
        "modules/database_manager.py",
        "modules/alert_manager.py",
    ]
    
    results = []
    
    print("Directories:")
    for dir_name in required_dirs:
        exists = Path(dir_name).exists()
        print_test(dir_name, exists)
        results.append(exists)
    
    print("\nFiles:")
    for file_name in required_files:
        exists = Path(file_name).exists()
        print_test(file_name, exists)
        results.append(exists)
    
    return all(results)

def test_configuration():
    """Test configuration files"""
    print_header("TEST 3: CONFIGURATION")
    
    results = []
    
    # Test config.json
    try:
        with open("config.json") as f:
            config = json.load(f)
        
        required_keys = ["system", "detection", "cameras", "alerts"]
        for key in required_keys:
            exists = key in config
            print_test(f"config.json['{key}']", exists)
            results.append(exists)
        
        # Check model file
        model_path = config.get("detection", {}).get("model", "")
        model_exists = Path(model_path).exists()
        print_test(f"Model file: {model_path}", model_exists)
        results.append(model_exists)
        
    except Exception as e:
        print_test("config.json", False, str(e))
        results.append(False)
    
    # Test .env
    env_exists = Path(".env").exists()
    print_test(".env file", env_exists)
    results.append(env_exists)
    
    return all(results)

def test_modules():
    """Test module functionality"""
    print_header("TEST 4: MODULE FUNCTIONALITY")
    
    results = []
    
    # Test VideoSource
    try:
        from modules.video_source import VideoSource
        vs = VideoSource(0, (320, 240))
        print_test("VideoSource initialization", True)
        results.append(True)
    except Exception as e:
        print_test("VideoSource initialization", False, str(e))
        results.append(False)
    
    # Test PersonDetector
    try:
        from modules.detector import PersonDetector, CrowdAnalyzer
        pd = PersonDetector("yolov8n.pt", 0.5, False)
        print_test("PersonDetector initialization", True)
        
        ca = CrowdAnalyzer(5, 10)
        print_test("CrowdAnalyzer initialization", True)
        results.append(True)
    except Exception as e:
        print_test("PersonDetector initialization", False, str(e))
        results.append(False)
    
    # Test WeaponDetector
    try:
        from modules.weapon_detector import WeaponDetector
        wd = WeaponDetector("yolov8n.pt", 0.5, False)
        print_test("WeaponDetector initialization", True)
        results.append(True)
    except Exception as e:
        print_test("WeaponDetector initialization", False, str(e))
        results.append(False)
    
    # Test ZoneManager
    try:
        from modules.zone_manager import ZoneManager
        zm = ZoneManager()
        print_test("ZoneManager initialization", True)
        results.append(True)
    except Exception as e:
        print_test("ZoneManager initialization", False, str(e))
        results.append(False)
    
    # Test AlertManager
    try:
        from modules.alert_manager import CrowdAlertManager, WeaponAlertManager
        cam = CrowdAlertManager()
        wam = WeaponAlertManager()
        print_test("AlertManager initialization", True)
        results.append(True)
    except Exception as e:
        print_test("AlertManager initialization", False, str(e))
        results.append(False)
    
    # Test DatabaseManager
    try:
        from modules.database_manager import FaceDatabase
        db = FaceDatabase(":memory:")
        print_test("DatabaseManager initialization", True)
        results.append(True)
    except Exception as e:
        print_test("DatabaseManager initialization", False, str(e))
        results.append(False)
    
    return all(results)

def test_applications():
    """Test application files"""
    print_header("TEST 5: APPLICATIONS")
    
    applications = [
        ("main.py", "Basic person detection"),
        ("main_fast.py", "Optimized detection"),
        ("main_with_weapons.py", "Weapons detection"),
        ("main_with_zones.py", "Zone management"),
        ("main_complete.py", "Complete system"),
        ("main_gui_fixed.py", "Modern GUI"),
        ("demo.py", "Demo application"),
        ("enroll_face.py", "Face enrollment"),
        ("frontend/app.py", "Web dashboard"),
    ]
    
    results = []
    for app_file, description in applications:
        exists = Path(app_file).exists()
        print_test(f"{app_file} ({description})", exists)
        results.append(exists)
    
    return all(results)

def test_camera():
    """Test camera access"""
    print_header("TEST 6: CAMERA ACCESS")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            
            if ret and frame is not None:
                print_test("Camera access", True, f"Resolution: {frame.shape[1]}x{frame.shape[0]}")
                return True
            else:
                print_test("Camera access", False, "Could not read frame")
                return False
        else:
            print_test("Camera access", False, "Could not open camera")
            return False
            
    except Exception as e:
        print_test("Camera access", False, str(e))
        return False

def generate_report(results):
    """Generate final report"""
    print_header("TEST SUMMARY")
    
    total = len(results)
    passed = sum(results.values())
    failed = total - passed
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"Total Tests: {total}")
    print(f"Passed: {passed} ✓")
    print(f"Failed: {failed} ✗")
    print(f"Success Rate: {percentage:.1f}%")
    print()
    
    if percentage == 100:
        print("🎉 ALL TESTS PASSED! System is ready to use.")
    elif percentage >= 80:
        print("⚠️  Most tests passed. Check failed tests above.")
    else:
        print("✗ Multiple tests failed. Please fix issues before using.")
    
    print("\n" + "="*70)
    
    # Detailed results
    print("\nDetailed Results:")
    for test_name, result in results.items():
        status = "PASS ✓" if result else "FAIL ✗"
        print(f"  {test_name}: {status}")
    
    return percentage >= 80

def main():
    """Main test function"""
    
    print("="*70)
    print("CROWD INTELLIGENCE SYSTEM - COMPREHENSIVE TEST SUITE")
    print("="*70)
    
    results = {}
    
    # Run all tests
    results["Module Imports"] = test_imports()
    results["Project Structure"] = test_project_structure()
    results["Configuration"] = test_configuration()
    results["Module Functionality"] = test_modules()
    results["Applications"] = test_applications()
    results["Camera Access"] = test_camera()
    
    # Generate report
    success = generate_report(results)
    
    # Exit code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
