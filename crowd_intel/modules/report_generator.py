"""
Report Generator Module
Exports analytics data and visualizations to PDF, CSV, and Excel formats
"""
import csv
import json
from pathlib import Path
from typing import List, Dict, Optional, Any, Union, Tuple
from datetime import datetime
import logging
import pandas as pd
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates exportable reports in multiple formats"""
    
    def __init__(self, output_dir: str = "reports"):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory to save generated reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Report Generator initialized (output: {self.output_dir})")
    
    def validate_filepath(self, filepath: str) -> Tuple[bool, Optional[str]]:
        """
        Validate output file path before writing
        
        Args:
            filepath: Path to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            path = Path(filepath)
            
            # Check if parent directory exists or can be created
            if not path.parent.exists():
                try:
                    path.parent.mkdir(parents=True, exist_ok=True)
                except Exception as e:
                    return False, f"Cannot create directory: {e}"
            
            # Check if path is writable
            if path.exists() and not path.is_file():
                return False, "Path exists but is not a file"
            
            # Check if we have write permissions
            try:
                # Try to create/open file for writing
                with open(path, 'a'):
                    pass
                return True, None
            except PermissionError:
                return False, "Permission denied: Cannot write to this location"
            except Exception as e:
                return False, f"Cannot write to file: {e}"
                
        except Exception as e:
            return False, f"Invalid file path: {e}"
    
    def export_to_csv(self, data: Union[pd.DataFrame, Dict[str, Any], List[Dict]], 
                     filepath: str) -> bool:
        """
        Export data as CSV file
        
        Args:
            data: Data to export (DataFrame, dict, or list of dicts)
            filepath: Output CSV file path
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            # Validate filepath
            is_valid, error_msg = self.validate_filepath(filepath)
            if not is_valid:
                logger.error(f"CSV export failed: {error_msg}")
                return False
            
            # Convert data to DataFrame if needed
            if isinstance(data, pd.DataFrame):
                df = data
            elif isinstance(data, dict):
                # Convert dict to DataFrame
                df = pd.DataFrame([data])
            elif isinstance(data, list):
                # Convert list of dicts to DataFrame
                df = pd.DataFrame(data)
            else:
                logger.error(f"Unsupported data type for CSV export: {type(data)}")
                return False
            
            # Export to CSV
            df.to_csv(filepath, index=False)
            logger.info(f"✓ CSV exported successfully: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"CSV export failed: {e}")
            return False
    
    def export_to_excel(self, data: Dict[str, pd.DataFrame], 
                       filepath: str, 
                       include_charts: bool = False) -> bool:
        """
        Export data as Excel workbook with multiple sheets
        
        Args:
            data: Dictionary of sheet_name -> DataFrame
            filepath: Output Excel file path
            include_charts: Whether to include charts (requires openpyxl)
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            # Validate filepath
            is_valid, error_msg = self.validate_filepath(filepath)
            if not is_valid:
                logger.error(f"Excel export failed: {error_msg}")
                return False
            
            # Check if openpyxl is available
            try:
                import openpyxl
            except ImportError:
                logger.warning("openpyxl not installed. Install with: pip install openpyxl")
                logger.info("Falling back to basic Excel export without charts")
                include_charts = False
            
            # Create Excel writer
            with pd.ExcelWriter(filepath, engine='openpyxl' if include_charts else 'xlsxwriter') as writer:
                # Write each DataFrame to a separate sheet
                for sheet_name, df in data.items():
                    # Sanitize sheet name (Excel has 31 char limit)
                    safe_sheet_name = sheet_name[:31]
                    df.to_excel(writer, sheet_name=safe_sheet_name, index=False)
                
                # Add charts if requested and openpyxl is available
                if include_charts:
                    try:
                        self._add_excel_charts(writer, data)
                    except Exception as e:
                        logger.warning(f"Could not add charts to Excel: {e}")
            
            logger.info(f"✓ Excel exported successfully: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Excel export failed: {e}")
            return False
    
    def _add_excel_charts(self, writer, data: Dict[str, pd.DataFrame]):
        """
        Add charts to Excel workbook (requires openpyxl)
        
        Args:
            writer: ExcelWriter object
            data: Dictionary of sheet_name -> DataFrame
        """
        try:
            from openpyxl.chart import LineChart, Reference
            
            workbook = writer.book
            
            # Add a chart for each numeric column in each sheet
            for sheet_name, df in data.items():
                if sheet_name not in workbook.sheetnames:
                    continue
                
                worksheet = workbook[sheet_name]
                
                # Find numeric columns
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                
                if len(numeric_cols) > 0:
                    # Create a line chart for the first numeric column
                    chart = LineChart()
                    chart.title = f"{sheet_name} Trend"
                    chart.style = 10
                    chart.y_axis.title = numeric_cols[0]
                    chart.x_axis.title = "Row"
                    
                    # Add data to chart
                    data_ref = Reference(worksheet, min_col=2, min_row=1, 
                                       max_row=len(df) + 1, max_col=2)
                    chart.add_data(data_ref, titles_from_data=True)
                    
                    # Add chart to worksheet
                    worksheet.add_chart(chart, "E2")
                    
        except Exception as e:
            logger.warning(f"Could not add Excel charts: {e}")
    
    def export_to_pdf(self, report_data: Dict[str, Any], 
                     filepath: str, 
                     include_charts: bool = True) -> bool:
        """
        Export report as PDF with charts and tables
        
        Args:
            report_data: Report data dictionary with title, summary, tables, charts
            filepath: Output PDF file path
            include_charts: Whether to include chart images
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            # Validate filepath
            is_valid, error_msg = self.validate_filepath(filepath)
            if not is_valid:
                logger.error(f"PDF export failed: {error_msg}")
                return False
            
            # Check if reportlab is available
            try:
                from reportlab.lib.pagesizes import letter, A4
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import inch
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
                from reportlab.lib import colors
            except ImportError:
                logger.error("reportlab not installed. Install with: pip install reportlab")
                return False
            
            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Add title
            title = report_data.get('title', 'Analytics Report')
            story.append(Paragraph(title, styles['Title']))
            story.append(Spacer(1, 0.2 * inch))
            
            # Add generation info
            generated_at = report_data.get('generated_at', datetime.now())
            if isinstance(generated_at, datetime):
                generated_at = generated_at.strftime('%Y-%m-%d %H:%M:%S')
            story.append(Paragraph(f"Generated: {generated_at}", styles['Normal']))
            story.append(Spacer(1, 0.3 * inch))
            
            # Add summary section
            if 'summary' in report_data:
                story.append(Paragraph("Summary", styles['Heading1']))
                story.append(Spacer(1, 0.1 * inch))
                
                summary = report_data['summary']
                for key, value in summary.items():
                    story.append(Paragraph(f"<b>{key}:</b> {value}", styles['Normal']))
                
                story.append(Spacer(1, 0.3 * inch))
            
            # Add data tables
            if 'tables' in report_data:
                story.append(Paragraph("Detailed Data", styles['Heading1']))
                story.append(Spacer(1, 0.1 * inch))
                
                for table_name, table_data in report_data['tables'].items():
                    story.append(Paragraph(table_name, styles['Heading2']))
                    story.append(Spacer(1, 0.1 * inch))
                    
                    # Convert DataFrame to table data
                    if isinstance(table_data, pd.DataFrame):
                        # Limit to first 50 rows for PDF
                        df_subset = table_data.head(50)
                        
                        # Create table data with headers
                        table_list = [df_subset.columns.tolist()] + df_subset.values.tolist()
                        
                        # Create table
                        t = Table(table_list)
                        t.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                            ('FONTSIZE', (0, 0), (-1, 0), 10),
                            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                            ('GRID', (0, 0), (-1, -1), 1, colors.black)
                        ]))
                        
                        story.append(t)
                        
                        if len(table_data) > 50:
                            story.append(Paragraph(f"(Showing 50 of {len(table_data)} rows)", styles['Italic']))
                    
                    story.append(Spacer(1, 0.3 * inch))
            
            # Add charts
            if include_charts and 'charts' in report_data:
                story.append(PageBreak())
                story.append(Paragraph("Visualizations", styles['Heading1']))
                story.append(Spacer(1, 0.1 * inch))
                
                for chart_name, chart_path in report_data['charts'].items():
                    if Path(chart_path).exists():
                        story.append(Paragraph(chart_name, styles['Heading2']))
                        story.append(Spacer(1, 0.1 * inch))
                        
                        # Add image
                        img = Image(chart_path, width=6*inch, height=4*inch)
                        story.append(img)
                        story.append(Spacer(1, 0.3 * inch))
            
            # Build PDF
            doc.build(story)
            logger.info(f"✓ PDF exported successfully: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"PDF export failed: {e}")
            return False
    
    def create_summary_report(self, 
                            date_range: Tuple[datetime, datetime],
                            analytics_data: Dict[str, Any],
                            format: str = 'pdf') -> Optional[str]:
        """
        Create comprehensive summary report
        
        Args:
            date_range: Tuple of (start_time, end_time)
            analytics_data: Dictionary containing analytics data
            format: Output format ('pdf', 'csv', 'excel')
            
        Returns:
            Path to generated report file or None if failed
        """
        try:
            start_time, end_time = date_range
            
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"analytics_report_{timestamp}.{format}"
            filepath = str(self.output_dir / filename)
            
            # Prepare report data
            report_data = {
                'title': 'Analytics Summary Report',
                'generated_at': datetime.now(),
                'time_range': {
                    'start': start_time.isoformat(),
                    'end': end_time.isoformat()
                },
                'summary': analytics_data.get('summary', {}),
                'tables': analytics_data.get('tables', {}),
                'charts': analytics_data.get('charts', {})
            }
            
            # Export based on format
            if format == 'pdf':
                success = self.export_to_pdf(report_data, filepath, include_charts=True)
            elif format == 'csv':
                # For CSV, export the first table only
                tables = analytics_data.get('tables', {})
                if tables:
                    first_table = next(iter(tables.values()))
                    success = self.export_to_csv(first_table, filepath)
                else:
                    logger.error("No tables available for CSV export")
                    return None
            elif format == 'excel':
                tables = analytics_data.get('tables', {})
                if tables:
                    success = self.export_to_excel(tables, filepath, include_charts=True)
                else:
                    logger.error("No tables available for Excel export")
                    return None
            else:
                logger.error(f"Unsupported format: {format}")
                return None
            
            if success:
                return filepath
            else:
                return None
                
        except Exception as e:
            logger.error(f"Failed to create summary report: {e}")
            return None
    
    def export_zone_statistics(self, 
                              zone_stats: List[Dict[str, Any]], 
                              filepath: str,
                              format: str = 'csv') -> bool:
        """
        Export zone statistics to file
        
        Args:
            zone_stats: List of zone statistics dictionaries
            filepath: Output file path
            format: Output format ('csv', 'excel')
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            if format == 'csv':
                return self.export_to_csv(zone_stats, filepath)
            elif format == 'excel':
                df = pd.DataFrame(zone_stats)
                return self.export_to_excel({'Zone Statistics': df}, filepath)
            else:
                logger.error(f"Unsupported format: {format}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to export zone statistics: {e}")
            return False
    
    def export_flow_metrics(self, 
                           flow_metrics: Dict[str, Any], 
                           filepath: str,
                           format: str = 'csv') -> bool:
        """
        Export flow metrics to file
        
        Args:
            flow_metrics: Flow metrics dictionary
            filepath: Output file path
            format: Output format ('csv', 'excel', 'json')
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            if format == 'json':
                # Validate filepath
                is_valid, error_msg = self.validate_filepath(filepath)
                if not is_valid:
                    logger.error(f"JSON export failed: {error_msg}")
                    return False
                
                # Export as JSON
                with open(filepath, 'w') as f:
                    json.dump(flow_metrics, f, indent=2, default=str)
                logger.info(f"✓ JSON exported successfully: {filepath}")
                return True
                
            elif format == 'csv':
                # Convert flow metrics to flat structure for CSV
                flat_data = []
                
                # Add transition matrix
                if 'transition_matrix' in flow_metrics:
                    for (from_zone, to_zone), count in flow_metrics['transition_matrix'].items():
                        flat_data.append({
                            'type': 'transition',
                            'from_zone': from_zone,
                            'to_zone': to_zone,
                            'count': count
                        })
                
                # Add zone speeds
                if 'zone_speeds' in flow_metrics:
                    for zone_id, speed in flow_metrics['zone_speeds'].items():
                        flat_data.append({
                            'type': 'speed',
                            'zone_id': zone_id,
                            'average_speed': speed
                        })
                
                return self.export_to_csv(flat_data, filepath)
                
            elif format == 'excel':
                # Create multiple sheets for different metrics
                sheets = {}
                
                # Transition matrix sheet
                if 'transition_matrix' in flow_metrics:
                    transitions = []
                    for (from_zone, to_zone), count in flow_metrics['transition_matrix'].items():
                        transitions.append({
                            'From Zone': from_zone,
                            'To Zone': to_zone,
                            'Count': count
                        })
                    sheets['Transitions'] = pd.DataFrame(transitions)
                
                # Zone speeds sheet
                if 'zone_speeds' in flow_metrics:
                    speeds = []
                    for zone_id, speed in flow_metrics['zone_speeds'].items():
                        speeds.append({
                            'Zone ID': zone_id,
                            'Average Speed': speed
                        })
                    sheets['Zone Speeds'] = pd.DataFrame(speeds)
                
                # Bottlenecks sheet
                if 'bottlenecks' in flow_metrics:
                    sheets['Bottlenecks'] = pd.DataFrame(flow_metrics['bottlenecks'])
                
                return self.export_to_excel(sheets, filepath)
                
            else:
                logger.error(f"Unsupported format: {format}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to export flow metrics: {e}")
            return False


# Convenience function for quick exports
def quick_export(data: Any, filepath: str, format: str = None) -> bool:
    """
    Quick export function for common use cases
    
    Args:
        data: Data to export
        filepath: Output file path
        format: Output format (auto-detected from filepath if None)
        
    Returns:
        True if export successful, False otherwise
    """
    if format is None:
        # Auto-detect format from file extension
        ext = Path(filepath).suffix.lower()
        format_map = {
            '.csv': 'csv',
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.pdf': 'pdf',
            '.json': 'json'
        }
        format = format_map.get(ext, 'csv')
    
    generator = ReportGenerator()
    
    if format == 'csv':
        return generator.export_to_csv(data, filepath)
    elif format == 'excel':
        if isinstance(data, dict):
            return generator.export_to_excel(data, filepath)
        else:
            return generator.export_to_excel({'Data': pd.DataFrame(data)}, filepath)
    elif format == 'pdf':
        if isinstance(data, dict):
            return generator.export_to_pdf(data, filepath)
        else:
            return generator.export_to_pdf({'tables': {'Data': pd.DataFrame(data)}}, filepath)
    elif format == 'json':
        return generator.export_flow_metrics(data, filepath, format='json')
    else:
        logger.error(f"Unsupported format: {format}")
        return False
