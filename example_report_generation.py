"""
Example: Report Generation Integration
Demonstrates how to use the Report Generator with analytics modules
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

# Add crowd_intel to path
sys.path.insert(0, str(Path(__file__).parent / 'crowd_intel'))

from modules.report_generator import ReportGenerator, quick_export
from modules.analytics_database import AnalyticsDatabase
from modules.trend_reporter import TrendReporter


def example_1_basic_csv_export():
    """Example 1: Basic CSV export of zone statistics"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic CSV Export")
    print("="*70)
    
    # Sample zone statistics data
    zone_stats = [
        {
            'zone_id': 'zone_1',
            'zone_name': 'Entrance',
            'total_persons': 450,
            'average_count': 15.2,
            'peak_count': 45,
            'average_dwell_time': 32.5
        },
        {
            'zone_id': 'zone_2',
            'zone_name': 'Main Hall',
            'total_persons': 680,
            'average_count': 22.7,
            'peak_count': 67,
            'average_dwell_time': 58.3
        },
        {
            'zone_id': 'zone_3',
            'zone_name': 'Exit',
            'total_persons': 420,
            'average_count': 14.0,
            'peak_count': 38,
            'average_dwell_time': 18.2
        }
    ]
    
    # Export using quick_export
    filepath = quick_export(zone_stats, "examples/zone_statistics.csv")
    
    if filepath:
        print(f"✓ Zone statistics exported to: examples/zone_statistics.csv")
        print(f"  Records: {len(zone_stats)}")
    else:
        print("✗ Export failed")


def example_2_excel_multi_sheet():
    """Example 2: Excel export with multiple sheets"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Multi-Sheet Excel Export")
    print("="*70)
    
    generator = ReportGenerator(output_dir="examples")
    
    # Create sample data for different sheets
    zone_data = pd.DataFrame({
        'Zone': ['Entrance', 'Main Hall', 'Exit'],
        'Total Count': [450, 680, 420],
        'Avg Dwell (s)': [32.5, 58.3, 18.2],
        'Peak Count': [45, 67, 38]
    })
    
    flow_data = pd.DataFrame({
        'From Zone': ['Entrance', 'Entrance', 'Main Hall'],
        'To Zone': ['Main Hall', 'Exit', 'Exit'],
        'Transitions': [380, 70, 590]
    })
    
    peak_times = pd.DataFrame({
        'Day': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
        'Peak Hour': ['14:00', '15:00', '14:30', '15:00', '14:00'],
        'Peak Count': [67, 72, 65, 70, 68]
    })
    
    # Export to Excel with multiple sheets
    sheets = {
        'Zone Statistics': zone_data,
        'Flow Patterns': flow_data,
        'Peak Times': peak_times
    }
    
    success = generator.export_to_excel(
        sheets,
        "examples/analytics_report.xlsx",
        include_charts=True
    )
    
    if success:
        print(f"✓ Multi-sheet Excel report created")
        print(f"  Sheets: {list(sheets.keys())}")
        print(f"  File: examples/analytics_report.xlsx")
    else:
        print("✗ Export failed")


def example_3_pdf_comprehensive_report():
    """Example 3: Comprehensive PDF report"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Comprehensive PDF Report")
    print("="*70)
    
    generator = ReportGenerator(output_dir="examples")
    
    # Prepare comprehensive report data
    report_data = {
        'title': 'Weekly Analytics Report',
        'generated_at': datetime.now(),
        'summary': {
            'Report Period': 'May 1-7, 2026',
            'Total Detections': 5420,
            'Peak Count': 87,
            'Average Count': 23.5,
            'Total Zones Monitored': 4,
            'Total Tracking Hours': 168,
            'Unique Tracks': 1250
        },
        'tables': {
            'Zone Performance': pd.DataFrame({
                'Zone': ['Entrance', 'Main Hall', 'Cafeteria', 'Exit'],
                'Total Count': [1200, 2100, 1500, 620],
                'Avg Dwell (s)': [32.5, 58.3, 125.7, 18.2],
                'Peak Count': [45, 87, 62, 38],
                'Alert Level': ['GREEN', 'YELLOW', 'GREEN', 'GREEN']
            }),
            'Daily Summary': pd.DataFrame({
                'Date': pd.date_range('2026-05-01', '2026-05-07'),
                'Total Count': [720, 780, 810, 750, 820, 690, 850],
                'Peak Count': [65, 72, 78, 70, 87, 62, 82],
                'Avg Dwell (s)': [45.2, 48.1, 52.3, 46.8, 55.2, 42.1, 51.7]
            })
        }
    }
    
    success = generator.export_to_pdf(
        report_data,
        "examples/weekly_report.pdf",
        include_charts=False
    )
    
    if success:
        print(f"✓ PDF report created")
        print(f"  Title: {report_data['title']}")
        print(f"  Tables: {len(report_data['tables'])}")
        print(f"  File: examples/weekly_report.pdf")
    else:
        print("✗ Export failed")


def example_4_summary_report_with_database():
    """Example 4: Generate summary report from database"""
    print("\n" + "="*70)
    print("EXAMPLE 4: Summary Report from Database")
    print("="*70)
    
    # Note: This example shows the pattern, but requires actual database data
    print("Pattern for generating reports from analytics database:")
    print()
    print("```python")
    print("# Initialize components")
    print("db = AnalyticsDatabase('database/analytics.db')")
    print("trend_reporter = TrendReporter(db)")
    print("report_generator = ReportGenerator('reports')")
    print()
    print("# Define date range")
    print("end_time = datetime.now()")
    print("start_time = end_time - timedelta(days=7)")
    print()
    print("# Generate trend report")
    print("trend_report = trend_reporter.generate_weekly_report(start_time.date())")
    print()
    print("# Prepare data for export")
    print("analytics_data = {")
    print("    'summary': trend_report.metrics,")
    print("    'tables': {")
    print("        'Trends': pd.DataFrame(trend_report.trends),")
    print("        'Anomalies': pd.DataFrame(trend_report.anomalies)")
    print("    }")
    print("}")
    print()
    print("# Generate comprehensive report")
    print("filepath = report_generator.create_summary_report(")
    print("    (start_time, end_time),")
    print("    analytics_data,")
    print("    format='pdf'")
    print(")")
    print("```")
    print()
    print("✓ Pattern demonstrated")


def example_5_flow_metrics_export():
    """Example 5: Export flow metrics in multiple formats"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Flow Metrics Export")
    print("="*70)
    
    generator = ReportGenerator(output_dir="examples")
    
    # Sample flow metrics data
    flow_metrics = {
        'time_range': {
            'start': '2026-05-01T00:00:00',
            'end': '2026-05-07T23:59:59'
        },
        'transition_matrix': {
            ('Entrance', 'Main Hall'): 380,
            ('Entrance', 'Exit'): 70,
            ('Main Hall', 'Cafeteria'): 250,
            ('Main Hall', 'Exit'): 590,
            ('Cafeteria', 'Exit'): 240
        },
        'zone_speeds': {
            'Entrance': 1.2,
            'Main Hall': 0.8,
            'Cafeteria': 0.5,
            'Exit': 1.5
        },
        'bottlenecks': [
            {
                'zone_id': 'Main Hall',
                'severity': 0.75,
                'average_speed': 0.8,
                'density': 0.82
            }
        ],
        'total_transitions': 1530
    }
    
    # Export as JSON (best for structured data)
    success_json = generator.export_flow_metrics(
        flow_metrics,
        "examples/flow_metrics.json",
        format='json'
    )
    
    # Export as CSV (flat structure)
    success_csv = generator.export_flow_metrics(
        flow_metrics,
        "examples/flow_metrics.csv",
        format='csv'
    )
    
    # Export as Excel (multi-sheet)
    success_excel = generator.export_flow_metrics(
        flow_metrics,
        "examples/flow_metrics.xlsx",
        format='excel'
    )
    
    print(f"✓ Flow metrics exported:")
    print(f"  JSON: {'✓' if success_json else '✗'} examples/flow_metrics.json")
    print(f"  CSV:  {'✓' if success_csv else '✗'} examples/flow_metrics.csv")
    print(f"  Excel: {'✓' if success_excel else '✗'} examples/flow_metrics.xlsx")


def run_all_examples():
    """Run all integration examples"""
    print("\n" + "="*70)
    print("REPORT GENERATOR INTEGRATION EXAMPLES")
    print("="*70)
    
    # Create examples directory
    Path("examples").mkdir(exist_ok=True)
    
    # Run examples
    example_1_basic_csv_export()
    example_2_excel_multi_sheet()
    example_3_pdf_comprehensive_report()
    example_4_summary_report_with_database()
    example_5_flow_metrics_export()
    
    print("\n" + "="*70)
    print("✓ All examples completed!")
    print("="*70)
    print("\nGenerated files in 'examples/' directory:")
    print("  - zone_statistics.csv")
    print("  - analytics_report.xlsx")
    print("  - weekly_report.pdf")
    print("  - flow_metrics.json")
    print("  - flow_metrics.csv")
    print("  - flow_metrics.xlsx")
    print()


if __name__ == '__main__':
    run_all_examples()
