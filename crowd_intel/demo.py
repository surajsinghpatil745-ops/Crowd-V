"""
Quick Demo - Test Crowd Intelligence System
"""
import cv2
import numpy as np
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.alert_manager import CrowdAlertManager
import time


def create_demo_image(num_persons: int = 5) -> np.ndarray:
    """Create a demo image with simulated persons"""
    # Create blank image
    img = np.ones((480, 640, 3), dtype=np.uint8) * 200
    
    # Add title
    cv2.putText(img, f"DEMO: {num_persons} Simulated Persons", 
               (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    
    # Draw simulated person boxes
    for i in range(num_persons):
        x = 50 + (i % 4) * 150
        y = 100 + (i // 4) * 150
        cv2.rectangle(img, (x, y), (x + 100, y + 120), (0, 255, 0), 2)
        cv2.putText(img, f"P{i+1}", (x + 30, y + 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    return img


def demo_without_camera():
    """Run demo without camera using simulated data"""
    print("=" * 60)
    print("CROWD INTELLIGENCE SYSTEM - DEMO MODE")
    print("=" * 60)
    print("\nRunning without camera (simulated data)")
    print("Press 'q' to quit, number keys (1-9) to change crowd size")
    print("-" * 60)
    
    # Initialize components
    print("\nInitializing components...")
    detector = PersonDetector()
    detector.load_model()
    
    crowd_analyzer = CrowdAnalyzer(safe_limit=5, warning_limit=10, critical_limit=20)
    alert_manager = CrowdAlertManager()
    
    print("✓ Components initialized")
    print("\nStarting demo...\n")
    
    # Demo loop
    num_persons = 5
    frame_count = 0
    
    while True:
        frame_count += 1
        
        # Create demo image
        demo_img = create_demo_image(num_persons)
        
        # Simulate detections (create fake detection data)
        detections = []
        for i in range(num_persons):
            x = 50 + (i % 4) * 150
            y = 100 + (i // 4) * 150
            detections.append({
                'bbox': [x, y, x + 100, y + 120],
                'confidence': 0.95,
                'class_id': 0,
                'class_name': 'person'
            })
        
        # Analyze crowd
        analysis = crowd_analyzer.analyze(detections)
        
        # Check for alerts (every 30 frames)
        if frame_count % 30 == 0:
            alert = alert_manager.check_crowd_level(analysis)
            if alert:
                print(f"🚨 {alert}")
        
        # Draw analysis on image
        count = analysis['count']
        status = analysis['status']
        level = analysis['level']
        
        # Status color
        colors = [(0, 255, 0), (0, 255, 255), (0, 0, 255)]
        color = colors[level]
        
        # Draw status
        status_text = f"Count: {count} | Status: {status}"
        cv2.putText(demo_img, status_text, (50, 450),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        # Draw limits
        limits_text = f"Safe: <={analysis['safe_limit']} | Warning: <={analysis['warning_limit']}"
        cv2.putText(demo_img, limits_text, (50, 420),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        # Display
        cv2.imshow('Crowd Intelligence System - DEMO', demo_img)
        
        # Handle keyboard
        key = cv2.waitKey(100) & 0xFF
        
        if key == ord('q'):
            break
        elif ord('1') <= key <= ord('9'):
            num_persons = key - ord('0')
            print(f"\n→ Changed crowd size to {num_persons}")
    
    # Cleanup
    cv2.destroyAllWindows()
    
    # Show statistics
    print("\n" + "=" * 60)
    print("DEMO COMPLETE - Alert Statistics")
    print("=" * 60)
    stats = alert_manager.get_statistics()
    print(f"Total Alerts: {stats['total']}")
    print(f"  Critical: {stats['critical']}")
    print(f"  Warning: {stats['warning']}")
    print(f"  Info: {stats['info']}")
    print("=" * 60)


def demo_with_camera():
    """Run demo with actual camera"""
    print("=" * 60)
    print("CROWD INTELLIGENCE SYSTEM - CAMERA DEMO")
    print("=" * 60)
    
    # Test camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("\n✗ Camera not available")
        print("Falling back to demo mode without camera...\n")
        cap.release()
        demo_without_camera()
        return
    
    print("\n✓ Camera detected")
    print("Press 'q' to quit, 's' to save screenshot")
    print("-" * 60)
    
    # Initialize components
    print("\nInitializing components...")
    detector = PersonDetector()
    detector.load_model()
    
    crowd_analyzer = CrowdAnalyzer(safe_limit=5, warning_limit=10, critical_limit=20)
    alert_manager = CrowdAlertManager()
    
    print("✓ Components initialized")
    print("\nStarting camera demo...\n")
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("Failed to read frame")
                break
            
            frame_count += 1
            
            # Detect persons
            detections, annotated_frame = detector.detect(frame, return_annotated=True)
            
            # Analyze crowd
            analysis = crowd_analyzer.analyze(detections)
            
            # Check for alerts
            if frame_count % 30 == 0:
                alert = alert_manager.check_crowd_level(analysis)
                if alert:
                    print(f"🚨 {alert}")
            
            # Draw info
            count = analysis['count']
            status = analysis['status']
            level = analysis['level']
            
            colors = [(0, 255, 0), (0, 255, 255), (0, 0, 255)]
            color = colors[level]
            
            info_text = f"Count: {count} | Status: {status}"
            cv2.putText(annotated_frame, info_text, 
                       (10, annotated_frame.shape[0] - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # Display
            cv2.imshow('Crowd Intelligence System - Camera Demo', annotated_frame)
            
            # Handle keyboard
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('s'):
                filename = f"screenshot_{int(time.time())}.jpg"
                cv2.imwrite(filename, annotated_frame)
                print(f"✓ Screenshot saved: {filename}")
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        cap.release()
        cv2.destroyAllWindows()
    
    # Show statistics
    print("\n" + "=" * 60)
    print("DEMO COMPLETE - Alert Statistics")
    print("=" * 60)
    stats = alert_manager.get_statistics()
    print(f"Total Alerts: {stats['total']}")
    print(f"  Critical: {stats['critical']}")
    print(f"  Warning: {stats['warning']}")
    print(f"  Info: {stats['info']}")
    print("=" * 60)


def main():
    """Main demo entry point"""
    print("\nCrowd Intelligence System - Demo")
    print("\nChoose demo mode:")
    print("1. Demo with camera (if available)")
    print("2. Demo without camera (simulated)")
    print("3. Exit")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == '1':
        demo_with_camera()
    elif choice == '2':
        demo_without_camera()
    elif choice == '3':
        print("Exiting...")
    else:
        print("Invalid choice. Running demo without camera...")
        demo_without_camera()


if __name__ == "__main__":
    main()
