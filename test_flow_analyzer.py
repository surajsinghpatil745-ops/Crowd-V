"""
Integration test for FlowPatternAnalyzer (Task 5.1)
Tests flow analysis with mock track data
"""
import sys
from datetime import datetime
from crowd_intel.modules.flow_analyzer import FlowPatternAnalyzer, FlowMetrics


def test_flow_analyzer_basic():
    """Test basic flow analysis functionality"""
    print("Test 1: Basic Flow Analysis")
    
    analyzer = FlowPatternAnalyzer()
    
    # Create mock tracks
    tracks = [
        {
            'track_id': 1,
            'first_seen': datetime(2024, 1, 1, 10, 0, 0),
            'last_seen': datetime(2024, 1, 1, 10, 5, 0),
            'positions': [(100, 100), (150, 120), (200, 140)],
            'timestamps': [
                datetime(2024, 1, 1, 10, 0, 0),
                datetime(2024, 1, 1, 10, 2, 0),
                datetime(2024, 1, 1, 10, 4, 0)
            ],
            'zones_visited': ['zone_A', 'zone_B', 'zone_C'],
            'zone_dwell_times': {'zone_A': 60.0, 'zone_B': 60.0, 'zone_C': 60.0},
            'total_distance': 100.0,
            'average_speed': 0.33,
            'status': 'completed'
        },
        {
            'track_id': 2,
            'first_seen': datetime(2024, 1, 1, 10, 1, 0),
            'last_seen': datetime(2024, 1, 1, 10, 6, 0),
            'positions': [(120, 110), (170, 130), (220, 150)],
            'timestamps': [
                datetime(2024, 1, 1, 10, 1, 0),
                datetime(2024, 1, 1, 10, 3, 0),
                datetime(2024, 1, 1, 10, 5, 0)
            ],
            'zones_visited': ['zone_A', 'zone_B', 'zone_C'],
            'zone_dwell_times': {'zone_A': 60.0, 'zone_B': 60.0, 'zone_C': 60.0},
            'total_distance': 100.0,
            'average_speed': 0.33,
            'status': 'completed'
        }
    ]
    
    # Analyze trajectories
    flow_metrics = analyzer.analyze_trajectories(tracks)
    
    # Verify FlowMetrics completeness (Property 37)
    assert isinstance(flow_metrics, FlowMetrics), "Should return FlowMetrics object"
    assert hasattr(flow_metrics, 'transition_matrix'), "Should have transition_matrix"
    assert hasattr(flow_metrics, 'transition_probabilities'), "Should have transition_probabilities"
    assert hasattr(flow_metrics, 'average_vectors'), "Should have average_vectors"
    assert hasattr(flow_metrics, 'bottlenecks'), "Should have bottlenecks"
    assert hasattr(flow_metrics, 'average_speeds'), "Should have average_speeds"
    
    print("  ✓ FlowMetrics completeness verified")
    
    # Verify transition matrix (Requirements 6.1)
    assert len(flow_metrics.transition_matrix) > 0, "Should have transitions"
    assert ('zone_A', 'zone_B') in flow_metrics.transition_matrix, "Should have A->B transition"
    assert ('zone_B', 'zone_C') in flow_metrics.transition_matrix, "Should have B->C transition"
    
    print("  ✓ Transition matrix calculated")
    
    # Verify transition probabilities (Requirements 6.2, Property 14)
    for (from_zone, to_zone), prob in flow_metrics.transition_probabilities.items():
        assert 0.0 <= prob <= 1.0, f"Probability should be in [0,1], got {prob}"
    
    print("  ✓ Transition probabilities valid")
    
    # Verify average speeds (Requirements 6.4, Property 15)
    for zone_id, speed in flow_metrics.average_speeds.items():
        assert speed >= 0.0, f"Speed should be non-negative, got {speed}"
    
    print("  ✓ Average speeds calculated")
    
    # Verify average vectors (Requirements 6.3)
    assert len(flow_metrics.average_vectors) > 0, "Should have movement vectors"
    
    print("  ✓ Average vectors calculated")
    
    print("✓ Test 1 passed\n")


def test_zone_transitions():
    """Test zone transition calculation"""
    print("Test 2: Zone Transitions")
    
    analyzer = FlowPatternAnalyzer()
    
    tracks = [
        {
            'track_id': 1,
            'first_seen': datetime(2024, 1, 1, 10, 0, 0),
            'last_seen': datetime(2024, 1, 1, 10, 5, 0),
            'positions': [(100, 100), (150, 120)],
            'timestamps': [datetime(2024, 1, 1, 10, 0, 0), datetime(2024, 1, 1, 10, 5, 0)],
            'zones_visited': ['zone_A', 'zone_B'],
            'zone_dwell_times': {'zone_A': 150.0, 'zone_B': 150.0},
            'total_distance': 50.0,
            'average_speed': 0.17,
            'status': 'completed'
        }
    ]
    
    transition_matrix, transition_probabilities = analyzer.calculate_zone_transitions(tracks)
    
    # Verify transition count
    assert ('zone_A', 'zone_B') in transition_matrix, "Should have A->B transition"
    assert transition_matrix[('zone_A', 'zone_B')] == 1, "Should have 1 transition"
    
    # Verify probability
    assert ('zone_A', 'zone_B') in transition_probabilities, "Should have A->B probability"
    assert transition_probabilities[('zone_A', 'zone_B')] == 1.0, "Probability should be 1.0"
    
    print("  ✓ Transition matrix correct")
    print("  ✓ Transition probabilities correct")
    print("✓ Test 2 passed\n")


def test_average_speed():
    """Test average speed calculation"""
    print("Test 3: Average Speed Calculation")
    
    analyzer = FlowPatternAnalyzer()
    
    tracks = [
        {
            'track_id': 1,
            'first_seen': datetime(2024, 1, 1, 10, 0, 0),
            'last_seen': datetime(2024, 1, 1, 10, 5, 0),
            'positions': [(0, 0), (100, 0)],  # 100 pixels
            'timestamps': [datetime(2024, 1, 1, 10, 0, 0), datetime(2024, 1, 1, 10, 5, 0)],
            'zones_visited': ['zone_A', 'zone_A'],
            'zone_dwell_times': {'zone_A': 100.0},  # 100 seconds
            'total_distance': 100.0,
            'average_speed': 1.0,
            'status': 'completed'
        }
    ]
    
    speed = analyzer.calculate_average_speed(tracks, 'zone_A')
    
    # Speed should be distance / time = 100 / 100 = 1.0 pixels/second
    assert speed == 1.0, f"Expected speed 1.0, got {speed}"
    
    print("  ✓ Speed calculation correct")
    print("✓ Test 3 passed\n")


def test_bottleneck_detection():
    """Test bottleneck detection"""
    print("Test 4: Bottleneck Detection")
    
    analyzer = FlowPatternAnalyzer()
    
    # Create tracks with varying speeds
    tracks = [
        {
            'track_id': 1,
            'first_seen': datetime(2024, 1, 1, 10, 0, 0),
            'last_seen': datetime(2024, 1, 1, 10, 5, 0),
            'positions': [(0, 0), (10, 0)],  # Slow movement
            'timestamps': [datetime(2024, 1, 1, 10, 0, 0), datetime(2024, 1, 1, 10, 5, 0)],
            'zones_visited': ['zone_A', 'zone_A'],
            'zone_dwell_times': {'zone_A': 100.0},
            'total_distance': 10.0,
            'average_speed': 0.1,
            'status': 'completed'
        },
        {
            'track_id': 2,
            'first_seen': datetime(2024, 1, 1, 10, 0, 0),
            'last_seen': datetime(2024, 1, 1, 10, 5, 0),
            'positions': [(0, 0), (100, 0)],  # Fast movement
            'timestamps': [datetime(2024, 1, 1, 10, 0, 0), datetime(2024, 1, 1, 10, 5, 0)],
            'zones_visited': ['zone_B', 'zone_B'],
            'zone_dwell_times': {'zone_B': 100.0},
            'total_distance': 100.0,
            'average_speed': 1.0,
            'status': 'completed'
        }
    ]
    
    flow_metrics = analyzer.analyze_trajectories(tracks)
    
    # zone_A should be identified as bottleneck (slow speed)
    bottleneck_zones = [b['zone_id'] for b in flow_metrics.bottlenecks]
    assert 'zone_A' in bottleneck_zones, "zone_A should be identified as bottleneck"
    
    # Verify severity levels
    for bottleneck in flow_metrics.bottlenecks:
        assert bottleneck['severity'] in ['low', 'medium', 'high'], "Should have valid severity"
    
    print("  ✓ Bottleneck detection working")
    print("  ✓ Severity levels assigned")
    print("✓ Test 4 passed\n")


def test_flow_visualization():
    """Test flow visualization generation"""
    print("Test 5: Flow Visualization")
    
    analyzer = FlowPatternAnalyzer()
    
    tracks = [
        {
            'track_id': 1,
            'first_seen': datetime(2024, 1, 1, 10, 0, 0),
            'last_seen': datetime(2024, 1, 1, 10, 5, 0),
            'positions': [(100, 100), (150, 120)],
            'timestamps': [datetime(2024, 1, 1, 10, 0, 0), datetime(2024, 1, 1, 10, 5, 0)],
            'zones_visited': ['zone_A', 'zone_B'],
            'zone_dwell_times': {'zone_A': 150.0, 'zone_B': 150.0},
            'total_distance': 50.0,
            'average_speed': 0.17,
            'status': 'completed'
        }
    ]
    
    flow_metrics = analyzer.analyze_trajectories(tracks)
    
    zone_centers = {
        'zone_A': (150, 150),
        'zone_B': (250, 200)
    }
    
    flow_viz = analyzer.generate_flow_visualization(
        flow_metrics,
        frame_shape=(480, 640),
        zone_centers=zone_centers
    )
    
    # Verify visualization shape
    assert flow_viz.shape == (480, 640, 3), f"Expected shape (480, 640, 3), got {flow_viz.shape}"
    
    print("  ✓ Flow visualization generated")
    print("  ✓ Correct shape")
    print("✓ Test 5 passed\n")


def test_empty_tracks():
    """Test handling of empty tracks"""
    print("Test 6: Empty Tracks Handling")
    
    analyzer = FlowPatternAnalyzer()
    
    flow_metrics = analyzer.analyze_trajectories([])
    
    # Should return valid but empty FlowMetrics
    assert isinstance(flow_metrics, FlowMetrics), "Should return FlowMetrics"
    assert len(flow_metrics.transition_matrix) == 0, "Should have no transitions"
    assert len(flow_metrics.average_speeds) == 0, "Should have no speeds"
    
    print("  ✓ Empty tracks handled gracefully")
    print("✓ Test 6 passed\n")


def test_top_transitions():
    """Test get_top_transitions method"""
    print("Test 7: Top Transitions")
    
    analyzer = FlowPatternAnalyzer()
    
    tracks = [
        {
            'track_id': i,
            'first_seen': datetime(2024, 1, 1, 10, 0, 0),
            'last_seen': datetime(2024, 1, 1, 10, 5, 0),
            'positions': [(100, 100), (150, 120)],
            'timestamps': [datetime(2024, 1, 1, 10, 0, 0), datetime(2024, 1, 1, 10, 5, 0)],
            'zones_visited': ['zone_A', 'zone_B'],
            'zone_dwell_times': {'zone_A': 150.0, 'zone_B': 150.0},
            'total_distance': 50.0,
            'average_speed': 0.17,
            'status': 'completed'
        }
        for i in range(5)  # 5 tracks with same transition
    ]
    
    flow_metrics = analyzer.analyze_trajectories(tracks)
    
    top_transitions = flow_metrics.get_top_transitions(n=1)
    
    assert len(top_transitions) == 1, "Should return 1 transition"
    assert top_transitions[0] == ('zone_A', 'zone_B', 5), "Should have 5 A->B transitions"
    
    print("  ✓ Top transitions calculated correctly")
    print("✓ Test 7 passed\n")


if __name__ == "__main__":
    print("=" * 60)
    print("Flow Pattern Analyzer Integration Tests (Task 5.1)")
    print("=" * 60)
    print()
    
    try:
        test_flow_analyzer_basic()
        test_zone_transitions()
        test_average_speed()
        test_bottleneck_detection()
        test_flow_visualization()
        test_empty_tracks()
        test_top_transitions()
        
        print("=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        sys.exit(0)
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
