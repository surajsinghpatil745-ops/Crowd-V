"""
Full integration test: Analytics Engine + Analytics Database
"""
import sys
import numpy as np
from datetime import datetime
from modules.analytics_engine import AnalyticsEngine
from modules.analytics_database import AnalyticsDatabase
from modules.zone_manager import Zone

def test_full_analytics_integration():
    """Test analytics engine with database storage"""
    print("Testing Full Analytics Integration (Engine + Database)...")
    
    # Clean up test database if it exists
    import os
    test_db_path = "database/test_analytics_integration.db"
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
        print(f"✓ Cleaned up existing test database")
    
    # Initialize components
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    db = AnalyticsDatabase(test_db_path)
    
    # Create test zones
    zone1 = Zone(
        id="entrance",
        name="Entrance",
        polygon=[(50, 50), (200, 50), (200, 200), (50, 200)],
        limits={'green': 5, 'yellow': 15, 'red': 30, 'black': 50}
    )
    
    zones = {'entrance': zone1}
    
    # Process frames and store to database
    print("\nProcessing and storing 3 frames...")
    
    for frame_num in range(3):
        detections = [
            {'bbox': [80 + frame_num * 10, 80, 120 + frame_num * 10, 180], 'confidence': 0.9},
            {'bbox': [150, 100, 180, 190], 'confidence': 0.85}
        ]
        
        timestamp = datetime.now()
        analytics_frame = engine.process_detections(detections, zones, timestamp)
        
        # Store frame analytics to database
        frame_id = db.store_frame_analytics(
            timestamp=analytics_frame.timestamp,
            frame_id=analytics_frame.frame_id,
            total_count=analytics_frame.total_count,
            zone_counts=analytics_frame.zone_counts,
            zone_levels=analytics_frame.zone_levels,
            spatial_density=analytics_frame.spatial_density,
            active_tracks=analytics_frame.active_tracks
        )
        
        print(f"  Frame {analytics_frame.frame_id} stored with ID: {frame_id}")
    
    # Store completed tracks
    print("\n✓ Aging out tracks and storing to database...")
    
    # Age out tracks
    for i in range(35):
        engine.process_detections([], zones, datetime.now())
    
    completed_tracks = engine.get_completed_tracks()
    print(f"  Completed tracks: {len(completed_tracks)}")
    
    for track in completed_tracks:
        track_id = db.store_track_data(
            track_id=track.track_id,
            first_seen=track.first_seen,
            last_seen=track.last_seen,
            positions=track.positions,
            timestamps=track.timestamps,
            zones_visited=track.zones_visited,
            zone_dwell_times=track.zone_dwell_times,
            total_distance=track.total_distance,
            average_speed=track.average_speed,
            status=track.status
        )
        print(f"  Track {track.track_id} stored with ID: {track_id}")
    
    # Query database
    print("\n✓ Querying database...")
    
    # Get database statistics
    stats = db.get_database_statistics()
    print(f"  Total frames in DB: {stats['total_frames']}")
    print(f"  Total tracks in DB: {stats['total_tracks']}")
    print(f"  Completed tracks in DB: {stats['completed_tracks']}")
    
    # Query frames
    end_time = datetime.now()
    start_time = datetime(2020, 1, 1)  # Far in past to get all frames
    
    frames = db.query_frames_by_time_range(start_time, end_time)
    print(f"\n  Queried {len(frames)} frames from database")
    
    for frame in frames[:2]:  # Show first 2
        print(f"    Frame {frame['frame_id']}: {frame['total_count']} persons, "
              f"zones: {frame['zone_counts']}")
    
    # Query tracks
    tracks = db.query_tracks_by_time_range(start_time, end_time, status='completed')
    print(f"\n  Queried {len(tracks)} completed tracks from database")
    
    for track in tracks[:2]:  # Show first 2
        print(f"    Track {track['track_id']}: {len(track['positions'])} positions, "
              f"distance: {track['total_distance']:.2f}px")
    
    # Verify data integrity
    print("\n✓ Verifying data integrity...")
    
    assert len(frames) == 3, f"Expected 3 frames, got {len(frames)}"
    assert len(tracks) == 2, f"Expected 2 tracks, got {len(tracks)}"
    
    for frame in frames:
        assert frame['total_count'] >= 0, "Total count should be non-negative"
        assert isinstance(frame['zone_counts'], dict), "Zone counts should be dict"
        assert isinstance(frame['spatial_density'], np.ndarray), "Spatial density should be numpy array"
        assert frame['spatial_density'].shape == (24, 32), "Spatial density shape mismatch"
    
    for track in tracks:
        assert track['status'] == 'completed', "Track should be completed"
        assert len(track['positions']) > 0, "Track should have positions"
        assert track['total_distance'] >= 0, "Distance should be non-negative"
        assert track['average_speed'] >= 0, "Speed should be non-negative"
    
    print("  ✓ All data integrity checks passed")
    
    print("\n✓ Full integration test passed!")
    return True


if __name__ == "__main__":
    try:
        success = test_full_analytics_integration()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
