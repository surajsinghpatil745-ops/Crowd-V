# Analytics System API Documentation

## Table of Contents
1. [Overview](#overview)
2. [Module Architecture](#module-architecture)
3. [Analytics Database API](#analytics-database-api)
4. [Analytics Engine API](#analytics-engine-api)
5. [Heatmap Visualizer API](#heatmap-visualizer-api)
6. [Flow Analyzer API](#flow-analyzer-api)
7. [Trend Reporter API](#trend-reporter-api)
8. [Report Generator API](#report-generator-api)
9. [Performance Optimizer API](#performance-optimizer-api)
10. [Data Retention API](#data-retention-api)
11. [Data Models](#data-models)
12. [Integration Guide](#integration-guide)
13. [Performance Tuning](#performance-tuning)

---

## Overview

The Analytics System provides a comprehensive API for processing, storing, and analyzing crowd intelligence data. The system is built with modularity, performance, and extensibility in mind.

### Design Principles

- **Modularity**: Each component is independent and can be used standalone
- **Performance**: Optimized for real-time processing (<1ms per frame)
- **Scalability**: Handles large datasets with efficient indexing and caching
- **Extensibility**: Easy to extend with custom analytics and visualizations

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Main GUI Application                     │
│                  (main_gui_fixed.py)                        │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   Analytics Engine                           │
│              (analytics_engine.py)                          │
│  • Process detections                                       │
│  • Track persons                                            │
│  • Calculate spatial density                                │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼
┌─────────────┐  ┌──────────────┐  ┌──────────────┐
│  Analytics  │  │   Heatmap    │  │     Flow     │
│  Database   │  │  Visualizer  │  │   Analyzer   │
└─────────────┘  └──────────────┘  └──────────────┘
         │               │               │
         └───────────────┼───────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  Streamlit Dashboard                         │
│                 (dashboard_app.py)                          │
│  • Real-time view                                           │
│  • Historical analysis                                      │
│  • Heatmaps & flow visualization                           │
│  • Export & reporting                                       │
└─────────────────────────────────────────────────────────────┘
```

---

## Module Architecture

### Core Modules

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| `analytics_database.py` | Data storage and retrieval | `AnalyticsDatabase` |
| `analytics_engine.py` | Real-time analytics processing | `AnalyticsEngine`, `PersonTrack` |
| `heatmap_visualizer.py` | Spatial density visualization | `HeatmapVisualizer` |
| `flow_analyzer.py` | Movement pattern analysis | `FlowPatternAnalyzer` |
| `trend_reporter.py` | Trend analysis and reporting | `TrendReporter` |
| `report_generator.py` | Multi-format report generation | `ReportGenerator` |
| `performance_optimizer.py` | Caching and optimization | `PerformanceOptimizer` |
| `data_retention.py` | Data archiving and cleanup | `DataRetentionManager` |

### Dependencies

```python
# Core dependencies
import numpy as np
import pandas as pd
import cv2
import sqlite3

# Visualization
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import streamlit as st

# Export
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate
import openpyxl
import xlsxwriter

# Performance
import psutil
from collections import OrderedDict
```

---

## Analytics Database API

### Class: `AnalyticsDatabase`

Manages SQLite database for analytics data storage and retrieval.

#### Constructor

```python
AnalyticsDatabase(db_path: str = "database/analytics.db", max_retries: int = 5)
```

**Parameters**:
- `db_path` (str): Path to SQLite database file
- `max_retries` (int): Maximum connection retry attempts

**Example**:
```python
from crowd_intel.modules.analytics_database import AnalyticsDatabase

db = AnalyticsDatabase("crowd_intel/database/analytics.db")
```

#### Methods

##### `store_frame_analytics()`

Store analytics data for a single frame.

```python
store_frame_analytics(
    timestamp: datetime,
    frame_id: int,
    total_count: int,
    zone_counts: Dict[str, int],
    zone_levels: Dict[str, str],
    spatial_density: np.ndarray,
    active_tracks: List[int]
) -> Optional[int]
```

**Parameters**:
- `timestamp`: Frame timestamp
- `frame_id`: Frame identifier
- `total_count`: Total person count
- `zone_counts`: Dictionary of zone_id → count
- `zone_levels`: Dictionary of zone_id → level (GREEN/YELLOW/RED/BLACK)
- `spatial_density`: 2D numpy array of spatial density
- `active_tracks`: List of active track IDs

**Returns**: Frame analytics ID or None if failed

**Example**:
```python
frame_id = db.store_frame_analytics(
    timestamp=datetime.now(),
    frame_id=1,
    total_count=10,
    zone_counts={'zone1': 5, 'zone2': 5},
    zone_levels={'zone1': 'GREEN', 'zone2': 'YELLOW'},
    spatial_density=np.random.rand(24, 32),
    active_tracks=[1, 2, 3, 4, 5]
)
```

##### `store_track_data()`

Store or update person tracking data.

```python
store_track_data(
    track_id: int,
    first_seen: datetime,
    last_seen: datetime,
    positions: List[Tuple[int, int]],
    timestamps: List[datetime],
    zones_visited: List[str],
    zone_dwell_times: Dict[str, float],
    total_distance: float,
    average_speed: float,
    status: str = 'active'
) -> Optional[int]
```

**Parameters**:
- `track_id`: Unique track identifier
- `first_seen`: First detection timestamp
- `last_seen`: Last detection timestamp
- `positions`: List of (x, y) positions
- `timestamps`: List of timestamps for each position
- `zones_visited`: List of zone IDs visited
- `zone_dwell_times`: Dictionary of zone_id → dwell time (seconds)
- `total_distance`: Total distance traveled (pixels)
- `average_speed`: Average speed (pixels/second)
- `status`: Track status ('active' or 'completed')

**Returns**: Track record ID or None if failed

**Example**:
```python
track_id = db.store_track_data(
    track_id=1,
    first_seen=datetime.now(),
    last_seen=datetime.now(),
    positions=[(100, 100), (110, 105), (120, 110)],
    timestamps=[t1, t2, t3],
    zones_visited=['zone1', 'zone2'],
    zone_dwell_times={'zone1': 5.0, 'zone2': 3.0},
    total_distance=28.28,
    average_speed=3.5,
    status='active'
)
```

##### `query_frames_by_time_range()`

Query analytics frames within a time range.

```python
query_frames_by_time_range(
    start_time: datetime,
    end_time: datetime
) -> List[Dict[str, Any]]
```

**Parameters**:
- `start_time`: Start of time range
- `end_time`: End of time range

**Returns**: List of frame analytics dictionaries

**Example**:
```python
frames = db.query_frames_by_time_range(
    start_time=datetime(2026, 5, 1),
    end_time=datetime(2026, 5, 2)
)

for frame in frames:
    print(f"Frame {frame['frame_id']}: {frame['total_count']} persons")
```

##### `query_tracks_by_time_range()`

Query person tracks within a time range.

```python
query_tracks_by_time_range(
    start_time: datetime,
    end_time: datetime,
    status: Optional[str] = None
) -> List[Dict[str, Any]]
```

**Parameters**:
- `start_time`: Start of time range
- `end_time`: End of time range
- `status`: Optional status filter ('active' or 'completed')

**Returns**: List of track dictionaries

**Example**:
```python
tracks = db.query_tracks_by_time_range(
    start_time=datetime(2026, 5, 1),
    end_time=datetime(2026, 5, 2),
    status='completed'
)

for track in tracks:
    print(f"Track {track['track_id']}: {track['total_distance']:.1f}px")
```

##### `aggregate_spatial_density()`

Aggregate spatial density data for heatmap generation.

```python
aggregate_spatial_density(
    start_time: datetime,
    end_time: datetime,
    grid_size: Tuple[int, int]
) -> Optional[np.ndarray]
```

**Parameters**:
- `start_time`: Start of time range
- `end_time`: End of time range
- `grid_size`: Desired (rows, cols) grid size

**Returns**: Aggregated density numpy array or None if no data

**Example**:
```python
density = db.aggregate_spatial_density(
    start_time=datetime(2026, 5, 1),
    end_time=datetime(2026, 5, 2),
    grid_size=(24, 32)
)

if density is not None:
    print(f"Density shape: {density.shape}")
    print(f"Max density: {density.max():.3f}")
```

##### `get_database_statistics()`

Get database statistics.

```python
get_database_statistics() -> Dict[str, Any]
```

**Returns**: Dictionary containing database statistics

**Example**:
```python
stats = db.get_database_statistics()
print(f"Total frames: {stats['total_frames']}")
print(f"Total tracks: {stats['total_tracks']}")
print(f"Date range: {stats['date_range']}")
```

---

## Analytics Engine API

### Class: `AnalyticsEngine`

Processes detections and generates real-time analytics.

#### Constructor

```python
AnalyticsEngine(
    frame_shape: Tuple[int, int],
    grid_resolution: Tuple[int, int] = (24, 32)
)
```

**Parameters**:
- `frame_shape`: (height, width) of video frames
- `grid_resolution`: (rows, cols) for spatial density grid

**Example**:
```python
from crowd_intel.modules.analytics_engine import AnalyticsEngine

engine = AnalyticsEngine(
    frame_shape=(480, 640),
    grid_resolution=(24, 32)
)
```

#### Methods

##### `process_detections()`

Process detections for a single frame.

```python
process_detections(
    detections: List[Dict[str, Any]],
    zones: Dict[str, Any],
    timestamp: datetime
) -> AnalyticsFrame
```

**Parameters**:
- `detections`: List of detection dictionaries with 'bbox', 'confidence', 'class'
- `zones`: Dictionary of zone_id → zone object (with .polygon and .limits)
- `timestamp`: Frame timestamp

**Returns**: `AnalyticsFrame` object with analytics data

**Example**:
```python
detections = [
    {'bbox': [100, 100, 50, 100], 'confidence': 0.9, 'class': 'person'},
    {'bbox': [200, 150, 50, 100], 'confidence': 0.85, 'class': 'person'}
]

analytics = engine.process_detections(
    detections=detections,
    zones=zones,
    timestamp=datetime.now()
)

print(f"Total count: {analytics.total_count}")
print(f"Zone counts: {analytics.zone_counts}")
print(f"Spatial density shape: {analytics.spatial_density.shape}")
```

### Class: `PersonTrack`

Represents a tracked person.

#### Attributes

```python
class PersonTrack:
    track_id: int
    positions: List[Tuple[int, int]]
    timestamps: List[datetime]
    zones_visited: List[str]
    zone_dwell_times: Dict[str, float]
    total_distance: float
    average_speed: float
    status: str  # 'active' or 'completed'
```

---

## Heatmap Visualizer API

### Class: `HeatmapVisualizer`

Generates heatmap visualizations from spatial density data.

#### Constructor

```python
HeatmapVisualizer(default_colormap: str = 'hot')
```

**Parameters**:
- `default_colormap`: Default color scheme ('hot', 'jet', 'viridis', 'plasma', 'inferno')

**Example**:
```python
from crowd_intel.modules.heatmap_visualizer import HeatmapVisualizer

visualizer = HeatmapVisualizer(default_colormap='hot')
```

#### Methods

##### `generate_heatmap()`

Generate heatmap from density data.

```python
generate_heatmap(
    density_data: np.ndarray,
    frame_shape: Tuple[int, int],
    colormap: str = 'hot'
) -> np.ndarray
```

**Parameters**:
- `density_data`: 2D numpy array of density values
- `frame_shape`: (height, width) of output heatmap
- `colormap`: Color scheme to use

**Returns**: BGR image array (height, width, 3)

**Example**:
```python
heatmap = visualizer.generate_heatmap(
    density_data=density_array,
    frame_shape=(480, 640),
    colormap='hot'
)

cv2.imshow('Heatmap', heatmap)
```

##### `overlay_on_frame()`

Overlay heatmap on background frame.

```python
overlay_on_frame(
    heatmap: np.ndarray,
    background: np.ndarray,
    alpha: float = 0.6
) -> np.ndarray
```

**Parameters**:
- `heatmap`: Heatmap image
- `background`: Background frame
- `alpha`: Transparency (0=transparent, 1=opaque)

**Returns**: Overlaid image

**Example**:
```python
overlay = visualizer.overlay_on_frame(
    heatmap=heatmap,
    background=frame,
    alpha=0.6
)

cv2.imshow('Overlay', overlay)
```

##### `export_heatmap_image()`

Export heatmap as PNG file.

```python
export_heatmap_image(
    heatmap: np.ndarray,
    filepath: str,
    include_legend: bool = True
) -> bool
```

**Parameters**:
- `heatmap`: Heatmap image
- `filepath`: Output file path
- `include_legend`: Include color legend

**Returns**: True if successful

**Example**:
```python
success = visualizer.export_heatmap_image(
    heatmap=heatmap,
    filepath='heatmap.png',
    include_legend=True
)
```

---

## Flow Analyzer API

### Class: `FlowPatternAnalyzer`

Analyzes movement patterns and flow metrics.

#### Constructor

```python
FlowPatternAnalyzer()
```

**Example**:
```python
from crowd_intel.modules.flow_analyzer import FlowPatternAnalyzer

analyzer = FlowPatternAnalyzer()
```

#### Methods

##### `analyze_trajectories()`

Analyze movement trajectories.

```python
analyze_trajectories(
    tracks: List[Dict[str, Any]]
) -> Dict[str, Any]
```

**Parameters**:
- `tracks`: List of track dictionaries

**Returns**: Dictionary with trajectory analysis

**Example**:
```python
tracks = db.query_tracks_by_time_range(start_time, end_time)
analysis = analyzer.analyze_trajectories(tracks)

print(f"Total tracks: {analysis['total_tracks']}")
print(f"Average distance: {analysis['average_distance']:.1f}px")
```

##### `calculate_zone_transitions()`

Calculate zone transition matrix.

```python
calculate_zone_transitions(
    tracks: List[Dict[str, Any]]
) -> Tuple[np.ndarray, List[str]]
```

**Parameters**:
- `tracks`: List of track dictionaries

**Returns**: Tuple of (transition_matrix, zone_ids)

**Example**:
```python
transition_matrix, zone_ids = analyzer.calculate_zone_transitions(tracks)

print(f"Transition matrix shape: {transition_matrix.shape}")
print(f"Zones: {zone_ids}")
```

##### `identify_bottlenecks()`

Identify bottleneck zones.

```python
identify_bottlenecks(
    flow_metrics: Dict[str, Any],
    threshold: float = 0.7
) -> List[Dict[str, Any]]
```

**Parameters**:
- `flow_metrics`: Flow metrics dictionary
- `threshold`: Severity threshold (0-1)

**Returns**: List of bottleneck dictionaries sorted by severity

**Example**:
```python
bottlenecks = analyzer.identify_bottlenecks(
    flow_metrics=flow_metrics,
    threshold=0.7
)

for bottleneck in bottlenecks:
    print(f"Zone {bottleneck['zone_id']}: severity {bottleneck['severity']:.2f}")
```

---

## Trend Reporter API

### Class: `TrendReporter`

Generates trend reports and comparative analysis.

#### Constructor

```python
TrendReporter(database: AnalyticsDatabase)
```

**Parameters**:
- `database`: AnalyticsDatabase instance

**Example**:
```python
from crowd_intel.modules.trend_reporter import TrendReporter

reporter = TrendReporter(database=db)
```

#### Methods

##### `generate_daily_report()`

Generate daily aggregation report.

```python
generate_daily_report(
    date: datetime
) -> Dict[str, Any]
```

**Parameters**:
- `date`: Date for report

**Returns**: Dictionary with daily statistics

**Example**:
```python
report = reporter.generate_daily_report(date=datetime(2026, 5, 1))

print(f"Total count: {report['total_count']}")
print(f"Peak hour: {report['peak_hour']}")
```

##### `generate_weekly_report()`

Generate weekly aggregation report.

```python
generate_weekly_report(
    start_date: datetime
) -> Dict[str, Any]
```

**Parameters**:
- `start_date`: Start date of week

**Returns**: Dictionary with weekly statistics

**Example**:
```python
report = reporter.generate_weekly_report(start_date=datetime(2026, 5, 1))

print(f"Total count: {report['total_count']}")
print(f"Busiest day: {report['busiest_day']}")
```

##### `compare_periods()`

Compare two time periods.

```python
compare_periods(
    period1: Tuple[datetime, datetime],
    period2: Tuple[datetime, datetime]
) -> Dict[str, Any]
```

**Parameters**:
- `period1`: (start, end) for first period
- `period2`: (start, end) for second period

**Returns**: Dictionary with comparative analysis

**Example**:
```python
comparison = reporter.compare_periods(
    period1=(datetime(2026, 5, 1), datetime(2026, 5, 7)),
    period2=(datetime(2026, 5, 8), datetime(2026, 5, 14))
)

print(f"Count change: {comparison['count_change_percent']:.1f}%")
```

---

## Report Generator API

### Class: `ReportGenerator`

Generates multi-format reports.

#### Constructor

```python
ReportGenerator()
```

**Example**:
```python
from crowd_intel.modules.report_generator import ReportGenerator

generator = ReportGenerator()
```

#### Methods

##### `export_to_pdf()`

Export report as PDF.

```python
export_to_pdf(
    data: Dict[str, Any],
    filepath: str,
    title: str = "Analytics Report"
) -> bool
```

**Parameters**:
- `data`: Report data dictionary
- `filepath`: Output file path
- `title`: Report title

**Returns**: True if successful

**Example**:
```python
success = generator.export_to_pdf(
    data={'frames': frames, 'zones': zones},
    filepath='report.pdf',
    title='Daily Analytics Report'
)
```

##### `export_to_csv()`

Export data as CSV.

```python
export_to_csv(
    data: Dict[str, Any],
    filepath: str
) -> bool
```

**Parameters**:
- `data`: Data dictionary
- `filepath`: Output file path

**Returns**: True if successful

**Example**:
```python
success = generator.export_to_csv(
    data={'frames': frames},
    filepath='data.csv'
)
```

##### `export_to_excel()`

Export report as Excel workbook.

```python
export_to_excel(
    data: Dict[str, Any],
    filepath: str
) -> bool
```

**Parameters**:
- `data`: Report data dictionary
- `filepath`: Output file path

**Returns**: True if successful

**Example**:
```python
success = generator.export_to_excel(
    data={'frames': frames, 'tracks': tracks, 'zones': zones},
    filepath='report.xlsx'
)
```

---

## Performance Optimizer API

### Class: `PerformanceOptimizer`

Manages caching, batching, and memory monitoring.

#### Constructor

```python
PerformanceOptimizer(config: Optional[Dict[str, Any]] = None)
```

**Parameters**:
- `config`: Configuration dictionary (uses defaults if None)

**Example**:
```python
from crowd_intel.modules.performance_optimizer import PerformanceOptimizer

optimizer = PerformanceOptimizer()
```

#### Methods

##### `cache_query_result()`

Cache query result.

```python
cache_query_result(query_key: str, result: Any) -> bool
```

**Parameters**:
- `query_key`: Unique query identifier
- `result`: Query result to cache

**Returns**: True if successfully cached

**Example**:
```python
query_key = optimizer.generate_cache_key('query_frames', start='2026-05-01', end='2026-05-02')
optimizer.cache_query_result(query_key, frames)
```

##### `get_cached_query()`

Get cached query result.

```python
get_cached_query(query_key: str) -> Optional[Any]
```

**Parameters**:
- `query_key`: Unique query identifier

**Returns**: Cached result or None if not found

**Example**:
```python
cached = optimizer.get_cached_query(query_key)
if cached is not None:
    print("Cache hit!")
```

##### `check_memory()`

Check memory usage.

```python
check_memory() -> Dict[str, Any]
```

**Returns**: Dictionary with memory status

**Example**:
```python
status = optimizer.check_memory()
if status['warning']:
    print(f"Memory usage high: {status['usage']['rss_mb']:.1f}MB")
```

---

## Data Retention API

### Class: `DataRetentionManager`

Manages data archiving and cleanup.

#### Constructor

```python
DataRetentionManager(
    db_path: str,
    config: Optional[Dict[str, Any]] = None
)
```

**Parameters**:
- `db_path`: Path to analytics database
- `config`: Configuration dictionary

**Example**:
```python
from crowd_intel.modules.data_retention import DataRetentionManager

manager = DataRetentionManager("crowd_intel/database/analytics.db")
```

#### Methods

##### `archive_old_data()`

Archive data older than cutoff date.

```python
archive_old_data(
    cutoff_date: Optional[datetime] = None
) -> Dict[str, Any]
```

**Parameters**:
- `cutoff_date`: Date before which to archive (uses retention_days if None)

**Returns**: Dictionary with archiving results

**Example**:
```python
result = manager.archive_old_data()
print(f"Archived {result['frames_archived']} frames")
```

##### `run_maintenance()`

Run full maintenance (backup, archive, cleanup).

```python
run_maintenance() -> Dict[str, Any]
```

**Returns**: Dictionary with maintenance results

**Example**:
```python
results = manager.run_maintenance()
print(f"Backup: {results['backup']['success']}")
print(f"Archive: {results['archive']['success']}")
```

---

## Data Models

### AnalyticsFrame

```python
@dataclass
class AnalyticsFrame:
    timestamp: datetime
    frame_id: int
    total_count: int
    zone_counts: Dict[str, int]
    zone_levels: Dict[str, str]
    spatial_density: np.ndarray
    active_tracks: List[int]
```

### PersonTrack

```python
@dataclass
class PersonTrack:
    track_id: int
    positions: List[Tuple[int, int]]
    timestamps: List[datetime]
    zones_visited: List[str]
    zone_dwell_times: Dict[str, float]
    total_distance: float
    average_speed: float
    status: str
```

### FlowMetrics

```python
@dataclass
class FlowMetrics:
    transition_matrix: np.ndarray
    zone_ids: List[str]
    average_speeds: Dict[str, float]
    bottlenecks: List[Dict[str, Any]]
```

---

## Integration Guide

### Basic Integration

```python
from datetime import datetime
from crowd_intel.modules.analytics_database import AnalyticsDatabase
from crowd_intel.modules.analytics_engine import AnalyticsEngine

# Initialize components
db = AnalyticsDatabase("crowd_intel/database/analytics.db")
engine = AnalyticsEngine(frame_shape=(480, 640))

# Process frame
detections = get_detections_from_yolo(frame)
analytics = engine.process_detections(
    detections=detections,
    zones=zones,
    timestamp=datetime.now()
)

# Store to database
db.store_frame_analytics(
    timestamp=analytics.timestamp,
    frame_id=analytics.frame_id,
    total_count=analytics.total_count,
    zone_counts=analytics.zone_counts,
    zone_levels=analytics.zone_levels,
    spatial_density=analytics.spatial_density,
    active_tracks=analytics.active_tracks
)
```

### Advanced Integration with Optimization

```python
from crowd_intel.modules.performance_optimizer import PerformanceOptimizer

# Initialize optimizer
optimizer = PerformanceOptimizer()

# Process with batching
for frame in video_stream:
    analytics = engine.process_detections(...)
    
    # Add to batch
    should_flush, batch = optimizer.add_to_batch(analytics)
    
    if should_flush:
        # Batch write to database
        for item in batch:
            db.store_frame_analytics(...)
    
    # Check memory periodically
    if frame_count % 100 == 0:
        status = optimizer.check_memory()
        if status['warning']:
            optimizer.reduce_memory_usage()
```

---

## Performance Tuning

### Database Optimization

1. **Use Indexes**: Queries on timestamp and zone_id are indexed
2. **Batch Writes**: Use batch processing for multiple inserts
3. **Connection Pooling**: Reuse connections when possible
4. **VACUUM**: Run periodically to reclaim space

### Memory Optimization

1. **Cache Size**: Adjust based on available RAM
2. **Batch Size**: Balance between latency and throughput
3. **Data Retention**: Archive old data regularly

### Query Optimization

1. **Time Range**: Use narrow time ranges for faster queries
2. **Caching**: Enable query caching for repeated queries
3. **Aggregation**: Use database aggregation instead of in-memory

---

*Last Updated: May 2, 2026*
