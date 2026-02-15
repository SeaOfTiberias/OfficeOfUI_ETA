"""
Generate missing state reports for Maryland and South Carolina
"""

from generate_reports import SimpleReportGenerator
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    generator = SimpleReportGenerator()
    
    try:
        generator.connect()
        
        # Generate missing reports
        missing_states = ['MD', 'SC']
        
        print("\n" + "=" * 100)
        print("GENERATING MISSING STATE REPORTS")
        print("=" * 100 + "\n")
        
        for state in missing_states:
            print(f"\nGenerating report for {state}...")
            try:
                generator.generate_state_report(state)
                generator.export_to_excel(state)
                print(f"✓ {state} report generated successfully")
            except Exception as e:
                print(f"✗ Failed to generate {state} report: {e}")
                import traceback
                traceback.print_exc()
        
        print("\n" + "=" * 100)
        print("MISSING REPORTS GENERATED")
        print(f"Reports saved to: {generator.output_dir.absolute()}")
        print("=" * 100 + "\n")
        
    except Exception as e:
        logger.error(f"Failed to generate reports: {e}")
        raise
    finally:
        generator.close()


if __name__ == "__main__":
    main()
