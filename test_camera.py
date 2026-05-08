"""
Quick camera availability test
"""
import cv2

print("Testing camera availability...\n")

available_cameras = []

for i in range(5):
    print(f"Testing Camera {i}...", end=" ")
    cap = cv2.VideoCapture(i)
    
    if cap.isOpened():
        ret, frame = cap.read()
        if ret and frame is not None:
            print(f"✓ Available (Resolution: {frame.shape[1]}x{frame.shape[0]})")
            available_cameras.append(i)
        else:
            print("✗ Opens but can't read frames")
        cap.release()
    else:
        print("✗ Not available")

print(f"\n{'='*50}")
if available_cameras:
    print(f"✓ Found {len(available_cameras)} working camera(s): {available_cameras}")
    print(f"\nRecommendation: Use Camera {available_cameras[0]} in the web UI")
else:
    print("✗ No working cameras found")
    print("\nRecommendations:")
    print("1. Close other apps using the camera (Zoom, Teams, etc.)")
    print("2. Check camera permissions in Windows Settings")
    print("3. Use your phone as an IP camera (recommended!)")
    print("   - Android: Install 'IP Webcam' app")
    print("   - iPhone: Install 'EpocCam' app")
print(f"{'='*50}\n")
