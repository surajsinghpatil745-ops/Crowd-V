"""
Data Retention Module
Implements automatic archiving and cleanup of old analytics data
"""
import sqlite3
import shutil
import gzip
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataRetentionManager:
    """Manages data retention, archiving, and cleanup for analytics database"""
    
    def __init__(self, db_path: str, config: Optional[Dict[str, Any]] = None):
        """
        Initialize data retention manager
        
        Args:
            db_path: Path to analytics database
            config: Configuration dictionary (uses defaults if None)
        """
        self.db_path = db_path
        
        # Load configuration
        if config is None:
            config = self._load_default_config()
        
        self.config = config.get('database', {})
        self.retention_days = self.config.get('retention_days', 90)
        self.auto_cleanup = self.config.get('auto_cleanup', True)
        self.archive_enabled = self.config.get('archive_enabled', True)
        self.archive_path = Path(self.config.get('archive_path', 'crowd_intel/database/archives/'))
        self.backup_path = Path(self.config.get('backup_path', 'crowd_intel/database/backups/'))
        
        # Create directories
        self.archive_path.mkdir(parents=True, exist_ok=True)
        self.backup_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"✓ Data retention manager initialized (retention: {self.retention_days} days)")
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration"""
        config_path = Path("config.json")
        
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    return config.get('analytics', {})
            except Exception as e:
                logger.warning(f"Failed to load config.json: {e}")
        
        # Return default configuration
        return {
            'database': {
                'retention_days': 90,
                'auto_cleanup': True,
                'archive_enabled': True,
                'archive_path': 'crowd_intel/database/archives/',
                'backup_path': 'crowd_intel/database/backups/'
            }
        }
    
    def _get_connection(self) -> Optional[sqlite3.Connection]:
        """Get database connection"""
        try:
            return sqlite3.connect(self.db_path, timeout=10.0)
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            return None
    
    def get_data_age_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about data age
        
        Returns:
            Dictionary with data age statistics
        """
        conn = self._get_connection()
        if conn is None:
            return {}
        
        try:
            cursor = conn.cursor()
            
            # Get oldest and newest data
            cursor.execute('SELECT MIN(timestamp), MAX(timestamp) FROM analytics_frames')
            time_range = cursor.fetchone()
            
            if not time_range[0] or not time_range[1]:
                return {
                    'oldest_data': None,
                    'newest_data': None,
                    'total_days': 0,
                    'retention_days': self.retention_days,
                    'data_to_archive': 0
                }
            
            oldest = datetime.fromisoformat(time_range[0]) if isinstance(time_range[0], str) else time_range[0]
            newest = datetime.fromisoformat(time_range[1]) if isinstance(time_range[1], str) else time_range[1]
            
            # Calculate cutoff date
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            
            # Count data older than retention period
            cursor.execute('SELECT COUNT(*) FROM analytics_frames WHERE timestamp < ?', (cutoff_date,))
            old_frames = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM person_tracks WHERE first_seen < ?', (cutoff_date,))
            old_tracks = cursor.fetchone()[0]
            
            return {
                'oldest_data': oldest,
                'newest_data': newest,
                'total_days': (newest - oldest).days,
                'retention_days': self.retention_days,
                'cutoff_date': cutoff_date,
                'frames_to_archive': old_frames,
                'tracks_to_archive': old_tracks,
                'total_to_archive': old_frames + old_tracks
            }
            
        except sqlite3.Error as e:
            logger.error(f"Failed to get data age statistics: {e}")
            return {}
        finally:
            conn.close()
    
    def archive_old_data(self, cutoff_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Archive data older than cutoff date
        
        Args:
            cutoff_date: Date before which to archive data (uses retention_days if None)
            
        Returns:
            Dictionary with archiving results
        """
        if not self.archive_enabled:
            logger.info("Archiving is disabled in configuration")
            return {'success': False, 'reason': 'archiving_disabled'}
        
        if cutoff_date is None:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        logger.info(f"Archiving data older than {cutoff_date.isoformat()}...")
        
        conn = self._get_connection()
        if conn is None:
            return {'success': False, 'reason': 'connection_failed'}
        
        try:
            cursor = conn.cursor()
            
            # Create archive filename
            archive_filename = f"analytics_archive_{cutoff_date.strftime('%Y%m%d')}.json.gz"
            archive_filepath = self.archive_path / archive_filename
            
            # Query old data
            cursor.execute('''
                SELECT id, timestamp, frame_id, total_count, zone_counts, zone_levels,
                       active_tracks
                FROM analytics_frames
                WHERE timestamp < ?
                ORDER BY timestamp ASC
            ''', (cutoff_date,))
            
            old_frames = cursor.fetchall()
            
            cursor.execute('''
                SELECT id, track_id, first_seen, last_seen, zones_visited,
                       zone_dwell_times, total_distance, average_speed, status
                FROM person_tracks
                WHERE first_seen < ?
                ORDER BY first_seen ASC
            ''', (cutoff_date,))
            
            old_tracks = cursor.fetchall()
            
            if not old_frames and not old_tracks:
                logger.info("No old data to archive")
                return {'success': True, 'frames_archived': 0, 'tracks_archived': 0}
            
            # Prepare archive data
            archive_data = {
                'metadata': {
                    'archive_date': datetime.now().isoformat(),
                    'cutoff_date': cutoff_date.isoformat(),
                    'retention_days': self.retention_days,
                    'database_path': self.db_path
                },
                'frames': [
                    {
                        'id': row[0],
                        'timestamp': row[1],
                        'frame_id': row[2],
                        'total_count': row[3],
                        'zone_counts': row[4],
                        'zone_levels': row[5],
                        'active_tracks': row[6]
                    }
                    for row in old_frames
                ],
                'tracks': [
                    {
                        'id': row[0],
                        'track_id': row[1],
                        'first_seen': row[2],
                        'last_seen': row[3],
                        'zones_visited': row[4],
                        'zone_dwell_times': row[5],
                        'total_distance': row[6],
                        'average_speed': row[7],
                        'status': row[8]
                    }
                    for row in old_tracks
                ]
            }
            
            # Write compressed archive
            with gzip.open(archive_filepath, 'wt', encoding='utf-8') as f:
                json.dump(archive_data, f, indent=2)
            
            logger.info(f"✓ Created archive: {archive_filepath}")
            logger.info(f"  Frames: {len(old_frames)}, Tracks: {len(old_tracks)}")
            
            # Delete archived data from database
            cursor.execute('DELETE FROM analytics_frames WHERE timestamp < ?', (cutoff_date,))
            frames_deleted = cursor.rowcount
            
            cursor.execute('DELETE FROM person_tracks WHERE first_seen < ?', (cutoff_date,))
            tracks_deleted = cursor.rowcount
            
            # Also clean up related data
            cursor.execute('DELETE FROM zone_statistics WHERE start_time < ?', (cutoff_date,))
            stats_deleted = cursor.rowcount
            
            cursor.execute('DELETE FROM spatial_density WHERE timestamp < ?', (cutoff_date,))
            density_deleted = cursor.rowcount
            
            conn.commit()
            
            logger.info(f"✓ Deleted old data from database:")
            logger.info(f"  Frames: {frames_deleted}, Tracks: {tracks_deleted}")
            logger.info(f"  Zone stats: {stats_deleted}, Density: {density_deleted}")
            
            # Vacuum database to reclaim space
            cursor.execute('VACUUM')
            logger.info("✓ Database vacuumed")
            
            return {
                'success': True,
                'archive_file': str(archive_filepath),
                'frames_archived': len(old_frames),
                'tracks_archived': len(old_tracks),
                'frames_deleted': frames_deleted,
                'tracks_deleted': tracks_deleted,
                'stats_deleted': stats_deleted,
                'density_deleted': density_deleted
            }
            
        except Exception as e:
            logger.error(f"Failed to archive data: {e}")
            return {'success': False, 'reason': str(e)}
        finally:
            conn.close()
    
    def cleanup_old_data(self, cutoff_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Delete old data without archiving
        
        Args:
            cutoff_date: Date before which to delete data (uses retention_days if None)
            
        Returns:
            Dictionary with cleanup results
        """
        if cutoff_date is None:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        logger.info(f"Cleaning up data older than {cutoff_date.isoformat()}...")
        
        conn = self._get_connection()
        if conn is None:
            return {'success': False, 'reason': 'connection_failed'}
        
        try:
            cursor = conn.cursor()
            
            # Delete old data
            cursor.execute('DELETE FROM analytics_frames WHERE timestamp < ?', (cutoff_date,))
            frames_deleted = cursor.rowcount
            
            cursor.execute('DELETE FROM person_tracks WHERE first_seen < ?', (cutoff_date,))
            tracks_deleted = cursor.rowcount
            
            cursor.execute('DELETE FROM zone_statistics WHERE start_time < ?', (cutoff_date,))
            stats_deleted = cursor.rowcount
            
            cursor.execute('DELETE FROM spatial_density WHERE timestamp < ?', (cutoff_date,))
            density_deleted = cursor.rowcount
            
            conn.commit()
            
            logger.info(f"✓ Deleted old data:")
            logger.info(f"  Frames: {frames_deleted}, Tracks: {tracks_deleted}")
            logger.info(f"  Zone stats: {stats_deleted}, Density: {density_deleted}")
            
            # Vacuum database
            cursor.execute('VACUUM')
            logger.info("✓ Database vacuumed")
            
            return {
                'success': True,
                'frames_deleted': frames_deleted,
                'tracks_deleted': tracks_deleted,
                'stats_deleted': stats_deleted,
                'density_deleted': density_deleted
            }
            
        except sqlite3.Error as e:
            logger.error(f"Failed to cleanup data: {e}")
            return {'success': False, 'reason': str(e)}
        finally:
            conn.close()
    
    def create_backup(self) -> Dict[str, Any]:
        """
        Create backup of current database
        
        Returns:
            Dictionary with backup results
        """
        logger.info("Creating database backup...")
        
        try:
            # Create backup filename
            backup_filename = f"analytics_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            backup_filepath = self.backup_path / backup_filename
            
            # Copy database file
            shutil.copy2(self.db_path, backup_filepath)
            
            # Get file sizes
            original_size = Path(self.db_path).stat().st_size / (1024 * 1024)
            backup_size = backup_filepath.stat().st_size / (1024 * 1024)
            
            logger.info(f"✓ Created backup: {backup_filepath}")
            logger.info(f"  Size: {backup_size:.2f}MB")
            
            return {
                'success': True,
                'backup_file': str(backup_filepath),
                'original_size_mb': original_size,
                'backup_size_mb': backup_size
            }
            
        except Exception as e:
            logger.error(f"Failed to create backup: {e}")
            return {'success': False, 'reason': str(e)}
    
    def run_maintenance(self) -> Dict[str, Any]:
        """
        Run full maintenance: backup, archive, and cleanup
        
        Returns:
            Dictionary with maintenance results
        """
        logger.info("=" * 60)
        logger.info("Running database maintenance...")
        logger.info("=" * 60)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'backup': None,
            'archive': None,
            'cleanup': None
        }
        
        # Get data age statistics
        stats = self.get_data_age_statistics()
        logger.info(f"Data age: {stats.get('total_days', 0)} days")
        logger.info(f"Data to archive: {stats.get('total_to_archive', 0)} records")
        
        # Create backup
        if self.backup_path:
            results['backup'] = self.create_backup()
        
        # Archive old data if enabled
        if self.archive_enabled and stats.get('total_to_archive', 0) > 0:
            results['archive'] = self.archive_old_data()
        else:
            logger.info("Skipping archive (no old data or archiving disabled)")
        
        # Cleanup if auto_cleanup enabled
        if self.auto_cleanup and not self.archive_enabled:
            # Only cleanup without archiving if archiving is disabled
            results['cleanup'] = self.cleanup_old_data()
        
        logger.info("=" * 60)
        logger.info("✓ Maintenance complete")
        logger.info("=" * 60)
        
        return results
    
    def list_archives(self) -> list[Dict[str, Any]]:
        """
        List all archive files
        
        Returns:
            List of archive file information
        """
        archives = []
        
        for archive_file in self.archive_path.glob("analytics_archive_*.json.gz"):
            stat = archive_file.stat()
            archives.append({
                'filename': archive_file.name,
                'path': str(archive_file),
                'size_mb': stat.st_size / (1024 * 1024),
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat()
            })
        
        return sorted(archives, key=lambda x: x['created'], reverse=True)
    
    def list_backups(self) -> list[Dict[str, Any]]:
        """
        List all backup files
        
        Returns:
            List of backup file information
        """
        backups = []
        
        for backup_file in self.backup_path.glob("analytics_backup_*.db"):
            stat = backup_file.stat()
            backups.append({
                'filename': backup_file.name,
                'path': str(backup_file),
                'size_mb': stat.st_size / (1024 * 1024),
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat()
            })
        
        return sorted(backups, key=lambda x: x['created'], reverse=True)


if __name__ == "__main__":
    # Test data retention manager
    print("Testing Data Retention Manager...")
    
    # Use test database
    test_db = "database/test_analytics.db"
    
    manager = DataRetentionManager(test_db)
    
    # Get data age statistics
    print("\n1. Data age statistics:")
    stats = manager.get_data_age_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Create backup
    print("\n2. Creating backup...")
    backup_result = manager.create_backup()
    if backup_result['success']:
        print(f"✓ Backup created: {backup_result['backup_file']}")
    
    # List archives and backups
    print("\n3. Archives:")
    archives = manager.list_archives()
    if archives:
        for archive in archives[:3]:  # Show first 3
            print(f"  {archive['filename']} ({archive['size_mb']:.2f}MB)")
    else:
        print("  No archives found")
    
    print("\n4. Backups:")
    backups = manager.list_backups()
    if backups:
        for backup in backups[:3]:  # Show first 3
            print(f"  {backup['filename']} ({backup['size_mb']:.2f}MB)")
    else:
        print("  No backups found")
    
    print("\n✓ Data retention manager test complete")
