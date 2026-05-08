"""
Analytics Engine Module
Core analytics processing engine that transforms raw detection data into meaningful metrics
"""
import numpy as np
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from scipy.ndimage import gaussian_filter
import logging
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Detection:
    """Person detection data"""
    bbox: List[int]  # [x1, y1, x2, y2]
    confidence: float
    class_id: int = 0
    class_name: str = 'person'
    
    def get_center(self) -> Tuple[int, int]:
        """Get center point of bounding box"""
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) // 2, (y1 + y2) // 2)
    
    def get_bottom_center(self) -> Tuple[int, int]:
        """Get bottom center point (better for tracking)"""
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) // 2, y2)


@dataclass
class PersonTrack:
    """Tracking data for a single person"""
    track_id: int
    first_seen: datetime
    last_seen: datetime
    positions: List[Tuple[int, int]] = field(default_factory=list)
    timestamps: List[datetime] = field(default_factory=list)
    zones_visited: List[str] = field(default_factory=list)
    zone_dwell_times: Dict[str, float] = field(default_factory=dict)
    zone_entry_times: Dict[str, datetime] = field(default_factory=dict)
    current_zone: Optional[str] = None
    total_distance: float = 0.0
    average_speed: float = 0.0
    status: str = 'active'
    frames_since_update: int = 0
    
    def update_position(self, position: Tuple[int, int], timestamp: datetime):
        """Update track with new position"""
        # Calculate distance from last position
        if self.positions:
            last_pos = self.positions[-1]
            distance = np.sqrt((position[0] - last_pos[0])**2 + (position[1] - last_pos[1])**2)
            self.total_distance += distance
        
        self.positions.append(position)
        self.timestamps.append(timestamp)
        self.last_seen = timestamp
        self.frames_since_update = 0
        
        # Update average speed
        if len(self.timestamps) > 1:
            total_time = (self.last_seen - self.first_seen).total_seconds()
            if total_time > 0:
                self.average_speed = self.total_distance / total_time
    
    def update_zone(self, zone_id: Optional[str], timestamp: datetime):
        """Update current zone and track zone transitions"""
        if zone_id != self.current_zone:
            # Exiting previous zone
            if self.current_zone is not None:
                entry_time = self.zone_entry_times.get(self.current_zone)
                if entry_time:
                    dwell_time = (timestamp - entry_time).total_seconds()
                    # Accumulate dwell time for this zone
                    self.zone_dwell_times[self.current_zone] = \
                        self.zone_dwell_times.get(self.current_zone, 0.0) + dwell_time
            
            # Entering new zone
            if zone_id is not None:
                if zone_id not in self.zones_visited:
                    self.zones_visited.append(zone_id)
                self.zone_entry_times[zone_id] = timestamp
            
            self.current_zone = zone_id
    
    def calculate_dwell_time(self, zone_id: str) -> float:
        """Calculate total time spent in specific zone"""
        return self.zone_dwell_times.get(zone_id, 0.0)


@dataclass
class AnalyticsFrame:
    """Analytics data for a single frame"""
    timestamp: datetime
    frame_id: int
    total_count: int
    zone_counts: Dict[str, int]
    zone_levels: Dict[str, str]
    detections: List[Detection]
    spatial_density: np.ndarray
    active_tracks: List[int]
    processing_time_ms: float = 0.0
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage"""
        return {
            'timestamp': self.timestamp,
            'frame_id': self.frame_id,
            'total_count': self.total_count,
            'zone_counts': self.zone_counts,
            'zone_levels': self.zone_levels,
            'spatial_density': self.spatial_density,
            'active_tracks': self.active_tracks,
            'processing_time_ms': self.processing_time_ms
        }


@dataclass
class PeakPeriod:
    """Represents a peak time period"""
    start_time: datetime
    end_time: datetime
    peak_count: int
    average_count: float
    duration_minutes: int
    granularity: str  # 'minute', 'hour', or 'day'
    confidence: float  # 0-1, confidence that this is a true peak
    is_recurring: bool = False
    day_of_week: str = ""
    
    def overlaps_with(self, other: 'PeakPeriod') -> bool:
        """Check if this peak overlaps with another"""
        return not (self.end_time <= other.start_time or self.start_time >= other.end_time)


class AnalyticsEngine:
    """Core analytics processing engine"""
    
    def __init__(self, frame_shape: Tuple[int, int] = (480, 640),
                 grid_resolution: Tuple[int, int] = (24, 32),
                 max_track_age: int = 30,
                 max_association_distance: float = 50.0):
        """
        Initialize analytics engine
        
        Args:
            frame_shape: (height, width) of video frame
            grid_resolution: (rows, cols) for spatial density grid
            max_track_age: Maximum frames a track can exist without detection
            max_association_distance: Maximum distance for detection-to-track association (pixels)
        """
        self.frame_shape = frame_shape
        self.grid_resolution = grid_resolution
        self.max_track_age = max_track_age
        self.max_association_distance = max_association_distance
        
        # Track management
        self.active_tracks: Dict[int, PersonTrack] = {}
        self.next_track_id = 1
        self.completed_tracks: List[PersonTrack] = []
        
        # Frame counter
        self.frame_count = 0
        
        # Performance tracking
        self.processing_times = []
        
        logger.info(f"✓ Analytics Engine initialized: frame_shape={frame_shape}, "
                   f"grid_resolution={grid_resolution}")
    
    def process_detections(self, detections: List[Dict], zones: Dict[str, any],
                          timestamp: datetime) -> AnalyticsFrame:
        """
        Process detection frame and extract analytics
        
        Args:
            detections: List of detection dicts with 'bbox', 'confidence', etc.
            zones: Dictionary of zone_id -> Zone object
            timestamp: Frame timestamp
            
        Returns:
            AnalyticsFrame with all analytics data
        """
        start_time = time.time()
        
        # Convert detection dicts to Detection objects
        detection_objects = []
        for det in detections:
            detection_objects.append(Detection(
                bbox=det['bbox'],
                confidence=det.get('confidence', 1.0),
                class_id=det.get('class_id', 0),
                class_name=det.get('class_name', 'person')
            ))
        
        # Step 1: Update person tracks
        self._update_tracks(detection_objects, timestamp)
        
        # Step 2: Assign detections to zones
        zone_counts = {}
        zone_levels = {}
        
        for zone_id, zone in zones.items():
            zone_detections = []
            
            for detection in detection_objects:
                center = detection.get_bottom_center()
                if self._point_in_zone(center, zone):
                    zone_detections.append(detection)
            
            zone_counts[zone_id] = len(zone_detections)
            zone_levels[zone_id] = self._calculate_zone_level(len(zone_detections), zone)
        
        # Step 3: Update track zones
        for track_id, track in self.active_tracks.items():
            if track.positions:
                last_pos = track.positions[-1]
                assigned_zone = None
                
                for zone_id, zone in zones.items():
                    if self._point_in_zone(last_pos, zone):
                        assigned_zone = zone_id
                        break
                
                track.update_zone(assigned_zone, timestamp)
        
        # Step 4: Calculate spatial density
        spatial_density = self._calculate_spatial_density(detection_objects)
        
        # Step 5: Create analytics frame
        self.frame_count += 1
        processing_time = (time.time() - start_time) * 1000  # Convert to ms
        self.processing_times.append(processing_time)
        
        # Log performance warning if processing takes too long
        if processing_time > 200:
            logger.warning(f"Frame processing took {processing_time:.1f}ms (target: 100ms)")
        
        analytics_frame = AnalyticsFrame(
            timestamp=timestamp,
            frame_id=self.frame_count,
            total_count=len(detection_objects),
            zone_counts=zone_counts,
            zone_levels=zone_levels,
            detections=detection_objects,
            spatial_density=spatial_density,
            active_tracks=list(self.active_tracks.keys()),
            processing_time_ms=processing_time
        )
        
        return analytics_frame
    
    def _update_tracks(self, detections: List[Detection], timestamp: datetime):
        """
        Update person tracks using detection-to-track association
        
        Args:
            detections: List of Detection objects
            timestamp: Current frame timestamp
        """
        # Increment frames_since_update for all tracks
        for track in self.active_tracks.values():
            track.frames_since_update += 1
        
        # If no detections, just age tracks
        if not detections:
            self._remove_old_tracks()
            return
        
        # Build cost matrix for Hungarian algorithm (simplified nearest neighbor)
        unmatched_detections = list(detections)
        matched_tracks = set()
        
        # Match detections to tracks using nearest neighbor
        for detection in detections:
            det_pos = detection.get_bottom_center()
            best_track_id = None
            best_distance = float('inf')
            
            for track_id, track in self.active_tracks.items():
                if track_id in matched_tracks:
                    continue
                
                if not track.positions:
                    continue
                
                # Calculate distance to last known position
                last_pos = track.positions[-1]
                distance = np.sqrt((det_pos[0] - last_pos[0])**2 + 
                                 (det_pos[1] - last_pos[1])**2)
                
                if distance < best_distance and distance < self.max_association_distance:
                    best_distance = distance
                    best_track_id = track_id
            
            # If match found, update track
            if best_track_id is not None:
                self.active_tracks[best_track_id].update_position(det_pos, timestamp)
                matched_tracks.add(best_track_id)
                unmatched_detections.remove(detection)
        
        # Create new tracks for unmatched detections
        for detection in unmatched_detections:
            det_pos = detection.get_bottom_center()
            new_track = PersonTrack(
                track_id=self.next_track_id,
                first_seen=timestamp,
                last_seen=timestamp,
                positions=[det_pos],
                timestamps=[timestamp]
            )
            self.active_tracks[self.next_track_id] = new_track
            self.next_track_id += 1
        
        # Remove old tracks
        self._remove_old_tracks()
    
    def _remove_old_tracks(self):
        """Remove tracks that haven't been updated for max_track_age frames"""
        tracks_to_remove = []
        
        for track_id, track in self.active_tracks.items():
            if track.frames_since_update >= self.max_track_age:
                # Mark track as completed
                track.status = 'completed'
                
                # Handle any open zone dwell time
                if track.current_zone is not None:
                    entry_time = track.zone_entry_times.get(track.current_zone)
                    if entry_time:
                        dwell_time = (track.last_seen - entry_time).total_seconds()
                        track.zone_dwell_times[track.current_zone] = \
                            track.zone_dwell_times.get(track.current_zone, 0.0) + dwell_time
                
                self.completed_tracks.append(track)
                tracks_to_remove.append(track_id)
        
        # Remove completed tracks from active tracks
        for track_id in tracks_to_remove:
            del self.active_tracks[track_id]
    
    def _calculate_spatial_density(self, detections: List[Detection]) -> np.ndarray:
        """
        Calculate spatial density grid from detections
        
        Args:
            detections: List of Detection objects
            
        Returns:
            2D numpy array of normalized density values [0, 1]
        """
        rows, cols = self.grid_resolution
        frame_height, frame_width = self.frame_shape
        
        # Initialize density grid
        density_grid = np.zeros((rows, cols), dtype=np.float32)
        
        if not detections:
            return density_grid
        
        # Calculate cell dimensions
        cell_height = frame_height / rows
        cell_width = frame_width / cols
        
        # Accumulate density
        for detection in detections:
            center_x, center_y = detection.get_center()
            
            # Clip coordinates to frame boundaries
            center_x = max(0, min(center_x, frame_width - 1))
            center_y = max(0, min(center_y, frame_height - 1))
            
            # Map to grid cell
            grid_row = int(center_y / cell_height)
            grid_col = int(center_x / cell_width)
            
            # Bounds checking
            grid_row = max(0, min(grid_row, rows - 1))
            grid_col = max(0, min(grid_col, cols - 1))
            
            density_grid[grid_row, grid_col] += 1.0
        
        # Normalize to [0, 1] range
        max_density = np.max(density_grid)
        if max_density > 0:
            density_grid = density_grid / max_density
        
        # Apply Gaussian smoothing with sigma 1.5
        density_grid = gaussian_filter(density_grid, sigma=1.5)
        
        # Re-normalize after smoothing
        max_density = np.max(density_grid)
        if max_density > 0:
            density_grid = density_grid / max_density
        
        return density_grid
    
    def _point_in_zone(self, point: Tuple[int, int], zone: any) -> bool:
        """
        Check if point is inside zone polygon using ray casting algorithm
        
        Args:
            point: (x, y) point to check
            zone: Zone object with polygon attribute
            
        Returns:
            True if point is inside zone polygon
        """
        if not hasattr(zone, 'polygon'):
            return False
        
        polygon = zone.polygon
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
    
    def _calculate_zone_level(self, count: int, zone: any) -> str:
        """
        Calculate zone alert level based on count and zone limits
        
        Args:
            count: Number of persons in zone
            zone: Zone object with limits attribute
            
        Returns:
            Zone level string: 'GREEN', 'YELLOW', 'RED', or 'BLACK'
        """
        if not hasattr(zone, 'limits'):
            # Default limits if zone doesn't have them
            if count <= 5:
                return 'GREEN'
            elif count <= 15:
                return 'YELLOW'
            elif count <= 30:
                return 'RED'
            else:
                return 'BLACK'
        
        limits = zone.limits
        
        if count <= limits.get('green', 5):
            return 'GREEN'
        elif count <= limits.get('yellow', 15):
            return 'YELLOW'
        elif count <= limits.get('red', 30):
            return 'RED'
        else:
            return 'BLACK'
    
    def get_active_tracks(self) -> List[PersonTrack]:
        """Get list of all active tracks"""
        return list(self.active_tracks.values())
    
    def get_completed_tracks(self) -> List[PersonTrack]:
        """Get list of all completed tracks"""
        return self.completed_tracks
    
    def get_track_by_id(self, track_id: int) -> Optional[PersonTrack]:
        """Get track by ID (active or completed)"""
        if track_id in self.active_tracks:
            return self.active_tracks[track_id]
        
        for track in self.completed_tracks:
            if track.track_id == track_id:
                return track
        
        return None
    
    def calculate_dwell_time(self, track_id: int, zone_id: str) -> float:
        """
        Calculate how long a person stayed in a specific zone
        
        Args:
            track_id: Track identifier
            zone_id: Zone identifier
            
        Returns:
            Dwell time in seconds (0.0 if track not found or never in zone)
        """
        track = self.get_track_by_id(track_id)
        if track is None:
            return 0.0
        
        return track.calculate_dwell_time(zone_id)
    
    def get_performance_stats(self) -> Dict[str, float]:
        """
        Get performance statistics
        
        Returns:
            Dictionary with performance metrics
        """
        if not self.processing_times:
            return {
                'avg_processing_time_ms': 0.0,
                'max_processing_time_ms': 0.0,
                'min_processing_time_ms': 0.0,
                'frames_processed': 0,
                'active_tracks': 0,
                'completed_tracks': 0
            }
        
        return {
            'avg_processing_time_ms': np.mean(self.processing_times),
            'max_processing_time_ms': np.max(self.processing_times),
            'min_processing_time_ms': np.min(self.processing_times),
            'frames_processed': self.frame_count,
            'active_tracks': len(self.active_tracks),
            'completed_tracks': len(self.completed_tracks)
        }
    
    def identify_peak_times(self, analytics_frames: List[AnalyticsFrame],
                           granularity: str = 'hour',
                           threshold_percentile: float = 0.75) -> List[PeakPeriod]:
        """
        Identify peak time periods based on crowd count
        
        Args:
            analytics_frames: List of AnalyticsFrame objects to analyze
            granularity: Time granularity - 'minute', 'hour', or 'day'
            threshold_percentile: Percentile threshold for peak detection (0-1)
            
        Returns:
            List of PeakPeriod objects sorted by start_time
        """
        if not analytics_frames:
            logger.warning("No analytics frames provided for peak time identification")
            return []
        
        if granularity not in ['minute', 'hour', 'day']:
            logger.error(f"Invalid granularity: {granularity}. Must be 'minute', 'hour', or 'day'")
            return []
        
        if not 0 <= threshold_percentile <= 1:
            logger.error(f"Invalid threshold_percentile: {threshold_percentile}. Must be in [0, 1]")
            return []
        
        # Step 1: Aggregate data by time buckets
        time_buckets = {}
        
        # Determine bucket size
        if granularity == 'minute':
            delta = timedelta(minutes=1)
        elif granularity == 'hour':
            delta = timedelta(hours=1)
        else:  # day
            delta = timedelta(days=1)
        
        # Find time range
        start_date = min(frame.timestamp for frame in analytics_frames)
        end_date = max(frame.timestamp for frame in analytics_frames)
        
        # Initialize buckets
        current_time = start_date.replace(second=0, microsecond=0)
        if granularity == 'hour':
            current_time = current_time.replace(minute=0)
        elif granularity == 'day':
            current_time = current_time.replace(hour=0, minute=0)
        
        while current_time <= end_date:
            time_buckets[current_time] = []
            current_time += delta
        
        # Assign frames to buckets
        for frame in analytics_frames:
            # Round timestamp to bucket
            bucket_time = frame.timestamp.replace(second=0, microsecond=0)
            if granularity == 'hour':
                bucket_time = bucket_time.replace(minute=0)
            elif granularity == 'day':
                bucket_time = bucket_time.replace(hour=0, minute=0)
            
            if bucket_time in time_buckets:
                time_buckets[bucket_time].append(frame.total_count)
        
        # Calculate average count per bucket
        bucket_averages = {}
        for bucket_time, counts in time_buckets.items():
            if counts:
                bucket_averages[bucket_time] = np.mean(counts)
            else:
                bucket_averages[bucket_time] = 0.0
        
        # Step 2: Calculate threshold for peak detection
        all_counts = [avg for avg in bucket_averages.values() if avg > 0]
        if not all_counts:
            logger.warning("No non-zero counts found for peak detection")
            return []
        
        threshold = np.percentile(all_counts, threshold_percentile * 100)
        
        # Step 3: Identify peak periods
        peaks = []
        in_peak = False
        peak_start = None
        peak_counts = []
        peak_bucket_times = []
        
        for bucket_time in sorted(bucket_averages.keys()):
            avg_count = bucket_averages[bucket_time]
            
            if avg_count >= threshold and not in_peak:
                # Start of peak period
                in_peak = True
                peak_start = bucket_time
                peak_counts = [avg_count]
                peak_bucket_times = [bucket_time]
            
            elif avg_count >= threshold and in_peak:
                # Continue peak period
                peak_counts.append(avg_count)
                peak_bucket_times.append(bucket_time)
            
            elif avg_count < threshold and in_peak:
                # End of peak period
                in_peak = False
                # Peak ends at the last bucket that was above threshold
                peak_end = peak_bucket_times[-1] + delta
                
                # Calculate confidence score
                confidence = self._calculate_peak_confidence(peak_counts, threshold, all_counts)
                
                # Create PeakPeriod object
                peak = PeakPeriod(
                    start_time=peak_start,
                    end_time=peak_end,
                    peak_count=int(np.ceil(max(peak_counts))),  # Use ceiling to ensure >= average
                    average_count=float(np.mean(peak_counts)),
                    duration_minutes=int((peak_end - peak_start).total_seconds() / 60),
                    granularity=granularity,
                    confidence=confidence,
                    day_of_week=peak_start.strftime('%A'),
                    is_recurring=False  # Will be determined later
                )
                peaks.append(peak)
                
                peak_start = None
                peak_counts = []
                peak_bucket_times = []
        
        # Handle case where peak extends to end of range
        if in_peak and peak_start is not None and peak_bucket_times:
            # Peak ends at the last bucket plus one delta
            peak_end = peak_bucket_times[-1] + delta
            confidence = self._calculate_peak_confidence(peak_counts, threshold, all_counts)
            
            peak = PeakPeriod(
                start_time=peak_start,
                end_time=peak_end,
                peak_count=int(np.ceil(max(peak_counts))),  # Use ceiling to ensure >= average
                average_count=float(np.mean(peak_counts)),
                duration_minutes=int((peak_end - peak_start).total_seconds() / 60),
                granularity=granularity,
                confidence=confidence,
                day_of_week=peak_start.strftime('%A'),
                is_recurring=False
            )
            peaks.append(peak)
        
        # Step 4: Identify recurring peaks
        peaks = self._identify_recurring_patterns(peaks)
        
        logger.info(f"Identified {len(peaks)} peak periods with granularity={granularity}, "
                   f"threshold={threshold:.2f}")
        
        return peaks
    
    def _calculate_peak_confidence(self, peak_counts: List[float], 
                                   threshold: float, 
                                   all_counts: List[float]) -> float:
        """
        Calculate confidence score for a peak period
        
        Args:
            peak_counts: Counts during the peak period
            threshold: Threshold used for peak detection
            all_counts: All non-zero counts in the dataset
            
        Returns:
            Confidence score in [0, 1]
        """
        if not peak_counts or not all_counts:
            return 0.0
        
        # Factor 1: How far above threshold (0-0.5)
        avg_peak = np.mean(peak_counts)
        max_count = np.max(all_counts)
        if max_count > threshold:
            above_threshold_score = 0.5 * (avg_peak - threshold) / (max_count - threshold)
        else:
            above_threshold_score = 0.0
        
        # Factor 2: Duration of peak (0-0.3)
        duration_score = min(0.3, 0.3 * len(peak_counts) / 10)  # Max at 10 buckets
        
        # Factor 3: Consistency of peak (0-0.2)
        if len(peak_counts) > 1:
            consistency_score = 0.2 * (1.0 - np.std(peak_counts) / (np.mean(peak_counts) + 1e-6))
        else:
            consistency_score = 0.1
        
        confidence = above_threshold_score + duration_score + consistency_score
        return min(1.0, max(0.0, confidence))
    
    def _identify_recurring_patterns(self, peaks: List[PeakPeriod]) -> List[PeakPeriod]:
        """
        Identify recurring peak patterns across days
        
        Args:
            peaks: List of PeakPeriod objects
            
        Returns:
            Updated list with is_recurring flag set
        """
        if len(peaks) < 2:
            return peaks
        
        # Group peaks by time of day (hour and minute)
        time_groups = {}
        
        for peak in peaks:
            # Create time key (hour:minute)
            time_key = (peak.start_time.hour, peak.start_time.minute)
            
            if time_key not in time_groups:
                time_groups[time_key] = []
            time_groups[time_key].append(peak)
        
        # Mark peaks as recurring if they appear on multiple days
        for time_key, group_peaks in time_groups.items():
            if len(group_peaks) >= 2:
                # Check if peaks are on different days
                days = set(p.start_time.date() for p in group_peaks)
                if len(days) >= 2:
                    # Mark all peaks in this group as recurring
                    for peak in group_peaks:
                        peak.is_recurring = True
        
        return peaks
    
    def reset(self):
        """Reset analytics engine state"""
        self.active_tracks.clear()
        self.completed_tracks.clear()
        self.next_track_id = 1
        self.frame_count = 0
        self.processing_times.clear()
        logger.info("Analytics Engine reset")


if __name__ == "__main__":
    # Test analytics engine
    print("Testing Analytics Engine...")
    
    # Create mock zone
    class MockZone:
        def __init__(self):
            self.polygon = [(50, 50), (200, 50), (200, 200), (50, 200)]
            self.limits = {'green': 5, 'yellow': 15, 'red': 30, 'black': 50}
    
    # Initialize engine
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    
    # Create mock detections
    detections = [
        {'bbox': [80, 80, 120, 180], 'confidence': 0.9},
        {'bbox': [150, 100, 180, 190], 'confidence': 0.85},
        {'bbox': [280, 80, 320, 180], 'confidence': 0.92}
    ]
    
    zones = {'zone1': MockZone()}
    
    # Process frame
    timestamp = datetime.now()
    analytics_frame = engine.process_detections(detections, zones, timestamp)
    
    print(f"✓ Processed frame {analytics_frame.frame_id}")
    print(f"  Total count: {analytics_frame.total_count}")
    print(f"  Zone counts: {analytics_frame.zone_counts}")
    print(f"  Zone levels: {analytics_frame.zone_levels}")
    print(f"  Active tracks: {len(analytics_frame.active_tracks)}")
    print(f"  Spatial density shape: {analytics_frame.spatial_density.shape}")
    print(f"  Processing time: {analytics_frame.processing_time_ms:.2f}ms")
    
    # Test performance stats
    stats = engine.get_performance_stats()
    print(f"\n✓ Performance stats:")
    print(f"  Avg processing time: {stats['avg_processing_time_ms']:.2f}ms")
    print(f"  Active tracks: {stats['active_tracks']}")
    
    print("\n✓ Analytics Engine test complete")
