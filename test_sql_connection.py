"""
Test SQL Server Connection
"""
import pyodbc
import sys

SQL_SERVER = 'SPN-SQL01'
SQL_DATABASE = 'UI_PBI_ADDITIONAL_TEXT'

print("Testing SQL Server Connection...")
print(f"Server: {SQL_SERVER}")
print(f"Database: {SQL_DATABASE}")
print("-" * 60)

try:
    # Try to connect
    conn_str = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};Trusted_Connection=yes;Connection Timeout=5;'
    print(f"Connection string: {conn_str}")
    print("\nAttempting connection...")
    
    conn = pyodbc.connect(conn_str, timeout=5)
    print("[SUCCESS] Connected to SQL Server!")
    
    cursor = conn.cursor()
    
    # Test query
    cursor.execute("SELECT COUNT(*) FROM DimState WHERE StateName = 'Alabama'")
    result = cursor.fetchone()
    
    if result[0] > 0:
        print(f"\n[INFO] Alabama already exists in SQL Server DimState table")
    else:
        print(f"\n[INFO] Alabama NOT in SQL Server DimState table")
    
    # Check all states
    cursor.execute("""
        SELECT s.StateName, COUNT(*) as RecordCount
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE s.IsNational = 0
        GROUP BY s.StateName
        ORDER BY s.StateName
    """)
    
    print("\nCurrent states in SQL Server FactPerformance:")
    for row in cursor.fetchall():
        print(f"  {row[0]:20s} : {row[1]:4d} records")
    
    conn.close()
    print("\n[SUCCESS] Connection test completed")
    
except pyodbc.Error as e:
    print(f"\n[ERROR] SQL Server connection failed!")
    print(f"Error: {e}")
    print("\nPossible issues:")
    print("1. SQL Server name might be incorrect")
    print("2. Database might not exist")
    print("3. Windows Authentication might not have permissions")
    print("4. SQL Server might be offline or unreachable")
    print("5. ODBC Driver 17 might not be installed")
    sys.exit(1)
    
except Exception as e:
    print(f"\n[ERROR] Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
