"""
Test Report Generator Module
Tests CSV, Excel, and PDF export functionality
"""
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add crowd_intel to path
sys.path.insert(0, str(Path(__file__).parent / 'crowd_intel'))

from modules.report_generator import ReportGenerator, quick_export


def test_csv_export():
    """Test CSV export functionality"""
    print("\n" + "="*70)
    print("TEST 1: CSV Export")
    print("="*70)
    
    generator = ReportGenerator(output_dir="test_reports")
    
    # Test data
    data = [
        {'zone': 'Zone A', 'count': 10, 'avg_dwell': 45.2},
        {'zone': 'Zone B', 'count': 15, 'avg_dwell': 32.1},
        {'zone': 'Zone C', 'count': 8, 'avg_dwell': 58.7}
    ]
    
    filepath = "test_reports/test_export.csv"
    success = generator.export_to_csv(data, filepath)
    
    if success:
        print(f"✓ CSV export successful: {filepath}")
        
        # Verify file exists and can be read
        df = pd.read_csv(filepath)
        print(f"✓ CSV verified: {len(df)} rows, {len(df.columns)} columns")
        print(f"  Columns: {list(df.columns)}")
        return True
    else:
        print("✗ CSV export failed")
        return False


def test_excel_export():
    """Test Excel export functionality"""
    print("\n" + "="*70)
    print("TEST 2: Excel Export")
    print("="*70)
    
    generator = ReportGenerator(output_dir="test_reports")
    
    # Test data with multiple sheets
    data = {
        'Zone Statistics': pd.DataFrame({
            'Zone': ['Zone A', 'Zone B', 'Zone C'],
            'Total Count': [100, 150, 80],
            'Avg Dwell Time': [45.2, 32.1, 58.7],
            'Peak Count': [25, 35, 18]
        }),
        'Flow Metrics': pd.DataFrame({
            'From Zone': ['Zone A', 'Zone A', 'Zone B'],
            'To Zone': ['Zone B', 'Zone C', 'Zone C'],
            'Transition Count': [45, 30, 55]
        })
    }
    
    filepath = "test_reports/test_export.xlsx"
    success = generator.export_to_excel(data, filepath, include_charts=False)
    
    if success:
        print(f"✓ Excel export successful: {filepath}")
        
        # Verify file exists
        if Path(filepath).exists():
            print(f"✓ Excel file verified: {Path(filepath).stat().st_size} bytes")
            print(f"  Sheets: {list(data.keys())}")
            return True
        else:
            print("✗ Excel file not found")
            return False
    else:
        print("✗ Excel export failed")
        return False


def test_pdf_export():
    """Test PDF export functionality"""
    print("\n" + "="*70)
    print("TEST 3: PDF Export")
    print("="*70)
    
    generator = ReportGenerator(output_dir="test_reports")
    
    # Test report data
    report_data = {
        'title': 'Test Analytics Report',
        'generated_at': datetime.now(),
        'summary': {
            'Total Detections': 1250,
            'Peak Count': 45,
            'Average Dwell Time': '42.5 seconds',
            'Total Zones': 3
        },
        'tables': {
            'Zone Statistics': pd.DataFrame({
                'Zone': ['Zone A', 'Zone B', 'Zone C'],
                'Count': [100, 150, 80],
                'Dwell Time': [45.2, 32.1, 58.7]
            })
        }
    }
    
    filepath = "test_reports/test_export.pdf"
    success = generator.export_to_pdf(report_data, filepath, include_charts=False)
    
    if success:
        print(f"✓ PDF export successful: {filepath}")
        
        # Verify file exists
        if Path(filepath).exists():
            print(f"✓ PDF file verified: {Path(filepath).stat().st_size} bytes")
            return True
        else:
            print("✗ PDF file not found")
            return False
    else:
        print("✗ PDF export failed (reportlab may not be installed)")
        print("  Install with: pip install reportlab")
        return False


def test_filepath_validation():
    """Test filepath validation"""
    print("\n" + "="*70)
    print("TEST 4: Filepath Validation")
    print("="*70)
    
    generator = ReportGenerator()
    
    # Test valid path
    valid_path = "test_reports/valid_file.csv"
    is_valid, error = generator.validate_filepath(valid_path)
    print(f"Valid path test: {'✓ PASS' if is_valid else '✗ FAIL'}")
    if not is_valid:
        print(f"  Error: {error}")
    
    # Test invalid path (directory)
    invalid_path = "test_reports/"
    is_valid, error = generator.validate_filepath(invalid_path)
    print(f"Invalid path test: {'✓ PASS' if not is_valid else '✗ FAIL'}")
    if not is_valid:
        print(f"  Expected error: {error}")
    
    return True


def test_summary_report():
    """Test comprehensive summary report generation"""
    print("\n" + "="*70)
    print("TEST 5: Summary Report Generation")
    print("="*70)
    
    generator = ReportGenerator(output_dir="test_reports")
    
    # Prepare test data
    start_time = datetime.now() - timedelta(days=7)
    end_time = datetime.now()
    
    analytics_data = {
        'summary': {
            'Total Detections': 5420,
            'Peak Count': 87,
            'Average Count': 23.5,
            'Total Zones': 4,
            'Analysis Period': '7 days'
        },
        'tables': {
            'Daily Summary': pd.DataFrame({
                'Date': pd.date_range(start_time, end_time, freq='D'),
                'Total Count': np.random.randint(100, 500, 8),
                'Peak Count': np.random.randint(20, 100, 8),
                'Avg Dwell Time': np.random.uniform(30, 60, 8)
            })
        }
    }
    
    # Test CSV format
    csv_path = generator.create_summary_report(
        (start_time, end_time),
        analytics_data,
        format='csv'
    )
    
    if csv_path:
        print(f"✓ CSV summary report created: {csv_path}")
    else:
        print("✗ CSV summary report failed")
    
    # Test Excel format
    excel_path = generator.create_summary_report(
        (start_time, end_time),
        analytics_data,
        format='excel'
    )
    
    if excel_path:
        print(f"✓ Excel summary report created: {excel_path}")
    else:
        print("✗ Excel summary report failed")
    
    return csv_path is not None or excel_path is not None


def test_quick_export():
    """Test quick export convenience function"""
    print("\n" + "="*70)
    print("TEST 6: Quick Export Function")
    print("="*70)
    
    # Test data
    data = pd.DataFrame({
        'Zone': ['A', 'B', 'C'],
        'Count': [10, 20, 15]
    })
    
    # Test auto-detection of format from extension
    success1 = quick_export(data, "test_reports/quick_test.csv")
    print(f"Quick CSV export: {'✓ PASS' if success1 else '✗ FAIL'}")
    
    success2 = quick_export(data, "test_reports/quick_test.xlsx")
    print(f"Quick Excel export: {'✓ PASS' if success2 else '✗ FAIL'}")
    
    return success1 and success2


def run_all_tests():
    """Run all report generator tests"""
    print("\n" + "="*70)
    print("REPORT GENERATOR TEST SUITE")
    print("="*70)
    
    results = []
    
    # Run tests
    results.append(("CSV Export", test_csv_export()))
    results.append(("Excel Export", test_excel_export()))
    results.append(("PDF Export", test_pdf_export()))
    results.append(("Filepath Validation", test_filepath_validation()))
    results.append(("Summary Report", test_summary_report()))
    results.append(("Quick Export", test_quick_export()))
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:.<50} {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All tests passed!")
    else:
        print(f"\n✗ {total - passed} test(s) failed")
    
    return passed == total


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
