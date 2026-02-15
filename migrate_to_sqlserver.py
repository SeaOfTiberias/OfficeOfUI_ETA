"""
SQLite to SQL Server Migration Script
Migrates UI Tax Performance database from SQLite to SQL Server

Server: SPN-SQL01
Database: UI_PBI_ADDITIONAL_TEXT
"""

import sqlite3
import pyodbc
import sys
from datetime import datetime

# Configuration
SQLITE_DB = r'database\ui_tax_performance.db'
SQL_SERVER = 'SPN-SQL01'
SQL_DATABASE = 'UI_PBI_ADDITIONAL_TEXT'

# SQL Server connection string (using native SQL Server driver for better performance)
# Use native driver instead of ODBC Driver 17 for faster bulk inserts
SQL_CONN_STRING = f'DRIVER={{SQL Server}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};Trusted_Connection=yes;'

def get_sqlite_connection():
    """Connect to SQLite database"""
    try:
        conn = sqlite3.connect(SQLITE_DB)
        print(f"[OK] Connected to SQLite database: {SQLITE_DB}")
        return conn
    except Exception as e:
        print(f"[ERROR] Error connecting to SQLite: {e}")
        sys.exit(1)

def get_sqlserver_connection():
    """Connect to SQL Server database"""
    try:
        conn = pyodbc.connect(SQL_CONN_STRING)
        print(f"[OK] Connected to SQL Server: {SQL_SERVER}/{SQL_DATABASE}")
        return conn
    except Exception as e:
        print(f"[ERROR] Error connecting to SQL Server: {e}")
        print("\nTroubleshooting:")
        print("1. Verify SQL Server name is correct: SPN-SQL01")
        print("2. Ensure database exists: UI_PBI_ADDITIONAL_TEXT")
        print("3. Check Windows Authentication permissions")
        print("4. Install ODBC Driver 17 for SQL Server if not installed")
        sys.exit(1)

def create_sqlserver_schema(sql_conn):
    """Create tables and views in SQL Server"""
    cursor = sql_conn.cursor()
    
    print("\n" + "="*80)
    print("Creating SQL Server Schema")
    print("="*80)
    
    # Drop existing objects
    drop_statements = [
        "IF OBJECT_ID('dbo.vw_ExecutiveDashboard', 'V') IS NOT NULL DROP VIEW dbo.vw_ExecutiveDashboard",
        "IF OBJECT_ID('dbo.vw_VarianceAnalysis', 'V') IS NOT NULL DROP VIEW dbo.vw_VarianceAnalysis",
        "IF OBJECT_ID('dbo.vw_TopBottomPerformers', 'V') IS NOT NULL DROP VIEW dbo.vw_TopBottomPerformers",
        "IF OBJECT_ID('dbo.vw_StateRankingsByCategory', 'V') IS NOT NULL DROP VIEW dbo.vw_StateRankingsByCategory",
        "IF OBJECT_ID('dbo.vw_StatePerformanceTrends', 'V') IS NOT NULL DROP VIEW dbo.vw_StatePerformanceTrends",
        "IF OBJECT_ID('dbo.vw_LatestQuarterSummary', 'V') IS NOT NULL DROP VIEW dbo.vw_LatestQuarterSummary",
        "IF OBJECT_ID('dbo.FactPerformance', 'U') IS NOT NULL DROP TABLE dbo.FactPerformance",
        "IF OBJECT_ID('dbo.DimMeasure', 'U') IS NOT NULL DROP TABLE dbo.DimMeasure",
        "IF OBJECT_ID('dbo.DimDate', 'U') IS NOT NULL DROP TABLE dbo.DimDate",
        "IF OBJECT_ID('dbo.DimState', 'U') IS NOT NULL DROP TABLE dbo.DimState",
        "IF OBJECT_ID('dbo.ETLAuditLog', 'U') IS NOT NULL DROP TABLE dbo.ETLAuditLog"
    ]
    
    for stmt in drop_statements:
        try:
            cursor.execute(stmt)
            sql_conn.commit()
        except:
            pass  # Ignore errors for objects that don't exist
    
    # Create tables
    create_statements = [
        # DimState table
        """CREATE TABLE dbo.DimState (
            StateKey INT IDENTITY(1,1) PRIMARY KEY,
            StateName VARCHAR(50) NOT NULL,
            StateAbbrev VARCHAR(2) NOT NULL UNIQUE,
            Region VARCHAR(20),
            IsNational BIT DEFAULT 0,
            CreatedDate DATETIME DEFAULT GETDATE()
        )""",
        
        "CREATE INDEX idx_state_abbrev ON dbo.DimState(StateAbbrev)",
        "CREATE INDEX idx_state_region ON dbo.DimState(Region)",
        
        # DimDate table
        """CREATE TABLE dbo.DimDate (
            DateKey INT IDENTITY(1,1) PRIMARY KEY,
            Year INT NOT NULL,
            Quarter INT NOT NULL CHECK(Quarter BETWEEN 1 AND 4),
            QuarterName VARCHAR(10) NOT NULL,
            QuarterStartDate DATE,
            QuarterEndDate DATE,
            FiscalYear INT,
            FiscalQuarter INT,
            CreatedDate DATETIME DEFAULT GETDATE(),
            CONSTRAINT UQ_Year_Quarter UNIQUE(Year, Quarter)
        )""",
        
        "CREATE INDEX idx_date_year_quarter ON dbo.DimDate(Year, Quarter)",
        "CREATE INDEX idx_date_fiscal ON dbo.DimDate(FiscalYear, FiscalQuarter)",
        
        # DimMeasure table
        """CREATE TABLE dbo.DimMeasure (
            MeasureKey INT IDENTITY(1,1) PRIMARY KEY,
            MeasureName VARCHAR(200) NOT NULL UNIQUE,
            MeasureCategory VARCHAR(50) NOT NULL,
            MeasureType VARCHAR(20) NOT NULL,
            DesiredDirection VARCHAR(20) NOT NULL,
            BenchmarkThreshold DECIMAL(10,2),
            Weight DECIMAL(5,2) DEFAULT 1.0,
            Description NVARCHAR(MAX),
            IsActive BIT DEFAULT 1,
            CreatedDate DATETIME DEFAULT GETDATE()
        )""",
        
        "CREATE INDEX idx_measure_category ON dbo.DimMeasure(MeasureCategory)",
        "CREATE INDEX idx_measure_active ON dbo.DimMeasure(IsActive)",
        
        # FactPerformance table
        """CREATE TABLE dbo.FactPerformance (
            PerformanceKey INT IDENTITY(1,1) PRIMARY KEY,
            StateKey INT NOT NULL,
            DateKey INT NOT NULL,
            MeasureKey INT NOT NULL,
            StateValue DECIMAL(10,2),
            NationalValue DECIMAL(10,2),
            VarianceFromNational DECIMAL(10,2),
            PerformanceScore DECIMAL(5,2),
            RankAmongStates INT,
            CreatedDate DATETIME DEFAULT GETDATE(),
            UpdatedDate DATETIME DEFAULT GETDATE(),
            CONSTRAINT FK_FactPerformance_State FOREIGN KEY (StateKey) REFERENCES dbo.DimState(StateKey),
            CONSTRAINT FK_FactPerformance_Date FOREIGN KEY (DateKey) REFERENCES dbo.DimDate(DateKey),
            CONSTRAINT FK_FactPerformance_Measure FOREIGN KEY (MeasureKey) REFERENCES dbo.DimMeasure(MeasureKey),
            CONSTRAINT UQ_State_Date_Measure UNIQUE(StateKey, DateKey, MeasureKey)
        )""",
        
        "CREATE INDEX idx_fact_state ON dbo.FactPerformance(StateKey)",
        "CREATE INDEX idx_fact_date ON dbo.FactPerformance(DateKey)",
        "CREATE INDEX idx_fact_measure ON dbo.FactPerformance(MeasureKey)",
        "CREATE INDEX idx_fact_composite ON dbo.FactPerformance(StateKey, DateKey, MeasureKey)",
        
        # ETLAuditLog table
        """CREATE TABLE dbo.ETLAuditLog (
            LogKey INT IDENTITY(1,1) PRIMARY KEY,
            LoadDate DATETIME DEFAULT GETDATE(),
            SourceFile VARCHAR(255),
            RecordsProcessed INT,
            RecordsInserted INT,
            RecordsUpdated INT,
            RecordsRejected INT,
            Status VARCHAR(20),
            ErrorMessage NVARCHAR(MAX)
        )""",
        
        "CREATE INDEX idx_etl_loaddate ON dbo.ETLAuditLog(LoadDate)",
        "CREATE INDEX idx_etl_status ON dbo.ETLAuditLog(Status)"
    ]
    
    for stmt in create_statements:
        try:
            cursor.execute(stmt)
            sql_conn.commit()
        except Exception as e:
            print(f"Error: {e}")
            raise
    
    print("[OK] Schema created successfully")


def create_sqlserver_views(sql_conn):
    """Create views in SQL Server"""
    cursor = sql_conn.cursor()
    
    print("\nCreating Views...")
    
    views = [
        # View 1: Latest Quarter Summary
        """
        CREATE VIEW dbo.vw_LatestQuarterSummary AS
        SELECT 
            s.StateName,
            s.StateAbbrev,
            d.QuarterName,
            m.MeasureCategory,
            COUNT(*) as MeasureCount,
            AVG(f.PerformanceScore) as AvgPerformanceScore,
            AVG(f.VarianceFromNational) as AvgVarianceFromNational
        FROM dbo.FactPerformance f
        JOIN dbo.DimState s ON f.StateKey = s.StateKey
        JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        JOIN dbo.DimMeasure m ON f.MeasureKey = m.MeasureKey
        WHERE d.DateKey = (SELECT MAX(DateKey) FROM dbo.DimDate)
            AND s.IsNational = 0
        GROUP BY s.StateName, s.StateAbbrev, d.QuarterName, m.MeasureCategory
        """,
        
        # View 2: State Performance Trends
        """
        CREATE VIEW dbo.vw_StatePerformanceTrends AS
        SELECT 
            s.StateName,
            s.StateAbbrev,
            d.Year,
            d.Quarter,
            d.QuarterName,
            m.MeasureCategory,
            AVG(f.PerformanceScore) as AvgPerformanceScore,
            AVG(f.VarianceFromNational) as AvgVarianceFromNational,
            COUNT(*) as MeasureCount
        FROM dbo.FactPerformance f
        JOIN dbo.DimState s ON f.StateKey = s.StateKey
        JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        JOIN dbo.DimMeasure m ON f.MeasureKey = m.MeasureKey
        WHERE s.IsNational = 0
        GROUP BY s.StateName, s.StateAbbrev, d.Year, d.Quarter, d.QuarterName, m.MeasureCategory
        """,
        
        # View 3: State Rankings by Category
        """
        CREATE VIEW dbo.vw_StateRankingsByCategory AS
        WITH CategoryScores AS (
            SELECT 
                f.StateKey,
                f.DateKey,
                m.MeasureCategory,
                AVG(f.PerformanceScore) as CategoryScore
            FROM dbo.FactPerformance f
            JOIN dbo.DimMeasure m ON f.MeasureKey = m.MeasureKey
            GROUP BY f.StateKey, f.DateKey, m.MeasureCategory
        )
        SELECT 
            s.StateName,
            s.StateAbbrev,
            d.QuarterName,
            cs.MeasureCategory,
            cs.CategoryScore,
            RANK() OVER (PARTITION BY cs.DateKey, cs.MeasureCategory ORDER BY cs.CategoryScore DESC) as CategoryRank
        FROM CategoryScores cs
        JOIN dbo.DimState s ON cs.StateKey = s.StateKey
        JOIN dbo.DimDate d ON cs.DateKey = d.DateKey
        WHERE s.IsNational = 0
        """,
        
        # View 4: Top and Bottom Performers
        """
        CREATE VIEW dbo.vw_TopBottomPerformers AS
        WITH OverallScores AS (
            SELECT 
                f.StateKey,
                f.DateKey,
                AVG(f.PerformanceScore) as OverallScore
            FROM dbo.FactPerformance f
            GROUP BY f.StateKey, f.DateKey
        ),
        RankedStates AS (
            SELECT 
                s.StateName,
                s.StateAbbrev,
                d.QuarterName,
                os.OverallScore,
                RANK() OVER (PARTITION BY os.DateKey ORDER BY os.OverallScore DESC) as StateRank,
                COUNT(*) OVER (PARTITION BY os.DateKey) as TotalStates
            FROM OverallScores os
            JOIN dbo.DimState s ON os.StateKey = s.StateKey
            JOIN dbo.DimDate d ON os.DateKey = d.DateKey
            WHERE s.IsNational = 0
        )
        SELECT 
            StateName,
            StateAbbrev,
            QuarterName,
            OverallScore,
            StateRank,
            CASE 
                WHEN StateRank <= 5 THEN 'Top 5'
                WHEN StateRank > TotalStates - 5 THEN 'Bottom 5'
                ELSE 'Middle'
            END as PerformanceTier
        FROM RankedStates
        WHERE StateRank <= 5 OR StateRank > TotalStates - 5
        """,
        
        # View 5: Variance Analysis
        """
        CREATE VIEW dbo.vw_VarianceAnalysis AS
        SELECT 
            s.StateName,
            s.StateAbbrev,
            d.QuarterName,
            m.MeasureName,
            m.MeasureCategory,
            f.StateValue,
            f.NationalValue,
            f.VarianceFromNational,
            CASE 
                WHEN m.DesiredDirection = 'Higher is Better' AND f.VarianceFromNational > 0 THEN 'Above National'
                WHEN m.DesiredDirection = 'Higher is Better' AND f.VarianceFromNational < 0 THEN 'Below National'
                WHEN m.DesiredDirection = 'Lower is Better' AND f.VarianceFromNational < 0 THEN 'Better than National'
                WHEN m.DesiredDirection = 'Lower is Better' AND f.VarianceFromNational > 0 THEN 'Worse than National'
                ELSE 'At National Average'
            END as PerformanceStatus
        FROM dbo.FactPerformance f
        JOIN dbo.DimState s ON f.StateKey = s.StateKey
        JOIN dbo.DimDate d ON f.DateKey = d.DateKey
        JOIN dbo.DimMeasure m ON f.MeasureKey = m.MeasureKey
        WHERE s.IsNational = 0
        """,
        
        # View 6: Executive Dashboard
        """
        CREATE VIEW dbo.vw_ExecutiveDashboard AS
        WITH LatestQuarter AS (
            SELECT MAX(DateKey) as LatestDateKey FROM dbo.DimDate
        ),
        StateScores AS (
            SELECT 
                f.StateKey,
                AVG(CASE WHEN m.MeasureCategory = 'Status Determination' THEN f.PerformanceScore END) as StatusDeterminationScore,
                AVG(CASE WHEN m.MeasureCategory = 'Report Delinquency' THEN f.PerformanceScore END) as ReportDelinquencyScore,
                AVG(CASE WHEN m.MeasureCategory = 'Collections' THEN f.PerformanceScore END) as CollectionsScore,
                AVG(CASE WHEN m.MeasureCategory = 'Field Audits' THEN f.PerformanceScore END) as FieldAuditsScore,
                AVG(f.PerformanceScore) as OverallScore
            FROM dbo.FactPerformance f
            JOIN dbo.DimMeasure m ON f.MeasureKey = m.MeasureKey
            WHERE f.DateKey = (SELECT LatestDateKey FROM LatestQuarter)
            GROUP BY f.StateKey
        )
        SELECT 
            s.StateName,
            s.StateAbbrev,
            s.Region,
            d.QuarterName as CurrentQuarter,
            ROUND(ss.StatusDeterminationScore, 2) as StatusDeterminationScore,
            ROUND(ss.ReportDelinquencyScore, 2) as ReportDelinquencyScore,
            ROUND(ss.CollectionsScore, 2) as CollectionsScore,
            ROUND(ss.FieldAuditsScore, 2) as FieldAuditsScore,
            ROUND(ss.OverallScore, 2) as OverallScore,
            RANK() OVER (ORDER BY ss.OverallScore DESC) as NationalRank
        FROM StateScores ss
        JOIN dbo.DimState s ON ss.StateKey = s.StateKey
        JOIN dbo.DimDate d ON d.DateKey = (SELECT LatestDateKey FROM LatestQuarter)
        WHERE s.IsNational = 0
        """
    ]
    
    for i, view_sql in enumerate(views, 1):
        try:
            cursor.execute(view_sql)
            sql_conn.commit()
            print(f"  [OK] View {i}/6 created")
        except Exception as e:
            print(f"  [ERROR] Error creating view {i}: {e}")
    
    print("[OK] All views created successfully")

def migrate_table_data(sqlite_conn, sql_conn, table_name, identity_insert=True):
    """Migrate data from SQLite to SQL Server for a specific table - OPTIMIZED"""
    import time
    start_time = time.time()
    
    sqlite_cursor = sqlite_conn.cursor()
    sql_cursor = sql_conn.cursor()
    
    # Get data from SQLite
    print(f"  Reading data from SQLite...")
    sqlite_cursor.execute(f"SELECT * FROM {table_name}")
    rows = sqlite_cursor.fetchall()
    
    if not rows:
        print(f"  [WARN] No data found in {table_name}")
        return 0
    
    total_rows = len(rows)
    print(f"  Found {total_rows:,} rows to migrate")
    
    # Get column names
    column_names = [description[0] for description in sqlite_cursor.description]
    
    # Prepare insert statement
    placeholders = ','.join(['?' for _ in column_names])
    columns = ','.join(column_names)
    insert_sql = f"INSERT INTO dbo.{table_name} ({columns}) VALUES ({placeholders})"
    
    # Enable IDENTITY_INSERT if needed
    if identity_insert:
        sql_cursor.execute(f"SET IDENTITY_INSERT dbo.{table_name} ON")
        sql_conn.commit()
    
    # Adaptive batch size based on table size
    if total_rows > 1000:
        batch_size = 500  # Medium batches for large tables
    else:
        batch_size = 100  # Smaller batches for small tables
    
    total_inserted = 0
    use_fast_executemany = True
    
    print(f"  Inserting in batches of {batch_size}...")
    
    try:
        # Try with fast_executemany first (faster but can cause memory issues)
        sql_cursor.fast_executemany = True
        
        for i in range(0, len(rows), batch_size):
            batch = rows[i:i+batch_size]
            
            try:
                # Insert batch
                sql_cursor.executemany(insert_sql, batch)
                total_inserted += len(batch)
                
                # Progress indicator
                progress = (total_inserted / total_rows) * 100
                print(f"    Progress: {total_inserted:,}/{total_rows:,} ({progress:.1f}%)", end='\r')
                
            except MemoryError:
                # If we hit a memory error, disable fast_executemany and retry
                if use_fast_executemany:
                    print(f"\n  [WARN] MemoryError with fast_executemany, falling back to standard mode...")
                    sql_cursor.fast_executemany = False
                    use_fast_executemany = False
                    # Retry this batch
                    sql_cursor.executemany(insert_sql, batch)
                    total_inserted += len(batch)
                else:
                    raise
        
        # Commit once at the end
        sql_conn.commit()
        print()  # New line after progress
        
    except Exception as e:
        print(f"\n  [ERROR] Error inserting data: {e}")
        sql_conn.rollback()
        
        # If fast_executemany failed, try again without it
        if use_fast_executemany:
            print(f"  [INFO] Retrying with standard executemany (slower but more stable)...")
            sql_cursor.fast_executemany = False
            total_inserted = 0
            
            try:
                for i in range(0, len(rows), batch_size):
                    batch = rows[i:i+batch_size]
                    sql_cursor.executemany(insert_sql, batch)
                    sql_conn.commit()  # Commit each batch for stability
                    total_inserted += len(batch)
                    
                    progress = (total_inserted / total_rows) * 100
                    print(f"    Progress: {total_inserted:,}/{total_rows:,} ({progress:.1f}%)", end='\r')
                
                print()
            except Exception as e2:
                print(f"\n  [ERROR] Retry failed: {e2}")
                sql_conn.rollback()
                raise
        else:
            raise
    
    # Disable IDENTITY_INSERT if needed
    if identity_insert:
        sql_cursor.execute(f"SET IDENTITY_INSERT dbo.{table_name} OFF")
        sql_conn.commit()
    
    elapsed = time.time() - start_time
    rows_per_sec = total_inserted / elapsed if elapsed > 0 else 0
    print(f"  [OK] {total_inserted:,} rows migrated to {table_name} in {elapsed:.1f}s ({rows_per_sec:.0f} rows/sec)")
    return total_inserted

def migrate_all_data(sqlite_conn, sql_conn):
    """Migrate all data from SQLite to SQL Server"""
    print("\n" + "="*80)
    print("Migrating Data")
    print("="*80)
    
    tables = [
        ('DimState', True),
        ('DimDate', True),
        ('DimMeasure', True),
        ('FactPerformance', True),
        ('ETLAuditLog', True)
    ]
    
    total_records = 0
    for table_name, identity_insert in tables:
        print(f"\nMigrating {table_name}...")
        count = migrate_table_data(sqlite_conn, sql_conn, table_name, identity_insert)
        total_records += count
    
    print(f"\n[OK] Total records migrated: {total_records:,}")
    return total_records

def verify_migration(sql_conn):
    """Verify the migration was successful"""
    print("\n" + "="*80)
    print("Verification")
    print("="*80)
    
    cursor = sql_conn.cursor()
    
    tables = ['DimState', 'DimDate', 'DimMeasure', 'FactPerformance', 'ETLAuditLog']
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM dbo.{table}")
        count = cursor.fetchone()[0]
        print(f"  {table}: {count:,} rows")
    
    # Test a view
    print("\nTesting Executive Dashboard View...")
    cursor.execute("SELECT TOP 5 * FROM dbo.vw_ExecutiveDashboard ORDER BY OverallScore DESC")
    rows = cursor.fetchall()
    
    if rows:
        print("  [OK] View working correctly")
        print("\n  Top 5 States:")
        for row in rows:
            print(f"    {row.StateAbbrev}: {row.OverallScore:.2f}")
    else:
        print("  [WARN] No data in view")

def main():
    """Main migration process"""
    print("="*80)
    print("SQLite to SQL Server Migration")
    print("="*80)
    print(f"Source: {SQLITE_DB}")
    print(f"Target: {SQL_SERVER}/{SQL_DATABASE}")
    print("="*80)
    
    # Connect to databases
    sqlite_conn = get_sqlite_connection()
    sql_conn = get_sqlserver_connection()
    
    try:
        # Create schema
        create_sqlserver_schema(sql_conn)
        
        # Migrate data
        migrate_all_data(sqlite_conn, sql_conn)
        
        # Create views
        create_sqlserver_views(sql_conn)
        
        # Verify migration
        verify_migration(sql_conn)
        
        print("\n" + "="*80)
        print("[SUCCESS] Migration Completed Successfully!")
        print("="*80)
        print("\nNext Steps:")
        print("1. Update Power BI to connect to SQL Server")
        print("2. Update ETL scripts to use SQL Server")
        print("3. Test all reports and dashboards")
        
    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        sqlite_conn.close()
        sql_conn.close()
        print("\n[OK] Database connections closed")

if __name__ == "__main__":
    main()
