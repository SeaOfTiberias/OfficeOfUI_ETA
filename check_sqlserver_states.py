"""
Check all states in SQL Server
"""
import pyodbc

SQL_SERVER = 'SPN-SQL01'
SQL_DATABASE = 'UI_PBI_ADDITIONAL_TEXT'
SQL_CONN_STRING = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};Trusted_Connection=yes;Connection Timeout=30;'

print("Checking SQL Server Database...")
print("=" * 60)

try:
    conn = pyodbc.connect(SQL_CONN_STRING)
    cursor = conn.cursor()
    
    # Check all states in DimState
    print("\nStates in DimState table:")
    cursor.execute("SELECT StateName, StateAbbrev FROM DimState WHERE IsNational = 0 ORDER BY StateName")
    for row in cursor.fetchall():
        print(f"  {row[0]:20s} ({row[1]})")
    
    # Check all states with data in FactPerformance
    print("\nStates with data in FactPerformance:")
    cursor.execute("""
        SELECT s.StateName, COUNT(*) as RecordCount
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE s.IsNational = 0
        GROUP BY s.StateName
        ORDER BY s.StateName
    """)
    
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(f"  {row[0]:20s} : {row[1]:4d} records")
        print(f"\nTotal states with data: {len(rows)}")
    else:
        print("  No data found!")
    
    conn.close()
    
except Exception as e:
    print(f"Error: {e}")
