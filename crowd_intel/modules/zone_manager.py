"""
Zone Manager Module
Define, monitor, and visualize zones with 4-color categorization
"""
import cv2
import numpy as np
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class ZoneLevel(Enum):
    """Zone crowd level categories"""
    GREEN = 0   # Safe
    YELLOW = 1  # Moderate
    RED = 2     # Crowded
    BLACK = 3   # Critical/Dangerous


@dataclass
class Zone:
    """Represents a monitored zone"""
    id: str
    name: str
    polygon: List[Tuple[int, int]]  # List of (x, y) points
    limits: Dict[str, int]  # green, yellow, red, black thresholds
    enabled: bool = True
    
    # Runtime data
    person_count: int = 0
    level: ZoneLevel = ZoneLevel.GREEN
    detections: List[dict] = None
    
    def __post_init__(self):
        if self.detections is None:
            self.detections = []
    
    def get_color(self) -> Tuple[int, int, int]:
        """Get BGR color for current level"""
        colors = {
            ZoneLevel.GREEN: (0, 255, 0),      # Green
            ZoneLevel.YELLOW: (0, 255, 255),   # Yellow
            ZoneLevel.RED: (0, 0, 255),        # Red
            ZoneLevel.BLACK: (0, 0, 0)         # Black
        }
        return colors[self.level]
    
    def get_level_name(self) -> str:
        """Get level name"""
        names = {
            ZoneLevel.GREEN: "SAFE",
            ZoneLevel.YELLOW: "MODERATE",
            ZoneLevel.RED: "CROWDED",
            ZoneLevel.BLACK: "CRITICAL"
        }
        return names[self.level]
    
    def update_level(self):
        """Update zone level based on person count"""
        count = self.person_count
        
        if count <= self.limits.get('green', 5):
            self.level = ZoneLevel.GREEN
        elif count <= self.limits.get('yellow', 15):
            self.level = ZoneLevel.YELLOW
        elif count <= self.limits.get('red', 30):
            self.level = ZoneLevel.RED
        else:
            self.level = ZoneLevel.BLACK


class ZoneManager:
    """Manages multiple zones and monitors crowd levels"""
    
    def __init__(self, zones: List[Zone] = None):
        """
        Initialize zone manager
        
        Args:
            zones: List of Zone objects
        """
        self.zones = zones or []
        self.frame_shape = None
        
        # Statistics
        self.total_checks = 0
        self.alerts_by_zone = {}
    
    def add_zone(self, zone: Zone):
        """Add a zone to monitor"""
        self.zones.append(zone)
        self.alerts_by_zone[zone.id] = 0
    
    def remove_zone(self, zone_id: str) -> bool:
        """Remove a zone by ID"""
        for i, zone in enumerate(self.zones):
            if zone.id == zone_id:
                self.zones.pop(i)
                return True
        return False
    
    def get_zone(self, zone_id: str) -> Optional[Zone]:
        """Get zone by ID"""
        for zone in self.zones:
            if zone.id == zone_id:
                return zone
        return None
    
    def create_grid_zones(self, frame_width: int, frame_height: int, 
                         rows: int = 2, cols: int = 2) -> List[Zone]:
        """
        Create a grid of zones automatically
        
        Args:
            frame_width: Frame width
            frame_height: Frame height
            rows: Number of rows
            cols: Number of columns
            
        Returns:
            List of created zones
        """
        zones = []
        cell_width = frame_width // cols
        cell_height = frame_height // rows
        
        for row in range(rows):
            for col in range(cols):
                # Calculate zone boundaries
                x1 = col * cell_width
                y1 = row * cell_height
                x2 = x1 + cell_width
                y2 = y1 + cell_height
                
                # Create polygon (rectangle)
                polygon = [
                    (x1, y1),
                    (x2, y1),
                    (x2, y2),
                    (x1, y2)
                ]
                
                # Create zone
                zone_id = f"zone_{row}_{col}"
                zone_name = f"Zone {row+1}-{col+1}"
                
                zone = Zone(
                    id=zone_id,
                    name=zone_name,
                    polygon=polygon,
                    limits={'green': 5, 'yellow': 15, 'red': 30, 'black': 50}
                )
                
                zones.append(zone)
                self.add_zone(zone)
        
        return zones
    
    def point_in_polygon(self, point: Tuple[int, int], polygon: List[Tuple[int, int]]) -> bool:
        """
        Check if point is inside polygon using ray casting algorithm
        
        Args:
            point: (x, y) point to check
            polygon: List of (x, y) polygon vertices
            
        Returns:
            True if point is inside polygon
        """
        x, y = point
        n = len(polygon)
        inside = False
        
        p1x, p1y = polygon[0]
        for i in range(1, n + 1):
            p2x, p2y = polygon[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        
        return inside
    
    def get_detection_center(self, detection: dict) -> Tuple[int, int]:
        """
        Get center point of detection bounding box
        
        Args:
            detection: Detection dict with 'bbox' key
            
        Returns:
            (x, y) center point
        """
        bbox = detection['bbox']
        x1, y1, x2, y2 = bbox
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2
        return (center_x, center_y)
    
    def analyze_zones(self, detections: List[dict]) -> Dict[str, Zone]:
        """
        Analyze all zones and count persons in each
        
        Args:
            detections: List of person detections
            
        Returns:
            Dictionary of zone_id -> Zone with updated counts
        """
        self.total_checks += 1
        
        # Reset all zone counts
        for zone in self.zones:
            zone.person_count = 0
            zone.detections = []
        
        # Count persons in each zone
        for detection in detections:
            center = self.get_detection_center(detection)
            
            for zone in self.zones:
                if not zone.enabled:
                    continue
                
                if self.point_in_polygon(center, zone.polygon):
                    zone.person_count += 1
                    zone.detections.append(detection)
        
        # Update zone levels
        for zone in self.zones:
            zone.update_level()
        
        # Return as dictionary
        return {zone.id: zone for zone in self.zones}
    
    def draw_zones(self, frame: np.ndarray, show_labels: bool = True, 
                   show_counts: bool = True, alpha: float = 0.3) -> np.ndarray:
        """
        Draw zones on frame with color-coded overlays
        
        Args:
            frame: Input frame
            show_labels: Show zone names
            show_counts: Show person counts
            alpha: Transparency of zone overlay (0-1)
            
        Returns:
            Frame with zones drawn
        """
        overlay = frame.copy()
        
        for zone in self.zones:
            if not zone.enabled:
                continue
            
            # Get zone color
            color = zone.get_color()
            
            # Draw filled polygon
            pts = np.array(zone.polygon, np.int32)
            pts = pts.reshape((-1, 1, 2))
            cv2.fillPoly(overlay, [pts], color)
            
            # Draw polygon border (thicker)
            cv2.polylines(frame, [pts], True, color, 3)
            
            # Calculate zone center for text
            moments = cv2.moments(pts)
            if moments['m00'] != 0:
                cx = int(moments['m10'] / moments['m00'])
                cy = int(moments['m01'] / moments['m00'])
            else:
                # Fallback to first point
                cx, cy = zone.polygon[0]
            
            # Draw zone label
            if show_labels:
                label = zone.name
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
                
                # Background for label
                cv2.rectangle(frame, 
                            (cx - label_size[0]//2 - 5, cy - 40),
                            (cx + label_size[0]//2 + 5, cy - 10),
                            color, -1)
                
                # Text
                cv2.putText(frame, label, 
                          (cx - label_size[0]//2, cy - 20),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Draw count and status
            if show_counts:
                count_text = f"{zone.person_count} persons"
                status_text = zone.get_level_name()
                
                # Count
                cv2.putText(frame, count_text,
                          (cx - 50, cy + 10),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # Status
                cv2.putText(frame, status_text,
                          (cx - 50, cy + 35),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Blend overlay with original frame
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
        
        return frame
    
    def draw_zone_legend(self, frame: np.ndarray, x: int = 10, y: int = 10):
        """
        Draw color legend for zones
        
        Args:
            frame: Input frame
            x: Legend x position
            y: Legend y position
        """
        legend_items = [
            ("GREEN: Safe", (0, 255, 0)),
            ("YELLOW: Moderate", (0, 255, 255)),
            ("RED: Crowded", (0, 0, 255)),
            ("BLACK: Critical", (0, 0, 0))
        ]
        
        for i, (text, color) in enumerate(legend_items):
            y_pos = y + i * 25
            
            # Draw color box
            cv2.rectangle(frame, (x, y_pos), (x + 20, y_pos + 15), color, -1)
            cv2.rectangle(frame, (x, y_pos), (x + 20, y_pos + 15), (255, 255, 255), 1)
            
            # Draw text
            cv2.putText(frame, text, (x + 25, y_pos + 12),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    def get_critical_zones(self) -> List[Zone]:
        """Get all zones at RED or BLACK level"""
        return [z for z in self.zones if z.level in [ZoneLevel.RED, ZoneLevel.BLACK]]
    
    def get_zone_statistics(self) -> dict:
        """Get statistics for all zones"""
        stats = {
            'total_zones': len(self.zones),
            'enabled_zones': len([z for z in self.zones if z.enabled]),
            'by_level': {
                'green': len([z for z in self.zones if z.level == ZoneLevel.GREEN]),
                'yellow': len([z for z in self.zones if z.level == ZoneLevel.YELLOW]),
                'red': len([z for z in self.zones if z.level == ZoneLevel.RED]),
                'black': len([z for z in self.zones if z.level == ZoneLevel.BLACK])
            },
            'total_persons': sum(z.person_count for z in self.zones),
            'critical_zones': len(self.get_critical_zones()),
            'total_checks': self.total_checks
        }
        
        # Per-zone details
        stats['zones'] = []
        for zone in self.zones:
            stats['zones'].append({
                'id': zone.id,
                'name': zone.name,
                'count': zone.person_count,
                'level': zone.get_level_name(),
                'enabled': zone.enabled
            })
        
        return stats
    
    def export_zones_config(self) -> List[dict]:
        """Export zones configuration for saving to config file"""
        config = []
        for zone in self.zones:
            config.append({
                'id': zone.id,
                'name': zone.name,
                'polygon': zone.polygon,
                'limits': zone.limits,
                'enabled': zone.enabled
            })
        return config
    
    @staticmethod
    def load_zones_from_config(config: List[dict]) -> List[Zone]:
        """Load zones from configuration"""
        zones = []
        for zone_config in config:
            zone = Zone(
                id=zone_config['id'],
                name=zone_config['name'],
                polygon=zone_config['polygon'],
                limits=zone_config['limits'],
                enabled=zone_config.get('enabled', True)
            )
            zones.append(zone)
        return zones


class ZoneAlertManager:
    """Manages alerts for zone monitoring"""
    
    def __init__(self):
        self.last_alerts = {}  # zone_id -> timestamp
        self.alert_cooldown = 10  # seconds
        self.alert_history = []
    
    def check_zone_alerts(self, zones: Dict[str, Zone]) -> List[dict]:
        """
        Check zones and generate alerts for critical levels
        
        Args:
            zones: Dictionary of zone_id -> Zone
            
        Returns:
            List of alert dictionaries
        """
        import time
        alerts = []
        current_time = time.time()
        
        for zone_id, zone in zones.items():
            # Check if zone is at critical level
            if zone.level in [ZoneLevel.RED, ZoneLevel.BLACK]:
                # Check cooldown
                last_alert = self.last_alerts.get(zone_id, 0)
                if current_time - last_alert < self.alert_cooldown:
                    continue
                
                # Create alert
                alert = {
                    'zone_id': zone.id,
                    'zone_name': zone.name,
                    'level': zone.get_level_name(),
                    'person_count': zone.person_count,
                    'limit': zone.limits.get('red' if zone.level == ZoneLevel.RED else 'black'),
                    'timestamp': current_time
                }
                
                alerts.append(alert)
                self.alert_history.append(alert)
                self.last_alerts[zone_id] = current_time
        
        return alerts


if __name__ == "__main__":
    # Test zone manager
    print("Testing Zone Manager...")
    
    # Create test zones
    zone1 = Zone(
        id="entrance",
        name="Entrance",
        polygon=[(50, 50), (200, 50), (200, 200), (50, 200)],
        limits={'green': 5, 'yellow': 15, 'red': 30, 'black': 50}
    )
    
    zone2 = Zone(
        id="exit",
        name="Exit",
        polygon=[(250, 50), (400, 50), (400, 200), (250, 200)],
        limits={'green': 3, 'yellow': 10, 'red': 20, 'black': 40}
    )
    
    manager = ZoneManager([zone1, zone2])
    
    # Test point in polygon
    print(f"Point (100, 100) in entrance: {manager.point_in_polygon((100, 100), zone1.polygon)}")
    print(f"Point (300, 100) in entrance: {manager.point_in_polygon((300, 100), zone1.polygon)}")
    
    # Test with mock detections
    detections = [
        {'bbox': [80, 80, 120, 180]},   # In entrance
        {'bbox': [150, 100, 180, 190]}, # In entrance
        {'bbox': [280, 80, 320, 180]},  # In exit
    ]
    
    zones = manager.analyze_zones(detections)
    
    print(f"\nZone Analysis:")
    for zone_id, zone in zones.items():
        print(f"  {zone.name}: {zone.person_count} persons - {zone.get_level_name()}")
    
    print("\n✓ Zone Manager test complete")
