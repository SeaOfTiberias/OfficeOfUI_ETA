"""
US DOL Unemployment Insurance Tax Performance System
Simple Executive Report Generator

Generate C-suite ready reports directly from fact table
"""

import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class SimpleReportGenerator:
    """Generate executive reports from database"""
    
    def __init__(self, db_path='database/ui_tax_performance.db'):
        self.db_path = db_path
        self.conn = None
        self.output_dir = Path('reports')
        self.output_dir.mkdir(exist_ok=True)
    
    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path)
        logger.info(f"Connected to database: {self.db_path}")
    
    def get_latest_quarter_data(self, state_abbrev=None):
        """Get latest quarter performance data - uses each state's latest available quarter"""
        where_clause = f"AND s.StateAbbrev = '{state_abbrev}'" if state_abbrev else "AND s.IsNational = 0"
        
        # Modified query: Get each state's latest available quarter
        # This handles cases where some states have newer data than others
        query = f"""
        WITH StateLatestQuarter AS (
            SELECT 
                f.StateKey,
                MAX(f.DateKey) as LatestDateKey
            FROM FactPerformance f
            JOIN DimState s ON f.StateKey = s.StateKey
            WHERE s.IsNational = 0
                {where_clause.replace('AND s.', 'AND ')}
            GROUP BY f.StateKey
        )
        SELECT 
            s.StateName,
            s.StateAbbrev,
            s.Region,
            d.QuarterName,
            m.MeasureName,
            m.MeasureCategory,
            f.StateValue,
            f.NationalValue,
            f.VarianceFromNational,
            f.PerformanceScore,
            f.RankAmongStates,
            m.DesiredDirection
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        JOIN DimDate d ON f.DateKey = d.DateKey
        JOIN DimMeasure m ON f.MeasureKey = m.MeasureKey
        JOIN StateLatestQuarter slq ON f.StateKey = slq.StateKey AND f.DateKey = slq.LatestDateKey
        WHERE s.IsNational = 0
            {where_clause}
        ORDER BY s.StateName, m.MeasureCategory, m.MeasureName
        """
        return pd.read_sql(query, self.conn)
    
    def calculate_category_scores(self, df):
        """Calculate average scores by category"""
        if df.empty:
            return pd.DataFrame()
        
        category_scores = df.groupby(['StateName', 'StateAbbrev', 'Region', 'QuarterName', 'MeasureCategory'])['PerformanceScore'].mean().reset_index()
        category_scores.columns = ['StateName', 'StateAbbrev', 'Region', 'QuarterName', 'MeasureCategory', 'CategoryScore']
        
        # Pivot to get categories as columns
        pivot = category_scores.pivot_table(
            index=['StateName', 'StateAbbrev', 'Region', 'QuarterName'],
            columns='MeasureCategory',
            values='CategoryScore'
        ).reset_index()
        
        # Calculate overall score
        category_cols = [col for col in pivot.columns if col not in ['StateName', 'StateAbbrev', 'Region', 'QuarterName']]
        pivot['OverallScore'] = pivot[category_cols].mean(axis=1)
        
        # Add ranking
        pivot['NationalRank'] = pivot['OverallScore'].rank(ascending=False, method='min').astype(int)
        
        return pivot.sort_values('OverallScore', ascending=False)
    
    def generate_state_report(self, state_abbrev):
        """Generate executive summary for a state"""
        logger.info(f"Generating report for {state_abbrev}...")
        
        # Get data
        df = self.get_latest_quarter_data(state_abbrev)
        
        if df.empty:
            logger.warning(f"No data found for {state_abbrev}")
            return
        
        # Get all states for ranking
        all_states = self.get_latest_quarter_data()
        summary = self.calculate_category_scores(all_states)
        state_summary = summary[summary['StateAbbrev'] == state_abbrev].iloc[0]
        
        # Create report
        report_lines = []
        report_lines.append("=" * 100)
        report_lines.append(f"EXECUTIVE SUMMARY: {state_summary['StateName']} Unemployment Insurance Tax Performance")
        report_lines.append(f"Report Date: {datetime.now().strftime('%B %d, %Y')}")
        report_lines.append(f"Reporting Period: {state_summary['QuarterName']}")
        report_lines.append("=" * 100)
        report_lines.append("")
        
        # Overall Performance
        report_lines.append("OVERALL PERFORMANCE")
        report_lines.append("-" * 100)
        report_lines.append(f"Overall Score:              {state_summary['OverallScore']:.1f}/100")
        report_lines.append(f"National Ranking:           #{state_summary['NationalRank']} out of {len(summary)} states")
        report_lines.append(f"Region:                     {state_summary['Region']}")
        report_lines.append("")
        
        # Category Scores
        report_lines.append("CATEGORY PERFORMANCE SCORES")
        report_lines.append("-" * 100)
        
        categories = {
            'Collections': 'Collections',
            'Field Audits': 'Field Audits',
            'Report Delinquency': 'Report Delinquency',
            'Status Determination': 'Status Determination'
        }
        
        for cat_name, cat_col in categories.items():
            if cat_col in state_summary.index and pd.notna(state_summary[cat_col]):
                score = state_summary[cat_col]
                status = "[STRONG]" if score >= 70 else "[NEEDS ATTENTION]" if score >= 50 else "[CRITICAL]"
                report_lines.append(f"{cat_name:30s} {score:6.1f}/100  {status}")
        report_lines.append("")
        
        # Top Strengths
        strengths = df.nsmallest(5, 'RankAmongStates') if 'RankAmongStates' in df.columns else df.nlargest(5, 'PerformanceScore')
        report_lines.append("TOP 5 STRENGTHS")
        report_lines.append("-" * 100)
        report_lines.append(f"{'Measure':<60s} {'Score':>10s} {'Rank':>10s} {'vs National':>15s}")
        report_lines.append("-" * 100)
        for _, row in strengths.iterrows():
            variance_str = f"{row['VarianceFromNational']:+.1f}%" if pd.notna(row['VarianceFromNational']) else "N/A"
            rank_str = f"#{row['RankAmongStates']:.0f}" if pd.notna(row['RankAmongStates']) else "N/A"
            score_str = f"{row['PerformanceScore']:.1f}" if pd.notna(row['PerformanceScore']) else "N/A"
            report_lines.append(
                f"{row['MeasureName']:<60s} "
                f"{score_str:>10s} "
                f"{rank_str:>10s} "
                f"{variance_str:>15s}"
            )
        report_lines.append("")
        
        # Top Weaknesses
        weaknesses = df.nlargest(5, 'RankAmongStates') if 'RankAmongStates' in df.columns else df.nsmallest(5, 'PerformanceScore')
        report_lines.append("TOP 5 AREAS FOR IMPROVEMENT")
        report_lines.append("-" * 100)
        report_lines.append(f"{'Measure':<60s} {'Score':>10s} {'Rank':>10s} {'vs National':>15s}")
        report_lines.append("-" * 100)
        for _, row in weaknesses.iterrows():
            variance_str = f"{row['VarianceFromNational']:+.1f}%" if pd.notna(row['VarianceFromNational']) else "N/A"
            rank_str = f"#{row['RankAmongStates']:.0f}" if pd.notna(row['RankAmongStates']) else "N/A"
            score_str = f"{row['PerformanceScore']:.1f}" if pd.notna(row['PerformanceScore']) else "N/A"
            report_lines.append(
                f"{row['MeasureName']:<60s} "
                f"{score_str:>10s} "
                f"{rank_str:>10s} "
                f"{variance_str:>15s}"
            )
        report_lines.append("")
        
        # Regional Comparison
        regional_peers = summary[summary['Region'] == state_summary['Region']].sort_values('OverallScore', ascending=False)
        report_lines.append(f"REGIONAL COMPARISON ({state_summary['Region']})")
        report_lines.append("-" * 100)
        report_lines.append(f"{'State':<30s} {'Overall Score':>15s} {'Regional Rank':>15s}")
        report_lines.append("-" * 100)
        for idx, row in regional_peers.iterrows():
            marker = ">>> " if row['StateAbbrev'] == state_abbrev else "    "
            regional_rank = regional_peers.index.get_loc(idx) + 1
            report_lines.append(
                f"{marker}{row['StateName']:<26s} "
                f"{row['OverallScore']:>15.1f} "
                f"#{regional_rank:>14d}"
            )
        report_lines.append("")
        
        # Key Insights
        report_lines.append("KEY INSIGHTS & RECOMMENDATIONS")
        report_lines.append("-" * 100)
        
        insights = []
        if state_summary['OverallScore'] >= 70:
            insights.append("[+] Overall performance is STRONG. Continue current practices.")
        elif state_summary['OverallScore'] >= 50:
            insights.append("[!] Overall performance is MODERATE. Focus on improvement areas below.")
        else:
            insights.append("[-] Overall performance is CRITICAL. Immediate action required.")
        
        if state_summary['NationalRank'] <= 5:
            insights.append("[+] Top 5 national performer - consider sharing best practices.")
        elif state_summary['NationalRank'] >= len(summary) - 5:
            insights.append("[-] Bottom 5 national performer - benchmark against top states.")
        
        for insight in insights:
            report_lines.append(f"  • {insight}")
        
        report_lines.append("")
        report_lines.append("=" * 100)
        
        # Save report
        report_text = "\n".join(report_lines)
        report_file = self.output_dir / f"Executive_Summary_{state_abbrev}_{datetime.now().strftime('%Y%m%d')}.txt"
        with open(report_file, 'w') as f:
            f.write(report_text)
        
        logger.info(f"Report saved to: {report_file}")
        print("\n" + report_text)
        
        return report_text
    
    def generate_national_comparison(self):
        """Generate national comparison report"""
        logger.info("Generating national comparison report...")
        
        all_states = self.get_latest_quarter_data()
        summary = self.calculate_category_scores(all_states)
        
        if summary.empty:
            logger.warning("No data available for national comparison")
            return
        
        quarter_name = summary.iloc[0]['QuarterName']
        
        report_lines = []
        report_lines.append("=" * 120)
        report_lines.append("NATIONAL STATE COMPARISON REPORT")
        report_lines.append(f"Report Date: {datetime.now().strftime('%B %d, %Y')}")
        report_lines.append(f"Reporting Period: {quarter_name}")
        report_lines.append("=" * 120)
        report_lines.append("")
        
        report_lines.append("OVERALL STATE RANKINGS")
        report_lines.append("-" * 120)
        report_lines.append(
            f"{'Rank':<6s} {'State':<25s} {'Region':<12s} {'Overall':>10s}"
        )
        report_lines.append("-" * 120)
        
        for _, row in summary.iterrows():
            report_lines.append(
                f"#{row['NationalRank']:<5.0f} "
                f"{row['StateName']:<25s} "
                f"{row['Region']:<12s} "
                f"{row['OverallScore']:>10.1f}"
            )
        
        report_lines.append("")
        report_lines.append("=" * 120)
        
        # Save report
        report_text = "\n".join(report_lines)
        report_file = self.output_dir / f"National_Comparison_{datetime.now().strftime('%Y%m%d')}.txt"
        with open(report_file, 'w') as f:
            f.write(report_text)
        
        logger.info(f"Report saved to: {report_file}")
        print("\n" + report_text)
        
        return report_text
    
    def export_to_excel(self, state_abbrev=None):
        """Export data to Excel"""
        logger.info(f"Exporting data to Excel for {state_abbrev or 'all states'}...")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if state_abbrev:
            df = self.get_latest_quarter_data(state_abbrev)
            excel_file = self.output_dir / f"State_Analysis_{state_abbrev}_{timestamp}.xlsx"
        else:
            df = self.get_latest_quarter_data()
            excel_file = self.output_dir / f"National_Analysis_{timestamp}.xlsx"
        
        if df.empty:
            logger.warning("No data to export")
            return
        
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Performance Data', index=False)
            
            # Add summary sheet
            summary = self.calculate_category_scores(self.get_latest_quarter_data())
            summary.to_excel(writer, sheet_name='Summary', index=False)
        
        logger.info(f"Data exported to: {excel_file}")
        return excel_file
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")


def main():
    """Main execution"""
    generator = SimpleReportGenerator()
    
    try:
        generator.connect()
        
        # Tracked states
        tracked_states = ['CA', 'MD', 'NC', 'OH', 'SC', 'TX']
        
        print("\n" + "=" * 100)
        print("GENERATING EXECUTIVE REPORTS")
        print("=" * 100 + "\n")
        
        # National comparison
        generator.generate_national_comparison()
        
        # Individual state reports
        for state in tracked_states:
            print(f"\nGenerating report for {state}...")
            generator.generate_state_report(state)
            generator.export_to_excel(state)
        
        # Export national data
        generator.export_to_excel()
        
        print("\n" + "=" * 100)
        print("ALL REPORTS GENERATED SUCCESSFULLY")
        print(f"Reports saved to: {generator.output_dir.absolute()}")
        print("=" * 100 + "\n")
        
    except Exception as e:
        logger.error(f"Failed to generate reports: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        generator.close()


if __name__ == "__main__":
    main()
