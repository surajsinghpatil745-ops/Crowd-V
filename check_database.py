"""
Check Analytics Database Status

Quick script to check if the analytics database has data.
"""

from crowd_intel.modules.analytics_database import AnalyticsDatabase

def main():
    print("Checking analytics database...")
    print("=" * 60)
    
    db = AnalyticsDatabase('crowd_intel/database/analytics.db')
    stats = db.get_database_statistics()
    
    print(f"Total Frames: {stats.get('total_frames', 0)}")
    print(f"Total Tracks: {stats.get('total_tracks', 0)}")
    
    date_range = stats.get('date_range')
    if date_range:
        start, end = date_range
        print(f"Date Range: {start} to {end}")
    else:
        print("Date Range: No data")
    
    zones = stats.get('zones', [])
    print(f"Zones: {len(zones)} zones")
    if zones:
        print(f"  Zone IDs: {', '.join(zones)}")
    
    print("=" * 60)
    
    if stats.get('total_frames', 0) > 0:
        print("✅ Database has data - Dashboard will work")
    else:
        print("⚠️  Database is empty - Dashboard will show 'No data available'")
        print("💡 Run the main application to start collecting data")

if __name__ == "__main__":
    main()
