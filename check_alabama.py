import sqlite3

conn = sqlite3.connect('database/ui_tax_performance.db')
cursor = conn.cursor()

result = cursor.execute("""
SELECT s.StateName, d.QuarterName, COUNT(*) as MeasureCount 
FROM FactPerformance f 
JOIN DimState s ON f.StateKey = s.StateKey 
JOIN DimDate d ON f.DateKey = d.DateKey 
WHERE d.QuarterName = '2025 Q3' AND s.IsNational = 0 
GROUP BY s.StateName, d.QuarterName 
ORDER BY s.StateName
""").fetchall()

print('State                | Quarter    | Measures')
print('-' * 50)
for r in result:
    print(f'{r[0]:20s} | {r[1]:10s} | {r[2]:3d}')

conn.close()
