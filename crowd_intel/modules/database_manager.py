"""
Database Manager Module
Manages SQLite database for face recognition
"""
import sqlite3
import json
import pickle
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import numpy as np


class FaceDatabase:
    """Manages face recognition database"""
    
    def __init__(self, db_path: str = "database/faces.db"):
        """
        Initialize face database
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        
        # Create database directory if needed
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        self._init_database()
    
    def _init_database(self):
        """Create database tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Persons table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS persons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                photo_path TEXT,
                description TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Face encodings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS face_encodings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_id INTEGER NOT NULL,
                encoding BLOB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (person_id) REFERENCES persons (id) ON DELETE CASCADE
            )
        ''')
        
        # Face detections/sightings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS face_detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_id INTEGER NOT NULL,
                confidence REAL NOT NULL,
                location TEXT,
                screenshot_path TEXT,
                detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (person_id) REFERENCES persons (id) ON DELETE CASCADE
            )
        ''')
        
        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_persons_category ON persons(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_detections_person ON face_detections(person_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_detections_time ON face_detections(detected_at)')
        
        conn.commit()
        conn.close()
        
        print(f"✓ Face database initialized: {self.db_path}")
    
    def add_person(self, name: str, category: str, photo_path: str = None, 
                   description: str = None, metadata: dict = None) -> int:
        """
        Add a person to the database
        
        Args:
            name: Person's name
            category: Category (missing, wanted, vip)
            photo_path: Path to photo
            description: Description
            metadata: Additional metadata
            
        Returns:
            Person ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        metadata_json = json.dumps(metadata) if metadata else None
        
        cursor.execute('''
            INSERT INTO persons (name, category, photo_path, description, metadata)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, category, photo_path, description, metadata_json))
        
        person_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return person_id
    
    def add_face_encoding(self, person_id: int, encoding: np.ndarray) -> int:
        """
        Add face encoding for a person
        
        Args:
            person_id: Person ID
            encoding: Face encoding (128-d vector)
            
        Returns:
            Encoding ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Serialize encoding
        encoding_blob = pickle.dumps(encoding)
        
        cursor.execute('''
            INSERT INTO face_encodings (person_id, encoding)
            VALUES (?, ?)
        ''', (person_id, encoding_blob))
        
        encoding_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return encoding_id
    
    def get_person(self, person_id: int) -> Optional[Dict]:
        """Get person by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, category, photo_path, description, metadata, created_at
            FROM persons WHERE id = ?
        ''', (person_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'name': row[1],
                'category': row[2],
                'photo_path': row[3],
                'description': row[4],
                'metadata': json.loads(row[5]) if row[5] else None,
                'created_at': row[6]
            }
        return None
    
    def get_all_persons(self, category: str = None) -> List[Dict]:
        """
        Get all persons, optionally filtered by category
        
        Args:
            category: Filter by category (missing, wanted, vip)
            
        Returns:
            List of person dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if category:
            cursor.execute('''
                SELECT id, name, category, photo_path, description, metadata, created_at
                FROM persons WHERE category = ?
            ''', (category,))
        else:
            cursor.execute('''
                SELECT id, name, category, photo_path, description, metadata, created_at
                FROM persons
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        persons = []
        for row in rows:
            persons.append({
                'id': row[0],
                'name': row[1],
                'category': row[2],
                'photo_path': row[3],
                'description': row[4],
                'metadata': json.loads(row[5]) if row[5] else None,
                'created_at': row[6]
            })
        
        return persons
    
    def get_all_encodings(self) -> List[Tuple[int, np.ndarray, str]]:
        """
        Get all face encodings with person info
        
        Returns:
            List of (person_id, encoding, category) tuples
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT fe.person_id, fe.encoding, p.category
            FROM face_encodings fe
            JOIN persons p ON fe.person_id = p.id
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        encodings = []
        for row in rows:
            person_id = row[0]
            encoding = pickle.loads(row[1])
            category = row[2]
            encodings.append((person_id, encoding, category))
        
        return encodings
    
    def add_detection(self, person_id: int, confidence: float, 
                     location: str = None, screenshot_path: str = None) -> int:
        """
        Record a face detection/sighting
        
        Args:
            person_id: Person ID
            confidence: Match confidence
            location: Location description
            screenshot_path: Path to screenshot
            
        Returns:
            Detection ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO face_detections (person_id, confidence, location, screenshot_path)
            VALUES (?, ?, ?, ?)
        ''', (person_id, confidence, location, screenshot_path))
        
        detection_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return detection_id
    
    def get_detections(self, person_id: int = None, limit: int = 100) -> List[Dict]:
        """
        Get face detections
        
        Args:
            person_id: Filter by person ID
            limit: Maximum number of results
            
        Returns:
            List of detection dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if person_id:
            cursor.execute('''
                SELECT fd.id, fd.person_id, p.name, p.category, fd.confidence, 
                       fd.location, fd.screenshot_path, fd.detected_at
                FROM face_detections fd
                JOIN persons p ON fd.person_id = p.id
                WHERE fd.person_id = ?
                ORDER BY fd.detected_at DESC
                LIMIT ?
            ''', (person_id, limit))
        else:
            cursor.execute('''
                SELECT fd.id, fd.person_id, p.name, p.category, fd.confidence, 
                       fd.location, fd.screenshot_path, fd.detected_at
                FROM face_detections fd
                JOIN persons p ON fd.person_id = p.id
                ORDER BY fd.detected_at DESC
                LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        detections = []
        for row in rows:
            detections.append({
                'id': row[0],
                'person_id': row[1],
                'name': row[2],
                'category': row[3],
                'confidence': row[4],
                'location': row[5],
                'screenshot_path': row[6],
                'detected_at': row[7]
            })
        
        return detections
    
    def delete_person(self, person_id: int) -> bool:
        """Delete a person and all associated data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM persons WHERE id = ?', (person_id,))
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return deleted
    
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Count persons by category
        cursor.execute('''
            SELECT category, COUNT(*) 
            FROM persons 
            GROUP BY category
        ''')
        category_counts = dict(cursor.fetchall())
        
        # Total persons
        cursor.execute('SELECT COUNT(*) FROM persons')
        total_persons = cursor.fetchone()[0]
        
        # Total detections
        cursor.execute('SELECT COUNT(*) FROM face_detections')
        total_detections = cursor.fetchone()[0]
        
        # Recent detections (last 24 hours)
        cursor.execute('''
            SELECT COUNT(*) FROM face_detections 
            WHERE detected_at > datetime('now', '-1 day')
        ''')
        recent_detections = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_persons': total_persons,
            'by_category': category_counts,
            'total_detections': total_detections,
            'recent_detections_24h': recent_detections
        }


if __name__ == "__main__":
    # Test database
    print("Testing Face Database...")
    
    db = FaceDatabase("database/test_faces.db")
    
    # Add test person
    person_id = db.add_person(
        name="John Doe",
        category="wanted",
        description="Test person",
        metadata={'crime': 'theft', 'danger_level': 'medium'}
    )
    print(f"✓ Added person: ID {person_id}")
    
    # Add fake encoding
    fake_encoding = np.random.rand(128)
    encoding_id = db.add_face_encoding(person_id, fake_encoding)
    print(f"✓ Added encoding: ID {encoding_id}")
    
    # Get person
    person = db.get_person(person_id)
    print(f"✓ Retrieved person: {person['name']}")
    
    # Get statistics
    stats = db.get_statistics()
    print(f"✓ Statistics: {stats}")
    
    print("\n✓ Database test complete")
