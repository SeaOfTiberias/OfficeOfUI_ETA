"""
Quick Alabama Data Migration to SQL Server
Optimized for high-latency connections (540ms+)
"""

import sqlite3
import pyodbc
import sys
import time

# Configuration
SQLITE_DB = r'database\ui_tax_performance.db'
SQL_SERVER = 'SPN-SQL01'
SQL_DATABASE = 'UI_PBI_ADDITIONAL_TEXT'

# Optimized for high latency - longer timeouts, smaller batches
SQL_CONN_STRING = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};Trusted_Connection=yes;Connection Timeout=30;'

print("=" * 80)
print("Alabama Data Migration to SQL Server")
print("Optimized for High-Latency Connection")
print("=" * 80)

def retry_operation(func, max_retries=3, delay=2):
    """Retry an operation with exponential backoff"""
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = delay * (2 ** attempt)
                print(f"  [RETRY] Attempt {attempt + 1} failed, retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise e

try:
    # Connect to SQLite
    print("\n[1/6] Connecting to SQLite...")
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    print("  [OK] Connected to SQLite")
    
    # Connect to SQL Server with retry
    print("\n[2/6] Connecting to SQL Server...")
    def connect_sql():
        return pyodbc.connect(SQL_CONN_STRING)
    
    sql_conn = retry_operation(connect_sql)
    sql_conn.timeout = 30  # 30 second timeout for queries
    print(f"  [OK] Connected to SQL Server: {SQL_SERVER}/{SQL_DATABASE}")
    
    sql_cursor = sql_conn.cursor()
    
    # Check if Alabama exists in SQL Server
    print("\n[3/6] Checking Alabama in SQL Server...")
    result = sql_cursor.execute("SELECT StateKey FROM DimState WHERE StateName = 'Alabama'").fetchone()
    
    if result:
        alabama_key = result[0]
        print(f"  [OK] Alabama exists with StateKey: {alabama_key}")
    else:
        # Get Alabama data from SQLite
        print("  [INFO] Alabama not found, adding to DimState...")
        sqlite_cursor = sqlite_conn.cursor()
        alabama_data = sqlite_cursor.execute("""
            SELECT StateName, StateAbbrev, Region, IsNational 
            FROM DimState 
            WHERE StateName = 'Alabama'
        """).fetchone()
        
        if alabama_data:
            def insert_alabama():
                sql_cursor.execute("""
                    INSERT INTO DimState (StateName, StateAbbrev, Region, IsNational)
                    VALUES (?, ?, ?, ?)
                """, alabama_data)
                sql_conn.commit()
            
            retry_operation(insert_alabama)
            alabama_key = sql_cursor.execute("SELECT StateKey FROM DimState WHERE StateName = 'Alabama'").fetchone()[0]
            print(f"  [OK] Alabama inserted with StateKey: {alabama_key}")
        else:
            print("  [ERROR] Alabama not found in SQLite database")
            sys.exit(1)
    
    # Get Alabama performance data from SQLite
    print("\n[4/6] Loading Alabama data from SQLite...")
    sqlite_cursor = sqlite_conn.cursor()
    
    alabama_facts = sqlite_cursor.execute("""
        SELECT 
            f.StateKey, f.DateKey, f.MeasureKey, 
            f.StateValue, f.NationalValue, f.VarianceFromNational,
            f.PerformanceScore, f.RankAmongStates
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE s.StateName = 'Alabama'
    """).fetchall()
    
    print(f"  [OK] Found {len(alabama_facts)} Alabama records in SQLite")
    
    # Delete existing Alabama data from SQL Server
    print("\n[5/6] Clearing existing Alabama data from SQL Server...")
    def delete_existing():
        sql_cursor.execute("DELETE FROM FactPerformance WHERE StateKey = ?", (alabama_key,))
        sql_conn.commit()
    
    retry_operation(delete_existing)
    print("  [OK] Existing data cleared")
    
    # Insert Alabama data with small batches and retry logic
    print(f"\n[6/6] Inserting {len(alabama_facts)} Alabama records...")
    print("  (Using small batches for high-latency connection)")
    
    inserted = 0
    failed = 0
    batch_size = 10  # Small batches for high latency
    
    for i in range(0, len(alabama_facts), batch_size):
        batch = alabama_facts[i:i+batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(alabama_facts) + batch_size - 1) // batch_size
        
        def insert_batch():
            for row in batch:
                sql_cursor.execute("""
                    INSERT INTO FactPerformance 
                    (StateKey, DateKey, MeasureKey, StateValue, NationalValue, 
                     VarianceFromNational, PerformanceScore, RankAmongStates)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (alabama_key, row[1], row[2], row[3], row[4], row[5], row[6], row[7]))
            sql_conn.commit()
        
        try:
            retry_operation(insert_batch)
            inserted += len(batch)
            if batch_num % 5 == 0:  # Progress update every 5 batches
                print(f"  Progress: {batch_num}/{total_batches} batches ({inserted} records)")
        except Exception as e:
            print(f"  [WARN] Batch {batch_num} failed after retries: {e}")
            failed += len(batch)
    
    print(f"  [OK] Inserted {inserted} records ({failed} failed)")
    
    # Verify
    print("\n" + "=" * 80)
    print("Verification")
    print("=" * 80)
    
    result = sql_cursor.execute("""
        SELECT COUNT(*) 
        FROM FactPerformance 
        WHERE StateKey = ?
    """, (alabama_key,)).fetchone()
    
    print(f"\nAlabama records in SQL Server: {result[0]}")
    
    # Show all states
    sql_cursor.execute("""
        SELECT s.StateName, COUNT(*) as RecordCount
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE s.IsNational = 0
        GROUP BY s.StateName
        ORDER BY s.StateName
    """)
    
    print("\nAll states in SQL Server:")
    print("-" * 60)
    for row in sql_cursor.fetchall():
        print(f"{row[0]:20s} : {row[1]:4d} records")
    
    print("\n" + "=" * 80)
    if inserted > 0:
        print("[SUCCESS] Alabama data migrated successfully!")
        print("=" * 80)
        print(f"\nMigrated: {inserted} records")
        if failed > 0:
            print(f"Failed: {failed} records (may need manual retry)")
        print("\nNext step: Refresh your Power BI dashboard to see Alabama data")
    else:
        print("[PARTIAL] Migration completed with errors")
        print("=" * 80)
        print("Some records may not have been inserted due to connection issues.")
        print("You may need to run this script again or use manual import.")
    
except Exception as e:
    print(f"\n[ERROR] Migration failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

finally:
    if 'sqlite_conn' in locals():
        sqlite_conn.close()
    if 'sql_conn' in locals():
        sql_conn.close()
    print("\n[OK] Database connections closed")
