"""
Flow Pattern Analyzer Module
Analyzes crowd movement patterns, zone transitions, and identifies bottlenecks
"""
import numpy as np
import cv2
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from dataclasses import dataclass, field
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FlowMetrics:
    """Flow pattern analysis metrics"""
    time_range: Tuple[datetime, datetime]
    
    # Zone transition matrix
    transition_matrix: Dict[Tuple[str, str], int] = field(default_factory=dict)  # (from_zone, to_zone) -> count
    transition_probabilities: Dict[Tuple[str, str], float] = field(default_factory=dict)
    
    # Movement vectors
    average_vectors: Dict[str, Tuple[float, float]] = field(default_factory=dict)  # zone_id -> (dx, dy)
    
    # Bottleneck detection
    bottlenecks: List[Dict] = field(default_factory=list)  # List of bottleneck locations
    
    # Speed analysis
    average_speeds: Dict[str, float] = field(default_factory=dict)  # zone_id -> speed
    
    def get_top_transitions(self, n: int = 5) -> List[Tuple[str, str, int]]:
        """
        Get top N zone transitions by count
        
        Args:
            n: Number of top transitions to return
            
        Returns:
            List of (from_zone, to_zone, count) tuples sorted by count descending
        """
        # Sort transitions by count
        sorted_transitions = sorted(
            self.transition_matrix.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # Return top N
        return [(from_zone, to_zone, count) 
                for (from_zone, to_zone), count in sorted_transitions[:n]]


class FlowPatternAnalyzer:
    """Analyzes crowd movement and flow patterns"""
    
    def __init__(self):
        """Initialize flow pattern analyzer"""
        logger.info("✓ Flow Pattern Analyzer initialized")
    
    def analyze_trajectories(self, tracks: List[Dict]) -> FlowMetrics:
        """
        Analyze movement trajectories and calculate flow metrics
        
        Args:
            tracks: List of track dictionaries with keys:
                - track_id: int
                - first_seen: datetime
                - last_seen: datetime
                - positions: List[Tuple[int, int]]
                - timestamps: List[datetime]
                - zones_visited: List[str]
                - zone_dwell_times: Dict[str, float]
                - total_distance: float
                - average_speed: float
                - status: str
                
        Returns:
            FlowMetrics object with all calculated flow data
            
        Validates:
            - Requirements 6.1, 6.2, 6.3, 6.4, 6.6
            - Property 14: Transition Probability Validity
            - Property 15: Speed Calculation
            - Property 37: FlowMetrics Completeness
        """
        if not tracks:
            logger.warning("No tracks provided for flow analysis")
            # Return empty FlowMetrics
            return FlowMetrics(
                time_range=(datetime.now(), datetime.now()),
                transition_matrix={},
                transition_probabilities={},
                average_vectors={},
                bottlenecks=[],
                average_speeds={}
            )
        
        # Determine time range from tracks
        first_seen_times = [t['first_seen'] for t in tracks]
        last_seen_times = [t['last_seen'] for t in tracks]
        time_range = (min(first_seen_times), max(last_seen_times))
        
        # Calculate zone transitions and probabilities
        transition_matrix, transition_probabilities = self.calculate_zone_transitions(tracks)
        
        # Calculate average movement vectors per zone
        average_vectors = self._calculate_average_vectors(tracks)
        
        # Calculate average speeds per zone
        average_speeds = {}
        all_zones = set()
        for track in tracks:
            all_zones.update(track.get('zones_visited', []))
        
        for zone_id in all_zones:
            average_speeds[zone_id] = self.calculate_average_speed(tracks, zone_id)
        
        # Create FlowMetrics object
        flow_metrics = FlowMetrics(
            time_range=time_range,
            transition_matrix=transition_matrix,
            transition_probabilities=transition_probabilities,
            average_vectors=average_vectors,
            bottlenecks=[],  # Will be populated by identify_bottlenecks
            average_speeds=average_speeds
        )
        
        # Identify bottlenecks
        flow_metrics.bottlenecks = self.identify_bottlenecks(flow_metrics)
        
        logger.info(f"✓ Analyzed {len(tracks)} tracks: "
                   f"{len(transition_matrix)} transitions, "
                   f"{len(average_speeds)} zones, "
                   f"{len(flow_metrics.bottlenecks)} bottlenecks")
        
        return flow_metrics
    
    def calculate_zone_transitions(self, tracks: List[Dict]) -> Tuple[Dict[Tuple[str, str], int], 
                                                                       Dict[Tuple[str, str], float]]:
        """
        Calculate zone transition matrix and probabilities
        
        Args:
            tracks: List of track dictionaries
            
        Returns:
            Tuple of (transition_matrix, transition_probabilities)
            - transition_matrix: Dict mapping (from_zone, to_zone) -> count
            - transition_probabilities: Dict mapping (from_zone, to_zone) -> probability
            
        Validates:
            - Requirements 6.1, 6.2
            - Property 14: Transition Probability Validity
        """
        transition_matrix = {}
        
        # Count transitions between consecutive zones
        for track in tracks:
            zones_visited = track.get('zones_visited', [])
            
            # Count transitions between consecutive zones
            for i in range(len(zones_visited) - 1):
                from_zone = zones_visited[i]
                to_zone = zones_visited[i + 1]
                
                # Only count actual transitions (not staying in same zone)
                if from_zone != to_zone:
                    key = (from_zone, to_zone)
                    transition_matrix[key] = transition_matrix.get(key, 0) + 1
        
        # Calculate transition probabilities
        transition_probabilities = {}
        zone_totals = {}
        
        # Count total transitions from each zone
        for (from_zone, to_zone), count in transition_matrix.items():
            zone_totals[from_zone] = zone_totals.get(from_zone, 0) + count
        
        # Calculate probabilities
        for (from_zone, to_zone), count in transition_matrix.items():
            total = zone_totals[from_zone]
            probability = count / total if total > 0 else 0.0
            transition_probabilities[(from_zone, to_zone)] = probability
        
        return transition_matrix, transition_probabilities
    
    def _calculate_average_vectors(self, tracks: List[Dict]) -> Dict[str, Tuple[float, float]]:
        """
        Calculate average movement vectors per zone
        
        Args:
            tracks: List of track dictionaries
            
        Returns:
            Dict mapping zone_id -> (avg_dx, avg_dy)
            
        Validates:
            - Requirements 6.3
        """
        zone_vectors = {}  # zone_id -> list of (dx, dy) vectors
        
        for track in tracks:
            positions = track.get('positions', [])
            zones_visited = track.get('zones_visited', [])
            
            # Calculate movement vectors between consecutive positions
            for i in range(len(positions) - 1):
                pos1 = positions[i]
                pos2 = positions[i + 1]
                
                # Calculate movement vector
                dx = pos2[0] - pos1[0]
                dy = pos2[1] - pos1[1]
                
                # Associate with zone (use zone at position i)
                # For simplicity, we'll use the zones_visited list
                # In a more sophisticated implementation, we'd determine zone from position
                if i < len(zones_visited):
                    zone_id = zones_visited[min(i, len(zones_visited) - 1)]
                    if zone_id:
                        if zone_id not in zone_vectors:
                            zone_vectors[zone_id] = []
                        zone_vectors[zone_id].append((dx, dy))
        
        # Calculate average vectors per zone
        average_vectors = {}
        for zone_id, vectors in zone_vectors.items():
            if vectors:
                avg_dx = np.mean([v[0] for v in vectors])
                avg_dy = np.mean([v[1] for v in vectors])
                average_vectors[zone_id] = (float(avg_dx), float(avg_dy))
            else:
                average_vectors[zone_id] = (0.0, 0.0)
        
        return average_vectors
    
    def calculate_average_speed(self, tracks: List[Dict], zone_id: str) -> float:
        """
        Calculate average movement speed in a specific zone
        
        Args:
            tracks: List of track dictionaries
            zone_id: Zone identifier
            
        Returns:
            Average speed in pixels per second for the zone
            
        Validates:
            - Requirements 6.4
            - Property 15: Speed Calculation
        """
        speeds = []
        
        for track in tracks:
            zones_visited = track.get('zones_visited', [])
            zone_dwell_times = track.get('zone_dwell_times', {})
            
            # Check if track visited this zone
            if zone_id not in zones_visited:
                continue
            
            # Get dwell time for this zone
            dwell_time = zone_dwell_times.get(zone_id, 0.0)
            
            if dwell_time <= 0:
                continue
            
            # Calculate distance traveled in this zone
            # For simplicity, we'll estimate based on positions while in zone
            positions = track.get('positions', [])
            timestamps = track.get('timestamps', [])
            
            # Find positions corresponding to this zone
            zone_positions = []
            for i, zone in enumerate(zones_visited):
                if zone == zone_id and i < len(positions):
                    zone_positions.append(positions[i])
            
            # Calculate path distance
            distance = 0.0
            for i in range(len(zone_positions) - 1):
                pos1 = zone_positions[i]
                pos2 = zone_positions[i + 1]
                dist = np.sqrt((pos2[0] - pos1[0])**2 + (pos2[1] - pos1[1])**2)
                distance += dist
            
            # Calculate speed
            if dwell_time > 0:
                speed = distance / dwell_time
                speeds.append(speed)
        
        # Return average speed
        if speeds:
            return float(np.mean(speeds))
        else:
            return 0.0
    
    def identify_bottlenecks(self, flow_metrics: FlowMetrics, 
                            density_threshold: float = 0.7,
                            speed_threshold: float = 0.5) -> List[Dict]:
        """
        Identify bottlenecks as locations with high density and low speed
        
        Args:
            flow_metrics: FlowMetrics object with calculated metrics
            density_threshold: Threshold for high density (not used in current implementation)
            speed_threshold: Relative speed threshold (0-1, where 1 is max speed)
            
        Returns:
            List of bottleneck dictionaries with keys:
                - zone_id: str
                - average_speed: float
                - transition_count: int
                - severity: str ('low', 'medium', 'high')
                
        Validates:
            - Requirements 6.5
        """
        bottlenecks = []
        
        if not flow_metrics.average_speeds:
            return bottlenecks
        
        # Calculate speed statistics
        speeds = list(flow_metrics.average_speeds.values())
        if not speeds:
            return bottlenecks
        
        max_speed = max(speeds)
        if max_speed == 0:
            return bottlenecks
        
        # Identify zones with low relative speed
        for zone_id, speed in flow_metrics.average_speeds.items():
            relative_speed = speed / max_speed if max_speed > 0 else 0.0
            
            # Check if speed is below threshold
            if relative_speed < speed_threshold:
                # Count transitions through this zone
                transition_count = 0
                for (from_zone, to_zone), count in flow_metrics.transition_matrix.items():
                    if from_zone == zone_id or to_zone == zone_id:
                        transition_count += count
                
                # Determine severity based on relative speed
                if relative_speed < 0.2:
                    severity = 'high'
                elif relative_speed < 0.4:
                    severity = 'medium'
                else:
                    severity = 'low'
                
                bottlenecks.append({
                    'zone_id': zone_id,
                    'average_speed': speed,
                    'relative_speed': relative_speed,
                    'transition_count': transition_count,
                    'severity': severity
                })
        
        # Sort by severity and speed
        severity_order = {'high': 0, 'medium': 1, 'low': 2}
        bottlenecks.sort(key=lambda x: (severity_order[x['severity']], x['average_speed']))
        
        logger.info(f"✓ Identified {len(bottlenecks)} bottlenecks")
        
        return bottlenecks
    
    def generate_flow_visualization(self, flow_metrics: FlowMetrics, 
                                   frame_shape: Tuple[int, int],
                                   zone_centers: Optional[Dict[str, Tuple[int, int]]] = None) -> np.ndarray:
        """
        Generate flow pattern visualization with arrows showing movement
        
        Args:
            flow_metrics: FlowMetrics object with calculated metrics
            frame_shape: (height, width) of target frame
            zone_centers: Optional dict mapping zone_id -> (x, y) center position
                         If not provided, arrows will be drawn at origin
            
        Returns:
            BGR image with flow arrows as numpy array
            
        Validates:
            - Requirements 6.6
        """
        height, width = frame_shape
        
        # Create blank image
        flow_image = np.zeros((height, width, 3), dtype=np.uint8)
        
        # If no zone centers provided, we can't draw meaningful arrows
        if zone_centers is None:
            logger.warning("No zone centers provided, returning blank flow visualization")
            # Add text indicating no zone centers
            cv2.putText(flow_image, "No zone centers available", (10, height // 2),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
            return flow_image
        
        # Draw movement vectors for each zone
        for zone_id, (dx, dy) in flow_metrics.average_vectors.items():
            if zone_id not in zone_centers:
                continue
            
            center_x, center_y = zone_centers[zone_id]
            
            # Scale vector for visibility (multiply by factor)
            scale_factor = 5.0
            end_x = int(center_x + dx * scale_factor)
            end_y = int(center_y + dy * scale_factor)
            
            # Ensure coordinates are within bounds
            end_x = max(0, min(end_x, width - 1))
            end_y = max(0, min(end_y, height - 1))
            
            # Determine arrow color based on speed
            speed = flow_metrics.average_speeds.get(zone_id, 0.0)
            max_speed = max(flow_metrics.average_speeds.values()) if flow_metrics.average_speeds else 1.0
            
            if max_speed > 0:
                speed_ratio = speed / max_speed
            else:
                speed_ratio = 0.0
            
            # Color: green (fast) to red (slow)
            color = (
                int(255 * (1 - speed_ratio)),  # Blue
                int(255 * speed_ratio),         # Green
                0                                # Red
            )
            
            # Draw arrow
            cv2.arrowedLine(flow_image, (center_x, center_y), (end_x, end_y),
                          color, 2, tipLength=0.3)
            
            # Draw zone center
            cv2.circle(flow_image, (center_x, center_y), 5, (255, 255, 255), -1)
            
            # Add zone label
            cv2.putText(flow_image, zone_id, (center_x + 10, center_y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Draw transition arrows between zones
        # Get top transitions
        top_transitions = flow_metrics.get_top_transitions(n=10)
        
        for from_zone, to_zone, count in top_transitions:
            if from_zone not in zone_centers or to_zone not in zone_centers:
                continue
            
            from_x, from_y = zone_centers[from_zone]
            to_x, to_y = zone_centers[to_zone]
            
            # Calculate transition probability
            prob = flow_metrics.transition_probabilities.get((from_zone, to_zone), 0.0)
            
            # Line thickness based on probability
            thickness = max(1, int(prob * 5))
            
            # Color based on count (yellow to orange)
            color = (0, int(165 + 90 * prob), int(255 * prob))
            
            # Draw curved arrow (offset from center to avoid overlap)
            offset = 10
            cv2.arrowedLine(flow_image, 
                          (from_x + offset, from_y + offset), 
                          (to_x - offset, to_y - offset),
                          color, thickness, tipLength=0.2)
        
        # Add legend
        legend_y = 30
        cv2.putText(flow_image, "Flow Visualization", (10, legend_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(flow_image, "Arrow color: Green=Fast, Red=Slow", (10, legend_y + 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(flow_image, "Line thickness: Transition probability", (10, legend_y + 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        logger.info(f"✓ Generated flow visualization: {width}x{height}")
        
        return flow_image


if __name__ == "__main__":
    # Test flow pattern analyzer
    print("Testing Flow Pattern Analyzer...")
    
    # Initialize analyzer
    analyzer = FlowPatternAnalyzer()
    
    # Create mock track data
    mock_tracks = [
        {
            'track_id': 1,
            'first_seen': datetime(2024, 1, 1, 10, 0, 0),
            'last_seen': datetime(2024, 1, 1, 10, 5, 0),
            'positions': [(100, 100), (150, 120), (200, 140), (250, 160)],
            'timestamps': [
                datetime(2024, 1, 1, 10, 0, 0),
                datetime(2024, 1, 1, 10, 1, 0),
                datetime(2024, 1, 1, 10, 2, 0),
                datetime(2024, 1, 1, 10, 3, 0)
            ],
            'zones_visited': ['zone_A', 'zone_A', 'zone_B', 'zone_B'],
            'zone_dwell_times': {'zone_A': 120.0, 'zone_B': 180.0},
            'total_distance': 200.0,
            'average_speed': 0.67,
            'status': 'completed'
        },
        {
            'track_id': 2,
            'first_seen': datetime(2024, 1, 1, 10, 1, 0),
            'last_seen': datetime(2024, 1, 1, 10, 6, 0),
            'positions': [(120, 110), (170, 130), (220, 150), (270, 170), (320, 190)],
            'timestamps': [
                datetime(2024, 1, 1, 10, 1, 0),
                datetime(2024, 1, 1, 10, 2, 0),
                datetime(2024, 1, 1, 10, 3, 0),
                datetime(2024, 1, 1, 10, 4, 0),
                datetime(2024, 1, 1, 10, 5, 0)
            ],
            'zones_visited': ['zone_A', 'zone_B', 'zone_B', 'zone_C', 'zone_C'],
            'zone_dwell_times': {'zone_A': 60.0, 'zone_B': 120.0, 'zone_C': 120.0},
            'total_distance': 280.0,
            'average_speed': 0.93,
            'status': 'completed'
        },
        {
            'track_id': 3,
            'first_seen': datetime(2024, 1, 1, 10, 2, 0),
            'last_seen': datetime(2024, 1, 1, 10, 4, 0),
            'positions': [(300, 200), (280, 180), (260, 160)],
            'timestamps': [
                datetime(2024, 1, 1, 10, 2, 0),
                datetime(2024, 1, 1, 10, 3, 0),
                datetime(2024, 1, 1, 10, 4, 0)
            ],
            'zones_visited': ['zone_C', 'zone_B', 'zone_B'],
            'zone_dwell_times': {'zone_C': 60.0, 'zone_B': 60.0},
            'total_distance': 56.6,
            'average_speed': 0.47,
            'status': 'completed'
        }
    ]
    
    print(f"✓ Created {len(mock_tracks)} mock tracks")
    
    # Test 1: Analyze trajectories
    flow_metrics = analyzer.analyze_trajectories(mock_tracks)
    print(f"✓ Analyzed trajectories")
    print(f"  Time range: {flow_metrics.time_range[0]} to {flow_metrics.time_range[1]}")
    print(f"  Transitions: {len(flow_metrics.transition_matrix)}")
    print(f"  Zones with vectors: {len(flow_metrics.average_vectors)}")
    print(f"  Zones with speeds: {len(flow_metrics.average_speeds)}")
    print(f"  Bottlenecks: {len(flow_metrics.bottlenecks)}")
    
    # Test 2: Check transition matrix
    print("\n✓ Transition Matrix:")
    for (from_zone, to_zone), count in flow_metrics.transition_matrix.items():
        prob = flow_metrics.transition_probabilities[(from_zone, to_zone)]
        print(f"  {from_zone} -> {to_zone}: {count} transitions (p={prob:.2f})")
    
    # Test 3: Check average vectors
    print("\n✓ Average Movement Vectors:")
    for zone_id, (dx, dy) in flow_metrics.average_vectors.items():
        print(f"  {zone_id}: dx={dx:.2f}, dy={dy:.2f}")
    
    # Test 4: Check average speeds
    print("\n✓ Average Speeds:")
    for zone_id, speed in flow_metrics.average_speeds.items():
        print(f"  {zone_id}: {speed:.2f} pixels/second")
    
    # Test 5: Check bottlenecks
    print("\n✓ Bottlenecks:")
    for bottleneck in flow_metrics.bottlenecks:
        print(f"  {bottleneck['zone_id']}: speed={bottleneck['average_speed']:.2f}, "
              f"severity={bottleneck['severity']}, transitions={bottleneck['transition_count']}")
    
    # Test 6: Get top transitions
    top_transitions = flow_metrics.get_top_transitions(n=3)
    print("\n✓ Top 3 Transitions:")
    for from_zone, to_zone, count in top_transitions:
        print(f"  {from_zone} -> {to_zone}: {count}")
    
    # Test 7: Generate flow visualization
    zone_centers = {
        'zone_A': (150, 150),
        'zone_B': (250, 200),
        'zone_C': (350, 250)
    }
    
    flow_viz = analyzer.generate_flow_visualization(
        flow_metrics,
        frame_shape=(480, 640),
        zone_centers=zone_centers
    )
    print(f"\n✓ Generated flow visualization: shape={flow_viz.shape}")
    
    # Test 8: Export flow visualization
    import tempfile
    import os
    
    with tempfile.TemporaryDirectory() as tmpdir:
        viz_path = os.path.join(tmpdir, 'test_flow_viz.png')
        cv2.imwrite(viz_path, flow_viz)
        
        if os.path.exists(viz_path):
            print(f"✓ Exported flow visualization: {viz_path}")
        else:
            print("✗ Failed to export flow visualization")
    
    # Test 9: Empty tracks
    empty_flow = analyzer.analyze_trajectories([])
    print(f"\n✓ Handled empty tracks: {len(empty_flow.transition_matrix)} transitions")
    
    # Test 10: Single track with single zone
    single_track = [{
        'track_id': 99,
        'first_seen': datetime(2024, 1, 1, 10, 0, 0),
        'last_seen': datetime(2024, 1, 1, 10, 1, 0),
        'positions': [(100, 100), (110, 110)],
        'timestamps': [datetime(2024, 1, 1, 10, 0, 0), datetime(2024, 1, 1, 10, 1, 0)],
        'zones_visited': ['zone_A', 'zone_A'],
        'zone_dwell_times': {'zone_A': 60.0},
        'total_distance': 14.14,
        'average_speed': 0.24,
        'status': 'completed'
    }]
    
    single_flow = analyzer.analyze_trajectories(single_track)
    print(f"✓ Handled single-zone track: {len(single_flow.transition_matrix)} transitions")
    
    print("\n✓ Flow Pattern Analyzer test complete")
