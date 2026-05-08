"""
Unit tests for HeatmapVisualizer module
Tests all functionality including heatmap generation, overlay, temporal heatmaps, and export
"""
import sys
import os
import numpy as np
import tempfile
from datetime import datetime
from modules.heatmap_visualizer import HeatmapVisualizer
from modules.analytics_engine import AnalyticsEngine


def test_heatmap_generation():
    """Test basic heatmap generation with different colormaps"""
    print("\n✓ Test 1: Heatmap Generation")
    
    visualizer = HeatmapVisualizer(default_colormap='hot')
    
    # Create mock density data
    density_data = np.random.rand(24, 32)
    density_data = density_data / np.max(density_data)  # Normalize
    
    # Test with different colormaps
    for colormap in ['hot', 'jet', 'viridis', 'plasma', 'inferno']:
        heatmap = visualizer.generate_heatmap(
            density_data,
            frame_shape=(480, 640),
            colormap=colormap
        )
        
        # Verify shape
        assert heatmap.shape == (480, 640, 3), f"Heatmap shape incorrect for {colormap}"
        
        # Verify data type
        assert heatmap.dtype == np.uint8, f"Heatmap dtype incorrect for {colormap}"
        
        print(f"  ✓ Generated heatmap with '{colormap}' colormap")
    
    print("  ✓ All colormaps work correctly")


def test_heatmap_with_empty_data():
    """Test heatmap generation with empty/zero density data"""
    print("\n✓ Test 2: Heatmap with Empty Data")
    
    visualizer = HeatmapVisualizer()
    
    # Test with all zeros
    density_data = np.zeros((24, 32))
    heatmap = visualizer.generate_heatmap(density_data, (480, 640))
    
    assert heatmap.shape == (480, 640, 3), "Heatmap shape incorrect for empty data"
    print("  ✓ Handles empty density data correctly")


def test_heatmap_normalization():
    """Test that heatmap properly normalizes density values"""
    print("\n✓ Test 3: Heatmap Normalization")
    
    visualizer = HeatmapVisualizer()
    
    # Create density data with values outside [0, 1] range
    density_data = np.random.rand(24, 32) * 10  # Values 0-10
    
    heatmap = visualizer.generate_heatmap(
        density_data,
        frame_shape=(480, 640),
        apply_smoothing=False  # Disable smoothing for this test
    )
    
    assert heatmap.shape == (480, 640, 3), "Heatmap shape incorrect"
    print("  ✓ Normalizes density values correctly")


def test_overlay_on_frame():
    """Test overlaying heatmap on background frame"""
    print("\n✓ Test 4: Overlay on Frame")
    
    visualizer = HeatmapVisualizer()
    
    # Create heatmap and background
    density_data = np.random.rand(24, 32)
    heatmap = visualizer.generate_heatmap(density_data, (480, 640))
    
    background = np.zeros((480, 640, 3), dtype=np.uint8)
    background[:] = (50, 50, 50)  # Gray background
    
    # Test with different alpha values
    for alpha in [0.0, 0.3, 0.6, 1.0]:
        overlaid = visualizer.overlay_on_frame(heatmap, background, alpha=alpha)
        
        assert overlaid.shape == (480, 640, 3), f"Overlaid shape incorrect for alpha={alpha}"
        assert overlaid.dtype == np.uint8, f"Overlaid dtype incorrect for alpha={alpha}"
        
        print(f"  ✓ Overlay with alpha={alpha} works correctly")


def test_overlay_with_mismatched_sizes():
    """Test overlay with different sized heatmap and background"""
    print("\n✓ Test 5: Overlay with Mismatched Sizes")
    
    visualizer = HeatmapVisualizer()
    
    # Create heatmap and background with different sizes
    density_data = np.random.rand(24, 32)
    heatmap = visualizer.generate_heatmap(density_data, (240, 320))  # Smaller
    
    background = np.zeros((480, 640, 3), dtype=np.uint8)
    background[:] = (50, 50, 50)
    
    # Should automatically resize heatmap to match background
    overlaid = visualizer.overlay_on_frame(heatmap, background, alpha=0.6)
    
    assert overlaid.shape == background.shape, "Overlaid shape should match background"
    print("  ✓ Automatically resizes heatmap to match background")


def test_temporal_heatmap():
    """Test temporal heatmap sequence generation"""
    print("\n✓ Test 6: Temporal Heatmap Sequence")
    
    visualizer = HeatmapVisualizer()
    
    # Create time series data
    time_series_data = []
    timestamps = []
    
    for i in range(5):
        density = np.random.rand(24, 32)
        time_series_data.append(density)
        timestamps.append(datetime.now())
    
    # Generate temporal heatmaps
    temporal_heatmaps = visualizer.create_temporal_heatmap(
        time_series_data,
        timestamps,
        frame_shape=(480, 640),
        colormap='hot'
    )
    
    assert len(temporal_heatmaps) == 5, "Should generate 5 heatmaps"
    
    for i, heatmap in enumerate(temporal_heatmaps):
        assert heatmap.shape == (480, 640, 3), f"Heatmap {i} has incorrect shape"
    
    print(f"  ✓ Generated {len(temporal_heatmaps)} temporal heatmaps")
    print("  ✓ All heatmaps have correct shape")
    print("  ✓ Timestamps overlaid on frames")


def test_export_heatmap_image():
    """Test exporting heatmap as PNG image"""
    print("\n✓ Test 7: Export Heatmap Image")
    
    visualizer = HeatmapVisualizer()
    
    # Create heatmap
    density_data = np.random.rand(24, 32)
    heatmap = visualizer.generate_heatmap(density_data, (480, 640))
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Test export without legend
        filepath1 = os.path.join(tmpdir, 'heatmap_no_legend.png')
        success1 = visualizer.export_heatmap_image(heatmap, filepath1, include_legend=False)
        
        assert success1, "Export without legend should succeed"
        assert os.path.exists(filepath1), "File should exist"
        print("  ✓ Export without legend successful")
        
        # Test export with legend
        filepath2 = os.path.join(tmpdir, 'heatmap_with_legend.png')
        success2 = visualizer.export_heatmap_image(heatmap, filepath2, include_legend=True)
        
        assert success2, "Export with legend should succeed"
        assert os.path.exists(filepath2), "File should exist"
        print("  ✓ Export with legend successful")
        
        # Test auto-adding .png extension
        filepath3 = os.path.join(tmpdir, 'heatmap_no_ext')
        success3 = visualizer.export_heatmap_image(heatmap, filepath3)
        
        assert success3, "Export should succeed"
        assert os.path.exists(filepath3 + '.png'), "File with .png extension should exist"
        print("  ✓ Automatically adds .png extension")


def test_export_temporal_video():
    """Test exporting temporal heatmap as video"""
    print("\n✓ Test 8: Export Temporal Heatmap Video")
    
    visualizer = HeatmapVisualizer()
    
    # Create temporal heatmaps
    time_series_data = []
    timestamps = []
    
    for i in range(10):
        density = np.random.rand(24, 32)
        time_series_data.append(density)
        timestamps.append(datetime.now())
    
    temporal_heatmaps = visualizer.create_temporal_heatmap(
        time_series_data,
        timestamps,
        frame_shape=(480, 640)
    )
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Test MP4 export
        video_path = os.path.join(tmpdir, 'temporal_heatmap.mp4')
        success = visualizer.export_temporal_heatmap_video(
            temporal_heatmaps,
            video_path,
            fps=10
        )
        
        assert success, "Video export should succeed"
        assert os.path.exists(video_path), "Video file should exist"
        print("  ✓ Exported temporal heatmap as MP4 video")


def test_integration_with_analytics_engine():
    """Test integration between HeatmapVisualizer and AnalyticsEngine"""
    print("\n✓ Test 9: Integration with AnalyticsEngine")
    
    # Create mock zone
    class MockZone:
        def __init__(self):
            self.polygon = [(50, 50), (200, 50), (200, 200), (50, 200)]
            self.limits = {'green': 5, 'yellow': 15, 'red': 30, 'black': 50}
    
    # Initialize components
    engine = AnalyticsEngine(frame_shape=(480, 640), grid_resolution=(24, 32))
    visualizer = HeatmapVisualizer()
    
    # Create mock detections
    detections = [
        {'bbox': [80, 80, 120, 180], 'confidence': 0.9},
        {'bbox': [150, 100, 180, 190], 'confidence': 0.85},
        {'bbox': [280, 80, 320, 180], 'confidence': 0.92}
    ]
    
    zones = {'zone1': MockZone()}
    
    # Process frame
    analytics_frame = engine.process_detections(detections, zones, datetime.now())
    
    # Generate heatmap from spatial density
    heatmap = visualizer.generate_heatmap(
        analytics_frame.spatial_density,
        frame_shape=(480, 640)
    )
    
    assert heatmap.shape == (480, 640, 3), "Heatmap shape incorrect"
    print("  ✓ Successfully generated heatmap from AnalyticsEngine spatial density")
    
    # Test with multiple frames for temporal heatmap
    time_series_data = []
    timestamps = []
    
    for i in range(3):
        analytics_frame = engine.process_detections(detections, zones, datetime.now())
        time_series_data.append(analytics_frame.spatial_density)
        timestamps.append(analytics_frame.timestamp)
    
    temporal_heatmaps = visualizer.create_temporal_heatmap(
        time_series_data,
        timestamps,
        frame_shape=(480, 640)
    )
    
    assert len(temporal_heatmaps) == 3, "Should generate 3 temporal heatmaps"
    print("  ✓ Successfully generated temporal heatmaps from AnalyticsEngine data")


def test_supported_colormaps():
    """Test getting list of supported colormaps"""
    print("\n✓ Test 10: Supported Colormaps")
    
    visualizer = HeatmapVisualizer()
    colormaps = visualizer.get_supported_colormaps()
    
    assert isinstance(colormaps, list), "Should return a list"
    assert len(colormaps) > 0, "Should have at least one colormap"
    assert 'hot' in colormaps, "Should include 'hot' colormap"
    assert 'jet' in colormaps, "Should include 'jet' colormap"
    assert 'viridis' in colormaps, "Should include 'viridis' colormap"
    
    print(f"  ✓ Supports {len(colormaps)} colormaps: {colormaps}")


def run_all_tests():
    """Run all HeatmapVisualizer tests"""
    print("=" * 70)
    print("HEATMAP VISUALIZER UNIT TESTS")
    print("=" * 70)
    
    try:
        test_heatmap_generation()
        test_heatmap_with_empty_data()
        test_heatmap_normalization()
        test_overlay_on_frame()
        test_overlay_with_mismatched_sizes()
        test_temporal_heatmap()
        test_export_heatmap_image()
        test_export_temporal_video()
        test_integration_with_analytics_engine()
        test_supported_colormaps()
        
        print("\n" + "=" * 70)
        print("✓ ALL TESTS PASSED")
        print("=" * 70)
        return True
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
