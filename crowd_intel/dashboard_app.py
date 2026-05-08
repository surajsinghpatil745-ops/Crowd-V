"""
Advanced Analytics Dashboard - Streamlit Application

This module provides an interactive web-based dashboard for viewing crowd analytics,
including real-time monitoring, historical analysis, heatmaps, flow patterns, zone
statistics, and data export functionality.

Author: Crowd Intelligence System
Date: 2026-05-02
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, date
from typing import Dict, List, Tuple, Optional, Any
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from crowd_intel.modules.analytics_database import AnalyticsDatabase
from crowd_intel.modules.analytics_engine import AnalyticsEngine
from crowd_intel.modules.heatmap_visualizer import HeatmapVisualizer
from crowd_intel.modules.flow_analyzer import FlowPatternAnalyzer
from crowd_intel.modules.trend_reporter import TrendReporter
from crowd_intel.modules.report_generator import ReportGenerator


class AnalyticsDashboard:
    """Main dashboard UI controller for analytics visualization"""
    
    def __init__(self, db_path: str = "crowd_intel/database/analytics.db"):
        """
        Initialize dashboard with database connection
        
        Args:
            db_path: Path to analytics database
        """
        self.db = AnalyticsDatabase(db_path)
        self.visualizer = HeatmapVisualizer()
        self.flow_analyzer = FlowPatternAnalyzer()
        self.trend_reporter = TrendReporter(self.db)
        self.report_generator = ReportGenerator(output_dir="reports")
        
        # Initialize session state
        if 'selected_view' not in st.session_state:
            st.session_state.selected_view = 'Real-time'
        if 'date_range' not in st.session_state:
            st.session_state.date_range = (
                datetime.now() - timedelta(days=1),
                datetime.now()
            )
    
    def render_sidebar(self) -> str:
        """
        Render sidebar navigation and controls
        
        Returns:
            Selected view name
        """
        st.sidebar.title("📊 Analytics Dashboard")
        st.sidebar.markdown("---")
        
        # View selection
        view = st.sidebar.radio(
            "Select View",
            [
                "Real-time",
                "Historical",
                "Heatmaps",
                "Flow Analysis",
                "Zone Analytics",
                "Export"
            ],
            index=0
        )
        
        st.sidebar.markdown("---")
        
        # Database statistics
        st.sidebar.subheader("Database Info")
        db_stats = self.db.get_database_statistics()
        
        st.sidebar.metric("Total Frames", db_stats.get('total_frames', 0))
        st.sidebar.metric("Total Tracks", db_stats.get('total_tracks', 0))
        
        if db_stats.get('date_range'):
            start_date, end_date = db_stats['date_range']
            st.sidebar.text(f"Data Range:")
            st.sidebar.text(f"{start_date.strftime('%Y-%m-%d')}")
            st.sidebar.text(f"to {end_date.strftime('%Y-%m-%d')}")
        
        return view
    
    def handle_date_range_selection(self) -> Tuple[datetime, datetime]:
        """
        Handle user date range selection with validation
        
        Returns:
            Tuple of (start_datetime, end_datetime)
        """
        st.subheader("📅 Date Range Selection")
        
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input(
                "Start Date",
                value=datetime.now().date() - timedelta(days=1),
                max_value=datetime.now().date()
            )
            start_time = st.time_input("Start Time", value=datetime.min.time())
        
        with col2:
            end_date = st.date_input(
                "End Date",
                value=datetime.now().date(),
                max_value=datetime.now().date()
            )
            end_time = st.time_input("End Time", value=datetime.now().time())
        
        # Combine date and time
        start_datetime = datetime.combine(start_date, start_time)
        end_datetime = datetime.combine(end_date, end_time)
        
        # Validate date range
        if start_datetime >= end_datetime:
            st.error("❌ Start date/time must be before end date/time")
            # Return default valid range
            return (
                datetime.now() - timedelta(days=1),
                datetime.now()
            )
        
        # Check if range is too large (> 90 days)
        if (end_datetime - start_datetime).days > 90:
            st.warning("⚠️ Large date range selected. Query may take longer.")
        
        return start_datetime, end_datetime
    
    def render_realtime_view(self) -> None:
        """Render real-time analytics view"""
        st.title("🔴 Real-time Analytics")
        st.markdown("Live monitoring of crowd analytics and detection metrics")
        
        # Get latest analytics data (last 5 minutes)
        end_time = datetime.now()
        start_time = end_time - timedelta(minutes=5)
        
        with st.spinner("Loading real-time data..."):
            # Query recent data
            recent_data = self.db.query_time_range(
                start_time,
                end_time,
                metrics=['total_count', 'zone_counts', 'zone_levels']
            )
        
        if recent_data.empty:
            st.warning("⚠️ No real-time data available. System may not be running.")
            st.info("💡 Start the main application to begin collecting analytics data.")
            return
        
        # Display current metrics
        st.subheader("Current Metrics")
        
        # Get latest frame data
        latest = recent_data.iloc[-1]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Count",
                int(latest['total_count']),
                delta=None
            )
        
        with col2:
            # Calculate average over last 5 minutes
            avg_count = recent_data['total_count'].mean()
            st.metric(
                "5-Min Average",
                f"{avg_count:.1f}",
                delta=None
            )
        
        with col3:
            # Peak count in last 5 minutes
            peak_count = recent_data['total_count'].max()
            st.metric(
                "5-Min Peak",
                int(peak_count),
                delta=None
            )
        
        with col4:
            # Data freshness
            latest_time = pd.to_datetime(latest['timestamp'])
            seconds_ago = (datetime.now() - latest_time).total_seconds()
            st.metric(
                "Last Update",
                f"{int(seconds_ago)}s ago",
                delta=None
            )
        
        # Real-time count chart
        st.subheader("Count Trend (Last 5 Minutes)")
        
        fig = px.line(
            recent_data,
            x='timestamp',
            y='total_count',
            title='Person Count Over Time',
            labels={'total_count': 'Count', 'timestamp': 'Time'}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        
        # Zone breakdown
        st.subheader("Zone Breakdown")
        
        # Parse zone counts from latest frame
        zone_counts = eval(latest['zone_counts']) if isinstance(latest['zone_counts'], str) else latest['zone_counts']
        zone_levels = eval(latest['zone_levels']) if isinstance(latest['zone_levels'], str) else latest['zone_levels']
        
        if zone_counts:
            zone_df = pd.DataFrame([
                {
                    'Zone': zone_id,
                    'Count': count,
                    'Level': zone_levels.get(zone_id, 'UNKNOWN')
                }
                for zone_id, count in zone_counts.items()
            ])
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Zone counts bar chart
                fig = px.bar(
                    zone_df,
                    x='Zone',
                    y='Count',
                    color='Level',
                    title='Current Zone Counts',
                    color_discrete_map={
                        'GREEN': '#4CAF50',
                        'YELLOW': '#FFC107',
                        'RED': '#F44336',
                        'BLACK': '#000000'
                    }
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Zone table
                st.dataframe(
                    zone_df,
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.info("No zone data available")
        
        # Auto-refresh option
        st.markdown("---")
        auto_refresh = st.checkbox("Auto-refresh (every 5 seconds)", value=False)
        
        if auto_refresh:
            st.rerun()
    
    def render_historical_view(self) -> None:
        """Render historical analysis view"""
        st.title("📈 Historical Analysis")
        st.markdown("Analyze trends and patterns over time")
        
        # Date range selection
        start_time, end_time = self.handle_date_range_selection()
        
        if st.button("🔍 Analyze", type="primary"):
            with st.spinner("Analyzing historical data..."):
                # Query historical data
                data = self.db.query_time_range(
                    start_time,
                    end_time,
                    metrics=['total_count', 'zone_counts']
                )
                
                if data.empty:
                    st.warning("⚠️ No data found for selected date range")
                    return
                
                # Summary statistics
                st.subheader("Summary Statistics")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Frames", len(data))
                
                with col2:
                    st.metric("Average Count", f"{data['total_count'].mean():.1f}")
                
                with col3:
                    st.metric("Peak Count", int(data['total_count'].max()))
                
                with col4:
                    st.metric("Min Count", int(data['total_count'].min()))
                
                # Time series chart
                st.subheader("Count Over Time")
                
                fig = px.line(
                    data,
                    x='timestamp',
                    y='total_count',
                    title=f'Person Count: {start_time.strftime("%Y-%m-%d")} to {end_time.strftime("%Y-%m-%d")}',
                    labels={'total_count': 'Count', 'timestamp': 'Time'}
                )
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)
                
                # Distribution analysis
                st.subheader("Distribution Analysis")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Histogram
                    fig = px.histogram(
                        data,
                        x='total_count',
                        nbins=30,
                        title='Count Distribution',
                        labels={'total_count': 'Count'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Box plot
                    fig = px.box(
                        data,
                        y='total_count',
                        title='Count Statistics',
                        labels={'total_count': 'Count'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                # Peak periods
                st.subheader("Peak Periods")
                
                peaks = self.db.get_peak_periods((start_time, end_time))
                
                if peaks:
                    peaks_df = pd.DataFrame(peaks)
                    st.dataframe(
                        peaks_df[['start_time', 'end_time', 'peak_count', 'average_count', 'confidence']],
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("No significant peak periods detected")
    
    def render_heatmap_view(self) -> None:
        """Render heatmap visualization view"""
        st.title("🔥 Heatmap Visualization")
        st.markdown("Visualize crowd density distribution over time and space")
        
        # Date range selection
        start_time, end_time = self.handle_date_range_selection()
        
        # Heatmap settings
        st.subheader("Heatmap Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            colormap = st.selectbox(
                "Color Scheme",
                ['hot', 'jet', 'viridis', 'plasma', 'inferno'],
                index=0
            )
        
        with col2:
            grid_resolution = st.selectbox(
                "Grid Resolution",
                ['Low (12x16)', 'Medium (24x32)', 'High (48x64)'],
                index=1
            )
        
        # Parse grid resolution
        grid_map = {
            'Low (12x16)': (12, 16),
            'Medium (24x32)': (24, 32),
            'High (48x64)': (48, 64)
        }
        grid_size = grid_map[grid_resolution]
        
        if st.button("🔥 Generate Heatmap", type="primary"):
            with st.spinner("Generating heatmap..."):
                # Query spatial density data
                density_data = self.db.aggregate_spatial_density(
                    start_time,
                    end_time,
                    grid_size
                )
                
                if density_data is None or density_data.size == 0:
                    st.warning("⚠️ No spatial density data found for selected range")
                    return
                
                # Generate heatmap
                heatmap = self.visualizer.generate_heatmap(
                    density_data,
                    frame_shape=(480, 640),
                    colormap=colormap
                )
                
                # Display heatmap
                st.subheader("Density Heatmap")
                st.image(heatmap, channels="BGR", use_column_width=True)
                
                # Heatmap statistics
                st.subheader("Heatmap Statistics")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Max Density", f"{density_data.max():.2f}")
                
                with col2:
                    st.metric("Mean Density", f"{density_data.mean():.2f}")
                
                with col3:
                    st.metric("Total Detections", f"{density_data.sum():.0f}")
                
                # Export option
                st.markdown("---")
                if st.button("💾 Export Heatmap"):
                    output_path = f"reports/heatmap_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    success = self.visualizer.export_heatmap_image(
                        heatmap,
                        output_path,
                        include_legend=True,
                        colormap=colormap
                    )
                    
                    if success:
                        st.success(f"✅ Heatmap exported to {output_path}")
                    else:
                        st.error("❌ Failed to export heatmap")
    
    def render_flow_view(self) -> None:
        """Render flow pattern analysis view"""
        st.title("🔀 Flow Pattern Analysis")
        st.markdown("Analyze movement patterns and zone transitions")
        
        # Date range selection
        start_time, end_time = self.handle_date_range_selection()
        
        if st.button("🔍 Analyze Flow", type="primary"):
            with st.spinner("Analyzing flow patterns..."):
                # Query tracks from database
                tracks_data = self.db.query_tracks(start_time, end_time)
                
                if not tracks_data:
                    st.warning("⚠️ No track data found for selected range")
                    return
                
                # Analyze flow patterns
                flow_metrics = self.flow_analyzer.analyze_trajectories(tracks_data)
                
                if not flow_metrics.transition_matrix:
                    st.warning("⚠️ No flow data found for selected range")
                    return
                
                # Zone transitions
                st.subheader("Zone Transitions")
                
                # Get top transitions
                top_transitions = flow_metrics.get_top_transitions(n=10)
                
                if top_transitions:
                    transitions_df = pd.DataFrame([
                        {
                            'From Zone': from_zone,
                            'To Zone': to_zone,
                            'Count': count,
                            'Probability': f"{flow_metrics.transition_probabilities.get((from_zone, to_zone), 0):.1%}"
                        }
                        for from_zone, to_zone, count in top_transitions
                    ])
                    
                    st.dataframe(
                        transitions_df,
                        use_container_width=True,
                        hide_index=True
                    )
                    
                    # Transition visualization
                    fig = px.bar(
                        transitions_df,
                        x='From Zone',
                        y='Count',
                        color='To Zone',
                        title='Top Zone Transitions',
                        labels={'Count': 'Transition Count'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No zone transitions detected")
                
                # Average speeds
                st.subheader("Average Speeds by Zone")
                
                if flow_metrics.average_speeds:
                    speeds_df = pd.DataFrame([
                        {'Zone': zone_id, 'Speed (px/s)': speed}
                        for zone_id, speed in flow_metrics.average_speeds.items()
                    ])
                    
                    fig = px.bar(
                        speeds_df,
                        x='Zone',
                        y='Speed (px/s)',
                        title='Average Movement Speed by Zone',
                        color='Speed (px/s)',
                        color_continuous_scale='Viridis'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No speed data available")
                
                # Bottlenecks
                st.subheader("Detected Bottlenecks")
                
                bottlenecks = self.flow_analyzer.identify_bottlenecks(flow_metrics)
                
                if bottlenecks:
                    bottlenecks_df = pd.DataFrame(bottlenecks)
                    st.dataframe(
                        bottlenecks_df,
                        use_container_width=True,
                        hide_index=True
                    )
                    
                    st.warning(f"⚠️ {len(bottlenecks)} bottleneck(s) detected")
                else:
                    st.success("✅ No bottlenecks detected")
    
    def render_zone_analytics_view(self) -> None:
        """Render per-zone analytics view"""
        st.title("📍 Zone Analytics")
        st.markdown("Detailed statistics for each monitored zone")
        
        # Date range selection
        start_time, end_time = self.handle_date_range_selection()
        
        # Get available zones
        db_stats = self.db.get_database_statistics()
        available_zones = db_stats.get('zones', [])
        
        if not available_zones:
            st.warning("⚠️ No zones found in database")
            return
        
        # Zone selection
        selected_zone = st.selectbox(
            "Select Zone",
            available_zones,
            index=0
        )
        
        if st.button("📊 Analyze Zone", type="primary"):
            with st.spinner(f"Analyzing zone {selected_zone}..."):
                # Calculate zone statistics
                zone_stats_dict = self.db.calculate_zone_statistics(
                    selected_zone,
                    selected_zone,  # Use zone_id as name for now
                    start_time,
                    end_time
                )
                
                if zone_stats_dict is None:
                    st.warning(f"⚠️ No data found for zone {selected_zone}")
                    return
                
                # Display statistics
                st.subheader(f"Statistics for {zone_stats_dict['zone_name']}")
                
                # Count statistics
                st.markdown("### Count Statistics")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Persons", zone_stats_dict['total_persons'])
                
                with col2:
                    st.metric("Average Count", f"{zone_stats_dict['average_count']:.1f}")
                
                with col3:
                    st.metric("Peak Count", zone_stats_dict['peak_count'])
                
                with col4:
                    peak_time = zone_stats_dict['peak_time']
                    if peak_time:
                        if isinstance(peak_time, str):
                            peak_time = datetime.fromisoformat(peak_time)
                        peak_time_str = peak_time.strftime("%H:%M:%S")
                    else:
                        peak_time_str = "N/A"
                    st.metric("Peak Time", peak_time_str)
                
                # Dwell time statistics
                st.markdown("### Dwell Time Statistics")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Average Dwell", f"{zone_stats_dict['average_dwell_time']:.1f}s")
                
                with col2:
                    st.metric("Max Dwell", f"{zone_stats_dict['max_dwell_time']:.1f}s")
                
                with col3:
                    st.metric("Min Dwell", f"{zone_stats_dict['min_dwell_time']:.1f}s")
                
                # Alert level distribution
                st.markdown("### Alert Level Distribution")
                
                # Calculate percentages
                total_time = (zone_stats_dict['time_in_green'] + 
                            zone_stats_dict['time_in_yellow'] + 
                            zone_stats_dict['time_in_red'] + 
                            zone_stats_dict['time_in_black'])
                
                if total_time > 0:
                    level_percentages = {
                        'GREEN': (zone_stats_dict['time_in_green'] / total_time) * 100,
                        'YELLOW': (zone_stats_dict['time_in_yellow'] / total_time) * 100,
                        'RED': (zone_stats_dict['time_in_red'] / total_time) * 100,
                        'BLACK': (zone_stats_dict['time_in_black'] / total_time) * 100
                    }
                    
                    levels_df = pd.DataFrame([
                        {'Level': level, 'Percentage': pct}
                        for level, pct in level_percentages.items()
                        if pct > 0
                    ])
                    
                    if not levels_df.empty:
                        fig = px.pie(
                            levels_df,
                            values='Percentage',
                            names='Level',
                            title='Time in Each Alert Level',
                            color='Level',
                            color_discrete_map={
                                'GREEN': '#4CAF50',
                                'YELLOW': '#FFC107',
                                'RED': '#F44336',
                                'BLACK': '#000000'
                            }
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No alert level data available")
                else:
                    st.info("No alert level data available")
                
                # Flow statistics
                st.markdown("### Flow Statistics")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Entries", zone_stats_dict['entries'])
                
                with col2:
                    st.metric("Exits", zone_stats_dict['exits'])
                
                with col3:
                    net_flow = zone_stats_dict['net_flow']
                    net_flow_delta = "+" if net_flow >= 0 else ""
                    st.metric("Net Flow", f"{net_flow_delta}{net_flow}")
    
    def render_export_view(self) -> None:
        """Render export and reporting view"""
        st.title("📥 Export & Reports")
        st.markdown("Generate and download analytics reports")
        
        # Date range selection
        start_time, end_time = self.handle_date_range_selection()
        
        # Export format selection
        st.subheader("Export Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            export_format = st.selectbox(
                "Export Format",
                ['PDF', 'CSV', 'Excel'],
                index=0
            )
        
        with col2:
            report_type = st.selectbox(
                "Report Type",
                ['Summary', 'Detailed', 'Zone Statistics', 'Flow Analysis'],
                index=0
            )
        
        # Generate report
        if st.button("📄 Generate Report", type="primary"):
            with st.spinner("Generating report..."):
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                
                try:
                    if export_format == 'PDF':
                        output_path = f"reports/report_{timestamp}.pdf"
                        success = self.report_generator.export_to_pdf(
                            None,  # Will be generated internally
                            output_path,
                            include_charts=True
                        )
                    
                    elif export_format == 'CSV':
                        output_path = f"reports/report_{timestamp}.csv"
                        # Query data for export
                        data = self.db.query_time_range(
                            start_time,
                            end_time,
                            metrics=['total_count', 'zone_counts', 'zone_levels']
                        )
                        success = self.report_generator.export_to_csv(
                            data,
                            output_path
                        )
                    
                    else:  # Excel
                        output_path = f"reports/report_{timestamp}.xlsx"
                        # Query data for export
                        data = self.db.query_time_range(
                            start_time,
                            end_time,
                            metrics=['total_count', 'zone_counts', 'zone_levels']
                        )
                        success = self.report_generator.export_to_excel(
                            {'Analytics': data},
                            output_path,
                            include_charts=True
                        )
                    
                    if success:
                        st.success(f"✅ Report generated: {output_path}")
                        
                        # Provide download button
                        if os.path.exists(output_path):
                            with open(output_path, 'rb') as f:
                                st.download_button(
                                    label="⬇️ Download Report",
                                    data=f,
                                    file_name=os.path.basename(output_path),
                                    mime='application/octet-stream'
                                )
                    else:
                        st.error("❌ Failed to generate report")
                
                except Exception as e:
                    st.error(f"❌ Error generating report: {str(e)}")
        
        # Quick export options
        st.markdown("---")
        st.subheader("Quick Export")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Export Current Data (CSV)"):
                try:
                    data = self.db.query_time_range(
                        start_time,
                        end_time,
                        metrics=['total_count', 'zone_counts']
                    )
                    output_path = f"reports/quick_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                    success = self.report_generator.export_to_csv(data, output_path)
                    
                    if success:
                        st.success(f"✅ Exported to {output_path}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        with col2:
            if st.button("📈 Export Zone Stats (Excel)"):
                st.info("Zone statistics export - Coming soon")
        
        with col3:
            if st.button("🔥 Export Heatmap (PNG)"):
                st.info("Heatmap export - Use Heatmap view")


def main():
    """Main application entry point"""
    
    # Page configuration
    st.set_page_config(
        page_title="Advanced Analytics Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
        <style>
        .main {
            padding: 0rem 1rem;
        }
        .stMetric {
            background-color: #f0f2f6;
            padding: 10px;
            border-radius: 5px;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Initialize dashboard
    try:
        dashboard = AnalyticsDashboard()
        
        # Render sidebar and get selected view
        selected_view = dashboard.render_sidebar()
        
        # Render selected view
        if selected_view == "Real-time":
            dashboard.render_realtime_view()
        elif selected_view == "Historical":
            dashboard.render_historical_view()
        elif selected_view == "Heatmaps":
            dashboard.render_heatmap_view()
        elif selected_view == "Flow Analysis":
            dashboard.render_flow_view()
        elif selected_view == "Zone Analytics":
            dashboard.render_zone_analytics_view()
        elif selected_view == "Export":
            dashboard.render_export_view()
    
    except Exception as e:
        st.error(f"❌ Error initializing dashboard: {str(e)}")
        st.exception(e)


if __name__ == "__main__":
    main()
