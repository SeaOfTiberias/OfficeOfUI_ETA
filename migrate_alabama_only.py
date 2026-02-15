"""
Quick SQL Server Migration for Alabama Data
Migrates only the new Alabama data to SQL Server
"""

import sqlite3
import pyodbc
import sys

# Configuration
SQLITE_DB = r'database\ui_tax_performance.db'
SQL_SERVER = 'SPN-SQL01'
SQL_DATABASE = 'UI_PBI_ADDITIONAL_TEXT'

SQL_CONN_STRING = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};Trusted_Connection=yes;'

print("=" * 80)
print("Quick Alabama Data Migration to SQL Server")
print("=" * 80)

try:
    # Connect to SQLite
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    print(f"[OK] Connected to SQLite")
    
    # Connect to SQL Server
    sql_conn = pyodbc.connect(SQL_CONN_STRING)
    print(f"[OK] Connected to SQL Server: {SQL_SERVER}/{SQL_DATABASE}")
    
    # Get Alabama StateKey from SQL Server (or insert if not exists)
    sql_cursor = sql_conn.cursor()
    
    # Check if Alabama exists in SQL Server
    result = sql_cursor.execute("SELECT StateKey FROM DimState WHERE StateName = 'Alabama'").fetchone()
    
    if result:
        alabama_key = result[0]
        print(f"[INFO] Alabama already exists in SQL Server with StateKey: {alabama_key}")
    else:
        # Get Alabama data from SQLite
        sqlite_cursor = sqlite_conn.cursor()
        alabama_data = sqlite_cursor.execute("""
            SELECT StateName, StateAbbrev, Region, IsNational 
            FROM DimState 
            WHERE StateName = 'Alabama'
        """).fetchone()
        
        if alabama_data:
            # Insert Alabama into SQL Server
            sql_cursor.execute("""
                INSERT INTO DimState (StateName, StateAbbrev, Region, IsNational)
                VALUES (?, ?, ?, ?)
            """, alabama_data)
            sql_conn.commit()
            
            # Get the new StateKey
            alabama_key = sql_cursor.execute("SELECT StateKey FROM DimState WHERE StateName = 'Alabama'").fetchone()[0]
            print(f"[OK] Alabama inserted into SQL Server with StateKey: {alabama_key}")
        else:
            print("[ERROR] Alabama not found in SQLite database")
            sys.exit(1)
    
    # Now migrate Alabama's performance data
    sqlite_cursor = sqlite_conn.cursor()
    
    # Get Alabama performance data from SQLite
    alabama_facts = sqlite_cursor.execute("""
        SELECT 
            f.StateKey, f.DateKey, f.MeasureKey, 
            f.StateValue, f.NationalValue, f.VarianceFromNational,
            f.PerformanceScore, f.RankAmongStates
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE s.StateName = 'Alabama'
    """).fetchall()
    
    print(f"[INFO] Found {len(alabama_facts)} Alabama records in SQLite")
    
    # Delete existing Alabama data from SQL Server (if any)
    sql_cursor.execute("""
        DELETE FROM FactPerformance 
        WHERE StateKey = ?
    """, (alabama_key,))
    sql_conn.commit()
    print(f"[OK] Cleared existing Alabama data from SQL Server")
    
    # Insert Alabama data
    inserted = 0
    for row in alabama_facts:
        try:
            sql_cursor.execute("""
                INSERT INTO FactPerformance 
                (StateKey, DateKey, MeasureKey, StateValue, NationalValue, 
                 VarianceFromNational, PerformanceScore, RankAmongStates)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (alabama_key, row[1], row[2], row[3], row[4], row[5], row[6], row[7]))
            inserted += 1
        except Exception as e:
            print(f"[WARN] Error inserting row: {e}")
    
    sql_conn.commit()
    print(f"[OK] Inserted {inserted} Alabama records into SQL Server")
    
    # Verify
    result = sql_cursor.execute("""
        SELECT COUNT(*) 
        FROM FactPerformance 
        WHERE StateKey = ?
    """, (alabama_key,)).fetchone()
    
    print(f"\n[VERIFY] Alabama records in SQL Server: {result[0]}")
    
    # Show all states now in SQL Server
    sql_cursor.execute("""
        SELECT s.StateName, COUNT(*) as RecordCount
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE s.IsNational = 0
        GROUP BY s.StateName
        ORDER BY s.StateName
    """)
    
    print("\nAll states in SQL Server:")
    print("-" * 40)
    for row in sql_cursor.fetchall():
        print(f"{row[0]:20s} : {row[1]:4d} records")
    
    print("\n" + "=" * 80)
    print("[SUCCESS] Alabama data migrated successfully!")
    print("=" * 80)
    print("\nNext step: Refresh your Power BI dashboard to see Alabama data")
    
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
