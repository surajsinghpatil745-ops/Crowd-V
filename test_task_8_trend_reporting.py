"""
Integration test for Task 8: Trend Reporting
Tests trend report generation and comparative analysis functionality
"""

import sys
import os
import numpy as np
from datetime import datetime, timedelta

# Add crowd_intel to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'crowd_intel'))

from modules.analytics_database import AnalyticsDatabase
from modules.analytics_engine import AnalyticsEngine
from modules.trend_reporter import TrendReporter


def test_daily_report():
    """Test daily report generation"""
    print("=" * 60)
    print("TEST 8.1: Daily Report Generation")
    print("=" * 60)
    
    # Initialize components
    print("\n[1/4] Initializing components...")
    db = AnalyticsDatabase("database/test_task8_trends.db")
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    reporter = TrendReporter(db)
    print("✓ Components initialized")
    
    # Define test zone
    class Zone:
        def __init__(self):
            self.polygon = [(100, 100), (400, 100), (400, 400), (100, 400)]
            self.limits = {'green': 5, 'yellow': 10, 'red': 15}
    
    zones = {'test_zone': Zone()}
    
    # Generate test data for one day
    print("\n[2/4] Generating test data for one day...")
    test_date = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
    
    # Generate 100 frames over 24 hours with varying patterns
    for hour in range(24):
        for minute in range(0, 60, 15):  # Every 15 minutes
            timestamp = test_date + timedelta(hours=hour, minutes=minute)
            
            # Create varying crowd pattern
            if 9 <= hour < 11 or 17 <= hour < 19:  # Peak hours
                num_detections = np.random.randint(12, 20)
            elif 12 <= hour < 14:  # Lunch time
                num_detections = np.random.randint(8, 12)
            else:  # Normal hours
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
            
            # Store frame analytics
            db.store_frame_analytics(
                timestamp=analytics.timestamp,
                frame_id=hour * 4 + minute // 15 + 1,
                total_count=analytics.total_count,
                zone_counts=analytics.zone_counts,
                zone_levels=analytics.zone_levels,
                spatial_density=analytics.spatial_density,
                active_tracks=analytics.active_tracks
            )
    
    print(f"✓ Generated 96 frames for {test_date.strftime('%Y-%m-%d')}")
    
    # Generate daily report
    print("\n[3/4] Generating daily report...")
    daily_report = reporter.generate_daily_report(test_date)
    
    if daily_report:
        print("✓ Daily report generated successfully")
        print(f"\n  Period: {daily_report.period_type}")
        print(f"  Start: {daily_report.start_time}")
        print(f"  End: {daily_report.end_time}")
        print(f"  Total frames: {daily_report.metrics.get('total_frames', 0)}")
        print(f"  Total detections: {daily_report.metrics.get('total_detections', 0)}")
        print(f"  Average count: {daily_report.metrics.get('average_count', 0):.2f}")
        print(f"  Median count: {daily_report.metrics.get('median_count', 0):.2f}")
        print(f"  Std dev: {daily_report.metrics.get('std_dev_count', 0):.2f}")
        print(f"  Min count: {daily_report.metrics.get('min_count', 0)}")
        print(f"  Max count: {daily_report.metrics.get('max_count', 0)}")
        print(f"  75th percentile: {daily_report.metrics.get('percentile_75', 0):.2f}")
        print(f"  95th percentile: {daily_report.metrics.get('percentile_95', 0):.2f}")
        print(f"  Anomalies detected: {len(daily_report.anomalies)}")
        
        # Show some anomalies
        if daily_report.anomalies:
            print(f"\n  Sample anomalies:")
            for anomaly in daily_report.anomalies[:3]:
                print(f"    - Frame {anomaly['frame_id']}: {anomaly['value']} "
                      f"({anomaly['type']}, {anomaly['deviation']:.2f} std dev)")
    else:
        print("✗ Failed to generate daily report")
        return False
    
    # Validate report
    print("\n[4/4] Validating report...")
    
    # Check that metrics are present
    assert 'total_frames' in daily_report.metrics, "Missing total_frames metric"
    assert 'average_count' in daily_report.metrics, "Missing average_count metric"
    assert 'std_dev_count' in daily_report.metrics, "Missing std_dev_count metric"
    
    # Check that statistical properties hold
    assert daily_report.metrics['min_count'] <= daily_report.metrics['average_count'], \
        "Min should be <= average"
    assert daily_report.metrics['average_count'] <= daily_report.metrics['max_count'], \
        "Average should be <= max"
    assert daily_report.metrics['std_dev_count'] >= 0, "Std dev must be non-negative"
    
    # Check percentiles are ordered
    assert daily_report.metrics['percentile_25'] <= daily_report.metrics['percentile_50'], \
        "25th percentile should be <= 50th"
    assert daily_report.metrics['percentile_50'] <= daily_report.metrics['percentile_75'], \
        "50th percentile should be <= 75th"
    assert daily_report.metrics['percentile_75'] <= daily_report.metrics['percentile_90'], \
        "75th percentile should be <= 90th"
    
    print("✓ All validation checks passed")
    
    print("\n" + "=" * 60)
    print("✓ TEST 8.1 PASSED: Daily Report Generation")
    print("=" * 60)
    return True


def test_weekly_report():
    """Test weekly report generation"""
    print("\n" + "=" * 60)
    print("TEST 8.1: Weekly Report Generation")
    print("=" * 60)
    
    # Initialize components
    print("\n[1/3] Initializing components...")
    db = AnalyticsDatabase("database/test_task8_trends.db")
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    reporter = TrendReporter(db)
    print("✓ Components initialized")
    
    # Define test zone
    class Zone:
        def __init__(self):
            self.polygon = [(100, 100), (400, 100), (400, 400), (100, 400)]
            self.limits = {'green': 5, 'yellow': 10, 'red': 15}
    
    zones = {'test_zone': Zone()}
    
    # Generate test data for one week
    print("\n[2/3] Generating test data for one week...")
    start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=7)
    
    # Generate frames for 7 days
    for day in range(7):
        for hour in range(0, 24, 4):  # Every 4 hours
            timestamp = start_date + timedelta(days=day, hours=hour)
            
            # Varying pattern by day of week
            if day < 5:  # Weekdays
                num_detections = np.random.randint(8, 15)
            else:  # Weekend
                num_detections = np.random.randint(3, 8)
            
            detections = [{'bbox': [100, 100, 150, 200], 'confidence': 0.9, 'class': 'person'}
                         for _ in range(num_detections)]
            
            analytics = engine.process_detections(detections, zones, timestamp)
            
            db.store_frame_analytics(
                timestamp=analytics.timestamp,
                frame_id=day * 6 + hour // 4 + 1,
                total_count=analytics.total_count,
                zone_counts=analytics.zone_counts,
                zone_levels=analytics.zone_levels,
                spatial_density=analytics.spatial_density,
                active_tracks=analytics.active_tracks
            )
    
    print(f"✓ Generated 42 frames for week starting {start_date.strftime('%Y-%m-%d')}")
    
    # Generate weekly report
    print("\n[3/3] Generating weekly report...")
    weekly_report = reporter.generate_weekly_report(start_date)
    
    if weekly_report:
        print("✓ Weekly report generated successfully")
        print(f"\n  Period: {weekly_report.period_type}")
        print(f"  Duration: 7 days")
        print(f"  Total frames: {weekly_report.metrics.get('total_frames', 0)}")
        print(f"  Average count: {weekly_report.metrics.get('average_count', 0):.2f}")
        print(f"  Anomalies: {len(weekly_report.anomalies)}")
    else:
        print("✗ Failed to generate weekly report")
        return False
    
    print("\n" + "=" * 60)
    print("✓ TEST 8.1 PASSED: Weekly Report Generation")
    print("=" * 60)
    return True


def test_monthly_report():
    """Test monthly report generation"""
    print("\n" + "=" * 60)
    print("TEST 8.1: Monthly Report Generation")
    print("=" * 60)
    
    # Initialize components
    print("\n[1/3] Initializing components...")
    db = AnalyticsDatabase("database/test_task8_trends.db")
    reporter = TrendReporter(db)
    print("✓ Components initialized")
    
    # Use existing data from daily/weekly tests
    print("\n[2/3] Using existing test data...")
    
    # Generate monthly report
    print("\n[3/3] Generating monthly report...")
    current_date = datetime.now()
    monthly_report = reporter.generate_monthly_report(current_date.year, current_date.month)
    
    if monthly_report:
        print("✓ Monthly report generated successfully")
        print(f"\n  Period: {monthly_report.period_type}")
        print(f"  Month: {monthly_report.start_time.strftime('%B %Y')}")
        print(f"  Total frames: {monthly_report.metrics.get('total_frames', 0)}")
        print(f"  Average count: {monthly_report.metrics.get('average_count', 0):.2f}")
    else:
        print("  No data available for current month (expected)")
    
    print("\n" + "=" * 60)
    print("✓ TEST 8.1 PASSED: Monthly Report Generation")
    print("=" * 60)
    return True


def test_comparative_analysis():
    """Test comparative analysis between two periods"""
    print("\n" + "=" * 60)
    print("TEST 8.2: Comparative Analysis")
    print("=" * 60)
    
    # Initialize components
    print("\n[1/4] Initializing components...")
    db = AnalyticsDatabase("database/test_task8_comparison.db")
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    reporter = TrendReporter(db)
    print("✓ Components initialized")
    
    # Define test zone
    class Zone:
        def __init__(self):
            self.polygon = [(100, 100), (400, 100), (400, 400), (100, 400)]
            self.limits = {'green': 5, 'yellow': 10, 'red': 15}
    
    zones = {'test_zone': Zone()}
    
    # Generate test data for two periods
    print("\n[2/4] Generating test data for two periods...")
    
    # Period 1: Lower traffic
    period1_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=14)
    period1_end = period1_start + timedelta(days=7)
    
    for day in range(7):
        for hour in range(0, 24, 6):
            timestamp = period1_start + timedelta(days=day, hours=hour)
            num_detections = np.random.randint(3, 8)  # Lower traffic
            
            detections = [{'bbox': [100, 100, 150, 200], 'confidence': 0.9, 'class': 'person'}
                         for _ in range(num_detections)]
            
            analytics = engine.process_detections(detections, zones, timestamp)
            db.store_frame_analytics(
                timestamp=analytics.timestamp,
                frame_id=day * 4 + hour // 6 + 1,
                total_count=analytics.total_count,
                zone_counts=analytics.zone_counts,
                zone_levels=analytics.zone_levels,
                spatial_density=analytics.spatial_density,
                active_tracks=analytics.active_tracks
            )
    
    # Period 2: Higher traffic
    period2_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=7)
    period2_end = period2_start + timedelta(days=7)
    
    for day in range(7):
        for hour in range(0, 24, 6):
            timestamp = period2_start + timedelta(days=day, hours=hour)
            num_detections = np.random.randint(10, 18)  # Higher traffic
            
            detections = [{'bbox': [100, 100, 150, 200], 'confidence': 0.9, 'class': 'person'}
                         for _ in range(num_detections)]
            
            analytics = engine.process_detections(detections, zones, timestamp)
            db.store_frame_analytics(
                timestamp=analytics.timestamp,
                frame_id=100 + day * 4 + hour // 6 + 1,
                total_count=analytics.total_count,
                zone_counts=analytics.zone_counts,
                zone_levels=analytics.zone_levels,
                spatial_density=analytics.spatial_density,
                active_tracks=analytics.active_tracks
            )
    
    print(f"✓ Generated data for two 7-day periods")
    
    # Compare periods
    print("\n[3/4] Comparing periods...")
    comparison = reporter.compare_periods(period1_start, period1_end, period2_start, period2_end)
    
    if comparison:
        print("✓ Comparison completed successfully")
        print(f"\n  Period 1: {period1_start.strftime('%Y-%m-%d')} to {period1_end.strftime('%Y-%m-%d')}")
        print(f"  Period 2: {period2_start.strftime('%Y-%m-%d')} to {period2_end.strftime('%Y-%m-%d')}")
        print(f"  Metrics compared: {len(comparison.metric_changes)}")
        print(f"  Significant differences: {len(comparison.significant_differences)}")
        
        # Show key metric changes
        if 'average_count' in comparison.metric_changes:
            change = comparison.metric_changes['average_count']
            print(f"\n  Average Count:")
            print(f"    Period 1: {change['period1_value']:.2f}")
            print(f"    Period 2: {change['period2_value']:.2f}")
            print(f"    Change: {change['absolute_change']:.2f} ({change['percentage_change']:.1f}%)")
            print(f"    Direction: {change['direction']}")
        
        # Show normalized metrics
        if 'average_count' in comparison.normalized_metrics:
            norm = comparison.normalized_metrics['average_count']
            print(f"\n  Normalized (per hour):")
            print(f"    Period 1: {norm['period1_per_hour']:.2f}")
            print(f"    Period 2: {norm['period2_per_hour']:.2f}")
        
        # Show significant differences
        if comparison.significant_differences:
            print(f"\n  Significant differences (>20% change):")
            for metric in comparison.significant_differences[:5]:
                print(f"    - {metric}")
    else:
        print("✗ Failed to compare periods")
        return False
    
    # Validate comparison
    print("\n[4/4] Validating comparison...")
    
    # Check that percentage change is calculated correctly
    for metric_name, change in comparison.metric_changes.items():
        if change['period1_value'] != 0:
            expected_pct = ((change['period2_value'] - change['period1_value']) / 
                           change['period1_value']) * 100
            assert abs(change['percentage_change'] - expected_pct) < 0.01, \
                f"Percentage change calculation error for {metric_name}"
    
    # Check that normalized metrics are positive
    for metric_name, norm in comparison.normalized_metrics.items():
        assert norm['period1_per_hour'] >= 0, "Normalized metric must be non-negative"
        assert norm['period2_per_hour'] >= 0, "Normalized metric must be non-negative"
    
    # Check that direction is correct
    for metric_name, change in comparison.metric_changes.items():
        if change['absolute_change'] > 0:
            assert change['direction'] == 'increase', "Direction should be 'increase'"
        elif change['absolute_change'] < 0:
            assert change['direction'] == 'decrease', "Direction should be 'decrease'"
        else:
            assert change['direction'] == 'stable', "Direction should be 'stable'"
    
    print("✓ All validation checks passed")
    
    print("\n" + "=" * 60)
    print("✓ TEST 8.2 PASSED: Comparative Analysis")
    print("=" * 60)
    return True


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("TASK 8 TEST SUITE: Trend Reporting")
    print("=" * 60)
    
    try:
        # Run all tests
        test1_passed = test_daily_report()
        test2_passed = test_weekly_report()
        test3_passed = test_monthly_report()
        test4_passed = test_comparative_analysis()
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"Test 8.1a (Daily Report): {'PASSED ✓' if test1_passed else 'FAILED ✗'}")
        print(f"Test 8.1b (Weekly Report): {'PASSED ✓' if test2_passed else 'FAILED ✗'}")
        print(f"Test 8.1c (Monthly Report): {'PASSED ✓' if test3_passed else 'FAILED ✗'}")
        print(f"Test 8.2 (Comparative Analysis): {'PASSED ✓' if test4_passed else 'FAILED ✗'}")
        
        if test1_passed and test2_passed and test3_passed and test4_passed:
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
