# Requirements Document: Advanced Analytics Dashboard

## Introduction

The Advanced Analytics Dashboard is a comprehensive enhancement to the existing Crowd Intelligence System that transforms raw detection data into actionable intelligence. The system provides deep insights into crowd behavior, movement patterns, and historical trends through interactive visualizations, statistical analysis, and automated reporting. It supports both real-time monitoring and historical analysis, enabling security personnel and facility managers to identify patterns, optimize resource allocation, and make data-driven decisions about crowd management.

The dashboard integrates seamlessly with the existing YOLOv8 detection pipeline, SQLite database, and zone management system while adding new analytics capabilities including heatmap generation, dwell time tracking, flow pattern analysis, peak time identification, and comprehensive export functionality.

## Glossary

- **Analytics_Engine**: Core processing component that transforms raw detection data into meaningful metrics and insights
- **Analytics_Database**: Persistent storage system optimized for time-series queries and spatial analysis
- **Heatmap_Visualizer**: Component that generates visual heatmaps showing crowd density distribution
- **Flow_Analyzer**: Component that analyzes movement patterns, trajectories, and traffic flow between zones
- **Trend_Reporter**: Component that generates historical trend reports and statistical analysis
- **Report_Generator**: Component that exports analytics data and visualizations to PDF, CSV, and Excel formats
- **Dashboard_UI**: Interactive Streamlit-based web interface for viewing analytics
- **Detection**: A person detection from the YOLOv8 model with bounding box coordinates
- **PersonTrack**: Tracking data for a single person across multiple frames
- **Zone**: A defined polygonal area within the camera frame with crowd limits
- **AnalyticsFrame**: Analytics data for a single video frame
- **DwellTime**: Duration a person spends in a specific zone
- **FlowMetrics**: Movement pattern analysis including zone transitions and speeds
- **PeakPeriod**: A time period with crowd count above threshold
- **Spatial_Density**: 2D grid representing crowd concentration across the frame
- **Transition_Matrix**: Zone-to-zone movement counts and probabilities
- **Bottleneck**: Location with high density and low movement speed

## Requirements

### Requirement 1: Real-time Analytics Processing

**User Story:** As a security operator, I want the system to process detection data in real-time and extract analytics, so that I can monitor crowd behavior as it happens.

**Implementation Note:** Tasks 1-4 testing shows frame processing averages 0.62ms, which is 161x faster than the 100ms target. This allows for much more sophisticated analytics than originally planned.

#### Acceptance Criteria

1. WHEN a video frame with detections is received, THE Analytics_Engine SHALL process it within 100 milliseconds
   - **Actual Performance:** 0.62ms average (tested with 3-5 detections per frame)
2. WHEN detections are processed, THE Analytics_Engine SHALL assign each detection to at most one zone
   - **Implementation:** Uses point-in-polygon ray casting algorithm
3. WHEN a frame is processed, THE Analytics_Engine SHALL calculate spatial density on a grid
   - **Implementation:** Configurable grid resolution (default 24x32), Gaussian smoothing with sigma 1.5
4. WHEN a frame is processed, THE Analytics_Engine SHALL update all active person tracks
   - **Implementation:** Nearest-neighbor association with 50px max distance, 30-frame max age
5. THE Analytics_Engine SHALL maintain a frame processing rate of at least 15 frames per second
   - **Actual Performance:** Can handle 1600+ FPS based on 0.62ms processing time
6. WHEN analytics are calculated, THE Analytics_Engine SHALL store the results to the Analytics_Database
   - **Implementation:** Stores to SQLite with retry logic and error handling

### Requirement 2: Person Tracking

**User Story:** As an analyst, I want the system to track individual persons across frames, so that I can analyze movement patterns and dwell times.

#### Acceptance Criteria

1. WHEN a new person is detected, THE Analytics_Engine SHALL create a new PersonTrack with a unique track ID
2. WHEN a person appears in subsequent frames, THE Analytics_Engine SHALL associate the detection with the existing track
3. WHEN a track is not matched for 30 consecutive frames, THE Analytics_Engine SHALL mark the track as completed
4. WHEN a person moves between zones, THE Analytics_Engine SHALL record the zone transition in the track
5. THE Analytics_Engine SHALL calculate dwell time for each zone a person visits
6. WHEN a track is completed, THE Analytics_Engine SHALL store the complete track data to the Analytics_Database

### Requirement 3: Spatial Density Calculation

**User Story:** As a facility manager, I want to see where crowds concentrate in the monitored area, so that I can identify high-traffic zones and optimize space usage.

#### Acceptance Criteria

1. WHEN detections are processed, THE Analytics_Engine SHALL calculate a spatial density grid
2. THE spatial density grid SHALL have configurable resolution between 10x10 and 100x100 cells
3. WHEN calculating density, THE Analytics_Engine SHALL map each detection center to the appropriate grid cell
4. THE Analytics_Engine SHALL normalize density values to the range 0.0 to 1.0
5. WHEN the density grid is calculated, THE Analytics_Engine SHALL apply Gaussian smoothing with sigma 1.5
6. THE Analytics_Engine SHALL store spatial density data for each processed frame

### Requirement 4: Heatmap Visualization

**User Story:** As a security analyst, I want to view heatmaps of crowd density over time, so that I can identify patterns and hotspots visually.

#### Acceptance Criteria

1. WHEN a user requests a heatmap for a time range, THE Heatmap_Visualizer SHALL query spatial density data from the Analytics_Database
2. WHEN generating a heatmap, THE Heatmap_Visualizer SHALL aggregate density data across all frames in the time range
3. THE Heatmap_Visualizer SHALL apply a color gradient to represent density levels
4. WHEN displaying a heatmap, THE Heatmap_Visualizer SHALL overlay it on a background frame with configurable transparency
5. THE Heatmap_Visualizer SHALL support multiple color schemes including hot, jet, and viridis
6. WHEN a user requests export, THE Heatmap_Visualizer SHALL save the heatmap as a PNG image with legend

### Requirement 5: Dwell Time Analysis

**User Story:** As a retail analyst, I want to know how long people spend in different zones, so that I can understand engagement and optimize layouts.

#### Acceptance Criteria

1. WHEN a person enters a zone, THE Analytics_Engine SHALL record the entry timestamp
2. WHEN a person exits a zone, THE Analytics_Engine SHALL calculate the dwell time as the difference between exit and entry timestamps
3. WHEN a person re-enters a zone, THE Analytics_Engine SHALL accumulate the additional dwell time
4. THE Analytics_Engine SHALL calculate average dwell time per zone over any time range
5. THE Analytics_Engine SHALL identify the maximum and minimum dwell times per zone
6. WHEN queried, THE Analytics_Database SHALL return dwell time statistics for any zone and time range

### Requirement 6: Flow Pattern Analysis

**User Story:** As a facility planner, I want to understand how people move between zones, so that I can optimize traffic flow and identify bottlenecks.

#### Acceptance Criteria

1. WHEN analyzing flow patterns, THE Flow_Analyzer SHALL calculate a transition matrix showing movement counts between all zone pairs
2. WHEN calculating transitions, THE Flow_Analyzer SHALL compute transition probabilities for each source zone
3. THE Flow_Analyzer SHALL calculate average movement vectors for each zone
4. WHEN analyzing movement, THE Flow_Analyzer SHALL calculate average speed in pixels per second for each zone
5. THE Flow_Analyzer SHALL identify bottlenecks as locations with high density and low speed
6. WHEN flow analysis is complete, THE Flow_Analyzer SHALL return FlowMetrics containing all calculated data

### Requirement 7: Peak Time Identification

**User Story:** As a resource manager, I want to identify peak crowd times, so that I can allocate staff and resources effectively.

#### Acceptance Criteria

1. WHEN analyzing a date range, THE Analytics_Engine SHALL identify time periods where crowd count exceeds the 75th percentile
2. THE Analytics_Engine SHALL support peak detection at minute, hour, or day granularity
3. WHEN a peak period is identified, THE Analytics_Engine SHALL record start time, end time, peak count, and average count
4. THE Analytics_Engine SHALL calculate a confidence score for each peak period
5. THE Analytics_Engine SHALL identify recurring peak patterns across multiple days
6. WHEN queried, THE Analytics_Database SHALL return all peak periods for a specified date range sorted by start time

### Requirement 8: Zone Statistics

**User Story:** As a security manager, I want detailed statistics for each monitored zone, so that I can assess zone utilization and safety.

#### Acceptance Criteria

1. WHEN querying zone statistics, THE Analytics_Database SHALL return total persons, average count, peak count, and peak time
2. THE Analytics_Database SHALL calculate average, maximum, and minimum dwell times for the zone
3. THE Analytics_Database SHALL report time spent in each alert level (GREEN, YELLOW, RED, BLACK)
4. THE Analytics_Database SHALL calculate entry count, exit count, and net flow for the zone
5. WHEN calculating net flow, THE Analytics_Database SHALL ensure net flow equals entries minus exits
6. THE Analytics_Database SHALL return zone statistics for any specified time range

### Requirement 9: Historical Trend Reporting

**User Story:** As an operations analyst, I want to view historical trends over days, weeks, and months, so that I can identify long-term patterns and make strategic decisions.

#### Acceptance Criteria

1. WHEN a user requests a daily report, THE Trend_Reporter SHALL aggregate all analytics data for the specified date
2. WHEN a user requests a weekly report, THE Trend_Reporter SHALL aggregate data for seven consecutive days
3. WHEN a user requests a monthly report, THE Trend_Reporter SHALL aggregate data for the specified month
4. THE Trend_Reporter SHALL calculate statistical trends including mean, median, standard deviation, and percentiles
5. WHEN comparing periods, THE Trend_Reporter SHALL calculate percentage changes and identify significant differences
6. THE Trend_Reporter SHALL identify anomalies as data points exceeding 2 standard deviations from the mean

### Requirement 10: Data Export

**User Story:** As a compliance officer, I want to export analytics data and reports in multiple formats, so that I can share insights with stakeholders and maintain records.

#### Acceptance Criteria

1. WHEN a user requests PDF export, THE Report_Generator SHALL create a formatted PDF document with charts and tables
2. WHEN a user requests CSV export, THE Report_Generator SHALL export raw data as comma-separated values
3. WHEN a user requests Excel export, THE Report_Generator SHALL create a workbook with multiple sheets for different data types
4. THE Report_Generator SHALL include all relevant charts and visualizations in PDF and Excel exports
5. WHEN export fails due to file permissions or disk space, THE Report_Generator SHALL return an error message and preserve data in memory
6. THE Report_Generator SHALL validate the output file path before attempting to write

### Requirement 11: Interactive Dashboard

**User Story:** As a system user, I want an interactive web dashboard to view analytics and control the system, so that I can access insights from any device with a browser.

#### Acceptance Criteria

1. WHEN the dashboard starts, THE Dashboard_UI SHALL display a navigation menu with options for Real-time, Historical, Heatmaps, Flow Analysis, Zone Analytics, and Export views
2. WHEN a user selects a view, THE Dashboard_UI SHALL render the corresponding interface within 2 seconds
3. WHEN displaying real-time data, THE Dashboard_UI SHALL update visualizations at least once per second
4. THE Dashboard_UI SHALL provide date range selection controls for historical analysis
5. WHEN a user selects a date range, THE Dashboard_UI SHALL validate that the start date is before the end date
6. THE Dashboard_UI SHALL display loading indicators during data queries and processing

### Requirement 12: Database Management

**User Story:** As a system administrator, I want efficient data storage and retrieval, so that the system can handle large volumes of historical data.

#### Acceptance Criteria

1. THE Analytics_Database SHALL store analytics data in SQLite with optimized schema for time-series queries
2. THE Analytics_Database SHALL create indexes on timestamp and zone_id columns
3. WHEN storing frame analytics, THE Analytics_Database SHALL batch writes every 10 frames or 1 second
4. WHEN querying time ranges, THE Analytics_Database SHALL return results within 5 seconds for ranges up to 30 days
5. THE Analytics_Database SHALL implement a data retention policy to archive data older than 90 days
6. WHEN the database connection fails, THE Analytics_Database SHALL attempt reconnection with exponential backoff up to 5 times

### Requirement 13: Data Validation

**User Story:** As a quality assurance engineer, I want the system to validate all input data, so that invalid data does not corrupt analytics or cause system failures.

#### Acceptance Criteria

1. WHEN receiving detections, THE Analytics_Engine SHALL validate that bounding box coordinates are within frame boundaries
2. WHEN coordinates are out of bounds, THE Analytics_Engine SHALL clip them to frame boundaries and log a warning
3. WHEN processing zone definitions, THE Analytics_Engine SHALL validate that polygons have at least 3 points and are not self-intersecting
4. WHEN a zone is invalid, THE Analytics_Engine SHALL reject it and continue with valid zones
5. WHEN receiving timestamps, THE Analytics_Engine SHALL validate that they are valid datetime objects
6. WHEN calculating dwell time, THE Analytics_Engine SHALL ensure the result is non-negative

### Requirement 14: Error Handling

**User Story:** As a system operator, I want the system to handle errors gracefully, so that temporary issues do not cause system crashes or data loss.

#### Acceptance Criteria

1. WHEN a database write fails, THE Analytics_Engine SHALL retry up to 3 times with 1-second delays
2. WHEN database writes continue to fail, THE Analytics_Engine SHALL buffer data in memory and log an error
3. WHEN an export operation fails, THE Report_Generator SHALL display a user-friendly error message with the failure reason
4. WHEN memory usage exceeds 2GB, THE Analytics_Engine SHALL reduce the number of cached frames
5. WHEN processing a frame takes longer than 200ms, THE Analytics_Engine SHALL log a performance warning
6. WHEN the system encounters an unexpected exception, THE Analytics_Engine SHALL log the full stack trace and continue operation

### Requirement 15: Performance Optimization

**User Story:** As a system administrator, I want the system to operate efficiently, so that it can process high-resolution video streams without lag.

#### Acceptance Criteria

1. THE Analytics_Engine SHALL process analytics for a frame with up to 50 detections within 100 milliseconds
2. THE Analytics_Engine SHALL maintain memory usage below 2GB during normal operation
3. WHEN querying historical data, THE Analytics_Database SHALL use prepared statements and query caching
4. THE Heatmap_Visualizer SHALL generate a heatmap for 24 hours of data within 10 seconds
5. THE Dashboard_UI SHALL render visualizations with up to 10,000 data points without lag
6. THE Analytics_Engine SHALL cache zone geometries and limits to avoid repeated calculations

### Requirement 16: Integration with Existing System

**User Story:** As a system integrator, I want the analytics dashboard to integrate seamlessly with the existing Crowd Intelligence System, so that users have a unified experience.

#### Acceptance Criteria

1. THE Analytics_Engine SHALL accept detections from the existing PersonDetector class without modification
2. THE Analytics_Engine SHALL use zone definitions from the existing ZoneManager class
3. THE Analytics_Database SHALL extend the existing database schema without breaking existing functionality
4. THE Dashboard_UI SHALL be accessible via a separate port from the main GUI
5. WHEN the main system is stopped, THE Analytics_Engine SHALL complete processing of buffered data before shutdown
6. THE Analytics_Engine SHALL read configuration from the existing config.json file

### Requirement 17: Temporal Heatmap Animation

**User Story:** As a security analyst, I want to view animated heatmaps showing crowd density changes over time, so that I can understand temporal patterns visually.

#### Acceptance Criteria

1. WHEN a user requests a temporal heatmap, THE Heatmap_Visualizer SHALL generate a sequence of heatmaps for the time range
2. THE Heatmap_Visualizer SHALL support time intervals from 1 minute to 1 hour between frames
3. WHEN generating animation frames, THE Heatmap_Visualizer SHALL maintain consistent color scaling across all frames
4. THE Heatmap_Visualizer SHALL overlay timestamps on each animation frame
5. THE Heatmap_Visualizer SHALL export temporal heatmaps as MP4 video or animated GIF
6. THE temporal heatmap animation SHALL play at a configurable frame rate between 1 and 30 FPS

### Requirement 18: Bottleneck Detection

**User Story:** As a facility manager, I want the system to automatically detect bottlenecks, so that I can address congestion issues proactively.

#### Acceptance Criteria

1. WHEN analyzing flow patterns, THE Flow_Analyzer SHALL identify bottlenecks as locations with density above 0.7 and speed below 50% of average
2. WHEN a bottleneck is detected, THE Flow_Analyzer SHALL record the zone ID, severity level, and average speed
3. THE Flow_Analyzer SHALL calculate a severity score from 0 to 1 based on density and speed
4. THE Flow_Analyzer SHALL rank bottlenecks by severity score in descending order
5. WHEN displaying bottlenecks, THE Dashboard_UI SHALL highlight affected zones on the video frame
6. THE Flow_Analyzer SHALL track bottleneck duration and frequency over time

### Requirement 19: Comparative Analysis

**User Story:** As a business analyst, I want to compare analytics between different time periods, so that I can measure the impact of changes and interventions.

#### Acceptance Criteria

1. WHEN a user selects two time periods, THE Trend_Reporter SHALL calculate metrics for both periods
2. THE Trend_Reporter SHALL compute percentage change for all numeric metrics
3. WHEN comparing periods, THE Trend_Reporter SHALL identify metrics with statistically significant differences
4. THE Trend_Reporter SHALL generate side-by-side visualizations for the two periods
5. THE Trend_Reporter SHALL highlight metrics that improved, worsened, or remained stable
6. WHEN periods have different durations, THE Trend_Reporter SHALL normalize metrics to per-day or per-hour rates

### Requirement 20: Alert Level Time Distribution

**User Story:** As a safety officer, I want to know how much time each zone spends in different alert levels, so that I can assess safety compliance and risk.

#### Acceptance Criteria

1. WHEN calculating zone statistics, THE Analytics_Database SHALL track cumulative time in GREEN, YELLOW, RED, and BLACK levels
2. THE Analytics_Database SHALL calculate the percentage of total time spent in each level
3. WHEN a zone transitions between levels, THE Analytics_Database SHALL record the transition timestamp
4. THE Analytics_Database SHALL ensure the sum of time in all levels equals the total time range
5. THE Dashboard_UI SHALL display alert level distribution as a stacked bar chart or pie chart
6. THE Trend_Reporter SHALL identify zones that frequently exceed safe limits

