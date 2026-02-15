import sqlite3
import pandas as pd

conn = sqlite3.connect('database/ui_tax_performance.db')

# Check which states have data
print("States with data in FactPerformance:")
print("=" * 80)
df = pd.read_sql("""
    SELECT s.StateAbbrev, s.StateName, COUNT(*) as RecordCount
    FROM FactPerformance f
    JOIN DimState s ON f.StateKey = s.StateKey
    WHERE s.IsNational = 0
    GROUP BY s.StateAbbrev, s.StateName
    ORDER BY s.StateName
""", conn)
print(df.to_string(index=False))

print("\n\nChecking Maryland specifically:")
print("=" * 80)
md_data = pd.read_sql("""
    SELECT COUNT(*) as TotalRecords
    FROM FactPerformance f
    JOIN DimState s ON f.StateKey = s.StateKey
    WHERE s.StateAbbrev = 'MD'
""", conn)
print(f"Maryland records in database: {md_data['TotalRecords'].iloc[0]}")

# Check source CSV
print("\n\nChecking source CSV file:")
print("=" * 80)
source_df = pd.read_csv('DataFiles/master_ui_tax_metrics.csv')
md_source = source_df[source_df['State'] == 'Maryland']
print(f"Maryland records in source CSV: {len(md_source)}")

if len(md_source) > 0:
    print("\nSample Maryland data from CSV:")
    print(md_source.head(10))
    
    print("\n\nMaryland quarters in CSV:")
    print(md_source.groupby(['Year', 'Quarter']).size())

conn.close()
