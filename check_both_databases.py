import sqlite3

# Check SQLite database
print("=" * 60)
print("SQLite Database Check")
print("=" * 60)

conn = sqlite3.connect('database/ui_tax_performance.db')
cursor = conn.cursor()

# Check Alabama records
result = cursor.execute('''
    SELECT COUNT(*) 
    FROM FactPerformance f 
    JOIN DimState s ON f.StateKey = s.StateKey 
    WHERE s.StateName = "Alabama"
''').fetchone()
print(f'\nAlabama records in SQLite FactPerformance: {result[0]}')

# Check all states
result = cursor.execute('''
    SELECT s.StateName, COUNT(*) as RecordCount
    FROM FactPerformance f 
    JOIN DimState s ON f.StateKey = s.StateKey 
    WHERE s.IsNational = 0
    GROUP BY s.StateName
    ORDER BY s.StateName
''').fetchall()

print('\nAll states in SQLite database:')
print('-' * 60)
for state, count in result:
    print(f'{state:20s} : {count:4d} records')

conn.close()

# Check SQL Server database
print("\n" + "=" * 60)
print("SQL Server Database Check")
print("=" * 60)

try:
    import pyodbc
    conn_str = (
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=SPN-SQL01;'
        'DATABASE=UI_PBI_ADDITIONAL_TEXT;'
        'Trusted_Connection=yes;'
    )
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    # Check Alabama records
    result = cursor.execute('''
        SELECT COUNT(*) 
        FROM FactPerformance f 
        JOIN DimState s ON f.StateKey = s.StateKey 
        WHERE s.StateName = 'Alabama'
    ''').fetchone()
    print(f'\nAlabama records in SQL Server FactPerformance: {result[0]}')
    
    # Check all states
    cursor.execute('''
        SELECT s.StateName, COUNT(*) as RecordCount
        FROM FactPerformance f 
        JOIN DimState s ON f.StateKey = s.StateKey 
        WHERE s.IsNational = 0
        GROUP BY s.StateName
        ORDER BY s.StateName
    ''')
    
    print('\nAll states in SQL Server database:')
    print('-' * 60)
    for row in cursor.fetchall():
        print(f'{row[0]:20s} : {row[1]:4d} records')
    
    conn.close()
    
except Exception as e:
    print(f'\nSQL Server check failed: {e}')
    print('\nNote: You need to migrate the data to SQL Server.')
    print('Run: python migrate_to_sqlserver.py')
