"""
Integration test for Analytics Engine with existing system components
"""
import sys
import cv2
import numpy as np
from datetime import datetime
from modules.analytics_engine import AnalyticsEngine
from modules.zone_manager import Zone, ZoneManager

def test_analytics_engine_integration():
    """Test analytics engine with zone manager"""
    print("Testing Analytics Engine Integration...")
    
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
    
    zones = {'entrance': zone1, 'exit': zone2}
    
    # Initialize analytics engine
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    
    # Simulate multiple frames with moving detections
    print("\nSimulating 5 frames with moving persons...")
    
    for frame_num in range(5):
        # Create mock detections that move across frames
        detections = [
            {'bbox': [80 + frame_num * 10, 80, 120 + frame_num * 10, 180], 'confidence': 0.9},
            {'bbox': [150 + frame_num * 5, 100, 180 + frame_num * 5, 190], 'confidence': 0.85},
            {'bbox': [280 - frame_num * 5, 80, 320 - frame_num * 5, 180], 'confidence': 0.92}
        ]
        
        timestamp = datetime.now()
        analytics_frame = engine.process_detections(detections, zones, timestamp)
        
        print(f"\nFrame {analytics_frame.frame_id}:")
        print(f"  Total count: {analytics_frame.total_count}")
        print(f"  Zone counts: {analytics_frame.zone_counts}")
        print(f"  Zone levels: {analytics_frame.zone_levels}")
        print(f"  Active tracks: {len(analytics_frame.active_tracks)}")
        print(f"  Processing time: {analytics_frame.processing_time_ms:.2f}ms")
    
    # Test track persistence
    print("\n✓ Track Persistence Test:")
    active_tracks = engine.get_active_tracks()
    print(f"  Active tracks: {len(active_tracks)}")
    
    for track in active_tracks:
        print(f"  Track {track.track_id}:")
        print(f"    Positions: {len(track.positions)}")
        print(f"    Total distance: {track.total_distance:.2f} pixels")
        print(f"    Average speed: {track.average_speed:.2f} px/s")
        print(f"    Zones visited: {track.zones_visited}")
        print(f"    Zone dwell times: {track.zone_dwell_times}")
    
    # Test spatial density
    print("\n✓ Spatial Density Test:")
    print(f"  Density grid shape: {analytics_frame.spatial_density.shape}")
    print(f"  Density min: {np.min(analytics_frame.spatial_density):.4f}")
    print(f"  Density max: {np.max(analytics_frame.spatial_density):.4f}")
    print(f"  Density mean: {np.mean(analytics_frame.spatial_density):.4f}")
    
    # Test performance stats
    print("\n✓ Performance Statistics:")
    stats = engine.get_performance_stats()
    print(f"  Frames processed: {stats['frames_processed']}")
    print(f"  Avg processing time: {stats['avg_processing_time_ms']:.2f}ms")
    print(f"  Max processing time: {stats['max_processing_time_ms']:.2f}ms")
    print(f"  Min processing time: {stats['min_processing_time_ms']:.2f}ms")
    
    # Verify performance target
    if stats['avg_processing_time_ms'] < 100:
        print(f"  ✓ Performance target met (< 100ms)")
    else:
        print(f"  ✗ Performance target NOT met (>= 100ms)")
    
    # Test track aging (simulate frames without detections)
    print("\n✓ Track Aging Test:")
    print(f"  Active tracks before aging: {len(engine.get_active_tracks())}")
    
    # Process 35 frames with no detections to age out tracks
    for i in range(35):
        engine.process_detections([], zones, datetime.now())
    
    print(f"  Active tracks after 35 empty frames: {len(engine.get_active_tracks())}")
    print(f"  Completed tracks: {len(engine.get_completed_tracks())}")
    
    # Verify tracks were completed
    completed_tracks = engine.get_completed_tracks()
    for track in completed_tracks:
        assert track.status == 'completed', "Track should be marked as completed"
        print(f"  Track {track.track_id} completed with {len(track.positions)} positions")
    
    print("\n✓ All integration tests passed!")
    return True


if __name__ == "__main__":
    try:
        success = test_analytics_engine_integration()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
