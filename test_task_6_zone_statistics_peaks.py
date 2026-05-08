"""
Integration test for Task 6: Zone Statistics and Peak Time Identification
Tests zone statistics calculation and peak time identification functionality
"""

import sys
import os
import numpy as np
from datetime import datetime, timedelta

# Add crowd_intel to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'crowd_intel'))

from modules.analytics_database import AnalyticsDatabase
from modules.analytics_engine import AnalyticsEngine, PeakPeriod


def test_zone_statistics():
    """Test zone statistics calculation"""
    print("=" * 60)
    print("TEST 6.1: Zone Statistics Calculation")
    print("=" * 60)
    
    # Initialize components
    print("\n[1/4] Initializing components...")
    db = AnalyticsDatabase("database/test_task6_analytics.db")
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    print("✓ Components initialized")
    
    # Define test zone
    class Zone:
        def __init__(self, name, polygon, capacity, thresholds):
            self.name = name
            self.polygon = polygon
            self.capacity = capacity
            self.limits = {
                'green': thresholds.get('yellow', 10) - 3,
                'yellow': thresholds.get('yellow', 10),
                'red': thresholds.get('red', 15)
            }
    
    test_zone = Zone(
        name='Test Zone',
        polygon=[(100, 100), (400, 100), (400, 400), (100, 400)],
        capacity=20,
        thresholds={'yellow': 10, 'red': 15}
    )
    
    zones = {'test_zone': test_zone}
    
    # Generate test data with varying counts
    print("\n[2/4] Generating test data with varying crowd counts...")
    start_time = datetime.now()
    
    # Simulate 50 frames over 5 minutes with varying counts
    frame_counts = []
    for frame_num in range(50):
        timestamp = start_time + timedelta(seconds=frame_num * 6)  # 6 seconds apart
        
        # Create varying number of detections (simulate crowd fluctuation)
        # Pattern: low -> high -> low
        if frame_num < 15:
            num_detections = np.random.randint(2, 5)  # Low crowd
        elif frame_num < 35:
            num_detections = np.random.randint(8, 15)  # High crowd (peak)
        else:
            num_detections = np.random.randint(3, 6)  # Low crowd again
        
        frame_counts.append(num_detections)
        
        # Generate detections within test zone
        detections = []
        for i in range(num_detections):
            x = np.random.randint(100, 400)
            y = np.random.randint(100, 400)
            w = np.random.randint(40, 80)
            h = np.random.randint(80, 150)
            detections.append({
                'bbox': [x, y, w, h],
                'confidence': np.random.uniform(0.7, 0.95),
                'class': 'person'
            })
        
        # Process frame
        analytics = engine.process_detections(detections, zones, timestamp)
        
        # Store frame analytics
        db.store_frame_analytics(
            timestamp=analytics.timestamp,
            frame_id=frame_num + 1,
            total_count=analytics.total_count,
            zone_counts=analytics.zone_counts,
            zone_levels=analytics.zone_levels,
            spatial_density=analytics.spatial_density,
            active_tracks=analytics.active_tracks
        )
        
        # Store track data for active tracks
        for track_id in analytics.active_tracks:
            track = engine.get_track_by_id(track_id)
            if track and len(track.positions) >= 1:
                db.store_track_data(
                    track_id=track_id,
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
    
    end_time = start_time + timedelta(seconds=50 * 6)
    
    print(f"✓ Generated {len(frame_counts)} frames")
    print(f"  Count range: {min(frame_counts)} - {max(frame_counts)}")
    print(f"  Average count: {np.mean(frame_counts):.1f}")
    
    # Calculate zone statistics
    print("\n[3/4] Calculating zone statistics...")
    stats = db.calculate_zone_statistics(
        zone_id='test_zone',
        zone_name='Test Zone',
        start_time=start_time,
        end_time=end_time
    )
    
    if stats:
        print("✓ Zone statistics calculated successfully")
        print(f"\n  Zone: {stats['zone_name']} ({stats['zone_id']})")
        print(f"  Time range: {stats['start_time']} to {stats['end_time']}")
        print(f"  Total persons: {stats['total_persons']}")
        print(f"  Average count: {stats['average_count']:.2f}")
        print(f"  Peak count: {stats['peak_count']}")
        print(f"  Peak time: {stats['peak_time']}")
        print(f"  Average dwell time: {stats['average_dwell_time']:.2f}s")
        print(f"  Max dwell time: {stats['max_dwell_time']:.2f}s")
        print(f"  Min dwell time: {stats['min_dwell_time']:.2f}s")
        print(f"  Time in GREEN: {stats['time_in_green']:.2f}s")
        print(f"  Time in YELLOW: {stats['time_in_yellow']:.2f}s")
        print(f"  Time in RED: {stats['time_in_red']:.2f}s")
        print(f"  Time in BLACK: {stats['time_in_black']:.2f}s")
        print(f"  Entries: {stats['entries']}")
        print(f"  Exits: {stats['exits']}")
        print(f"  Net flow: {stats['net_flow']}")
        
        # Validate statistics
        print("\n[4/4] Validating statistics...")
        
        # Check that average count is reasonable
        assert 0 <= stats['average_count'] <= stats['peak_count'], \
            "Average count should be between 0 and peak count"
        
        # Check that peak count is positive (we generated data with detections)
        assert stats['peak_count'] > 0, \
            f"Peak count should be positive, got {stats['peak_count']}"
        
        # Check dwell time non-negativity
        assert stats['average_dwell_time'] >= 0, "Average dwell time must be non-negative"
        assert stats['max_dwell_time'] >= 0, "Max dwell time must be non-negative"
        assert stats['min_dwell_time'] >= 0, "Min dwell time must be non-negative"
        
        # Check net flow calculation
        assert stats['net_flow'] == stats['entries'] - stats['exits'], \
            "Net flow must equal entries minus exits"
        
        # Check alert level times are non-negative
        assert stats['time_in_green'] >= 0, "Time in GREEN must be non-negative"
        assert stats['time_in_yellow'] >= 0, "Time in YELLOW must be non-negative"
        assert stats['time_in_red'] >= 0, "Time in RED must be non-negative"
        assert stats['time_in_black'] >= 0, "Time in BLACK must be non-negative"
        
        print("✓ All validation checks passed")
        
        # Store statistics to database
        stats_id = db.store_zone_statistics(
            zone_id='test_zone',
            zone_name='Test Zone',
            start_time=start_time,
            end_time=end_time,
            stats=stats
        )
        print(f"✓ Statistics stored to database with ID: {stats_id}")
        
        # Query stored statistics
        queried_stats = db.query_zone_statistics('test_zone', start_time, end_time)
        assert len(queried_stats) > 0, "Should retrieve stored statistics"
        print(f"✓ Successfully queried {len(queried_stats)} statistics records")
        
    else:
        print("✗ Failed to calculate zone statistics")
        return False
    
    print("\n" + "=" * 60)
    print("✓ TEST 6.1 PASSED: Zone Statistics Calculation")
    print("=" * 60)
    return True


def test_peak_time_identification():
    """Test peak time identification"""
    print("\n" + "=" * 60)
    print("TEST 6.3: Peak Time Identification")
    print("=" * 60)
    
    # Initialize engine
    print("\n[1/4] Initializing analytics engine...")
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    print("✓ Engine initialized")
    
    # Define test zone
    class Zone:
        def __init__(self):
            self.polygon = [(100, 100), (400, 100), (400, 400), (100, 400)]
            self.limits = {'green': 5, 'yellow': 10, 'red': 15}
    
    zones = {'test_zone': Zone()}
    
    # Generate test data with clear peak patterns
    print("\n[2/4] Generating test data with peak patterns...")
    start_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
    analytics_frames = []
    
    # Simulate 24 hours of data with peaks at 9-11am and 5-7pm
    for hour in range(24):
        for minute in range(0, 60, 10):  # Every 10 minutes
            timestamp = start_time + timedelta(hours=hour, minutes=minute)
            
            # Create crowd pattern with morning and evening peaks
            if 9 <= hour < 11:  # Morning peak
                num_detections = np.random.randint(12, 18)
            elif 17 <= hour < 19:  # Evening peak
                num_detections = np.random.randint(15, 20)
            else:  # Normal times
                num_detections = np.random.randint(2, 6)
            
            # Generate detections
            detections = []
            for i in range(num_detections):
                x = np.random.randint(100, 400)
                y = np.random.randint(100, 400)
                detections.append({
                    'bbox': [x, y, x + 50, y + 100],
                    'confidence': 0.9,
                    'class': 'person'
                })
            
            # Process frame
            analytics = engine.process_detections(detections, zones, timestamp)
            analytics_frames.append(analytics)
    
    print(f"✓ Generated {len(analytics_frames)} analytics frames")
    
    # Test peak identification with different granularities
    print("\n[3/4] Testing peak identification with different granularities...")
    
    # Test 1: Hour granularity
    print("\n  Testing hour granularity...")
    peaks_hour = engine.identify_peak_times(
        analytics_frames,
        granularity='hour',
        threshold_percentile=0.75
    )
    
    print(f"  ✓ Identified {len(peaks_hour)} peak periods (hour granularity)")
    for i, peak in enumerate(peaks_hour[:5], 1):  # Show first 5
        print(f"    Peak {i}: {peak.start_time.strftime('%H:%M')} - {peak.end_time.strftime('%H:%M')}, "
              f"Peak: {peak.peak_count}, Avg: {peak.average_count:.1f}, "
              f"Confidence: {peak.confidence:.2f}, Recurring: {peak.is_recurring}")
    
    # Test 2: Minute granularity
    print("\n  Testing minute granularity...")
    peaks_minute = engine.identify_peak_times(
        analytics_frames,
        granularity='minute',
        threshold_percentile=0.75
    )
    
    print(f"  ✓ Identified {len(peaks_minute)} peak periods (minute granularity)")
    
    # Test 3: Day granularity (need multi-day data)
    print("\n  Testing day granularity...")
    # Add another day of data
    for hour in range(24):
        for minute in range(0, 60, 10):
            timestamp = start_time + timedelta(days=1, hours=hour, minutes=minute)
            
            if 9 <= hour < 11 or 17 <= hour < 19:
                num_detections = np.random.randint(12, 18)
            else:
                num_detections = np.random.randint(2, 6)
            
            detections = [{'bbox': [100, 100, 150, 200], 'confidence': 0.9, 'class': 'person'}
                         for _ in range(num_detections)]
            
            analytics = engine.process_detections(detections, zones, timestamp)
            analytics_frames.append(analytics)
    
    peaks_day = engine.identify_peak_times(
        analytics_frames,
        granularity='day',
        threshold_percentile=0.75
    )
    
    print(f"  ✓ Identified {len(peaks_day)} peak periods (day granularity)")
    
    # Validate peak properties
    print("\n[4/4] Validating peak properties...")
    
    for peaks, granularity in [(peaks_hour, 'hour'), (peaks_minute, 'minute'), (peaks_day, 'day')]:
        if peaks:
            for peak in peaks:
                # Validate temporal consistency
                assert peak.start_time < peak.end_time, \
                    f"Peak start_time must be before end_time"
                
                # Validate confidence range
                assert 0 <= peak.confidence <= 1, \
                    f"Peak confidence must be in [0, 1], got {peak.confidence}"
                
                # Validate peak count >= average count
                assert peak.peak_count >= peak.average_count, \
                    f"Peak count must be >= average count"
                
                # Validate duration
                assert peak.duration_minutes >= 0, \
                    f"Duration must be non-negative"
                
                # Validate granularity
                assert peak.granularity == granularity, \
                    f"Peak granularity should match requested granularity"
    
    print("✓ All peak validation checks passed")
    
    # Test recurring pattern detection
    print("\n  Testing recurring pattern detection...")
    recurring_peaks = [p for p in peaks_hour if p.is_recurring]
    print(f"  ✓ Found {len(recurring_peaks)} recurring peaks")
    
    if recurring_peaks:
        print("  Recurring peak times:")
        for peak in recurring_peaks[:3]:
            print(f"    {peak.start_time.strftime('%H:%M')} on {peak.day_of_week}")
    
    # Test edge cases
    print("\n  Testing edge cases...")
    
    # Empty frames list
    empty_peaks = engine.identify_peak_times([], granularity='hour')
    assert empty_peaks == [], "Empty frames should return empty peaks list"
    print("  ✓ Empty frames handled correctly")
    
    # Invalid granularity
    invalid_peaks = engine.identify_peak_times(analytics_frames, granularity='invalid')
    assert invalid_peaks == [], "Invalid granularity should return empty list"
    print("  ✓ Invalid granularity handled correctly")
    
    # Invalid threshold
    invalid_peaks = engine.identify_peak_times(analytics_frames, threshold_percentile=1.5)
    assert invalid_peaks == [], "Invalid threshold should return empty list"
    print("  ✓ Invalid threshold handled correctly")
    
    print("\n" + "=" * 60)
    print("✓ TEST 6.3 PASSED: Peak Time Identification")
    print("=" * 60)
    return True


def test_integration():
    """Test complete Task 6 integration"""
    print("\n" + "=" * 60)
    print("INTEGRATION TEST: Task 6 Complete Pipeline")
    print("=" * 60)
    
    # Initialize components
    print("\n[1/3] Initializing components...")
    db = AnalyticsDatabase("database/test_task6_integration.db")
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    print("✓ Components initialized")
    
    # Define zones
    class Zone:
        def __init__(self, name, polygon):
            self.name = name
            self.polygon = polygon
            self.limits = {'green': 5, 'yellow': 10, 'red': 15}
    
    zones = {
        'zone1': Zone('Zone 1', [(50, 50), (300, 50), (300, 300), (50, 300)]),
        'zone2': Zone('Zone 2', [(350, 50), (600, 50), (600, 300), (350, 300)])
    }
    
    # Generate comprehensive test data
    print("\n[2/3] Generating comprehensive test data...")
    start_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
    analytics_frames = []
    
    for hour in range(12):  # 12 hours of data
        for minute in range(0, 60, 5):  # Every 5 minutes
            timestamp = start_time + timedelta(hours=hour, minutes=minute)
            
            # Varying crowd patterns
            if 9 <= hour < 11:
                num_detections = np.random.randint(10, 15)
            else:
                num_detections = np.random.randint(3, 7)
            
            detections = []
            for i in range(num_detections):
                # Distribute across zones
                if i % 2 == 0:
                    x = np.random.randint(50, 300)
                else:
                    x = np.random.randint(350, 600)
                y = np.random.randint(50, 300)
                
                detections.append({
                    'bbox': [x, y, x + 50, y + 100],
                    'confidence': 0.9,
                    'class': 'person'
                })
            
            # Process frame
            analytics = engine.process_detections(detections, zones, timestamp)
            analytics_frames.append(analytics)
            
            # Store to database
            db.store_frame_analytics(
                timestamp=analytics.timestamp,
                frame_id=len(analytics_frames),
                total_count=analytics.total_count,
                zone_counts=analytics.zone_counts,
                zone_levels=analytics.zone_levels,
                spatial_density=analytics.spatial_density,
                active_tracks=analytics.active_tracks
            )
    
    end_time = start_time + timedelta(hours=12)
    print(f"✓ Generated {len(analytics_frames)} frames over 12 hours")
    
    # Calculate statistics for both zones
    print("\n[3/3] Calculating statistics and identifying peaks...")
    
    for zone_id, zone in zones.items():
        stats = db.calculate_zone_statistics(zone_id, zone.name, start_time, end_time)
        if stats:
            print(f"\n  {zone.name}:")
            print(f"    Average count: {stats['average_count']:.2f}")
            print(f"    Peak count: {stats['peak_count']}")
            print(f"    Total persons: {stats['total_persons']}")
            
            # Store statistics
            db.store_zone_statistics(zone_id, zone.name, start_time, end_time, stats)
    
    # Identify peaks
    peaks = engine.identify_peak_times(analytics_frames, granularity='hour', threshold_percentile=0.75)
    print(f"\n  Identified {len(peaks)} peak periods")
    
    if peaks:
        print(f"  Top peak: {peaks[0].start_time.strftime('%H:%M')} - {peaks[0].end_time.strftime('%H:%M')}, "
              f"Count: {peaks[0].peak_count}, Confidence: {peaks[0].confidence:.2f}")
    
    print("\n" + "=" * 60)
    print("✓ INTEGRATION TEST PASSED: Task 6 Complete")
    print("=" * 60)
    return True


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("TASK 6 TEST SUITE: Zone Statistics and Peak Time Identification")
    print("=" * 60)
    
    try:
        # Run all tests
        test1_passed = test_zone_statistics()
        test2_passed = test_peak_time_identification()
        test3_passed = test_integration()
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"Test 6.1 (Zone Statistics): {'PASSED ✓' if test1_passed else 'FAILED ✗'}")
        print(f"Test 6.3 (Peak Time Identification): {'PASSED ✓' if test2_passed else 'FAILED ✗'}")
        print(f"Integration Test: {'PASSED ✓' if test3_passed else 'FAILED ✗'}")
        
        if test1_passed and test2_passed and test3_passed:
            print("\n✓ ALL TESTS PASSED")
            print("=" * 60)
        else:
            print("\n✗ SOME TESTS FAILED")
            print("=" * 60)
            sys.exit(1)
            
    except Exception as e:
        print(f"\n✗ TEST SUITE FAILED WITH ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
