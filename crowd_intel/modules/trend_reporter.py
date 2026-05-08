"""
Trend Reporter Module
Generates historical trend reports and comparative analysis
"""
import numpy as np
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class TrendReport:
    """Represents a trend report for a time period"""
    period_type: str  # 'daily', 'weekly', 'monthly'
    start_time: datetime
    end_time: datetime
    metrics: Dict[str, Any] = field(default_factory=dict)
    trends: Dict[str, Dict[str, float]] = field(default_factory=dict)
    anomalies: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/export"""
        return {
            'period_type': self.period_type,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat(),
            'metrics': self.metrics,
            'trends': self.trends,
            'anomalies': self.anomalies
        }


@dataclass
class ComparisonResult:
    """Represents comparison between two time periods"""
    period1_start: datetime
    period1_end: datetime
    period2_start: datetime
    period2_end: datetime
    metric_changes: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    significant_differences: List[str] = field(default_factory=list)
    normalized_metrics: Dict[str, Dict[str, float]] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/export"""
        return {
            'period1': {
                'start': self.period1_start.isoformat(),
                'end': self.period1_end.isoformat()
            },
            'period2': {
                'start': self.period2_start.isoformat(),
                'end': self.period2_end.isoformat()
            },
            'metric_changes': self.metric_changes,
            'significant_differences': self.significant_differences,
            'normalized_metrics': self.normalized_metrics
        }


class TrendReporter:
    """Generates historical trend reports and comparative analysis"""
    
    def __init__(self, analytics_database):
        """
        Initialize trend reporter
        
        Args:
            analytics_database: AnalyticsDatabase instance for querying data
        """
        self.db = analytics_database
        logger.info("✓ Trend Reporter initialized")
    
    def generate_daily_report(self, date: datetime) -> Optional[TrendReport]:
        """
        Generate trend report for a single day
        
        Args:
            date: Date to generate report for
            
        Returns:
            TrendReport object or None if no data available
        """
        # Define time range for the day
        start_time = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(days=1)
        
        logger.info(f"Generating daily report for {date.strftime('%Y-%m-%d')}")
        
        # Query frame data
        frames = self.db.query_frames_by_time_range(start_time, end_time)
        
        if not frames:
            logger.warning(f"No data available for {date.strftime('%Y-%m-%d')}")
            return None
        
        # Calculate metrics
        metrics = self._calculate_metrics(frames)
        
        # Calculate trends
        trends = self._calculate_trends(frames)
        
        # Identify anomalies
        anomalies = self._identify_anomalies(frames, trends)
        
        report = TrendReport(
            period_type='daily',
            start_time=start_time,
            end_time=end_time,
            metrics=metrics,
            trends=trends,
            anomalies=anomalies
        )
        
        logger.info(f"✓ Daily report generated: {len(frames)} frames, "
                   f"{len(anomalies)} anomalies detected")
        
        return report
    
    def generate_weekly_report(self, start_date: datetime) -> Optional[TrendReport]:
        """
        Generate trend report for a 7-day week
        
        Args:
            start_date: Start date of the week (typically Monday)
            
        Returns:
            TrendReport object or None if no data available
        """
        # Define time range for the week
        start_time = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(days=7)
        
        logger.info(f"Generating weekly report for {start_time.strftime('%Y-%m-%d')} "
                   f"to {end_time.strftime('%Y-%m-%d')}")
        
        # Query frame data
        frames = self.db.query_frames_by_time_range(start_time, end_time)
        
        if not frames:
            logger.warning(f"No data available for week starting {start_date.strftime('%Y-%m-%d')}")
            return None
        
        # Calculate metrics
        metrics = self._calculate_metrics(frames)
        
        # Calculate trends
        trends = self._calculate_trends(frames)
        
        # Identify anomalies
        anomalies = self._identify_anomalies(frames, trends)
        
        report = TrendReport(
            period_type='weekly',
            start_time=start_time,
            end_time=end_time,
            metrics=metrics,
            trends=trends,
            anomalies=anomalies
        )
        
        logger.info(f"✓ Weekly report generated: {len(frames)} frames, "
                   f"{len(anomalies)} anomalies detected")
        
        return report
    
    def generate_monthly_report(self, year: int, month: int) -> Optional[TrendReport]:
        """
        Generate trend report for a calendar month
        
        Args:
            year: Year (e.g., 2024)
            month: Month (1-12)
            
        Returns:
            TrendReport object or None if no data available
        """
        # Validate month
        if not 1 <= month <= 12:
            logger.error(f"Invalid month: {month}. Must be 1-12")
            return None
        
        # Define time range for the month
        start_time = datetime(year, month, 1, 0, 0, 0)
        
        # Calculate end of month
        if month == 12:
            end_time = datetime(year + 1, 1, 1, 0, 0, 0)
        else:
            end_time = datetime(year, month + 1, 1, 0, 0, 0)
        
        logger.info(f"Generating monthly report for {start_time.strftime('%B %Y')}")
        
        # Query frame data
        frames = self.db.query_frames_by_time_range(start_time, end_time)
        
        if not frames:
            logger.warning(f"No data available for {start_time.strftime('%B %Y')}")
            return None
        
        # Calculate metrics
        metrics = self._calculate_metrics(frames)
        
        # Calculate trends
        trends = self._calculate_trends(frames)
        
        # Identify anomalies
        anomalies = self._identify_anomalies(frames, trends)
        
        report = TrendReport(
            period_type='monthly',
            start_time=start_time,
            end_time=end_time,
            metrics=metrics,
            trends=trends,
            anomalies=anomalies
        )
        
        logger.info(f"✓ Monthly report generated: {len(frames)} frames, "
                   f"{len(anomalies)} anomalies detected")
        
        return report
    
    def compare_periods(self, period1_start: datetime, period1_end: datetime,
                       period2_start: datetime, period2_end: datetime) -> Optional[ComparisonResult]:
        """
        Compare analytics between two time periods
        
        Args:
            period1_start: Start of first period
            period1_end: End of first period
            period2_start: Start of second period
            period2_end: End of second period
            
        Returns:
            ComparisonResult object or None if insufficient data
        """
        logger.info(f"Comparing periods: "
                   f"{period1_start.strftime('%Y-%m-%d')} to {period1_end.strftime('%Y-%m-%d')} vs "
                   f"{period2_start.strftime('%Y-%m-%d')} to {period2_end.strftime('%Y-%m-%d')}")
        
        # Validate time ranges
        if period1_start >= period1_end:
            logger.error("Period 1 start must be before end")
            return None
        
        if period2_start >= period2_end:
            logger.error("Period 2 start must be before end")
            return None
        
        # Query data for both periods
        frames1 = self.db.query_frames_by_time_range(period1_start, period1_end)
        frames2 = self.db.query_frames_by_time_range(period2_start, period2_end)
        
        if not frames1 or not frames2:
            logger.warning("Insufficient data for comparison")
            return None
        
        # Calculate metrics for both periods
        metrics1 = self._calculate_metrics(frames1)
        metrics2 = self._calculate_metrics(frames2)
        
        # Calculate period durations for normalization
        duration1 = (period1_end - period1_start).total_seconds() / 3600  # hours
        duration2 = (period2_end - period2_start).total_seconds() / 3600  # hours
        
        # Calculate metric changes and percentage changes
        metric_changes = {}
        significant_differences = []
        normalized_metrics = {}
        
        for metric_name in metrics1.keys():
            if metric_name in metrics2:
                value1 = metrics1[metric_name]
                value2 = metrics2[metric_name]
                
                # Skip non-numeric metrics
                if not isinstance(value1, (int, float)) or not isinstance(value2, (int, float)):
                    continue
                
                # Calculate absolute and percentage change
                absolute_change = value2 - value1
                
                if value1 != 0:
                    percentage_change = (absolute_change / value1) * 100
                else:
                    percentage_change = float('inf') if value2 != 0 else 0.0
                
                metric_changes[metric_name] = {
                    'period1_value': value1,
                    'period2_value': value2,
                    'absolute_change': absolute_change,
                    'percentage_change': percentage_change,
                    'direction': 'increase' if absolute_change > 0 else 'decrease' if absolute_change < 0 else 'stable'
                }
                
                # Normalize metrics by duration (per hour)
                normalized_metrics[metric_name] = {
                    'period1_per_hour': value1 / duration1 if duration1 > 0 else 0,
                    'period2_per_hour': value2 / duration2 if duration2 > 0 else 0
                }
                
                # Identify significant differences (>20% change)
                if abs(percentage_change) > 20 and percentage_change != float('inf'):
                    significant_differences.append(metric_name)
        
        result = ComparisonResult(
            period1_start=period1_start,
            period1_end=period1_end,
            period2_start=period2_start,
            period2_end=period2_end,
            metric_changes=metric_changes,
            significant_differences=significant_differences,
            normalized_metrics=normalized_metrics
        )
        
        logger.info(f"✓ Comparison complete: {len(metric_changes)} metrics compared, "
                   f"{len(significant_differences)} significant differences found")
        
        return result
    
    def _calculate_metrics(self, frames: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate aggregate metrics from frame data
        
        Args:
            frames: List of frame dictionaries from database
            
        Returns:
            Dictionary of calculated metrics
        """
        if not frames:
            return {}
        
        # Extract counts
        total_counts = [frame['total_count'] for frame in frames]
        
        # Calculate basic statistics
        metrics = {
            'total_frames': len(frames),
            'total_detections': sum(total_counts),
            'average_count': float(np.mean(total_counts)),
            'median_count': float(np.median(total_counts)),
            'std_dev_count': float(np.std(total_counts)),
            'min_count': int(np.min(total_counts)),
            'max_count': int(np.max(total_counts)),
            'percentile_25': float(np.percentile(total_counts, 25)),
            'percentile_50': float(np.percentile(total_counts, 50)),
            'percentile_75': float(np.percentile(total_counts, 75)),
            'percentile_90': float(np.percentile(total_counts, 90)),
            'percentile_95': float(np.percentile(total_counts, 95))
        }
        
        # Calculate zone-specific metrics if available
        zone_metrics = {}
        for frame in frames:
            zone_counts = frame.get('zone_counts', {})
            for zone_id, count in zone_counts.items():
                if zone_id not in zone_metrics:
                    zone_metrics[zone_id] = []
                zone_metrics[zone_id].append(count)
        
        for zone_id, counts in zone_metrics.items():
            metrics[f'zone_{zone_id}_avg'] = float(np.mean(counts))
            metrics[f'zone_{zone_id}_max'] = int(np.max(counts))
        
        return metrics
    
    def _calculate_trends(self, frames: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
        """
        Calculate statistical trends from frame data
        
        Args:
            frames: List of frame dictionaries from database
            
        Returns:
            Dictionary of trend statistics for each metric
        """
        if not frames:
            return {}
        
        # Extract counts
        total_counts = [frame['total_count'] for frame in frames]
        
        # Calculate trend statistics
        trends = {
            'total_count': {
                'mean': float(np.mean(total_counts)),
                'median': float(np.median(total_counts)),
                'std_dev': float(np.std(total_counts)),
                'min': float(np.min(total_counts)),
                'max': float(np.max(total_counts)),
                'range': float(np.max(total_counts) - np.min(total_counts)),
                'variance': float(np.var(total_counts))
            }
        }
        
        return trends
    
    def _identify_anomalies(self, frames: List[Dict[str, Any]], 
                           trends: Dict[str, Dict[str, float]]) -> List[Dict[str, Any]]:
        """
        Identify anomalies as data points exceeding 2 standard deviations from mean
        
        Args:
            frames: List of frame dictionaries from database
            trends: Trend statistics calculated from frames
            
        Returns:
            List of anomaly dictionaries
        """
        if not frames or not trends:
            return []
        
        anomalies = []
        
        # Get mean and std dev for total count
        if 'total_count' in trends:
            mean = trends['total_count']['mean']
            std_dev = trends['total_count']['std_dev']
            
            # Calculate threshold (2 standard deviations)
            upper_threshold = mean + (2 * std_dev)
            lower_threshold = mean - (2 * std_dev)
            
            # Identify anomalous frames
            for frame in frames:
                count = frame['total_count']
                
                if count > upper_threshold:
                    anomalies.append({
                        'timestamp': frame['timestamp'],
                        'frame_id': frame['frame_id'],
                        'metric': 'total_count',
                        'value': count,
                        'expected_range': (lower_threshold, upper_threshold),
                        'deviation': (count - mean) / std_dev if std_dev > 0 else 0,
                        'type': 'high'
                    })
                elif count < lower_threshold and lower_threshold >= 0:
                    anomalies.append({
                        'timestamp': frame['timestamp'],
                        'frame_id': frame['frame_id'],
                        'metric': 'total_count',
                        'value': count,
                        'expected_range': (lower_threshold, upper_threshold),
                        'deviation': (count - mean) / std_dev if std_dev > 0 else 0,
                        'type': 'low'
                    })
        
        return anomalies


if __name__ == "__main__":
    # Test trend reporter
    print("Testing Trend Reporter...")
    
    from analytics_database import AnalyticsDatabase
    
    # Initialize database
    db = AnalyticsDatabase("../database/test_trends.db")
    
    # Initialize reporter
    reporter = TrendReporter(db)
    
    # Test daily report
    today = datetime.now()
    daily_report = reporter.generate_daily_report(today)
    
    if daily_report:
        print(f"✓ Daily report generated for {today.strftime('%Y-%m-%d')}")
        print(f"  Metrics: {len(daily_report.metrics)}")
        print(f"  Anomalies: {len(daily_report.anomalies)}")
    else:
        print("  No data available for today")
    
    print("\n✓ Trend Reporter test complete")
