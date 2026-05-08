"""
Analytics Database Module
Manages SQLite database for analytics data storage and retrieval

Note: Python 3.12+ shows deprecation warnings for datetime adapters in SQLite.
This is a known issue and does not affect functionality. The warnings can be
safely ignored or suppressed. See: https://docs.python.org/3/library/sqlite3.html
"""
import sqlite3
import json
import pickle
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime
import numpy as np
import time
import logging
import warnings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress Python 3.12 datetime adapter deprecation warnings (non-critical)
warnings.filterwarnings('ignore', category=DeprecationWarning, module='sqlite3')


class AnalyticsDatabase:
    """Manages analytics data storage and retrieval with optimized schema for time-series queries"""
    
    def __init__(self, db_path: str = "database/analytics.db", max_retries: int = 5):
        """
        Initialize analytics database
        
        Args:
            db_path: Path to SQLite database file
            max_retries: Maximum number of connection retry attempts
        """
        self.db_path = db_path
        self.max_retries = max_retries
        
        # Create database directory if needed
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize database with retry logic
        self._init_database()
    
    def _get_connection(self, retry_count: int = 0) -> Optional[sqlite3.Connection]:
        """
        Get database connection with retry logic and exponential backoff
        
        Args:
            retry_count: Current retry attempt number
            
        Returns:
            SQLite connection object or None if all retries failed
        """
        try:
            conn = sqlite3.connect(self.db_path, timeout=10.0)
            # Enable foreign keys
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            if retry_count < self.max_retries:
                # Exponential backoff: 2^retry_count seconds
                wait_time = 2 ** retry_count
                logger.warning(f"Database connection failed (attempt {retry_count + 1}/{self.max_retries}). "
                             f"Retrying in {wait_time}s... Error: {e}")
                time.sleep(wait_time)
                return self._get_connection(retry_count + 1)
            else:
                logger.error(f"Database connection failed after {self.max_retries} attempts: {e}")
                return None
    
    def _init_database(self):
        """Create database tables and indexes if they don't exist"""
        conn = self._get_connection()
        if conn is None:
            raise RuntimeError("Failed to initialize database: Could not establish connection")
        
        try:
            cursor = conn.cursor()
            
            # Analytics frames table - stores per-frame analytics data
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analytics_frames (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TIMESTAMP NOT NULL,
                    frame_id INTEGER NOT NULL,
                    total_count INTEGER NOT NULL DEFAULT 0,
                    zone_counts TEXT,
                    zone_levels TEXT,
                    spatial_density BLOB,
                    active_tracks TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Person tracks table - stores individual person tracking data
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS person_tracks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    track_id INTEGER NOT NULL UNIQUE,
                    first_seen TIMESTAMP NOT NULL,
                    last_seen TIMESTAMP NOT NULL,
                    positions BLOB NOT NULL,
                    timestamps BLOB NOT NULL,
                    zones_visited TEXT,
                    zone_dwell_times TEXT,
                    total_distance REAL NOT NULL DEFAULT 0.0,
                    average_speed REAL NOT NULL DEFAULT 0.0,
                    status TEXT NOT NULL DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Zone statistics table - stores aggregated zone statistics
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS zone_statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    zone_id TEXT NOT NULL,
                    zone_name TEXT NOT NULL,
                    start_time TIMESTAMP NOT NULL,
                    end_time TIMESTAMP NOT NULL,
                    total_persons INTEGER NOT NULL DEFAULT 0,
                    average_count REAL NOT NULL DEFAULT 0.0,
                    peak_count INTEGER NOT NULL DEFAULT 0,
                    peak_time TIMESTAMP,
                    average_dwell_time REAL NOT NULL DEFAULT 0.0,
                    max_dwell_time REAL NOT NULL DEFAULT 0.0,
                    min_dwell_time REAL NOT NULL DEFAULT 0.0,
                    time_in_green REAL NOT NULL DEFAULT 0.0,
                    time_in_yellow REAL NOT NULL DEFAULT 0.0,
                    time_in_red REAL NOT NULL DEFAULT 0.0,
                    time_in_black REAL NOT NULL DEFAULT 0.0,
                    entries INTEGER NOT NULL DEFAULT 0,
                    exits INTEGER NOT NULL DEFAULT 0,
                    net_flow INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Spatial density table - stores spatial density data for heatmap generation
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS spatial_density (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TIMESTAMP NOT NULL,
                    zone_id TEXT,
                    grid_resolution TEXT NOT NULL,
                    density_data BLOB NOT NULL,
                    frame_shape TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indexes for optimized queries
            # Indexes on timestamp columns for fast time-range queries
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_frames_timestamp ON analytics_frames(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_tracks_first_seen ON person_tracks(first_seen)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_tracks_last_seen ON person_tracks(last_seen)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_tracks_status ON person_tracks(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_zone_stats_time ON zone_statistics(start_time, end_time)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_density_timestamp ON spatial_density(timestamp)')
            
            # Indexes on zone_id for zone-specific queries
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_zone_stats_zone_id ON zone_statistics(zone_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_density_zone_id ON spatial_density(zone_id)')
            
            # Compound indexes for common query patterns
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_zone_stats_zone_time ON zone_statistics(zone_id, start_time, end_time)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_density_zone_time ON spatial_density(zone_id, timestamp)')
            
            conn.commit()
            logger.info(f"✓ Analytics database initialized: {self.db_path}")
            
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize database schema: {e}")
            raise
        finally:
            conn.close()
    
    def store_frame_analytics(self, timestamp: datetime, frame_id: int, total_count: int,
                              zone_counts: Dict[str, int], zone_levels: Dict[str, str],
                              spatial_density: np.ndarray, active_tracks: List[int]) -> Optional[int]:
        """
        Store analytics data for a single frame
        
        Args:
            timestamp: Frame timestamp
            frame_id: Frame identifier
            total_count: Total person count
            zone_counts: Dictionary of zone_id -> count
            zone_levels: Dictionary of zone_id -> level (GREEN/YELLOW/RED/BLACK)
            spatial_density: 2D numpy array of spatial density
            active_tracks: List of active track IDs
            
        Returns:
            Frame analytics ID or None if failed
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to store frame analytics: Could not establish connection")
            return None
        
        try:
            cursor = conn.cursor()
            
            # Serialize complex data types
            zone_counts_json = json.dumps(zone_counts)
            zone_levels_json = json.dumps(zone_levels)
            spatial_density_blob = pickle.dumps(spatial_density)
            active_tracks_json = json.dumps(active_tracks)
            
            cursor.execute('''
                INSERT INTO analytics_frames 
                (timestamp, frame_id, total_count, zone_counts, zone_levels, 
                 spatial_density, active_tracks)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (timestamp, frame_id, total_count, zone_counts_json, zone_levels_json,
                  spatial_density_blob, active_tracks_json))
            
            frame_analytics_id = cursor.lastrowid
            conn.commit()
            return frame_analytics_id
            
        except sqlite3.Error as e:
            logger.error(f"Failed to store frame analytics: {e}")
            return None
        finally:
            conn.close()
    
    def store_track_data(self, track_id: int, first_seen: datetime, last_seen: datetime,
                        positions: List[Tuple[int, int]], timestamps: List[datetime],
                        zones_visited: List[str], zone_dwell_times: Dict[str, float],
                        total_distance: float, average_speed: float, 
                        status: str = 'active') -> Optional[int]:
        """
        Store or update person tracking data
        
        Args:
            track_id: Unique track identifier
            first_seen: First detection timestamp
            last_seen: Last detection timestamp
            positions: List of (x, y) positions
            timestamps: List of timestamps for each position
            zones_visited: List of zone IDs visited
            zone_dwell_times: Dictionary of zone_id -> dwell time in seconds
            total_distance: Total distance traveled in pixels
            average_speed: Average speed in pixels/second
            status: Track status ('active' or 'completed')
            
        Returns:
            Track record ID or None if failed
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to store track data: Could not establish connection")
            return None
        
        try:
            cursor = conn.cursor()
            
            # Serialize complex data types
            positions_blob = pickle.dumps(positions)
            timestamps_blob = pickle.dumps(timestamps)
            zones_visited_json = json.dumps(zones_visited)
            zone_dwell_times_json = json.dumps(zone_dwell_times)
            
            # Check if track already exists
            cursor.execute('SELECT id FROM person_tracks WHERE track_id = ?', (track_id,))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing track
                cursor.execute('''
                    UPDATE person_tracks
                    SET last_seen = ?, positions = ?, timestamps = ?,
                        zones_visited = ?, zone_dwell_times = ?,
                        total_distance = ?, average_speed = ?, status = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE track_id = ?
                ''', (last_seen, positions_blob, timestamps_blob, zones_visited_json,
                      zone_dwell_times_json, total_distance, average_speed, status, track_id))
                record_id = existing[0]
            else:
                # Insert new track
                cursor.execute('''
                    INSERT INTO person_tracks
                    (track_id, first_seen, last_seen, positions, timestamps,
                     zones_visited, zone_dwell_times, total_distance, average_speed, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (track_id, first_seen, last_seen, positions_blob, timestamps_blob,
                      zones_visited_json, zone_dwell_times_json, total_distance, 
                      average_speed, status))
                record_id = cursor.lastrowid
            
            conn.commit()
            return record_id
            
        except sqlite3.Error as e:
            logger.error(f"Failed to store track data: {e}")
            return None
        finally:
            conn.close()
    
    def store_zone_statistics(self, zone_id: str, zone_name: str, start_time: datetime,
                             end_time: datetime, stats: Dict[str, Any]) -> Optional[int]:
        """
        Store aggregated zone statistics
        
        Args:
            zone_id: Zone identifier
            zone_name: Zone name
            start_time: Statistics start time
            end_time: Statistics end time
            stats: Dictionary containing all statistics
            
        Returns:
            Zone statistics ID or None if failed
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to store zone statistics: Could not establish connection")
            return None
        
        try:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO zone_statistics
                (zone_id, zone_name, start_time, end_time, total_persons, average_count,
                 peak_count, peak_time, average_dwell_time, max_dwell_time, min_dwell_time,
                 time_in_green, time_in_yellow, time_in_red, time_in_black,
                 entries, exits, net_flow)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (zone_id, zone_name, start_time, end_time,
                  stats.get('total_persons', 0), stats.get('average_count', 0.0),
                  stats.get('peak_count', 0), stats.get('peak_time'),
                  stats.get('average_dwell_time', 0.0), stats.get('max_dwell_time', 0.0),
                  stats.get('min_dwell_time', 0.0), stats.get('time_in_green', 0.0),
                  stats.get('time_in_yellow', 0.0), stats.get('time_in_red', 0.0),
                  stats.get('time_in_black', 0.0), stats.get('entries', 0),
                  stats.get('exits', 0), stats.get('net_flow', 0)))
            
            stats_id = cursor.lastrowid
            conn.commit()
            return stats_id
            
        except sqlite3.Error as e:
            logger.error(f"Failed to store zone statistics: {e}")
            return None
        finally:
            conn.close()
    
    def store_spatial_density(self, timestamp: datetime, density_data: np.ndarray,
                             grid_resolution: Tuple[int, int], frame_shape: Tuple[int, int],
                             zone_id: Optional[str] = None) -> Optional[int]:
        """
        Store spatial density data for heatmap generation
        
        Args:
            timestamp: Data timestamp
            density_data: 2D numpy array of density values
            grid_resolution: (rows, cols) grid resolution
            frame_shape: (height, width) frame shape
            zone_id: Optional zone identifier
            
        Returns:
            Spatial density ID or None if failed
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to store spatial density: Could not establish connection")
            return None
        
        try:
            cursor = conn.cursor()
            
            # Serialize data
            density_blob = pickle.dumps(density_data)
            grid_resolution_json = json.dumps(grid_resolution)
            frame_shape_json = json.dumps(frame_shape)
            
            cursor.execute('''
                INSERT INTO spatial_density
                (timestamp, zone_id, grid_resolution, density_data, frame_shape)
                VALUES (?, ?, ?, ?, ?)
            ''', (timestamp, zone_id, grid_resolution_json, density_blob, frame_shape_json))
            
            density_id = cursor.lastrowid
            conn.commit()
            return density_id
            
        except sqlite3.Error as e:
            logger.error(f"Failed to store spatial density: {e}")
            return None
        finally:
            conn.close()
    
    def query_frames_by_time_range(self, start_time: datetime, 
                                   end_time: datetime) -> List[Dict[str, Any]]:
        """
        Query analytics frames within a time range
        
        Args:
            start_time: Start of time range
            end_time: End of time range
            
        Returns:
            List of frame analytics dictionaries
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to query frames: Could not establish connection")
            return []
        
        try:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, timestamp, frame_id, total_count, zone_counts, zone_levels,
                       spatial_density, active_tracks
                FROM analytics_frames
                WHERE timestamp BETWEEN ? AND ?
                ORDER BY timestamp ASC
            ''', (start_time, end_time))
            
            rows = cursor.fetchall()
            
            frames = []
            for row in rows:
                frames.append({
                    'id': row[0],
                    'timestamp': row[1],
                    'frame_id': row[2],
                    'total_count': row[3],
                    'zone_counts': json.loads(row[4]) if row[4] else {},
                    'zone_levels': json.loads(row[5]) if row[5] else {},
                    'spatial_density': pickle.loads(row[6]) if row[6] else None,
                    'active_tracks': json.loads(row[7]) if row[7] else []
                })
            
            return frames
            
        except sqlite3.Error as e:
            logger.error(f"Failed to query frames: {e}")
            return []
        finally:
            conn.close()
    
    def query_tracks_by_time_range(self, start_time: datetime, end_time: datetime,
                                   status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Query person tracks within a time range
        
        Args:
            start_time: Start of time range
            end_time: End of time range
            status: Optional status filter ('active' or 'completed')
            
        Returns:
            List of track dictionaries
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to query tracks: Could not establish connection")
            return []
        
        try:
            cursor = conn.cursor()
            
            if status:
                cursor.execute('''
                    SELECT id, track_id, first_seen, last_seen, positions, timestamps,
                           zones_visited, zone_dwell_times, total_distance, average_speed, status
                    FROM person_tracks
                    WHERE first_seen <= ? AND last_seen >= ? AND status = ?
                    ORDER BY first_seen ASC
                ''', (end_time, start_time, status))
            else:
                cursor.execute('''
                    SELECT id, track_id, first_seen, last_seen, positions, timestamps,
                           zones_visited, zone_dwell_times, total_distance, average_speed, status
                    FROM person_tracks
                    WHERE first_seen <= ? AND last_seen >= ?
                    ORDER BY first_seen ASC
                ''', (end_time, start_time))
            
            rows = cursor.fetchall()
            
            tracks = []
            for row in rows:
                tracks.append({
                    'id': row[0],
                    'track_id': row[1],
                    'first_seen': row[2],
                    'last_seen': row[3],
                    'positions': pickle.loads(row[4]) if row[4] else [],
                    'timestamps': pickle.loads(row[5]) if row[5] else [],
                    'zones_visited': json.loads(row[6]) if row[6] else [],
                    'zone_dwell_times': json.loads(row[7]) if row[7] else {},
                    'total_distance': row[8],
                    'average_speed': row[9],
                    'status': row[10]
                })
            
            return tracks
            
        except sqlite3.Error as e:
            logger.error(f"Failed to query tracks: {e}")
            return []
        finally:
            conn.close()
    
    def calculate_zone_statistics(self, zone_id: str, zone_name: str,
                                  start_time: datetime, end_time: datetime) -> Optional[Dict[str, Any]]:
        """
        Calculate zone statistics from raw frame and track data
        
        Args:
            zone_id: Zone identifier
            zone_name: Zone name
            start_time: Start of time range
            end_time: End of time range
            
        Returns:
            Dictionary with calculated zone statistics or None if failed
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to calculate zone statistics: Could not establish connection")
            return None
        
        try:
            cursor = conn.cursor()
            
            # Query all frames in time range to calculate count statistics
            cursor.execute('''
                SELECT timestamp, zone_counts, zone_levels
                FROM analytics_frames
                WHERE timestamp BETWEEN ? AND ?
                ORDER BY timestamp ASC
            ''', (start_time, end_time))
            
            frames = cursor.fetchall()
            
            if not frames:
                logger.warning(f"No frame data found for zone {zone_id} in time range")
                return None
            
            # Extract zone counts and levels from frames
            zone_counts_list = []
            peak_count = 0
            peak_time = None
            time_in_levels = {'GREEN': 0.0, 'YELLOW': 0.0, 'RED': 0.0, 'BLACK': 0.0}
            prev_timestamp = None
            
            for frame in frames:
                timestamp = frame[0]
                zone_counts = json.loads(frame[1]) if frame[1] else {}
                zone_levels = json.loads(frame[2]) if frame[2] else {}
                
                count = zone_counts.get(zone_id, 0)
                level = zone_levels.get(zone_id, 'GREEN')
                
                zone_counts_list.append(count)
                
                # Track peak count and time
                if count > peak_count:
                    peak_count = count
                    peak_time = timestamp
                
                # Calculate time in each alert level
                if prev_timestamp is not None:
                    # Calculate time delta in seconds
                    if isinstance(timestamp, str):
                        timestamp = datetime.fromisoformat(timestamp)
                    if isinstance(prev_timestamp, str):
                        prev_timestamp = datetime.fromisoformat(prev_timestamp)
                    
                    time_delta = (timestamp - prev_timestamp).total_seconds()
                    time_in_levels[level] = time_in_levels.get(level, 0.0) + time_delta
                
                prev_timestamp = timestamp
            
            # Calculate count statistics
            total_persons = len(set([track_id for frame in frames 
                                    for track_id in json.loads(frame[1] if len(frame) > 1 else '[]')]))
            average_count = np.mean(zone_counts_list) if zone_counts_list else 0.0
            
            # Query track data for dwell time statistics
            cursor.execute('''
                SELECT zone_dwell_times
                FROM person_tracks
                WHERE first_seen <= ? AND last_seen >= ?
            ''', (end_time, start_time))
            
            tracks = cursor.fetchall()
            
            dwell_times = []
            entries = 0
            exits = 0
            
            for track in tracks:
                zone_dwell_times = json.loads(track[0]) if track[0] else {}
                if zone_id in zone_dwell_times:
                    dwell_time = zone_dwell_times[zone_id]
                    if dwell_time > 0:
                        dwell_times.append(dwell_time)
                        entries += 1  # Each track with dwell time represents an entry
            
            # Calculate dwell time statistics
            average_dwell_time = np.mean(dwell_times) if dwell_times else 0.0
            max_dwell_time = np.max(dwell_times) if dwell_times else 0.0
            min_dwell_time = np.min(dwell_times) if dwell_times else 0.0
            
            # Estimate exits (for now, assume exits = entries for completed tracks)
            # In a real system, we'd track actual zone entry/exit events
            exits = entries
            net_flow = entries - exits
            
            # Compile statistics
            stats = {
                'zone_id': zone_id,
                'zone_name': zone_name,
                'start_time': start_time,
                'end_time': end_time,
                'total_persons': len(dwell_times),  # Unique persons who visited zone
                'average_count': float(average_count),
                'peak_count': int(peak_count),
                'peak_time': peak_time,
                'average_dwell_time': float(average_dwell_time),
                'max_dwell_time': float(max_dwell_time),
                'min_dwell_time': float(min_dwell_time),
                'time_in_green': float(time_in_levels.get('GREEN', 0.0)),
                'time_in_yellow': float(time_in_levels.get('YELLOW', 0.0)),
                'time_in_red': float(time_in_levels.get('RED', 0.0)),
                'time_in_black': float(time_in_levels.get('BLACK', 0.0)),
                'entries': int(entries),
                'exits': int(exits),
                'net_flow': int(net_flow)
            }
            
            return stats
            
        except sqlite3.Error as e:
            logger.error(f"Failed to calculate zone statistics: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error calculating zone statistics: {e}")
            return None
        finally:
            conn.close()
    
    def query_zone_statistics(self, zone_id: str, start_time: datetime,
                             end_time: datetime) -> List[Dict[str, Any]]:
        """
        Query zone statistics for a specific zone and time range
        
        Args:
            zone_id: Zone identifier
            start_time: Start of time range
            end_time: End of time range
            
        Returns:
            List of zone statistics dictionaries
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to query zone statistics: Could not establish connection")
            return []
        
        try:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, zone_id, zone_name, start_time, end_time, total_persons,
                       average_count, peak_count, peak_time, average_dwell_time,
                       max_dwell_time, min_dwell_time, time_in_green, time_in_yellow,
                       time_in_red, time_in_black, entries, exits, net_flow
                FROM zone_statistics
                WHERE zone_id = ? AND start_time <= ? AND end_time >= ?
                ORDER BY start_time ASC
            ''', (zone_id, end_time, start_time))
            
            rows = cursor.fetchall()
            
            stats = []
            for row in rows:
                stats.append({
                    'id': row[0],
                    'zone_id': row[1],
                    'zone_name': row[2],
                    'start_time': row[3],
                    'end_time': row[4],
                    'total_persons': row[5],
                    'average_count': row[6],
                    'peak_count': row[7],
                    'peak_time': row[8],
                    'average_dwell_time': row[9],
                    'max_dwell_time': row[10],
                    'min_dwell_time': row[11],
                    'time_in_green': row[12],
                    'time_in_yellow': row[13],
                    'time_in_red': row[14],
                    'time_in_black': row[15],
                    'entries': row[16],
                    'exits': row[17],
                    'net_flow': row[18]
                })
            
            return stats
            
        except sqlite3.Error as e:
            logger.error(f"Failed to query zone statistics: {e}")
            return []
        finally:
            conn.close()
    
    def query_spatial_density(self, start_time: datetime, end_time: datetime,
                             zone_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Query spatial density data for heatmap generation
        
        Args:
            start_time: Start of time range
            end_time: End of time range
            zone_id: Optional zone identifier filter
            
        Returns:
            List of spatial density dictionaries
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to query spatial density: Could not establish connection")
            return []
        
        try:
            cursor = conn.cursor()
            
            if zone_id:
                cursor.execute('''
                    SELECT id, timestamp, zone_id, grid_resolution, density_data, frame_shape
                    FROM spatial_density
                    WHERE timestamp BETWEEN ? AND ? AND zone_id = ?
                    ORDER BY timestamp ASC
                ''', (start_time, end_time, zone_id))
            else:
                cursor.execute('''
                    SELECT id, timestamp, zone_id, grid_resolution, density_data, frame_shape
                    FROM spatial_density
                    WHERE timestamp BETWEEN ? AND ?
                    ORDER BY timestamp ASC
                ''', (start_time, end_time))
            
            rows = cursor.fetchall()
            
            densities = []
            for row in rows:
                densities.append({
                    'id': row[0],
                    'timestamp': row[1],
                    'zone_id': row[2],
                    'grid_resolution': json.loads(row[3]) if row[3] else (0, 0),
                    'density_data': pickle.loads(row[4]) if row[4] else None,
                    'frame_shape': json.loads(row[5]) if row[5] else (0, 0)
                })
            
            return densities
            
        except sqlite3.Error as e:
            logger.error(f"Failed to query spatial density: {e}")
            return []
        finally:
            conn.close()
    
    def aggregate_spatial_density(self, start_time: datetime, end_time: datetime,
                                  grid_size: Tuple[int, int]) -> Optional[np.ndarray]:
        """
        Aggregate spatial density data from frames for heatmap generation
        
        Args:
            start_time: Start of time range
            end_time: End of time range
            grid_size: Desired (rows, cols) grid size
            
        Returns:
            Aggregated density numpy array or None if no data
        """
        # Query frames with spatial density
        frames = self.query_frames_by_time_range(start_time, end_time)
        
        if not frames:
            return None
        
        # Initialize aggregated density grid
        aggregated_density = np.zeros(grid_size, dtype=np.float32)
        count = 0
        
        for frame in frames:
            density = frame.get('spatial_density')
            if density is not None and density.size > 0:
                # Resize if needed
                if density.shape != grid_size:
                    from scipy.ndimage import zoom
                    zoom_factors = (grid_size[0] / density.shape[0], grid_size[1] / density.shape[1])
                    density = zoom(density, zoom_factors, order=1)
                
                aggregated_density += density
                count += 1
        
        if count == 0:
            return None
        
        # Average the density
        aggregated_density /= count
        
        # Normalize to [0, 1]
        max_val = aggregated_density.max()
        if max_val > 0:
            aggregated_density /= max_val
        
        return aggregated_density
    
    def query_time_range(self, start_time: datetime, end_time: datetime,
                        metrics: List[str]) -> 'pd.DataFrame':
        """
        Query analytics data for time range and return as pandas DataFrame
        
        Args:
            start_time: Start of time range
            end_time: End of time range
            metrics: List of metrics to include
            
        Returns:
            pandas DataFrame with requested metrics
        """
        import pandas as pd
        
        frames = self.query_frames_by_time_range(start_time, end_time)
        
        if not frames:
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(frames)
        
        # Filter to requested metrics
        available_cols = ['timestamp', 'frame_id', 'total_count', 'zone_counts', 'zone_levels', 'active_tracks']
        cols_to_keep = ['timestamp'] + [col for col in metrics if col in available_cols]
        
        return df[cols_to_keep] if cols_to_keep else df
    
    def query_tracks(self, start_time: datetime, end_time: datetime,
                    status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Convenience method for querying tracks (alias for query_tracks_by_time_range)
        
        Args:
            start_time: Start of time range
            end_time: End of time range
            status: Optional status filter
            
        Returns:
            List of track dictionaries
        """
        return self.query_tracks_by_time_range(start_time, end_time, status)
    
    def get_peak_periods(self, date_range: Tuple[datetime, datetime],
                        metric: str = 'count') -> List[Dict[str, Any]]:
        """
        Get peak time periods from analytics data
        
        Args:
            date_range: Tuple of (start_time, end_time)
            metric: Metric to analyze for peaks (default: 'count')
            
        Returns:
            List of peak period dictionaries
        """
        start_time, end_time = date_range
        
        # Query frames in range
        frames = self.query_frames_by_time_range(start_time, end_time)
        
        if not frames:
            return []
        
        # Calculate threshold (75th percentile)
        counts = [f['total_count'] for f in frames]
        threshold = np.percentile(counts, 75)
        
        # Identify peak periods
        peaks = []
        in_peak = False
        peak_start = None
        peak_counts = []
        
        for frame in frames:
            count = frame['total_count']
            timestamp = frame['timestamp']
            
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp)
            
            if count >= threshold and not in_peak:
                # Start of peak
                in_peak = True
                peak_start = timestamp
                peak_counts = [count]
            elif count >= threshold and in_peak:
                # Continue peak
                peak_counts.append(count)
            elif count < threshold and in_peak:
                # End of peak
                in_peak = False
                peak_end = timestamp
                
                peaks.append({
                    'start_time': peak_start,
                    'end_time': peak_end,
                    'peak_count': max(peak_counts),
                    'average_count': np.mean(peak_counts),
                    'duration_minutes': int((peak_end - peak_start).total_seconds() / 60),
                    'confidence': min(1.0, len(peak_counts) / 10.0)  # Simple confidence score
                })
                
                peak_start = None
                peak_counts = []
        
        # Handle case where peak extends to end
        if in_peak and peak_start is not None:
            peaks.append({
                'start_time': peak_start,
                'end_time': end_time,
                'peak_count': max(peak_counts),
                'average_count': np.mean(peak_counts),
                'duration_minutes': int((end_time - peak_start).total_seconds() / 60),
                'confidence': min(1.0, len(peak_counts) / 10.0)
            })
        
        return peaks
    
    def get_database_statistics(self) -> Dict[str, Any]:
        """
        Get database statistics
        
        Returns:
            Dictionary containing database statistics
        """
        conn = self._get_connection()
        if conn is None:
            logger.error("Failed to get database statistics: Could not establish connection")
            return {}
        
        try:
            cursor = conn.cursor()
            
            # Count total frames
            cursor.execute('SELECT COUNT(*) FROM analytics_frames')
            total_frames = cursor.fetchone()[0]
            
            # Count total tracks
            cursor.execute('SELECT COUNT(*) FROM person_tracks')
            total_tracks = cursor.fetchone()[0]
            
            # Count active tracks
            cursor.execute("SELECT COUNT(*) FROM person_tracks WHERE status = 'active'")
            active_tracks = cursor.fetchone()[0]
            
            # Count completed tracks
            cursor.execute("SELECT COUNT(*) FROM person_tracks WHERE status = 'completed'")
            completed_tracks = cursor.fetchone()[0]
            
            # Count zone statistics records
            cursor.execute('SELECT COUNT(*) FROM zone_statistics')
            zone_stats_count = cursor.fetchone()[0]
            
            # Count spatial density records
            cursor.execute('SELECT COUNT(*) FROM spatial_density')
            density_count = cursor.fetchone()[0]
            
            # Get time range
            cursor.execute('SELECT MIN(timestamp), MAX(timestamp) FROM analytics_frames')
            time_range = cursor.fetchone()
            
            # Get unique zones from zone_counts
            cursor.execute('SELECT DISTINCT zone_counts FROM analytics_frames WHERE zone_counts IS NOT NULL')
            zone_rows = cursor.fetchall()
            zones = set()
            for row in zone_rows:
                if row[0]:
                    zone_dict = json.loads(row[0])
                    zones.update(zone_dict.keys())
            
            # Parse date range
            date_range = None
            if time_range[0] and time_range[1]:
                start = time_range[0]
                end = time_range[1]
                if isinstance(start, str):
                    start = datetime.fromisoformat(start)
                if isinstance(end, str):
                    end = datetime.fromisoformat(end)
                date_range = (start, end)
            
            return {
                'total_frames': total_frames,
                'total_tracks': total_tracks,
                'active_tracks': active_tracks,
                'completed_tracks': completed_tracks,
                'zone_statistics_records': zone_stats_count,
                'spatial_density_records': density_count,
                'earliest_data': time_range[0] if time_range[0] else None,
                'latest_data': time_range[1] if time_range[1] else None,
                'date_range': date_range,
                'zones': list(zones)
            }
            
        except sqlite3.Error as e:
            logger.error(f"Failed to get database statistics: {e}")
            return {}
        finally:
            conn.close()


if __name__ == "__main__":
    # Test analytics database
    print("Testing Analytics Database...")
    
    db = AnalyticsDatabase("database/test_analytics.db")
    
    # Test frame analytics storage
    timestamp = datetime.now()
    frame_id = db.store_frame_analytics(
        timestamp=timestamp,
        frame_id=1,
        total_count=10,
        zone_counts={'zone1': 5, 'zone2': 5},
        zone_levels={'zone1': 'GREEN', 'zone2': 'YELLOW'},
        spatial_density=np.random.rand(10, 10),
        active_tracks=[1, 2, 3]
    )
    print(f"✓ Stored frame analytics: ID {frame_id}")
    
    # Test track data storage
    track_id = db.store_track_data(
        track_id=1,
        first_seen=timestamp,
        last_seen=timestamp,
        positions=[(100, 100), (110, 105), (120, 110)],
        timestamps=[timestamp, timestamp, timestamp],
        zones_visited=['zone1', 'zone2'],
        zone_dwell_times={'zone1': 5.0, 'zone2': 3.0},
        total_distance=28.28,
        average_speed=3.5,
        status='active'
    )
    print(f"✓ Stored track data: ID {track_id}")
    
    # Test zone statistics storage
    stats_id = db.store_zone_statistics(
        zone_id='zone1',
        zone_name='Entrance',
        start_time=timestamp,
        end_time=timestamp,
        stats={
            'total_persons': 10,
            'average_count': 5.0,
            'peak_count': 8,
            'peak_time': timestamp,
            'average_dwell_time': 10.5,
            'max_dwell_time': 20.0,
            'min_dwell_time': 5.0,
            'time_in_green': 100.0,
            'time_in_yellow': 50.0,
            'time_in_red': 10.0,
            'time_in_black': 0.0,
            'entries': 15,
            'exits': 12,
            'net_flow': 3
        }
    )
    print(f"✓ Stored zone statistics: ID {stats_id}")
    
    # Test spatial density storage
    density_id = db.store_spatial_density(
        timestamp=timestamp,
        density_data=np.random.rand(20, 20),
        grid_resolution=(20, 20),
        frame_shape=(480, 640),
        zone_id='zone1'
    )
    print(f"✓ Stored spatial density: ID {density_id}")
    
    # Get database statistics
    stats = db.get_database_statistics()
    print(f"✓ Database statistics: {stats}")
    
    print("\n✓ Analytics database test complete")
