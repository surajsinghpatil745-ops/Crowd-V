"""
Weapon Detector Module
Detects weapons (guns, knives, rifles) using YOLO
"""
import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Tuple, Optional
import time
from datetime import datetime
import os


class WeaponDetector:
    """Detects weapons in video frames using YOLO"""
    
    # Weapon class mappings (COCO dataset + custom weapons)
    WEAPON_CLASSES = {
        'knife': 0,
        'gun': 1,
        'rifle': 2,
        'pistol': 3,
        'sword': 4,
        'scissors': 5
    }
    
    DANGER_LEVELS = {
        'knife': 2,      # Medium danger
        'scissors': 1,   # Low danger
        'sword': 3,      # High danger
        'gun': 4,        # Critical danger
        'pistol': 4,     # Critical danger
        'rifle': 4       # Critical danger
    }
    
    def __init__(self, model_path: str = "yolov8n.pt", confidence: float = 0.5, use_gpu: bool = False):
        """
        Initialize weapon detector
        
        Args:
            model_path: Path to YOLO model (will use general model for now)
            confidence: Confidence threshold (0-1)
            use_gpu: Use GPU if available
        """
        self.model_path = model_path
        self.confidence = confidence
        self.use_gpu = use_gpu
        self.model = None
        
        # Detection tracking
        self.last_detection_time = {}
        self.detection_cooldown = 5.0  # seconds between alerts for same weapon type
        
        # Statistics
        self.total_detections = 0
        self.detections_by_type = {}
        
        # Screenshot settings
        self.screenshot_dir = "recordings/weapon_alerts"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
    def load_model(self) -> bool:
        """Load YOLO model"""
        try:
            print(f"Loading weapon detection model: {self.model_path}...")
            self.model = YOLO(self.model_path)
            
            # Set device
            device = 'cuda' if self.use_gpu else 'cpu'
            self.model.to(device)
            
            print(f"✓ Weapon detector loaded on {device}")
            print("⚠️  Note: Using general YOLO model. For better accuracy, use a weapons-specific model.")
            return True
            
        except Exception as e:
            print(f"Error loading weapon detector: {e}")
            return False
    
    def detect(self, frame: np.ndarray, return_annotated: bool = True) -> Tuple[List[dict], Optional[np.ndarray]]:
        """
        Detect weapons in frame
        
        Args:
            frame: Input frame (BGR)
            return_annotated: Return annotated frame
            
        Returns:
            (detections, annotated_frame) tuple
            detections: List of dicts with keys: bbox, confidence, class_name, danger_level
        """
        if self.model is None:
            return [], frame if return_annotated else None
        
        try:
            # Run detection
            results = self.model(frame, conf=self.confidence, verbose=False)
            
            # Extract weapon detections
            detections = []
            annotated_frame = frame.copy() if return_annotated else None
            
            for result in results:
                boxes = result.boxes
                
                for box in boxes:
                    # Get class name
                    class_id = int(box.cls[0])
                    class_name = result.names[class_id].lower()
                    
                    # Check if it's a weapon-like object
                    # Note: Standard YOLO doesn't have weapon classes
                    # This is a placeholder - you'll need a weapons-specific model
                    if self._is_weapon_class(class_name):
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = float(box.conf[0])
                        
                        detection = {
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'confidence': confidence,
                            'class_name': class_name,
                            'danger_level': self._get_danger_level(class_name),
                            'timestamp': datetime.now()
                        }
                        detections.append(detection)
                        
                        # Update statistics
                        self.total_detections += 1
                        self.detections_by_type[class_name] = self.detections_by_type.get(class_name, 0) + 1
                        
                        # Draw on frame if requested
                        if return_annotated:
                            self._draw_detection(annotated_frame, detection)
            
            return detections, annotated_frame
            
        except Exception as e:
            print(f"Error during weapon detection: {e}")
            return [], frame if return_annotated else None
    
    def _is_weapon_class(self, class_name: str) -> bool:
        """
        Check if class name indicates a weapon
        
        Note: Standard YOLO (COCO dataset) doesn't have weapon classes.
        This is a placeholder. For real weapon detection, use:
        - Custom trained model on weapons dataset
        - Pre-trained weapons model from Roboflow/Ultralytics Hub
        """
        weapon_keywords = ['knife', 'gun', 'rifle', 'pistol', 'sword', 'scissors', 'weapon']
        return any(keyword in class_name for keyword in weapon_keywords)
    
    def _get_danger_level(self, class_name: str) -> int:
        """
        Get danger level for weapon type
        
        Returns:
            1: Low danger (scissors)
            2: Medium danger (knife)
            3: High danger (sword)
            4: Critical danger (gun, rifle, pistol)
        """
        return self.DANGER_LEVELS.get(class_name, 2)
    
    def _draw_detection(self, frame: np.ndarray, detection: dict):
        """Draw weapon detection on frame"""
        x1, y1, x2, y2 = detection['bbox']
        confidence = detection['confidence']
        class_name = detection['class_name']
        danger_level = detection['danger_level']
        
        # Color based on danger level
        colors = {
            1: (0, 255, 255),    # Yellow - Low
            2: (0, 165, 255),    # Orange - Medium
            3: (0, 0, 255),      # Red - High
            4: (255, 0, 255)     # Magenta - Critical
        }
        color = colors.get(danger_level, (0, 0, 255))
        
        # Draw bounding box (thicker for weapons)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
        
        # Draw label with danger indicator
        danger_text = ['', '⚠️', '⚠️⚠️', '🚨', '🚨🚨'][danger_level]
        label = f"WEAPON: {class_name.upper()} {danger_text} {confidence:.2f}"
        
        # Background for label
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                     (x1 + label_size[0], y1), color, -1)
        
        # Text
        cv2.putText(frame, label, (x1, y1 - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Add warning overlay
        if danger_level >= 3:
            self._add_warning_overlay(frame)
    
    def _add_warning_overlay(self, frame: np.ndarray):
        """Add flashing warning overlay for critical detections"""
        # Add semi-transparent red overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], 50), (0, 0, 255), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        # Add warning text
        warning_text = "⚠️ WEAPON DETECTED - ALERT SECURITY ⚠️"
        text_size = cv2.getTextSize(warning_text, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 2)[0]
        text_x = (frame.shape[1] - text_size[0]) // 2
        cv2.putText(frame, warning_text, (text_x, 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 3)
    
    def should_alert(self, class_name: str) -> bool:
        """
        Check if we should send alert for this weapon type
        (Prevents alert spam)
        """
        current_time = time.time()
        last_time = self.last_detection_time.get(class_name, 0)
        
        if current_time - last_time >= self.detection_cooldown:
            self.last_detection_time[class_name] = current_time
            return True
        
        return False
    
    def save_screenshot(self, frame: np.ndarray, detection: dict) -> str:
        """
        Save screenshot of weapon detection
        
        Returns:
            Path to saved screenshot
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        class_name = detection['class_name']
        filename = f"{self.screenshot_dir}/weapon_{class_name}_{timestamp}.jpg"
        
        cv2.imwrite(filename, frame)
        return filename
    
    def get_statistics(self) -> dict:
        """Get detection statistics"""
        return {
            'total_detections': self.total_detections,
            'by_type': self.detections_by_type.copy(),
            'screenshot_dir': self.screenshot_dir
        }
    
    def reset_statistics(self):
        """Reset detection statistics"""
        self.total_detections = 0
        self.detections_by_type = {}
        self.last_detection_time = {}


class WeaponAlert:
    """Weapon detection alert"""
    
    def __init__(self, detection: dict, screenshot_path: str = None):
        self.detection = detection
        self.screenshot_path = screenshot_path
        self.timestamp = detection['timestamp']
        self.class_name = detection['class_name']
        self.confidence = detection['confidence']
        self.danger_level = detection['danger_level']
    
    def __str__(self):
        danger_emoji = ['', '⚠️', '⚠️⚠️', '🚨', '🚨🚨'][self.danger_level]
        return (f"{danger_emoji} WEAPON ALERT: {self.class_name.upper()} detected "
                f"(Confidence: {self.confidence:.2%}) at {self.timestamp.strftime('%H:%M:%S')}")
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp.isoformat(),
            'weapon_type': self.class_name,
            'confidence': self.confidence,
            'danger_level': self.danger_level,
            'screenshot': self.screenshot_path,
            'bbox': self.detection['bbox']
        }


# Utility function to download weapons model
def download_weapons_model():
    """
    Download a weapons-specific YOLO model
    
    Note: This is a placeholder. You'll need to:
    1. Train your own model on weapons dataset, OR
    2. Download from Roboflow/Ultralytics Hub, OR
    3. Use a pre-trained model from GitHub
    
    Recommended datasets:
    - Roboflow Weapons Dataset
    - Kaggle Weapons Detection Dataset
    - Custom dataset with gun, knife, rifle classes
    """
    print("=" * 60)
    print("WEAPON DETECTION MODEL SETUP")
    print("=" * 60)
    print("\nTo use weapon detection, you need a weapons-specific model:")
    print("\nOption 1: Train your own model")
    print("  - Collect weapons images (gun, knife, rifle)")
    print("  - Annotate with Roboflow or LabelImg")
    print("  - Train YOLOv8: yolo train data=weapons.yaml model=yolov8n.pt")
    print("\nOption 2: Download pre-trained model")
    print("  - Roboflow Universe: https://universe.roboflow.com/")
    print("  - Search for 'weapon detection' datasets")
    print("  - Export as YOLOv8 format")
    print("\nOption 3: Use existing model")
    print("  - GitHub: search 'yolov8 weapon detection'")
    print("  - Download .pt file to models/ directory")
    print("\nFor now, the system will use the general YOLO model")
    print("(Limited weapon detection capability)")
    print("=" * 60)


if __name__ == "__main__":
    # Test weapon detector
    print("Testing Weapon Detector...")
    
    detector = WeaponDetector()
    
    if detector.load_model():
        print("✓ Weapon detector ready")
        print("\nNote: Using general YOLO model")
        print("For actual weapon detection, use a weapons-specific model")
        
        download_weapons_model()
    else:
        print("✗ Failed to load weapon detector")
