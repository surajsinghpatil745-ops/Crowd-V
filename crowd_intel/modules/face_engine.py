"""
Face Recognition Engine
Identify and track known individuals using face recognition
"""
import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict
import time
from datetime import datetime
import os
import io

MAX_FACE_SEARCH_IMAGE_BYTES = 5 * 1024 * 1024

# Try to import face_recognition library
try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    print("⚠️  face_recognition library not available")
    print("   Install with: pip install face-recognition")

from modules.database_manager import FaceDatabase


class FaceRecognitionEngine:
    """Face recognition engine with database integration"""
    
    def __init__(self, db_path: str = "database/faces.db", 
                 tolerance: float = 0.6, model: str = "hog"):
        """
        Initialize face recognition engine
        
        Args:
            db_path: Path to face database
            tolerance: Face matching tolerance (lower = stricter)
            model: Face detection model ('hog' or 'cnn')
        """
        self.db = FaceDatabase(db_path)
        self.tolerance = tolerance
        self.model = model
        
        # Cache for known faces
        self.known_face_encodings = []
        self.known_face_ids = []
        self.known_face_categories = []
        
        # Detection tracking (prevent duplicate alerts)
        self.last_detections = {}
        self.detection_cooldown = 10.0  # seconds
        
        # Statistics
        self.total_detections = 0
        self.detections_by_category = {}
        
        # Screenshot settings
        self.screenshot_dir = "recordings/face_detections"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
        # Check if face_recognition is available
        if not FACE_RECOGNITION_AVAILABLE:
            print("⚠️  Face recognition disabled - library not installed")
        else:
            print(f"✓ Face recognition engine initialized")
            print(f"  Model: {model}, Tolerance: {tolerance}")
    
    def load_known_faces(self) -> int:
        """
        Load all known faces from database
        
        Returns:
            Number of faces loaded
        """
        if not FACE_RECOGNITION_AVAILABLE:
            print("⚠️  Cannot load faces - face_recognition not available")
            return 0
        
        print("Loading known faces from database...")
        
        encodings = self.db.get_all_encodings()
        
        self.known_face_encodings = []
        self.known_face_ids = []
        self.known_face_categories = []
        
        for person_id, encoding, category in encodings:
            self.known_face_encodings.append(encoding)
            self.known_face_ids.append(person_id)
            self.known_face_categories.append(category)
        
        print(f"✓ Loaded {len(self.known_face_encodings)} known faces")
        return len(self.known_face_encodings)
    
    def enroll_face(self, image_path: str, name: str, category: str, 
                   description: str = None, metadata: dict = None) -> Optional[int]:
        """
        Enroll a new face from image
        
        Args:
            image_path: Path to face image
            name: Person's name
            category: Category (missing, wanted, vip)
            description: Description
            metadata: Additional metadata
            
        Returns:
            Person ID if successful, None otherwise
        """
        if not FACE_RECOGNITION_AVAILABLE:
            print("⚠️  Cannot enroll face - face_recognition not available")
            return None
        
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)
            
            # Get face encodings
            encodings = face_recognition.face_encodings(image)
            
            if len(encodings) == 0:
                print(f"✗ No face found in image: {image_path}")
                return None
            
            if len(encodings) > 1:
                print(f"⚠️  Multiple faces found, using first one")
            
            encoding = encodings[0]
            
            # Add to database
            person_id = self.db.add_person(name, category, image_path, description, metadata)
            self.db.add_face_encoding(person_id, encoding)
            
            # Add to cache
            self.known_face_encodings.append(encoding)
            self.known_face_ids.append(person_id)
            self.known_face_categories.append(category)
            
            print(f"✓ Enrolled: {name} ({category}) - ID: {person_id}")
            return person_id
            
        except Exception as e:
            print(f"✗ Error enrolling face: {e}")
            return None
    
    def search_image_bytes(self, image_bytes: bytes) -> Dict:
        """Search local enrollments using an image uploaded in memory.

        The query image is never written to disk. Face distance is a matching
        metric, not a probability; treat results as a possible match to verify.
        """
        if not FACE_RECOGNITION_AVAILABLE:
            raise RuntimeError(
                "Face recognition is unavailable. Install the optional "
                "face-recognition dependency to enable this feature."
            )
        if not isinstance(image_bytes, (bytes, bytearray)) or not image_bytes:
            raise ValueError("Upload a non-empty image file.")
        if len(image_bytes) > MAX_FACE_SEARCH_IMAGE_BYTES:
            raise ValueError("Image is too large; the maximum upload size is 5 MB.")

        try:
            image = face_recognition.load_image_file(io.BytesIO(image_bytes))
            face_encodings = face_recognition.face_encodings(image)
        except Exception as exc:
            raise ValueError("The uploaded file is not a valid image.") from exc

        if not face_encodings:
            return {"status": "no_face"}
        if len(face_encodings) != 1:
            return {"status": "multiple_faces", "count": len(face_encodings)}

        enrolled = self.db.get_all_encodings()
        if not enrolled:
            return {"status": "no_enrolled_faces"}

        person_ids = [entry[0] for entry in enrolled]
        known_encodings = [entry[1] for entry in enrolled]
        distances = np.asarray(
            face_recognition.face_distance(known_encodings, face_encodings[0]),
            dtype=float,
        )
        if distances.size != len(person_ids) or not np.all(np.isfinite(distances)):
            raise ValueError("Could not compare the uploaded face to enrolled profiles.")

        # Build match list for all enrolled faces within tolerance, closest first
        match_entries = []
        for i, person_id in enumerate(person_ids):
            distance = float(distances[i])
            if distance <= self.tolerance:
                person = self.db.get_person(person_id)
                if person:
                    match_entries.append({
                        "id": person["id"],
                        "name": person["name"],
                        "category": person.get("category", ""),
                        "face_distance": distance,
                    })
        match_entries.sort(key=lambda m: m["face_distance"])

        if match_entries:
            return {
                "status": "matches",
                "count": len(match_entries),
                "matches": match_entries,
            }

        best_distance = float(np.min(distances))
        return {"status": "no_match", "face_distance": best_distance, "count": 0}

    def detect_and_recognize(self, frame: np.ndarray, 
                            return_annotated: bool = True) -> Tuple[List[Dict], Optional[np.ndarray]]:
        """
        Detect and recognize faces in frame
        
        Args:
            frame: Input frame (BGR)
            return_annotated: Return annotated frame
            
        Returns:
            (recognitions, annotated_frame) tuple
            recognitions: List of dicts with keys: bbox, person_id, name, category, confidence
        """
        if not FACE_RECOGNITION_AVAILABLE:
            return [], frame if return_annotated else None
        
        if len(self.known_face_encodings) == 0:
            return [], frame if return_annotated else None
        
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detect faces
            face_locations = face_recognition.face_locations(rgb_frame, model=self.model)
            
            if len(face_locations) == 0:
                return [], frame if return_annotated else None
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            recognitions = []
            annotated_frame = frame.copy() if return_annotated else None
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                # Compare with known faces
                matches = face_recognition.compare_faces(
                    self.known_face_encodings, 
                    face_encoding, 
                    tolerance=self.tolerance
                )
                
                # Get face distances
                face_distances = face_recognition.face_distance(
                    self.known_face_encodings, 
                    face_encoding
                )
                
                # Find best match
                if True in matches:
                    best_match_index = np.argmin(face_distances)
                    
                    if matches[best_match_index]:
                        person_id = self.known_face_ids[best_match_index]
                        category = self.known_face_categories[best_match_index]
                        confidence = 1.0 - face_distances[best_match_index]
                        
                        # Get person details
                        person = self.db.get_person(person_id)
                        
                        recognition = {
                            'bbox': [left, top, right, bottom],
                            'person_id': person_id,
                            'name': person['name'],
                            'category': category,
                            'confidence': float(confidence),
                            'timestamp': datetime.now()
                        }
                        
                        recognitions.append(recognition)
                        
                        # Update statistics
                        self.total_detections += 1
                        self.detections_by_category[category] = \
                            self.detections_by_category.get(category, 0) + 1
                        
                        # Draw on frame
                        if return_annotated:
                            self._draw_recognition(annotated_frame, recognition)
            
            return recognitions, annotated_frame
            
        except Exception as e:
            print(f"Error during face recognition: {e}")
            return [], frame if return_annotated else None
    
    def _draw_recognition(self, frame: np.ndarray, recognition: Dict):
        """Draw face recognition on frame"""
        left, top, right, bottom = recognition['bbox']
        name = recognition['name']
        category = recognition['category']
        confidence = recognition['confidence']
        
        # Color based on category
        colors = {
            'missing': (0, 165, 255),   # Orange
            'wanted': (0, 0, 255),      # Red
            'vip': (255, 0, 255)        # Magenta
        }
        color = colors.get(category, (0, 255, 0))
        
        # Draw face box
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Draw label
        category_emoji = {'missing': '🔍', 'wanted': '🚨', 'vip': '⭐'}
        emoji = category_emoji.get(category, '👤')
        label = f"{emoji} {name} ({category.upper()}) {confidence:.0%}"
        
        # Background for label
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (left, top - label_size[1] - 10), 
                     (left + label_size[0], top), color, -1)
        
        # Text
        cv2.putText(frame, label, (left, top - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Add category indicator
        if category in ['wanted', 'missing']:
            self._add_alert_overlay(frame, category)
    
    def _add_alert_overlay(self, frame: np.ndarray, category: str):
        """Add alert overlay for critical categories"""
        if category == 'wanted':
            text = "⚠️ WANTED PERSON DETECTED ⚠️"
            color = (0, 0, 255)
        elif category == 'missing':
            text = "🔍 MISSING PERSON FOUND 🔍"
            color = (0, 165, 255)
        else:
            return
        
        # Add semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], 50), color, -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        # Add text
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
        text_x = (frame.shape[1] - text_size[0]) // 2
        cv2.putText(frame, text, (text_x, 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    def should_alert(self, person_id: int) -> bool:
        """Check if we should send alert for this person (cooldown check)"""
        current_time = time.time()
        last_time = self.last_detections.get(person_id, 0)
        
        if current_time - last_time >= self.detection_cooldown:
            self.last_detections[person_id] = current_time
            return True
        
        return False
    
    def save_detection_screenshot(self, frame: np.ndarray, recognition: Dict) -> str:
        """Save screenshot of face detection"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        person_id = recognition['person_id']
        category = recognition['category']
        filename = f"{self.screenshot_dir}/face_{category}_{person_id}_{timestamp}.jpg"
        
        cv2.imwrite(filename, frame)
        return filename
    
    def record_detection(self, recognition: Dict, screenshot_path: str = None):
        """Record detection in database"""
        self.db.add_detection(
            person_id=recognition['person_id'],
            confidence=recognition['confidence'],
            location="Camera",
            screenshot_path=screenshot_path
        )
    
    def get_statistics(self) -> Dict:
        """Get recognition statistics"""
        db_stats = self.db.get_statistics()
        
        return {
            'total_detections': self.total_detections,
            'by_category': self.detections_by_category.copy(),
            'database': db_stats,
            'known_faces': len(self.known_face_encodings),
            'screenshot_dir': self.screenshot_dir
        }
    
    def get_recent_detections(self, limit: int = 10) -> List[Dict]:
        """Get recent face detections from database"""
        return self.db.get_detections(limit=limit)


class FaceAlertManager:
    """Manages alerts for face recognition"""
    
    def __init__(self):
        self.last_alerts = {}
        self.alert_cooldown = 10  # seconds
        self.alert_history = []
    
    def check_face_alerts(self, recognitions: List[Dict]) -> List[Dict]:
        """
        Check recognitions and generate alerts
        
        Args:
            recognitions: List of face recognitions
            
        Returns:
            List of alert dictionaries
        """
        import time
        alerts = []
        current_time = time.time()
        
        for recognition in recognitions:
            person_id = recognition['person_id']
            category = recognition['category']
            
            # Only alert for wanted and missing
            if category not in ['wanted', 'missing']:
                continue
            
            # Check cooldown
            last_alert = self.last_alerts.get(person_id, 0)
            if current_time - last_alert < self.alert_cooldown:
                continue
            
            # Create alert
            alert = {
                'person_id': person_id,
                'name': recognition['name'],
                'category': category,
                'confidence': recognition['confidence'],
                'timestamp': current_time
            }
            
            alerts.append(alert)
            self.alert_history.append(alert)
            self.last_alerts[person_id] = current_time
        
        return alerts


if __name__ == "__main__":
    # Test face recognition engine
    print("Testing Face Recognition Engine...")
    
    if not FACE_RECOGNITION_AVAILABLE:
        print("⚠️  face_recognition library not installed")
        print("   Install with: pip install face-recognition")
        print("   Note: Requires dlib and cmake")
    else:
        engine = FaceRecognitionEngine()
        print("✓ Face recognition engine ready")
        
        # Test database
        stats = engine.get_statistics()
        print(f"✓ Statistics: {stats}")
