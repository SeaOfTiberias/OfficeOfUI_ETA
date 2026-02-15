"""
US DOL Unemployment Insurance Tax Performance System
ETL Script - Load data from CSV to Star Schema Database

This script:
1. Creates SQLite database with star schema
2. Loads dimension tables
3. Transforms and loads fact table
4. Calculates performance scores and rankings
"""

import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, date
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class UITaxPerformanceETL:
    """ETL pipeline for UI Tax Performance data"""
    
    def __init__(self, db_path='database/ui_tax_performance.db', data_path='DataFiles'):
        self.db_path = db_path
        self.data_path = Path(data_path)
        self.conn = None
        
        # Measure definitions with categories and scoring
        self.measure_definitions = {
            'Status Determination': {
                'New Status Determination 90 days': {'direction': 'Higher is Better', 'weight': 1.5, 'threshold': 85.0},
                'New Status Determination 180 days': {'direction': 'Higher is Better', 'weight': 1.2, 'threshold': 90.0},
                'Successor Status Determination 90 days': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 60.0},
                'Successor Status Determination 180 days': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 70.0},
            },
            'Report Delinquency': {
                'Contributory Reports Filled Timely': {'direction': 'Higher is Better', 'weight': 1.2, 'threshold': 90.0},
                'Contributory Reports Secured': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 93.0},
                'Contributory Reports Resolved': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 97.0},
                'Reimbursing Reports Filled Timely': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 92.0},
                'Reimbursing Reports Secured': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 95.0},
                'Reimbursing Reports Resolved': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 97.0},
            },
            'Collections': {
                'Contributions Paid Timely': {'direction': 'Higher is Better', 'weight': 2.0, 'threshold': 90.0},
                'Contributions declared Uncollectable': {'direction': 'Lower is Better', 'weight': 1.0, 'threshold': 2.0},
                'Unpaid Contributions Due': {'direction': 'Lower is Better', 'weight': 1.5, 'threshold': 3.0},
                'Contributions Past Due for 6 Months or less': {'direction': 'Lower is Better', 'weight': 0.8, 'threshold': 25.0},
                'Contributions Past Due for 9 Months': {'direction': 'Lower is Better', 'weight': 1.0, 'threshold': 15.0},
                'Contributions Past Due for 12 Months': {'direction': 'Lower is Better', 'weight': 1.2, 'threshold': 20.0},
                'Contributions Past Due for 15 Months': {'direction': 'Lower is Better', 'weight': 1.0, 'threshold': 12.0},
                'Contributions Past Due for over 15 Months': {'direction': 'Lower is Better', 'weight': 1.5, 'threshold': 25.0},
                'Reimbursement Paid Timely': {'direction': 'Higher is Better', 'weight': 1.5, 'threshold': 60.0},
                'Reimbursements declared Uncollectible': {'direction': 'Lower is Better', 'weight': 0.8, 'threshold': 2.0},
                'Unpaid Reimbursements Due': {'direction': 'Lower is Better', 'weight': 1.2, 'threshold': 10.0},
                'Reimbursements Past Due for 6 Months or less': {'direction': 'Lower is Better', 'weight': 0.8, 'threshold': 50.0},
                'Reimbursements Past Due for 9 Months': {'direction': 'Lower is Better', 'weight': 1.0, 'threshold': 12.0},
                'Reimbursements Past Due for 12 Months': {'direction': 'Lower is Better', 'weight': 1.0, 'threshold': 10.0},
                'Reimbursements Past Due for 15 Months': {'direction': 'Lower is Better', 'weight': 1.0, 'threshold': 8.0},
                'Reimbursements Past Due for over 15 Months': {'direction': 'Lower is Better', 'weight': 1.2, 'threshold': 12.0},
            },
            'Field Audits': {
                'Employers Audited (Factor 1)': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 0.5},
                'Change in Total Wages from Audits (Factor 2)': {'direction': 'Higher is Better', 'weight': 1.2, 'threshold': 8.0},
                'Total Wages Audited (Factor 3)': {'direction': 'Higher is Better', 'weight': 1.0, 'threshold': 1.0},
                'Average Number of Misclassified Employees Detected per Audit (Factor 4)': {'direction': 'Higher is Better', 'weight': 1.5, 'threshold': 5.0},
                'Effective Audit Measure Total Score': {'direction': 'Higher is Better', 'weight': 2.0, 'threshold': 15.0},
            }
        }
    
    def connect(self):
        """Create database connection"""
        try:
            # Create database directory if it doesn't exist
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
            
            self.conn = sqlite3.connect(self.db_path)
            logger.info(f"Connected to database: {self.db_path}")
            return self.conn
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    def create_schema(self):
        """Create database schema from SQL file"""
        try:
            schema_file = Path('database/schema.sql')
            if schema_file.exists():
                with open(schema_file, 'r') as f:
                    schema_sql = f.read()
                self.conn.executescript(schema_sql)
                self.conn.commit()
                logger.info("Database schema created successfully")
            else:
                logger.error(f"Schema file not found: {schema_file}")
                raise FileNotFoundError(f"Schema file not found: {schema_file}")
        except Exception as e:
            logger.error(f"Failed to create schema: {e}")
            raise
    
    def load_dim_state(self):
        """Load State dimension"""
        try:
            # Load state reference data
            state_df = pd.read_csv(self.data_path / 'fact_state.csv')
            
            # Add national aggregate row
            national_row = pd.DataFrame({
                'State': ['National Aggregate'],
                'State Abbrev': ['US'],
                'Region': ['National']
            })
            state_df = pd.concat([state_df, national_row], ignore_index=True)
            
            # Insert into database
            for _, row in state_df.iterrows():
                is_national = 1 if row['State Abbrev'] == 'US' else 0
                self.conn.execute("""
                    INSERT OR IGNORE INTO DimState (StateName, StateAbbrev, Region, IsNational)
                    VALUES (?, ?, ?, ?)
                """, (row['State'], row['State Abbrev'], row['Region'], is_national))
            
            self.conn.commit()
            logger.info(f"Loaded {len(state_df)} states into DimState")
        except Exception as e:
            logger.error(f"Failed to load DimState: {e}")
            raise
    
    def load_dim_date(self):
        """Load Date dimension"""
        try:
            # Generate date records for 2021-2025
            dates = []
            for year in range(2021, 2026):
                for quarter in range(1, 5):
                    quarter_name = f"{year} Q{quarter}"
                    
                    # Calculate quarter start and end dates
                    start_month = (quarter - 1) * 3 + 1
                    if quarter == 4:
                        end_month = 12
                        end_day = 31
                    else:
                        end_month = quarter * 3
                        end_day = 30 if end_month in [4, 6, 9, 11] else 31
                    
                    start_date = date(year, start_month, 1)
                    end_date = date(year, end_month, end_day)
                    
                    # Fiscal year (Oct-Sep)
                    if quarter >= 4:
                        fiscal_year = year + 1
                        fiscal_quarter = quarter - 3
                    else:
                        fiscal_year = year
                        fiscal_quarter = quarter + 1
                    
                    dates.append({
                        'Year': year,
                        'Quarter': quarter,
                        'QuarterName': quarter_name,
                        'QuarterStartDate': start_date,
                        'QuarterEndDate': end_date,
                        'FiscalYear': fiscal_year,
                        'FiscalQuarter': fiscal_quarter
                    })
            
            # Insert into database
            for d in dates:
                self.conn.execute("""
                    INSERT OR IGNORE INTO DimDate 
                    (Year, Quarter, QuarterName, QuarterStartDate, QuarterEndDate, FiscalYear, FiscalQuarter)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (d['Year'], d['Quarter'], d['QuarterName'], d['QuarterStartDate'], 
                      d['QuarterEndDate'], d['FiscalYear'], d['FiscalQuarter']))
            
            self.conn.commit()
            logger.info(f"Loaded {len(dates)} date records into DimDate")
        except Exception as e:
            logger.error(f"Failed to load DimDate: {e}")
            raise
    
    def load_dim_measure(self):
        """Load Measure dimension"""
        try:
            measures = []
            for category, measure_dict in self.measure_definitions.items():
                for measure_name, props in measure_dict.items():
                    # Determine measure type
                    if 'Factor' in measure_name or 'Score' in measure_name:
                        measure_type = 'Score'
                    elif 'Number' in measure_name:
                        measure_type = 'Count'
                    else:
                        measure_type = 'Percentage'
                    
                    measures.append({
                        'MeasureName': measure_name,
                        'MeasureCategory': category,
                        'MeasureType': measure_type,
                        'DesiredDirection': props['direction'],
                        'BenchmarkThreshold': props['threshold'],
                        'Weight': props['weight'],
                        'Description': f"{category} - {measure_name}"
                    })
            
            # Insert into database
            for m in measures:
                self.conn.execute("""
                    INSERT OR IGNORE INTO DimMeasure 
                    (MeasureName, MeasureCategory, MeasureType, DesiredDirection, 
                     BenchmarkThreshold, Weight, Description)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (m['MeasureName'], m['MeasureCategory'], m['MeasureType'], 
                      m['DesiredDirection'], m['BenchmarkThreshold'], m['Weight'], m['Description']))
            
            self.conn.commit()
            logger.info(f"Loaded {len(measures)} measures into DimMeasure")
        except Exception as e:
            logger.error(f"Failed to load DimMeasure: {e}")
            raise
    
    def calculate_performance_score(self, state_value, national_value, direction, threshold):
        """
        Calculate performance score (0-100) based on state vs national performance
        
        Logic:
        - Compare state to national average
        - Apply direction (higher/lower is better)
        - Normalize to 0-100 scale
        """
        if pd.isna(state_value) or pd.isna(national_value):
            return None
        
        try:
            state_value = float(state_value)
            national_value = float(national_value)
        except:
            return None
        
        # Calculate variance
        variance = state_value - national_value
        
        # Base score starts at 50 (at national average)
        base_score = 50.0
        
        # Adjust based on direction
        if direction == 'Higher is Better':
            # Positive variance is good
            score = base_score + (variance * 2)  # Scale variance
        else:  # Lower is Better
            # Negative variance is good
            score = base_score - (variance * 2)  # Scale variance
        
        # Bonus for meeting threshold
        if direction == 'Higher is Better' and state_value >= threshold:
            score += 10
        elif direction == 'Lower is Better' and state_value <= threshold:
            score += 10
        
        # Cap score between 0 and 100
        score = max(0, min(100, score))
        
        return round(score, 2)
    
    def load_fact_performance(self):
        """Load Performance fact table from CSV"""
        try:
            # Load source data
            source_file = self.data_path / 'master_ui_tax_metrics.csv'
            df = pd.read_csv(source_file)
            
            logger.info(f"Loaded {len(df)} records from {source_file}")
            
            # Get dimension keys
            states = pd.read_sql("SELECT StateKey, StateName FROM DimState", self.conn)
            dates = pd.read_sql("SELECT DateKey, Year, Quarter FROM DimDate", self.conn)
            measures = pd.read_sql("""
                SELECT MeasureKey, MeasureName, DesiredDirection, BenchmarkThreshold 
                FROM DimMeasure
            """, self.conn)
            
            # Process each record
            records_inserted = 0
            records_skipped = 0
            
            for _, row in df.iterrows():
                try:
                    # Get foreign keys
                    state_key = states[states['StateName'] == row['State']]['StateKey'].values
                    if len(state_key) == 0:
                        records_skipped += 1
                        continue
                    state_key = int(state_key[0])
                    
                    # Parse quarter (e.g., "Q1" -> 1)
                    quarter = int(row['Quarter'].replace('Q', ''))
                    date_key = dates[(dates['Year'] == row['Year']) & (dates['Quarter'] == quarter)]['DateKey'].values
                    if len(date_key) == 0:
                        records_skipped += 1
                        continue
                    date_key = int(date_key[0])
                    
                    measure_key = measures[measures['MeasureName'] == row['Measure']]['MeasureKey'].values
                    if len(measure_key) == 0:
                        records_skipped += 1
                        continue
                    measure_key = int(measure_key[0])
                    
                    # Get measure properties
                    measure_info = measures[measures['MeasureKey'] == measure_key].iloc[0]
                    
                    # Parse values (handle percentages and numbers)
                    state_value = self._parse_value(row['State Avg'])
                    national_value = self._parse_value(row['National Avg'])
                    
                    # Calculate variance
                    variance = None
                    if state_value is not None and national_value is not None:
                        variance = round(state_value - national_value, 2)
                    
                    # Calculate performance score
                    performance_score = self.calculate_performance_score(
                        state_value, 
                        national_value,
                        measure_info['DesiredDirection'],
                        measure_info['BenchmarkThreshold']
                    )
                    
                    # Insert into fact table
                    self.conn.execute("""
                        INSERT OR REPLACE INTO FactPerformance 
                        (StateKey, DateKey, MeasureKey, StateValue, NationalValue, 
                         VarianceFromNational, PerformanceScore)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (state_key, date_key, measure_key, state_value, national_value, 
                          variance, performance_score))
                    
                    records_inserted += 1
                    
                except Exception as e:
                    logger.warning(f"Failed to process record: {row['State']}, {row['Year']}, {row['Quarter']}, {row['Measure']}: {e}")
                    records_skipped += 1
                    continue
            
            self.conn.commit()
            logger.info(f"Loaded {records_inserted} records into FactPerformance ({records_skipped} skipped)")
            
            # Log to audit table
            self.conn.execute("""
                INSERT INTO ETLAuditLog 
                (SourceFile, RecordsProcessed, RecordsInserted, RecordsRejected, Status)
                VALUES (?, ?, ?, ?, ?)
            """, (str(source_file), len(df), records_inserted, records_skipped, 'SUCCESS'))
            self.conn.commit()
            
        except Exception as e:
            logger.error(f"Failed to load FactPerformance: {e}")
            # Log error to audit table
            self.conn.execute("""
                INSERT INTO ETLAuditLog 
                (SourceFile, RecordsProcessed, Status, ErrorMessage)
                VALUES (?, ?, ?, ?)
            """, (str(source_file), 0, 'FAILED', str(e)))
            self.conn.commit()
            raise
    
    def _parse_value(self, value_str):
        """Parse value string (handle percentages, numbers, special cases)"""
        if pd.isna(value_str):
            return None
        
        value_str = str(value_str).strip()
        
        # Handle special cases
        if value_str in ['', 'INA', 'N/A', 'Pass', 'Fail']:
            return None
        
        # Remove percentage sign
        value_str = value_str.replace('%', '')
        
        # Handle "Passed:X Failed:Y" format
        if 'Passed:' in value_str or 'Failed:' in value_str:
            return None
        
        try:
            return float(value_str)
        except:
            return None
    
    def calculate_rankings(self):
        """Calculate state rankings for each measure and time period"""
        try:
            # Update rankings in fact table
            self.conn.execute("""
                UPDATE FactPerformance
                SET RankAmongStates = (
                    SELECT COUNT(*) + 1
                    FROM FactPerformance f2
                    JOIN DimState s2 ON f2.StateKey = s2.StateKey
                    JOIN DimMeasure m2 ON f2.MeasureKey = m2.MeasureKey
                    WHERE f2.DateKey = FactPerformance.DateKey
                        AND f2.MeasureKey = FactPerformance.MeasureKey
                        AND s2.IsNational = 0
                        AND (
                            (m2.DesiredDirection = 'Higher is Better' AND f2.StateValue > FactPerformance.StateValue)
                            OR
                            (m2.DesiredDirection = 'Lower is Better' AND f2.StateValue < FactPerformance.StateValue)
                        )
                )
                WHERE EXISTS (
                    SELECT 1 FROM DimState s
                    WHERE s.StateKey = FactPerformance.StateKey
                    AND s.IsNational = 0
                )
            """)
            
            self.conn.commit()
            logger.info("Rankings calculated successfully")
        except Exception as e:
            logger.error(f"Failed to calculate rankings: {e}")
            raise
    
    def run_full_etl(self):
        """Execute complete ETL pipeline"""
        try:
            logger.info("=" * 80)
            logger.info("Starting UI Tax Performance ETL Pipeline")
            logger.info("=" * 80)
            
            # Connect to database
            self.connect()
            
            # Create schema
            logger.info("Step 1: Creating database schema...")
            self.create_schema()
            
            # Load dimensions
            logger.info("Step 2: Loading dimension tables...")
            self.load_dim_state()
            self.load_dim_date()
            self.load_dim_measure()
            
            # Load fact table
            logger.info("Step 3: Loading fact table...")
            self.load_fact_performance()
            
            # Calculate rankings
            logger.info("Step 4: Calculating rankings...")
            self.calculate_rankings()
            
            logger.info("=" * 80)
            logger.info("ETL Pipeline completed successfully!")
            logger.info("=" * 80)
            
            # Print summary statistics
            self.print_summary()
            
        except Exception as e:
            logger.error(f"ETL Pipeline failed: {e}")
            raise
        finally:
            if self.conn:
                self.conn.close()
                logger.info("Database connection closed")
    
    def print_summary(self):
        """Print summary statistics"""
        try:
            cursor = self.conn.cursor()
            
            # Count records in each table
            tables = ['DimState', 'DimDate', 'DimMeasure', 'FactPerformance']
            
            print("\n" + "=" * 80)
            print("DATABASE SUMMARY")
            print("=" * 80)
            
            for table in tables:
                count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                print(f"{table:20s}: {count:,} records")
            
            # Latest quarter info
            latest_quarter = cursor.execute("""
                SELECT d.QuarterName, COUNT(DISTINCT f.StateKey) as StateCount, 
                       COUNT(*) as MeasureCount
                FROM FactPerformance f
                JOIN DimDate d ON f.DateKey = d.DateKey
                WHERE d.DateKey = (SELECT MAX(DateKey) FROM DimDate WHERE DateKey IN (SELECT DISTINCT DateKey FROM FactPerformance))
                GROUP BY d.QuarterName
            """).fetchone()
            
            if latest_quarter:
                print(f"\nLatest Quarter: {latest_quarter[0]}")
                print(f"  States: {latest_quarter[1]}")
                print(f"  Total Measures: {latest_quarter[2]}")
            
            print("=" * 80 + "\n")
            
        except Exception as e:
            logger.error(f"Failed to print summary: {e}")


if __name__ == "__main__":
    # Run ETL pipeline
    etl = UITaxPerformanceETL()
    etl.run_full_etl()
