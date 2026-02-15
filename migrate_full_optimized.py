"""
Full Migration from SQLite to SQL Server
Optimized for high-latency connections with progress reporting
"""

import sqlite3
import pyodbc
import sys
import time

# Configuration
SQLITE_DB = r'database\ui_tax_performance.db'
SQL_SERVER = 'SPN-SQL01'
SQL_DATABASE = 'UI_PBI_ADDITIONAL_TEXT'
SQL_CONN_STRING = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};Trusted_Connection=yes;Connection Timeout=30;'

print("=" * 80)
print("Full Database Migration: SQLite → SQL Server")
print("Optimized for High-Latency Connection")
print("=" * 80)
print(f"Source: {SQLITE_DB}")
print(f"Target: {SQL_SERVER}/{SQL_DATABASE}")
print("=" * 80)

try:
    # Connect to databases
    print("\n[1/4] Connecting to databases...")
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sql_conn = pyodbc.connect(SQL_CONN_STRING)
    sql_conn.timeout = 30
    print("  [OK] Connected to both databases")
    
    sqlite_cursor = sqlite_conn.cursor()
    sql_cursor = sql_conn.cursor()
    
    # Migrate FactPerformance data
    print("\n[2/4] Loading data from SQLite...")
    
    # Get all fact data
    sqlite_cursor.execute("""
        SELECT 
            s.StateName,
            f.StateKey, f.DateKey, f.MeasureKey,
            f.StateValue, f.NationalValue, f.VarianceFromNational,
            f.PerformanceScore, f.RankAmongStates
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE s.IsNational = 0
        ORDER BY s.StateName
    """)
    
    all_facts = sqlite_cursor.fetchall()
    print(f"  [OK] Found {len(all_facts)} total records")
    
    # Group by state
    from collections import defaultdict
    state_data = defaultdict(list)
    for row in all_facts:
        state_name = row[0]
        state_data[state_name].append(row[1:])  # Skip state name
    
    print(f"  [OK] Data from {len(state_data)} states")
    
    # Clear existing FactPerformance data
    print("\n[3/4] Clearing existing FactPerformance data...")
    sql_cursor.execute("DELETE FROM FactPerformance")
    sql_conn.commit()
    print("  [OK] Cleared")
    
    # Insert data state by state
    print(f"\n[4/4] Migrating {len(all_facts)} records...")
    
    total_inserted = 0
    state_num = 0
    
    for state_name in sorted(state_data.keys()):
        state_num += 1
        records = state_data[state_name]
        
        print(f"\n  [{state_num}/{len(state_data)}] {state_name}: {len(records)} records")
        
        # Get SQL Server StateKey for this state
        sql_state_key = sql_cursor.execute(
            "SELECT StateKey FROM DimState WHERE StateName = ?", 
            (state_name,)
        ).fetchone()
        
        if not sql_state_key:
            print(f"    [WARN] State not found in SQL Server, skipping")
            continue
        
        sql_state_key = sql_state_key[0]
        
        # Insert in small batches
        batch_size = 20
        inserted = 0
        
        for i in range(0, len(records), batch_size):
            batch = records[i:i+batch_size]
            
            try:
                for row in batch:
                    sql_cursor.execute("""
                        INSERT INTO FactPerformance 
                        (StateKey, DateKey, MeasureKey, StateValue, NationalValue,
                         VarianceFromNational, PerformanceScore, RankAmongStates)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (sql_state_key, row[1], row[2], row[3], row[4], row[5], row[6], row[7]))
                
                sql_conn.commit()
                inserted += len(batch)
                
                # Progress update
                if (i + batch_size) % 100 == 0:
                    print(f"    Progress: {inserted}/{len(records)}")
                    
            except Exception as e:
                print(f"    [WARN] Batch failed: {e}")
                sql_conn.rollback()
        
        total_inserted += inserted
        print(f"    [OK] Inserted {inserted} records")
    
    # Verify
    print("\n" + "=" * 80)
    print("Verification")
    print("=" * 80)
    
    sql_cursor.execute("""
        SELECT s.StateName, COUNT(*) as RecordCount
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE s.IsNational = 0
        GROUP BY s.StateName
        ORDER BY s.StateName
    """)
    
    print("\nStates in SQL Server:")
    for row in sql_cursor.fetchall():
        print(f"  {row[0]:20s} : {row[1]:4d} records")
    
    print("\n" + "=" * 80)
    print(f"[SUCCESS] Migration completed!")
    print("=" * 80)
    print(f"Total records migrated: {total_inserted:,}")
    print("\nNext step: Refresh your Power BI dashboard")
    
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
