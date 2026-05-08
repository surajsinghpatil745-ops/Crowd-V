# Analytics System User Guide

## Table of Contents
1. [Overview](#overview)
2. [Getting Started](#getting-started)
3. [Dashboard Features](#dashboard-features)
4. [Analytics Capabilities](#analytics-capabilities)
5. [Export and Reporting](#export-and-reporting)
6. [Configuration](#configuration)
7. [Troubleshooting](#troubleshooting)
8. [Best Practices](#best-practices)

---

## Overview

The Crowd Intelligence Analytics System provides comprehensive real-time and historical analytics for crowd monitoring. It transforms raw detection data into actionable insights through:

- **Real-time Analytics**: Live crowd counts, zone occupancy, and alert levels
- **Historical Analysis**: Trend analysis, peak period identification, and comparative reports
- **Heatmap Visualization**: Spatial density visualization showing crowd concentration
- **Flow Pattern Analysis**: Movement patterns, zone transitions, and bottleneck detection
- **Zone Analytics**: Per-zone statistics including dwell times and alert level distribution
- **Export & Reporting**: Multi-format reports (PDF, CSV, Excel) with visualizations

### Key Features

✅ **Real-time Processing**: Analytics processed in <1ms per frame (161x faster than target)  
✅ **Interactive Dashboard**: Web-based Streamlit dashboard with 6 specialized views  
✅ **Comprehensive Tracking**: Person tracking with zone transitions and dwell times  
✅ **Smart Caching**: LRU cache with 100MB capacity for fast query responses  
✅ **Data Retention**: Automatic archiving and cleanup of data older than 90 days  
✅ **Performance Optimized**: Batch processing, indexed queries, and memory monitoring  

---

## Getting Started

### Prerequisites

Ensure you have the following installed:
- Python 3.8+
- All dependencies from `requirements.txt`
- SQLite 3.x (included with Python)

### Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify Installation**:
   ```bash
   python -c "import streamlit, plotly, pandas; print('✓ All dependencies installed')"
   ```

### Quick Start

#### Option 1: Launch from GUI

1. Start the main GUI application:
   ```bash
   python crowd_intel/main_gui_fixed.py
   ```

2. Click the **"🌐 Open Dashboard"** button in the sidebar

3. The dashboard will open in your default web browser at `http://localhost:8501`

#### Option 2: Launch Dashboard Directly

1. Run the launch script:
   ```bash
   python launch_dashboard.py
   ```

2. Or run Streamlit directly:
   ```bash
   streamlit run crowd_intel/dashboard_app.py
   ```

### First-Time Setup

1. **Configure Analytics** (optional):
   - Edit `config.json` to customize analytics settings
   - See [Configuration](#configuration) section for details

2. **Start Collecting Data**:
   - Run the main GUI application
   - Start video processing to begin collecting analytics data
   - Data is automatically stored in `crowd_intel/database/analytics.db`

3. **View Analytics**:
   - Open the dashboard
   - Navigate through different views to explore your data

---

## Dashboard Features

The analytics dashboard provides 6 specialized views accessible from the sidebar:

### 1. Real-time Analytics View

**Purpose**: Monitor live crowd activity and current conditions

**Features**:
- Current total count and zone-specific counts
- Live alert level indicators (GREEN/YELLOW/RED/BLACK)
- Real-time trend charts (last 5 minutes)
- Active track count
- Auto-refresh every 5 seconds

**Use Cases**:
- Monitor current crowd conditions
- Respond to real-time alerts
- Track immediate trends

**Screenshot Placeholder**: [Real-time view showing live metrics and charts]

---

### 2. Historical Analysis View

**Purpose**: Analyze trends and patterns over time

**Features**:
- Interactive date range selection
- Time-series charts for:
  - Total count trends
  - Zone occupancy over time
  - Alert level distribution
- Peak period identification
- Statistical summaries (mean, median, std dev)
- Anomaly detection (>2σ from mean)

**Use Cases**:
- Identify busy periods
- Compare different time periods
- Detect unusual patterns
- Plan resource allocation

**How to Use**:
1. Select date range using the date picker
2. Choose metrics to display
3. View trend charts and statistics
4. Export data for further analysis

---

### 3. Heatmap Visualization View

**Purpose**: Visualize spatial crowd distribution

**Features**:
- Aggregated density heatmaps
- Multiple color schemes (hot, jet, viridis, plasma, inferno)
- Time range selection
- Temporal heatmap animations
- Export heatmap images

**Use Cases**:
- Identify high-traffic areas
- Optimize space utilization
- Plan facility layout
- Detect congestion zones

**How to Use**:
1. Select time range for heatmap generation
2. Choose color scheme
3. View aggregated heatmap
4. Export as PNG for reports

**Color Scheme Guide**:
- **Hot**: Red-yellow gradient (classic heat visualization)
- **Jet**: Blue-green-yellow-red spectrum
- **Viridis**: Perceptually uniform, colorblind-friendly
- **Plasma**: Purple-orange gradient
- **Inferno**: Dark purple to bright yellow

---

### 4. Flow Pattern Analysis View

**Purpose**: Understand movement patterns and transitions

**Features**:
- Zone transition matrix
- Top zone transitions with probabilities
- Movement vector visualization
- Bottleneck detection and ranking
- Average speed per zone
- Flow metrics export

**Use Cases**:
- Optimize traffic flow
- Identify bottlenecks
- Plan entry/exit strategies
- Improve wayfinding

**How to Use**:
1. Select time range for analysis
2. View transition matrix heatmap
3. Review top transitions
4. Check bottleneck alerts
5. Export flow metrics

**Understanding Bottlenecks**:
- **Severity Score**: 0-1 scale (higher = more severe)
- **Calculation**: Based on high density + low speed
- **Threshold**: Configurable in `config.json` (default: 0.7)

---

### 5. Zone Analytics View

**Purpose**: Detailed per-zone statistics and comparisons

**Features**:
- Comprehensive zone statistics table
- Alert level distribution charts
- Dwell time distributions
- Zone comparison functionality
- Peak count and peak time identification
- Entry/exit counts and net flow

**Metrics Explained**:
- **Total Persons**: Unique individuals who visited the zone
- **Average Count**: Mean occupancy during time period
- **Peak Count**: Maximum occupancy reached
- **Peak Time**: When peak occupancy occurred
- **Average Dwell Time**: Mean time spent in zone (seconds)
- **Max/Min Dwell Time**: Longest/shortest visits
- **Time in Alert Levels**: Duration in each alert state
- **Entries/Exits**: Number of people entering/leaving
- **Net Flow**: Entries - Exits (positive = more entries)

**Use Cases**:
- Compare zone performance
- Identify problematic zones
- Optimize zone capacity limits
- Plan zone-specific interventions

---

### 6. Export and Reports View

**Purpose**: Generate and download analytics reports

**Features**:
- Multiple export formats (PDF, CSV, Excel)
- Report type selection:
  - Daily reports
  - Weekly reports
  - Monthly reports
  - Custom date range reports
- Include visualizations option
- Metadata inclusion
- Download buttons for generated reports

**Report Contents**:
- **PDF Reports**: 
  - Executive summary
  - Charts and visualizations
  - Statistical tables
  - Metadata (generation time, date range)
  
- **CSV Reports**:
  - Raw data export
  - Time-series data
  - Zone statistics
  - Track data
  
- **Excel Reports**:
  - Multiple sheets (summary, frames, tracks, zones)
  - Formatted tables
  - Charts and graphs
  - Metadata sheet

**How to Use**:
1. Select report type (daily/weekly/monthly/custom)
2. Choose date range (for custom reports)
3. Select export format
4. Click "Generate Report"
5. Download generated file

---

## Analytics Capabilities

### Real-time Analytics Processing

The analytics engine processes each frame in real-time:

1. **Detection Processing**: Extracts person detections from video frames
2. **Zone Assignment**: Assigns each detection to appropriate zones
3. **Spatial Density**: Calculates crowd density on configurable grid
4. **Person Tracking**: Associates detections across frames
5. **Dwell Time Calculation**: Tracks time spent in each zone
6. **Database Storage**: Stores analytics data for historical analysis

**Performance**:
- Frame processing: <1ms average (0.62-0.80ms measured)
- Memory usage: ~40-100MB (well under 2GB limit)
- Database writes: Batched every 10 frames or 1 second

### Person Tracking

The system tracks individuals across frames:

- **Track Association**: Matches detections using position and appearance
- **Track Timeout**: Tracks terminated after 30 frames without match
- **Zone Transitions**: Records when person moves between zones
- **Dwell Time**: Accumulates time spent in each zone
- **Movement Metrics**: Calculates distance traveled and average speed

### Heatmap Generation

Spatial density visualization:

- **Grid Resolution**: Configurable (default: 24x32)
- **Smoothing**: Gaussian smoothing with σ=1.5
- **Normalization**: Density values normalized to [0, 1]
- **Aggregation**: Temporal aggregation for time-range heatmaps
- **Overlay**: Transparent overlay on video frames

### Flow Pattern Analysis

Movement pattern analysis:

- **Transition Matrix**: Zone-to-zone transition probabilities
- **Flow Metrics**: Entry/exit counts, net flow, average speed
- **Bottleneck Detection**: Identifies high-density, low-speed zones
- **Severity Scoring**: 0-1 scale based on density and speed

### Peak Time Identification

Automatic peak period detection:

- **Threshold**: 75th percentile of count distribution
- **Granularity**: Minute, hour, or day level
- **Confidence Score**: Based on peak duration and consistency
- **Recurring Patterns**: Identifies daily/weekly patterns

---

## Export and Reporting

### Export Formats

#### PDF Reports
- **Use Case**: Executive summaries, presentations
- **Contents**: Charts, tables, visualizations, metadata
- **Library**: ReportLab
- **File Size**: Typically 1-5MB

#### CSV Reports
- **Use Case**: Data analysis, spreadsheet import
- **Contents**: Raw time-series data, zone statistics
- **Format**: Standard CSV with headers
- **File Size**: Typically 100KB-10MB

#### Excel Reports
- **Use Case**: Detailed analysis, multi-sheet reports
- **Contents**: Multiple sheets (summary, frames, tracks, zones)
- **Library**: openpyxl, xlsxwriter
- **File Size**: Typically 500KB-20MB

### Report Types

#### Daily Reports
- Aggregates data for a single day
- Hourly breakdowns
- Peak hour identification
- Day-over-day comparison

#### Weekly Reports
- Aggregates data for 7 days
- Daily breakdowns
- Weekly trends
- Week-over-week comparison

#### Monthly Reports
- Aggregates data for 30 days
- Weekly breakdowns
- Monthly trends
- Month-over-month comparison

#### Custom Reports
- User-defined date range
- Flexible aggregation
- Comparative analysis
- Anomaly detection

### Generating Reports

**From Dashboard**:
1. Navigate to "Export and Reports" view
2. Select report type and format
3. Click "Generate Report"
4. Download generated file

**Programmatically**:
```python
from crowd_intel.modules.report_generator import ReportGenerator

generator = ReportGenerator()

# Generate PDF report
generator.export_to_pdf(
    data={'frames': frames, 'zones': zones},
    filepath='reports/daily_report.pdf',
    title='Daily Analytics Report'
)

# Generate Excel report
generator.export_to_excel(
    data={'frames': frames, 'tracks': tracks, 'zones': zones},
    filepath='reports/weekly_report.xlsx'
)
```

---

## Configuration

### Analytics Configuration

Edit `config.json` to customize analytics behavior:

```json
{
  "analytics": {
    "database": {
      "path": "crowd_intel/database/analytics.db",
      "retention_days": 90,
      "auto_cleanup": true,
      "archive_enabled": true
    },
    "processing": {
      "grid_resolution": [24, 32],
      "batch_size": 10,
      "batch_timeout_seconds": 1.0,
      "track_timeout_frames": 30
    },
    "performance": {
      "cache_size_mb": 100,
      "cache_ttl_seconds": 300,
      "max_memory_mb": 2048
    },
    "visualization": {
      "default_colormap": "hot",
      "heatmap_alpha": 0.6,
      "default_time_range_hours": 24
    },
    "export": {
      "default_format": "pdf",
      "output_directory": "reports/",
      "include_visualizations": true
    },
    "dashboard": {
      "port": 8501,
      "host": "localhost",
      "enable_auto_launch": false
    }
  }
}
```

### Configuration Options

#### Database Settings
- `path`: Database file location
- `retention_days`: Days to keep data before archiving (default: 90)
- `auto_cleanup`: Automatically delete old data (default: true)
- `archive_enabled`: Create compressed archives before deletion (default: true)
- `backup_path`: Location for database backups
- `archive_path`: Location for compressed archives

#### Processing Settings
- `grid_resolution`: Spatial density grid size [rows, cols] (default: [24, 32])
- `batch_size`: Number of frames to batch before database write (default: 10)
- `batch_timeout_seconds`: Maximum time before flushing batch (default: 1.0)
- `track_timeout_frames`: Frames before terminating inactive track (default: 30)
- `max_track_distance`: Maximum pixel distance for track association (default: 100)

#### Performance Settings
- `cache_size_mb`: LRU cache size in megabytes (default: 100)
- `cache_ttl_seconds`: Cache entry time-to-live (default: 300)
- `max_memory_mb`: Maximum memory usage limit (default: 2048)
- `enable_memory_monitoring`: Monitor memory usage (default: true)
- `query_timeout_seconds`: Database query timeout (default: 30)

#### Visualization Settings
- `default_colormap`: Default heatmap color scheme (default: "hot")
- `available_colormaps`: List of available color schemes
- `heatmap_alpha`: Heatmap overlay transparency 0-1 (default: 0.6)
- `heatmap_smoothing_sigma`: Gaussian smoothing parameter (default: 1.5)
- `default_time_range_hours`: Default time range for queries (default: 24)

#### Export Settings
- `default_format`: Default export format (default: "pdf")
- `available_formats`: List of supported formats ["pdf", "csv", "excel"]
- `output_directory`: Directory for generated reports (default: "reports/")
- `include_visualizations`: Include charts in reports (default: true)
- `max_export_size_mb`: Maximum report file size (default: 500)

#### Dashboard Settings
- `port`: Streamlit dashboard port (default: 8501)
- `host`: Dashboard host address (default: "localhost")
- `enable_auto_launch`: Auto-launch dashboard on startup (default: false)
- `theme`: Dashboard theme "light" or "dark" (default: "light")

---

## Troubleshooting

### Common Issues

#### Dashboard Won't Start

**Symptom**: Error when launching dashboard

**Solutions**:
1. Check if port 8501 is already in use:
   ```bash
   netstat -ano | findstr :8501
   ```
2. Change port in `config.json`:
   ```json
   "dashboard": {"port": 8502}
   ```
3. Verify Streamlit is installed:
   ```bash
   pip install streamlit
   ```

#### No Data in Dashboard

**Symptom**: Dashboard shows "No data available"

**Solutions**:
1. Verify database exists:
   ```bash
   ls crowd_intel/database/analytics.db
   ```
2. Check database has data:
   ```bash
   python check_database.py
   ```
3. Ensure main GUI is running and processing video
4. Wait a few seconds for data to accumulate

#### Slow Query Performance

**Symptom**: Dashboard takes long time to load data

**Solutions**:
1. Reduce time range in query
2. Enable query caching in `config.json`
3. Run database maintenance:
   ```python
   from crowd_intel.modules.data_retention import DataRetentionManager
   manager = DataRetentionManager("crowd_intel/database/analytics.db")
   manager.run_maintenance()
   ```
4. Check database size and archive old data

#### High Memory Usage

**Symptom**: System memory usage is high

**Solutions**:
1. Reduce cache size in `config.json`:
   ```json
   "performance": {"cache_size_mb": 50}
   ```
2. Enable auto-cleanup:
   ```json
   "database": {"auto_cleanup": true, "retention_days": 30}
   ```
3. Clear cache manually:
   ```python
   from crowd_intel.modules.performance_optimizer import PerformanceOptimizer
   optimizer = PerformanceOptimizer()
   optimizer.reduce_memory_usage()
   ```

#### Export Fails

**Symptom**: Report generation fails or produces empty files

**Solutions**:
1. Check output directory exists and is writable
2. Verify sufficient disk space
3. Check date range has data
4. Try different export format
5. Check logs for specific error messages

### Error Messages

#### "Database connection failed"
- **Cause**: Database file locked or corrupted
- **Solution**: Close other applications using the database, or restore from backup

#### "Memory limit exceeded"
- **Cause**: Analytics processing using too much memory
- **Solution**: Reduce cache size, enable auto-cleanup, or increase memory limit

#### "Query timeout"
- **Cause**: Database query taking too long
- **Solution**: Reduce time range, add indexes, or increase timeout in config

#### "Invalid date range"
- **Cause**: End date before start date
- **Solution**: Check date picker selections in dashboard

### Getting Help

If you encounter issues not covered here:

1. **Check Logs**: Review console output for error messages
2. **Database Statistics**: Run `python check_database.py` to verify data
3. **Test Components**: Run individual module tests to isolate issues
4. **Configuration**: Verify `config.json` syntax and values
5. **Dependencies**: Ensure all required packages are installed

---

## Best Practices

### Data Management

1. **Regular Maintenance**:
   - Run database maintenance weekly
   - Archive old data to keep database size manageable
   - Create backups before major operations

2. **Retention Policy**:
   - Set appropriate retention period (30-90 days typical)
   - Enable archiving to preserve historical data
   - Monitor disk space usage

3. **Performance Optimization**:
   - Enable query caching for frequently accessed data
   - Use batch processing for database writes
   - Monitor memory usage and adjust cache size

### Dashboard Usage

1. **Time Range Selection**:
   - Use shorter time ranges for faster queries
   - Start with recent data (last 24 hours)
   - Expand range as needed for historical analysis

2. **Visualization**:
   - Choose appropriate color schemes for your use case
   - Use heatmaps to identify spatial patterns
   - Combine multiple views for comprehensive analysis

3. **Export and Reporting**:
   - Generate reports during off-peak hours
   - Use CSV for large datasets
   - Use PDF for presentations and summaries

### System Integration

1. **GUI Integration**:
   - Launch dashboard from GUI for seamless workflow
   - Monitor real-time view while processing video
   - Use dashboard for historical analysis

2. **Automated Workflows**:
   - Schedule regular report generation
   - Set up automated archiving
   - Configure alerts for critical conditions

3. **Custom Extensions**:
   - Use API for custom integrations
   - Extend analytics with custom metrics
   - Integrate with external systems

### Performance Tips

1. **Optimize Queries**:
   - Use indexed columns in WHERE clauses
   - Limit result sets with appropriate time ranges
   - Enable query caching for repeated queries

2. **Memory Management**:
   - Monitor memory usage regularly
   - Adjust cache size based on available RAM
   - Clear cache when memory is constrained

3. **Database Maintenance**:
   - Run VACUUM periodically to reclaim space
   - Archive old data to reduce database size
   - Create indexes on frequently queried columns

---

## Appendix

### Keyboard Shortcuts

**Dashboard Navigation**:
- `Ctrl + R`: Refresh current view
- `Ctrl + E`: Open export view
- `Ctrl + H`: Open heatmap view

### File Locations

- **Database**: `crowd_intel/database/analytics.db`
- **Archives**: `crowd_intel/database/archives/`
- **Backups**: `crowd_intel/database/backups/`
- **Reports**: `reports/`
- **Configuration**: `config.json`

### Database Schema

**Tables**:
- `analytics_frames`: Per-frame analytics data
- `person_tracks`: Individual person tracking data
- `zone_statistics`: Aggregated zone statistics
- `spatial_density`: Spatial density data for heatmaps

**Indexes**:
- `idx_frames_timestamp`: Fast time-range queries on frames
- `idx_tracks_first_seen`: Fast track queries by start time
- `idx_zone_stats_zone_time`: Fast zone statistics queries

### API Quick Reference

See `ANALYTICS_API.md` for complete API documentation.

**Common Operations**:
```python
# Query frames
frames = db.query_frames_by_time_range(start_time, end_time)

# Query tracks
tracks = db.query_tracks_by_time_range(start_time, end_time)

# Generate heatmap
heatmap = visualizer.generate_heatmap(density_data, frame_shape)

# Analyze flow
flow_metrics = analyzer.analyze_trajectories(tracks)

# Generate report
generator.export_to_pdf(data, filepath, title)
```

---

## Version History

- **v1.0.0** (2026-05-02): Initial release
  - Real-time analytics processing
  - Interactive Streamlit dashboard
  - Multi-format export and reporting
  - Performance optimization and caching
  - Data retention and archiving

---

## Support

For additional support:
- Review `ANALYTICS_API.md` for developer documentation
- Check `DASHBOARD_README.md` for dashboard-specific help
- Review module docstrings for API details
- Run module tests to verify functionality

---

*Last Updated: May 2, 2026*
