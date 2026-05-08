# Advanced Analytics Dashboard

## Overview

The Advanced Analytics Dashboard is an interactive web-based interface for viewing and analyzing crowd intelligence data. Built with Streamlit, it provides real-time monitoring, historical analysis, heatmap visualization, flow pattern analysis, zone statistics, and comprehensive data export capabilities.

## Features

### 1. Real-time Analytics View
- Live monitoring of crowd metrics
- Current count, 5-minute average, and peak count
- Real-time count trend chart
- Zone breakdown with alert levels
- Auto-refresh capability

### 2. Historical Analysis View
- Time-series analysis over custom date ranges
- Summary statistics (average, peak, min counts)
- Count distribution histograms and box plots
- Peak period identification
- Trend visualization

### 3. Heatmap Visualization View
- Spatial density heatmaps
- Multiple color schemes (hot, jet, viridis, plasma, inferno)
- Configurable grid resolution (low, medium, high)
- Heatmap statistics
- Export to PNG

### 4. Flow Pattern Analysis View
- Zone transition analysis
- Top zone transitions with probabilities
- Average movement speeds by zone
- Bottleneck detection
- Flow visualization

### 5. Zone Analytics View
- Per-zone detailed statistics
- Count statistics (total, average, peak)
- Dwell time analysis (average, max, min)
- Alert level distribution
- Flow statistics (entries, exits, net flow)

### 6. Export & Reports View
- Multiple export formats (PDF, CSV, Excel)
- Report types (Summary, Detailed, Zone Statistics, Flow Analysis)
- Quick export options
- Download functionality

## Installation

### Prerequisites

Ensure all dependencies are installed:

```bash
pip install -r requirements.txt
```

Key dependencies:
- `streamlit>=1.10.0` - Dashboard framework
- `plotly>=5.0.0` - Interactive charts
- `pandas>=1.3.0` - Data manipulation
- `numpy>=1.24.0` - Numerical computations

### Verify Installation

Run the test script to verify the dashboard is properly configured:

```bash
python test_dashboard.py
```

Expected output:
```
✅ All tests passed! Dashboard is ready to use.
```

## Usage

### Starting the Dashboard

Launch the dashboard using Streamlit:

```bash
streamlit run crowd_intel/dashboard_app.py
```

The dashboard will open in your default web browser at `http://localhost:8501`

### Configuration

The dashboard connects to the analytics database at:
```
crowd_intel/database/analytics.db
```

To use a different database, modify the `db_path` parameter in `dashboard_app.py`:

```python
dashboard = AnalyticsDashboard(db_path="path/to/your/database.db")
```

### Navigation

Use the sidebar to navigate between different views:
1. **Real-time** - Live monitoring
2. **Historical** - Time-series analysis
3. **Heatmaps** - Density visualization
4. **Flow Analysis** - Movement patterns
5. **Zone Analytics** - Per-zone statistics
6. **Export** - Generate reports

### Date Range Selection

Most views include date range selection:
1. Select start date and time
2. Select end date and time
3. Click the analyze/generate button
4. View results

**Note:** Start date/time must be before end date/time. Large date ranges (>90 days) may take longer to process.

## Features in Detail

### Real-time View

**Metrics Displayed:**
- Total Count: Current number of people detected
- 5-Min Average: Average count over last 5 minutes
- 5-Min Peak: Maximum count in last 5 minutes
- Last Update: Time since last data update

**Charts:**
- Line chart showing count trend over last 5 minutes
- Bar chart showing current zone counts with alert levels

**Auto-refresh:**
- Enable auto-refresh checkbox to update every 5 seconds
- Useful for continuous monitoring

### Historical View

**Analysis Options:**
- Custom date range selection
- Summary statistics
- Time-series visualization
- Distribution analysis (histogram, box plot)
- Peak period detection

**Use Cases:**
- Identify long-term trends
- Compare different time periods
- Detect anomalies
- Plan resource allocation

### Heatmap View

**Settings:**
- Color Scheme: Choose from 5 color maps
- Grid Resolution: Low (12x16), Medium (24x32), High (48x64)

**Output:**
- Visual heatmap showing crowd density
- Statistics (max, mean, total detections)
- Export to PNG with legend

**Use Cases:**
- Identify high-traffic areas
- Optimize space layout
- Detect congestion patterns

### Flow Analysis View

**Metrics:**
- Zone transition matrix
- Transition probabilities
- Average movement speeds
- Bottleneck detection

**Visualizations:**
- Top zone transitions bar chart
- Speed by zone chart
- Bottleneck alerts

**Use Cases:**
- Optimize traffic flow
- Identify congestion points
- Plan zone layouts

### Zone Analytics View

**Per-Zone Statistics:**
- Count statistics (total, average, peak, peak time)
- Dwell time statistics (average, max, min)
- Alert level distribution (pie chart)
- Flow statistics (entries, exits, net flow)

**Use Cases:**
- Assess zone utilization
- Monitor safety compliance
- Optimize zone configurations

### Export View

**Export Formats:**
- **PDF**: Formatted report with charts and tables
- **CSV**: Raw data for further analysis
- **Excel**: Multi-sheet workbook with charts

**Report Types:**
- Summary: Overview of key metrics
- Detailed: Comprehensive analytics
- Zone Statistics: Per-zone breakdown
- Flow Analysis: Movement patterns

**Quick Export:**
- One-click export of current data
- Automatic timestamped filenames
- Download button for generated reports

## Troubleshooting

### Dashboard Won't Start

**Error:** `ModuleNotFoundError: No module named 'streamlit'`

**Solution:** Install dependencies:
```bash
pip install streamlit plotly seaborn
```

### No Data Available

**Error:** "No real-time data available. System may not be running."

**Solution:** 
1. Ensure the main application is running and collecting data
2. Check that the database path is correct
3. Verify data exists in the database

### Date Range Validation Error

**Error:** "Start date/time must be before end date/time"

**Solution:** Ensure start date/time is earlier than end date/time

### Large Date Range Warning

**Warning:** "Large date range selected. Query may take longer."

**Solution:** This is informational. Large ranges (>90 days) may take longer to process. Consider breaking into smaller ranges for faster results.

### Database Connection Issues

**Error:** Database connection failures

**Solution:**
1. Check database file exists at specified path
2. Verify file permissions
3. Ensure database is not locked by another process

## Performance Tips

1. **Use appropriate date ranges**: Smaller ranges load faster
2. **Lower grid resolution for heatmaps**: Use low/medium for faster generation
3. **Close unused browser tabs**: Reduces memory usage
4. **Disable auto-refresh when not needed**: Reduces server load

## Architecture

### Components

- **AnalyticsDashboard**: Main dashboard controller
- **AnalyticsDatabase**: Data storage and retrieval
- **HeatmapVisualizer**: Heatmap generation
- **FlowPatternAnalyzer**: Flow analysis
- **TrendReporter**: Historical trend analysis
- **ReportGenerator**: Export functionality

### Data Flow

```
Database → Dashboard → Visualization → User Interface
```

1. Dashboard queries database for requested data
2. Data is processed by analytics components
3. Visualizations are generated using Plotly
4. Results are displayed in Streamlit UI

## API Reference

### AnalyticsDashboard Class

```python
class AnalyticsDashboard:
    def __init__(self, db_path: str = "crowd_intel/database/analytics.db")
    def render_sidebar(self) -> str
    def handle_date_range_selection(self) -> Tuple[datetime, datetime]
    def render_realtime_view(self) -> None
    def render_historical_view(self) -> None
    def render_heatmap_view(self) -> None
    def render_flow_view(self) -> None
    def render_zone_analytics_view(self) -> None
    def render_export_view(self) -> None
```

## Development

### Running Tests

```bash
python test_dashboard.py
```

### Adding New Views

1. Create a new render method in `AnalyticsDashboard` class
2. Add view name to sidebar radio button options
3. Add conditional rendering in `main()` function
4. Implement view logic using Streamlit components

### Customizing Styles

Modify the custom CSS in `main()` function:

```python
st.markdown("""
    <style>
    /* Your custom CSS here */
    </style>
""", unsafe_allow_html=True)
```

## Support

For issues or questions:
1. Check this README for common solutions
2. Review the test output for diagnostic information
3. Check the Streamlit logs for detailed error messages

## Version History

- **v1.0.0** (2026-05-02): Initial release
  - Real-time analytics view
  - Historical analysis view
  - Heatmap visualization view
  - Flow pattern analysis view
  - Zone analytics view
  - Export and reporting view

## License

Part of the Crowd Intelligence System
