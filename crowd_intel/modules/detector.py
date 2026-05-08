"""
Detector Module - Person detection using YOLO
"""
import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Tuple, Optional
import time


class PersonDetector:
    """Detects persons in video frames using YOLO"""
    
    def __init__(self, model_path: str = "yolov8s.pt", confidence: float = 0.5, use_gpu: bool = False):
        """
        Initialize person detector
        
        Args:
            model_path: Path to YOLO model
            confidence: Confidence threshold (0-1)
            use_gpu: Use GPU if available
        """
        self.model_path = model_path
        self.confidence = confidence
        self.use_gpu = use_gpu
        self.model = None
        self.person_class_id = 0  # COCO dataset: 0 = person
        
        # Performance tracking
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        
    def load_model(self) -> bool:
        """Load YOLO model"""
        try:
            print(f"Loading model: {self.model_path}...")
            self.model = YOLO(self.model_path)
            
            # Set device
            device = 'cuda' if self.use_gpu else 'cpu'
            self.model.to(device)
            
            print(f"✓ Model loaded on {device}")
            return True
            
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def detect(self, frame: np.ndarray, return_annotated: bool = True) -> Tuple[List[dict], Optional[np.ndarray]]:
        """
        Detect persons in frame
        
        Args:
            frame: Input frame (BGR)
            return_annotated: Return annotated frame
            
        Returns:
            (detections, annotated_frame) tuple
            detections: List of dicts with keys: bbox, confidence, class_id
        """
        if self.model is None:
            return [], frame if return_annotated else None
        
        try:
            # Run detection with optimizations
            results = self.model(frame, conf=self.confidence, verbose=False, 
                               imgsz=320, half=False, device='cpu')
            
            # Extract detections
            detections = []
            annotated_frame = frame.copy() if return_annotated else None
            
            for result in results:
                boxes = result.boxes
                
                for box in boxes:
                    # Get class ID
                    class_id = int(box.cls[0])
                    
                    # Filter for person class only
                    if class_id == self.person_class_id:
                        # Get bounding box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = float(box.conf[0])
                        
                        detection = {
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'confidence': confidence,
                            'class_id': class_id,
                            'class_name': 'person'
                        }
                        detections.append(detection)
                        
                        # Draw on frame if requested
                        if return_annotated:
                            self._draw_detection(annotated_frame, detection)
            
            # Update FPS
            self._update_fps()
            
            # Draw FPS on frame
            if return_annotated and annotated_frame is not None:
                self._draw_fps(annotated_frame)
            
            return detections, annotated_frame
            
        except Exception as e:
            print(f"Error during detection: {e}")
            return [], frame if return_annotated else None
    
    def _draw_detection(self, frame: np.ndarray, detection: dict):
        """Draw detection on frame"""
        x1, y1, x2, y2 = detection['bbox']
        confidence = detection['confidence']
        
        # Draw bounding box
        color = (0, 255, 0)  # Green
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        
        # Draw label
        label = f"Person {confidence:.2f}"
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
        
        # Background for label
        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                     (x1 + label_size[0], y1), color, -1)
        
        # Text
        cv2.putText(frame, label, (x1, y1 - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
    
    def _draw_fps(self, frame: np.ndarray):
        """Draw FPS on frame"""
        fps_text = f"FPS: {self.fps:.1f}"
        cv2.putText(frame, fps_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    def _update_fps(self):
        """Update FPS counter"""
        self.frame_count += 1
        elapsed = time.time() - self.start_time
        
        if elapsed > 1.0:  # Update every second
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.start_time = time.time()
    
    def get_fps(self) -> float:
        """Get current FPS"""
        return self.fps
    
    def count_persons(self, frame: np.ndarray) -> int:
        """
        Count persons in frame
        
        Args:
            frame: Input frame
            
        Returns:
            Number of persons detected
        """
        detections, _ = self.detect(frame, return_annotated=False)
        return len(detections)


class CrowdAnalyzer:
    """Analyzes crowd density and behavior"""
    
    def __init__(self, safe_limit: int = 5, warning_limit: int = 10, critical_limit: int = 20):
        """
        Initialize crowd analyzer
        
        Args:
            safe_limit: Safe crowd count
            warning_limit: Warning threshold
            critical_limit: Critical threshold
        """
        self.safe_limit = safe_limit
        self.warning_limit = warning_limit
        self.critical_limit = critical_limit
    
    def analyze(self, detections: List[dict]) -> dict:
        """
        Analyze crowd
        
        Args:
            detections: List of person detections
            
        Returns:
            Analysis dict with keys: count, status, level
        """
        count = len(detections)
        
        if count <= self.safe_limit:
            status = "SAFE"
            level = 0
        elif count <= self.warning_limit:
            status = "WARNING"
            level = 1
        else:
            status = "CRITICAL"
            level = 2
        
        return {
            'count': count,
            'status': status,
            'level': level,
            'safe_limit': self.safe_limit,
            'warning_limit': self.warning_limit,
            'critical_limit': self.critical_limit
        }
    
    def get_density(self, detections: List[dict], frame_area: int) -> float:
        """
        Calculate crowd density
        
        Args:
            detections: List of person detections
            frame_area: Total frame area in pixels
            
        Returns:
            Density (persons per 1000 pixels)
        """
        if frame_area == 0:
            return 0.0
        
        count = len(detections)
        density = (count / frame_area) * 1000
        return density
