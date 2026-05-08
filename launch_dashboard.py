"""
Launch Script for Advanced Analytics Dashboard

This script provides a convenient way to launch the Streamlit dashboard
with proper configuration and error handling.

Usage:
    python launch_dashboard.py

Author: Crowd Intelligence System
Date: 2026-05-02
"""

import sys
import os
import subprocess
from pathlib import Path


def check_dependencies():
    """Check if required dependencies are installed"""
    print("Checking dependencies...")
    
    required_packages = {
        'streamlit': 'streamlit',
        'plotly': 'plotly',
        'pandas': 'pandas',
        'numpy': 'numpy'
    }
    
    missing = []
    
    for package_name, import_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"  ✅ {package_name} installed")
        except ImportError:
            print(f"  ❌ {package_name} NOT installed")
            missing.append(package_name)
    
    if missing:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        print("\nInstall with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    print("\n✅ All dependencies installed")
    return True


def check_database():
    """Check if analytics database exists"""
    print("\nChecking database...")
    
    db_path = Path("crowd_intel/database/analytics.db")
    
    if db_path.exists():
        size_mb = db_path.stat().st_size / (1024 * 1024)
        print(f"  ✅ Database found: {db_path}")
        print(f"  📊 Size: {size_mb:.2f} MB")
        return True
    else:
        print(f"  ⚠️  Database not found: {db_path}")
        print("  💡 The dashboard will work but may show 'No data available'")
        print("  💡 Run the main application to start collecting data")
        return True  # Not a critical error


def check_dashboard_file():
    """Check if dashboard file exists"""
    print("\nChecking dashboard file...")
    
    dashboard_path = Path("crowd_intel/dashboard_app.py")
    
    if dashboard_path.exists():
        print(f"  ✅ Dashboard file found: {dashboard_path}")
        return True
    else:
        print(f"  ❌ Dashboard file not found: {dashboard_path}")
        return False


def launch_dashboard():
    """Launch the Streamlit dashboard"""
    print("\n" + "=" * 60)
    print("Launching Advanced Analytics Dashboard")
    print("=" * 60)
    
    dashboard_path = "crowd_intel/dashboard_app.py"
    
    print(f"\n🚀 Starting Streamlit server...")
    print(f"📂 Dashboard: {dashboard_path}")
    print(f"🌐 URL: http://localhost:8501")
    print(f"\n💡 Press Ctrl+C to stop the server\n")
    
    try:
        # Launch Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            dashboard_path,
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Dashboard stopped by user")
    except Exception as e:
        print(f"\n❌ Error launching dashboard: {e}")
        return False
    
    return True


def main():
    """Main entry point"""
    print("=" * 60)
    print("Advanced Analytics Dashboard - Launch Script")
    print("=" * 60)
    print()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Cannot launch dashboard - missing dependencies")
        return 1
    
    # Check dashboard file
    if not check_dashboard_file():
        print("\n❌ Cannot launch dashboard - file not found")
        return 1
    
    # Check database (warning only)
    check_database()
    
    # Launch dashboard
    print("\n" + "=" * 60)
    input("Press Enter to launch dashboard (or Ctrl+C to cancel)...")
    
    success = launch_dashboard()
    
    if success:
        print("\n✅ Dashboard session completed")
        return 0
    else:
        print("\n❌ Dashboard launch failed")
        return 1


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n👋 Launch cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
