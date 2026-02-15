"""
Test Maryland report generation with detailed error logging
"""

from generate_reports import SimpleReportGenerator
import traceback

generator = SimpleReportGenerator()

try:
    generator.connect()
    
    print("Testing Maryland report generation...")
    print("=" * 80)
    
    # Get data for Maryland
    df = generator.get_latest_quarter_data('MD')
    print(f"\nMaryland data records: {len(df)}")
    
    if df.empty:
        print("ERROR: No data found for Maryland!")
    else:
        print("\nSample data:")
        print(df.head())
        
        # Try to generate report
        print("\n\nGenerating report...")
        try:
            generator.generate_state_report('MD')
            print("\n✓ Report generated successfully!")
        except Exception as e:
            print(f"\n✗ Error generating report: {e}")
            traceback.print_exc()
    
except Exception as e:
    print(f"Error: {e}")
    traceback.print_exc()
finally:
    generator.close()
