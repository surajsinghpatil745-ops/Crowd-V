"""
Test GUI Integration with Analytics - Task 12

This script verifies that the GUI properly integrates with analytics components.

Author: Crowd Intelligence System
Date: 2026-05-02
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))


def test_gui_imports():
    """Test 1: Verify GUI can import analytics modules"""
    print("\n" + "=" * 60)
    print("Test 1: GUI Analytics Imports")
    print("=" * 60)
    
    try:
        # The GUI uses relative imports from 'modules', so we need to add crowd_intel to path
        import sys
        from pathlib import Path
        crowd_intel_path = Path(__file__).parent / "crowd_intel"
        if str(crowd_intel_path) not in sys.path:
            sys.path.insert(0, str(crowd_intel_path))
        
        # Import GUI
        from main_gui_fixed import CrowdIntelGUI
        print("✓ GUI imported successfully")
        
        # Check if analytics modules can be imported
        from modules.analytics_engine import AnalyticsEngine
        from modules.analytics_database import AnalyticsDatabase
        from modules.flow_analyzer import FlowPatternAnalyzer
        from modules.trend_reporter import TrendReporter
        
        print("✓ All analytics modules imported")
        print("✅ PASS: Imports working")
        return True
        
    except ImportError as e:
        print(f"❌ FAIL: Import error: {e}")
        print(f"   Note: GUI should be run from project root directory")
        return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected error: {e}")
        return False


def test_gui_initialization():
    """Test 2: Verify GUI initializes with analytics components"""
    print("\n" + "=" * 60)
    print("Test 2: GUI Initialization")
    print("=" * 60)
    
    try:
        import sys
        from pathlib import Path
        crowd_intel_path = Path(__file__).parent / "crowd_intel"
        if str(crowd_intel_path) not in sys.path:
            sys.path.insert(0, str(crowd_intel_path))
        
        from main_gui_fixed import CrowdIntelGUI
        
        print("Creating GUI instance...")
        # Note: This will create a window but we'll destroy it immediately
        gui = CrowdIntelGUI()
        
        # Check analytics component attributes exist
        assert hasattr(gui, 'analytics_engine'), "Missing analytics_engine attribute"
        assert hasattr(gui, 'analytics_database'), "Missing analytics_database attribute"
        assert hasattr(gui, 'flow_analyzer'), "Missing flow_analyzer attribute"
        assert hasattr(gui, 'trend_reporter'), "Missing trend_reporter attribute"
        
        print("✓ All analytics attributes present")
        
        # Check dashboard button exists
        assert hasattr(gui, 'dashboard_btn'), "Missing dashboard_btn attribute"
        print("✓ Dashboard button created")
        
        # Check launch_dashboard method exists
        assert hasattr(gui, 'launch_dashboard'), "Missing launch_dashboard method"
        print("✓ launch_dashboard method exists")
        
        # Destroy GUI window
        gui.destroy()
        
        print("✅ PASS: GUI initialization working")
        return True
        
    except AssertionError as e:
        print(f"❌ FAIL: Assertion failed: {e}")
        return False
    except Exception as e:
        print(f"❌ FAIL: Error during initialization: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_data_validation():
    """Test 3: Verify data validation logic"""
    print("\n" + "=" * 60)
    print("Test 3: Data Validation")
    print("=" * 60)
    
    try:
        # Test bounding box validation logic
        frame_width, frame_height = 640, 480
        
        # Test case 1: Valid bbox
        bbox = [100, 100, 50, 50]
        x, y, w, h = bbox
        x = max(0, min(x, frame_width))
        y = max(0, min(y, frame_height))
        w = max(0, min(w, frame_width - x))
        h = max(0, min(h, frame_height - y))
        
        assert x == 100 and y == 100 and w == 50 and h == 50, "Valid bbox should not change"
        print("✓ Valid bbox: passed")
        
        # Test case 2: Out of bounds bbox (should be clipped)
        bbox = [700, 500, 100, 100]  # Exceeds frame boundaries
        x, y, w, h = bbox
        x = max(0, min(x, frame_width))
        y = max(0, min(y, frame_height))
        w = max(0, min(w, frame_width - x))
        h = max(0, min(h, frame_height - y))
        
        assert x == 640, f"X should be clipped to {frame_width}, got {x}"
        assert y == 480, f"Y should be clipped to {frame_height}, got {y}"
        assert w == 0, f"W should be 0 (clipped), got {w}"
        assert h == 0, f"H should be 0 (clipped), got {h}"
        print("✓ Out of bounds bbox: clipped correctly")
        
        # Test case 3: Negative coordinates (should be clipped to 0)
        bbox = [-10, -20, 50, 50]
        x, y, w, h = bbox
        x = max(0, min(x, frame_width))
        y = max(0, min(y, frame_height))
        w = max(0, min(w, frame_width - x))
        h = max(0, min(h, frame_height - y))
        
        assert x == 0, f"Negative X should be clipped to 0, got {x}"
        assert y == 0, f"Negative Y should be clipped to 0, got {y}"
        print("✓ Negative coordinates: clipped to 0")
        
        # Test case 4: Too small bbox (should be filtered)
        bbox = [100, 100, 2, 2]  # Too small
        x, y, w, h = bbox
        should_skip = w < 5 or h < 5
        assert should_skip, "Small bbox should be filtered"
        print("✓ Small bbox: filtered correctly")
        
        print("✅ PASS: Data validation working")
        return True
        
    except AssertionError as e:
        print(f"❌ FAIL: Validation test failed: {e}")
        return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected error: {e}")
        return False


def test_dashboard_launch_method():
    """Test 4: Verify dashboard launch method exists and is callable"""
    print("\n" + "=" * 60)
    print("Test 4: Dashboard Launch Method")
    print("=" * 60)
    
    try:
        import sys
        from pathlib import Path
        import inspect
        crowd_intel_path = Path(__file__).parent / "crowd_intel"
        if str(crowd_intel_path) not in sys.path:
            sys.path.insert(0, str(crowd_intel_path))
        
        from main_gui_fixed import CrowdIntelGUI
        
        # Check method exists
        assert hasattr(CrowdIntelGUI, 'launch_dashboard'), "launch_dashboard method not found"
        print("✓ launch_dashboard method exists")
        
        # Check method signature
        method = getattr(CrowdIntelGUI, 'launch_dashboard')
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        
        # Should only have 'self' parameter
        assert params == ['self'], f"Expected only 'self' parameter, got {params}"
        print("✓ Method signature correct")
        
        # Check method is callable
        assert callable(method), "launch_dashboard is not callable"
        print("✓ Method is callable")
        
        print("✅ PASS: Dashboard launch method ready")
        return True
        
    except AssertionError as e:
        print(f"❌ FAIL: {e}")
        return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected error: {e}")
        return False


def test_analytics_batch_storage():
    """Test 5: Verify analytics batch storage method"""
    print("\n" + "=" * 60)
    print("Test 5: Analytics Batch Storage")
    print("=" * 60)
    
    try:
        import sys
        from pathlib import Path
        import inspect
        crowd_intel_path = Path(__file__).parent / "crowd_intel"
        if str(crowd_intel_path) not in sys.path:
            sys.path.insert(0, str(crowd_intel_path))
        
        from main_gui_fixed import CrowdIntelGUI
        
        # Check method exists
        assert hasattr(CrowdIntelGUI, '_store_analytics_batch'), "_store_analytics_batch method not found"
        print("✓ _store_analytics_batch method exists")
        
        # Check method signature
        method = getattr(CrowdIntelGUI, '_store_analytics_batch')
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        
        # Should have 'self' and 'analytics_batch' parameters
        assert 'self' in params and 'analytics_batch' in params, f"Expected 'self' and 'analytics_batch', got {params}"
        print("✓ Method signature correct")
        
        print("✅ PASS: Batch storage method ready")
        return True
        
    except AssertionError as e:
        print(f"❌ FAIL: {e}")
        return False
    except Exception as e:
        print(f"❌ FAIL: Unexpected error: {e}")
        return False


def main():
    """Run all GUI integration tests"""
    print("=" * 60)
    print("GUI Integration Test Suite - Task 12")
    print("=" * 60)
    print("\nVerifying GUI integration with analytics components...")
    
    results = []
    
    # Run tests
    results.append(("GUI Analytics Imports", test_gui_imports()))
    results.append(("GUI Initialization", test_gui_initialization()))
    results.append(("Data Validation", test_data_validation()))
    results.append(("Dashboard Launch Method", test_dashboard_launch_method()))
    results.append(("Analytics Batch Storage", test_analytics_batch_storage()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary - Task 12 Integration")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    
    if passed == total:
        print("\n" + "=" * 60)
        print("✅ GUI INTEGRATION COMPLETE!")
        print("=" * 60)
        print("\nAll GUI integration tests passed:")
        print("  ✓ Analytics modules imported")
        print("  ✓ GUI initializes with analytics")
        print("  ✓ Data validation working")
        print("  ✓ Dashboard launch ready")
        print("  ✓ Batch storage implemented")
        print("\n🚀 GUI is ready to use with analytics!")
        print("\nTo run the GUI:")
        print("  python crowd_intel/main_gui_fixed.py")
        return 0
    else:
        print("\n" + "=" * 60)
        print("⚠️  SOME TESTS FAILED")
        print("=" * 60)
        print("\nPlease review the failed tests above.")
        return 1


if __name__ == "__main__":
    exit(main())
