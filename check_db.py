import sqlite3
import pandas as pd

conn = sqlite3.connect('database/ui_tax_performance.db')

# Check what's in the executive dashboard view
print("Checking vw_ExecutiveDashboard...")
try:
    dashboard = pd.read_sql("SELECT * FROM vw_ExecutiveDashboard", conn)
    print(f"Found {len(dashboard)} records")
    print(dashboard.head())
except Exception as e:
    print(f"Error: {e}")

# Check fact table
print("\nChecking FactPerformance...")
fact = pd.read_sql("SELECT COUNT(*) as count FROM FactPerformance", conn)
print(f"FactPerformance has {fact['count'].iloc[0]} records")

# Check latest date
print("\nChecking latest date...")
latest = pd.read_sql("""
    SELECT d.QuarterName, COUNT(*) as records
    FROM FactPerformance f
    JOIN DimDate d ON f.DateKey = d.DateKey
    GROUP BY d.QuarterName
    ORDER BY d.Year DESC, d.Quarter DESC
    LIMIT 5
""", conn)
print(latest)

# Check states
print("\nChecking states...")
states = pd.read_sql("SELECT * FROM DimState WHERE IsNational = 0 LIMIT 10", conn)
print(states)

conn.close()
