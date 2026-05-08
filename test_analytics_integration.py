"""
Test script to verify analytics integration with main_gui_fixed.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'crowd_intel'))

from datetime import datetime
from modules.analytics_engine import AnalyticsEngine
from modules.analytics_database import AnalyticsDatabase
import numpy as np

def test_analytics_integration():
    """Test analytics engine and database integration"""
    
    print("="*70)
    print("TESTING ANALYTICS INTEGRATION")
    print("="*70)
    
    # Test 1: Initialize analytics engine
    print("\n1. Testing Analytics Engine initialization...")
    try:
        engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
        print("   ✓ Analytics Engine initialized successfully")
    except Exception as e:
        print(f"   ✗ Failed to initialize Analytics Engine: {e}")
        return False
    
    # Test 2: Initialize analytics database
    print("\n2. Testing Analytics Database initialization...")
    try:
        db = AnalyticsDatabase(db_path="database/test_analytics_integration.db")
        print("   ✓ Analytics Database initialized successfully")
    except Exception as e:
        print(f"   ✗ Failed to initialize Analytics Database: {e}")
        return False
    
    # Test 3: Process mock detections
    print("\n3. Testing detection processing...")
    try:
        # Create mock zone
        class MockZone:
            def __init__(self):
                self.id = 'zone1'
                self.name = 'Test Zone'
                self.polygon = [(50, 50), (200, 50), (200, 200), (50, 200)]
                self.limits = {'green': 5, 'yellow': 15, 'red': 30, 'black': 50}
        
        zones = {'zone1': MockZone()}
        
        # Create mock detections
        detections = [
            {'bbox': [80, 80, 120, 180], 'confidence': 0.9, 'class_id': 0, 'class_name': 'person'},
            {'bbox': [150, 100, 180, 190], 'confidence': 0.85, 'class_id': 0, 'class_name': 'person'},
            {'bbox': [280, 80, 320, 180], 'confidence': 0.92, 'class_id': 0, 'class_name': 'person'}
        ]
        
        timestamp = datetime.now()
        analytics_frame = engine.process_detections(detections, zones, timestamp)
        
        print(f"   ✓ Processed frame {analytics_frame.frame_id}")
        print(f"     - Total count: {analytics_frame.total_count}")
        print(f"     - Zone counts: {analytics_frame.zone_counts}")
        print(f"     - Zone levels: {analytics_frame.zone_levels}")
        print(f"     - Active tracks: {len(analytics_frame.active_tracks)}")
        print(f"     - Processing time: {analytics_frame.processing_time_ms:.2f}ms")
        
    except Exception as e:
        print(f"   ✗ Failed to process detections: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 4: Store analytics to database
    print("\n4. Testing database storage...")
    try:
        frame_id = db.store_frame_analytics(
            timestamp=analytics_frame.timestamp,
            frame_id=analytics_frame.frame_id,
            total_count=analytics_frame.total_count,
            zone_counts=analytics_frame.zone_counts,
            zone_levels=analytics_frame.zone_levels,
            spatial_density=analytics_frame.spatial_density,
            active_tracks=analytics_frame.active_tracks
        )
        
        if frame_id:
            print(f"   ✓ Stored frame analytics with ID: {frame_id}")
        else:
            print("   ✗ Failed to store frame analytics (returned None)")
            return False
        
    except Exception as e:
        print(f"   ✗ Failed to store analytics: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 5: Query database statistics
    print("\n5. Testing database queries...")
    try:
        stats = db.get_database_statistics()
        print(f"   ✓ Database statistics:")
        print(f"     - Total frames: {stats['total_frames']}")
        print(f"     - Total tracks: {stats['total_tracks']}")
        print(f"     - Active tracks: {stats['active_tracks']}")
        
    except Exception as e:
        print(f"   ✗ Failed to query database: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 6: Performance check
    print("\n6. Testing performance...")
    try:
        perf_stats = engine.get_performance_stats()
        avg_time = perf_stats['avg_processing_time_ms']
        
        if avg_time < 100:
            print(f"   ✓ Average processing time: {avg_time:.2f}ms (target: <100ms)")
        else:
            print(f"   ⚠ Average processing time: {avg_time:.2f}ms (exceeds 100ms target)")
        
    except Exception as e:
        print(f"   ✗ Failed to get performance stats: {e}")
        return False
    
    print("\n" + "="*70)
    print("✓ ALL TESTS PASSED - Analytics integration is working!")
    print("="*70)
    return True


if __name__ == "__main__":
    success = test_analytics_integration()
    sys.exit(0 if success else 1)
