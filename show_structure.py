"""
Database Structure Visualization
Generate a simple diagram showing the star schema
"""

import sqlite3
import pandas as pd

conn = sqlite3.connect('database/ui_tax_performance.db')

print("=" * 100)
print("US DOL UNEMPLOYMENT INSURANCE TAX PERFORMANCE SYSTEM")
print("DATABASE STRUCTURE")
print("=" * 100)
print()

# Get table information
tables = {
    'DimState': 'State dimension (52 states + national)',
    'DimDate': 'Date dimension (quarters from 2021-2025)',
    'DimMeasure': 'Performance measure definitions',
    'FactPerformance': 'Core performance metrics fact table',
    'ETLAuditLog': 'ETL execution audit trail'
}

print("TABLES:")
print("-" * 100)
for table, description in tables.items():
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table:20s} {count:>8,} records  - {description}")

print()
print("=" * 100)
print("STAR SCHEMA STRUCTURE")
print("=" * 100)
print()
print("                           ┌─────────────────┐")
print("                           │    DimDate      │")
print("                           │  (20 quarters)  │")
print("                           └────────┬────────┘")
print("                                    │")
print("                                    │ DateKey")
print("                                    │")
print("┌─────────────────┐                 │                 ┌─────────────────┐")
print("│    DimState     │                 │                 │   DimMeasure    │")
print("│   (52 states)   │                 │                 │  (31 measures)  │")
print("└────────┬────────┘                 │                 └────────┬────────┘")
print("         │                          │                          │")
print("         │ StateKey                 │                          │ MeasureKey")
print("         │                          │                          │")
print("         │         ┌────────────────┴────────────────┐         │")
print("         └────────▶│      FactPerformance            │◀────────┘")
print("                   │      (3,286 records)            │")
print("                   │                                 │")
print("                   │  • StateValue                   │")
print("                   │  • NationalValue                │")
print("                   │  • VarianceFromNational         │")
print("                   │  • PerformanceScore (0-100)     │")
print("                   │  • RankAmongStates              │")
print("                   └─────────────────────────────────┘")
print()
print("=" * 100)
print("KEY METRICS")
print("=" * 100)
print()

# Get latest quarter stats
latest_quarter = conn.execute("""
    SELECT d.QuarterName, COUNT(DISTINCT f.StateKey) as States, 
           COUNT(DISTINCT f.MeasureKey) as Measures,
           COUNT(*) as TotalRecords
    FROM FactPerformance f
    JOIN DimDate d ON f.DateKey = d.DateKey
    WHERE d.DateKey = (SELECT MAX(DateKey) FROM DimDate WHERE DateKey IN (SELECT DISTINCT DateKey FROM FactPerformance))
    GROUP BY d.QuarterName
""").fetchone()

if latest_quarter:
    print(f"Latest Quarter:        {latest_quarter[0]}")
    print(f"States Tracked:        {latest_quarter[1]}")
    print(f"Measures per State:    {latest_quarter[2]}")
    print(f"Total Data Points:     {latest_quarter[3]:,}")
    print()

# Get measure categories
categories = conn.execute("""
    SELECT MeasureCategory, COUNT(*) as MeasureCount
    FROM DimMeasure
    WHERE IsActive = 1
    GROUP BY MeasureCategory
    ORDER BY MeasureCount DESC
""").fetchall()

print("MEASURE CATEGORIES:")
print("-" * 100)
for category, count in categories:
    print(f"  {category:30s} {count:>3} measures")

print()
print("=" * 100)
print("EXECUTIVE VIEWS")
print("=" * 100)
print()

views = [
    ('vw_LatestQuarterSummary', 'Current quarter performance by category'),
    ('vw_StatePerformanceTrends', 'Historical trends over time'),
    ('vw_StateRankingsByCategory', 'Rankings within each category'),
    ('vw_TopBottomPerformers', 'Top 5 and bottom 5 states'),
    ('vw_VarianceAnalysis', 'State vs national comparisons'),
    ('vw_ExecutiveDashboard', 'Executive summary with all scores')
]

for view_name, description in views:
    print(f"  {view_name:30s} - {description}")

print()
print("=" * 100)
print("SAMPLE DATA - Top Performing States (Latest Quarter)")
print("=" * 100)
print()

# Get top performers
top_performers = conn.execute("""
    WITH LatestQuarter AS (
        SELECT MAX(DateKey) as LatestDateKey FROM DimDate 
        WHERE DateKey IN (SELECT DISTINCT DateKey FROM FactPerformance)
    ),
    StateScores AS (
        SELECT 
            s.StateName,
            s.StateAbbrev,
            AVG(f.PerformanceScore) as OverallScore
        FROM FactPerformance f
        JOIN DimState s ON f.StateKey = s.StateKey
        WHERE f.DateKey = (SELECT LatestDateKey FROM LatestQuarter)
            AND s.IsNational = 0
            AND f.PerformanceScore IS NOT NULL
        GROUP BY s.StateName, s.StateAbbrev
    )
    SELECT StateName, StateAbbrev, ROUND(OverallScore, 1) as Score,
           RANK() OVER (ORDER BY OverallScore DESC) as Rank
    FROM StateScores
    ORDER BY OverallScore DESC
    LIMIT 10
""").fetchall()

print(f"{'Rank':<6s} {'State':<25s} {'Abbrev':<8s} {'Score':>10s}")
print("-" * 100)
for rank, (state, abbrev, score, _) in enumerate(top_performers, 1):
    print(f"#{rank:<5d} {state:<25s} {abbrev:<8s} {score:>10.1f}/100")

print()
print("=" * 100)
print()

conn.close()
