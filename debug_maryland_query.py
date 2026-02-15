"""
Debug the latest quarter query for Maryland
"""

import sqlite3
import pandas as pd

conn = sqlite3.connect('database/ui_tax_performance.db')

print("=" * 80)
print("DEBUGGING MARYLAND DATA QUERY")
print("=" * 80)

# Check what the latest quarter is
print("\n1. Latest quarter in database:")
latest = pd.read_sql("""
    SELECT MAX(d.DateKey) as LatestDateKey, d.QuarterName
    FROM DimDate d
    WHERE d.DateKey IN (SELECT DISTINCT DateKey FROM FactPerformance)
""", conn)
print(latest)

# Check what data exists for Maryland in that quarter
print("\n2. Maryland data in latest quarter:")
md_latest = pd.read_sql("""
    WITH LatestQuarter AS (
        SELECT MAX(DateKey) as LatestDateKey FROM DimDate 
        WHERE DateKey IN (SELECT DISTINCT DateKey FROM FactPerformance)
    )
    SELECT COUNT(*) as RecordCount
    FROM FactPerformance f
    JOIN DimState s ON f.StateKey = s.StateKey
    WHERE f.DateKey = (SELECT LatestDateKey FROM LatestQuarter)
        AND s.StateAbbrev = 'MD'
""", conn)
print(f"Records: {md_latest['RecordCount'].iloc[0]}")

# Check all quarters for Maryland
print("\n3. All quarters with Maryland data:")
all_quarters = pd.read_sql("""
    SELECT d.QuarterName, COUNT(*) as RecordCount
    FROM FactPerformance f
    JOIN DimState s ON f.StateKey = s.StateKey
    JOIN DimDate d ON f.DateKey = d.DateKey
    WHERE s.StateAbbrev = 'MD'
    GROUP BY d.QuarterName
    ORDER BY d.Year DESC, d.Quarter DESC
""", conn)
print(all_quarters)

# Check if Maryland has fewer measures than other states
print("\n4. Comparing measure counts by state (latest quarter):")
measure_counts = pd.read_sql("""
    WITH LatestQuarter AS (
        SELECT MAX(DateKey) as LatestDateKey FROM DimDate 
        WHERE DateKey IN (SELECT DISTINCT DateKey FROM FactPerformance)
    )
    SELECT s.StateAbbrev, COUNT(*) as MeasureCount
    FROM FactPerformance f
    JOIN DimState s ON f.StateKey = s.StateKey
    WHERE f.DateKey = (SELECT LatestDateKey FROM LatestQuarter)
        AND s.IsNational = 0
    GROUP BY s.StateAbbrev
    ORDER BY s.StateAbbrev
""", conn)
print(measure_counts)

conn.close()
