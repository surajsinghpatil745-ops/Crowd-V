"""
Test script for Streamlit Dashboard

This script verifies that the dashboard can be imported and initialized correctly.
To run the actual dashboard, use: streamlit run crowd_intel/dashboard_app.py

Author: Crowd Intelligence System
Date: 2026-05-02
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))


def test_dashboard_imports():
    """Test that all dashboard imports work correctly"""
    print("Testing dashboard imports...")
    
    try:
        from crowd_intel.dashboard_app import AnalyticsDashboard
        print("✅ AnalyticsDashboard imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def test_dashboard_initialization():
    """Test that dashboard can be initialized"""
    print("\nTesting dashboard initialization...")
    
    try:
        from crowd_intel.dashboard_app import AnalyticsDashboard
        
        # Initialize with test database
        dashboard = AnalyticsDashboard(db_path="crowd_intel/database/analytics.db")
        print("✅ Dashboard initialized successfully")
        
        # Check components
        assert dashboard.db is not None, "Database not initialized"
        assert dashboard.visualizer is not None, "Visualizer not initialized"
        assert dashboard.flow_analyzer is not None, "Flow analyzer not initialized"
        assert dashboard.trend_reporter is not None, "Trend reporter not initialized"
        assert dashboard.report_generator is not None, "Report generator not initialized"
        
        print("✅ All dashboard components initialized")
        return True
        
    except AssertionError as e:
        print(f"❌ Assertion failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_streamlit_availability():
    """Test that Streamlit is installed and available"""
    print("\nTesting Streamlit availability...")
    
    try:
        import streamlit as st
        print(f"✅ Streamlit version {st.__version__} is installed")
        return True
    except ImportError:
        print("❌ Streamlit is not installed")
        print("   Install with: pip install streamlit>=1.10.0")
        return False


def test_plotly_availability():
    """Test that Plotly is installed and available"""
    print("\nTesting Plotly availability...")
    
    try:
        import plotly
        print(f"✅ Plotly version {plotly.__version__} is installed")
        return True
    except ImportError:
        print("❌ Plotly is not installed")
        print("   Install with: pip install plotly>=5.0.0")
        return False


def main():
    """Run all dashboard tests"""
    print("=" * 60)
    print("Dashboard Test Suite")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Streamlit Availability", test_streamlit_availability()))
    results.append(("Plotly Availability", test_plotly_availability()))
    results.append(("Dashboard Imports", test_dashboard_imports()))
    results.append(("Dashboard Initialization", test_dashboard_initialization()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✅ All tests passed! Dashboard is ready to use.")
        print("\nTo launch the dashboard, run:")
        print("  streamlit run crowd_intel/dashboard_app.py")
    else:
        print("\n❌ Some tests failed. Please fix the issues above.")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
