# Power BI Connection - Quick Reference

## Connection Details

**Server:** `SPN-SQL01`  
**Database:** `UI_PBI_ADDITIONAL_TEXT`  
**Authentication:** Windows Authentication  

---

## Method 1: Connect to Tables (Full Control)

1. **Get Data** → **SQL Server**
2. Enter server and database
3. Select tables:
   - `FactPerformance` (main fact table)
   - `DimState` (state dimension)
   - `DimDate` (date dimension)
   - `DimMeasure` (measure dimension)
4. Power BI will auto-detect relationships
5. Build your visuals

**Use this when:** You want full control over measures and calculations

---

## Method 2: Connect to Views (Quick Start)

1. **Get Data** → **SQL Server**
2. Enter server and database
3. Select views:
   - `vw_ExecutiveDashboard` (executive summary)
   - `vw_StatePerformanceTrends` (trends)
   - `vw_StateRankingsByCategory` (rankings)
4. Data is pre-aggregated and ready to use
5. Just add to visuals

**Use this when:** You want quick dashboards with pre-calculated metrics

---

## Recommended Approach

### For Executive Dashboards
Use `vw_ExecutiveDashboard` - it has:
- Overall performance scores
- Category scores (Collections, Field Audits, etc.)
- National rankings
- Current quarter data

### For Detailed Analysis
Use the fact and dimension tables:
- More flexibility
- Custom calculations
- Drill-down capabilities

---

## Connection String (Advanced)

```
Server=SPN-SQL01;Database=UI_PBI_ADDITIONAL_TEXT;Trusted_Connection=True;
```

---

## DirectQuery vs Import

### DirectQuery (Recommended for Real-Time)
- ✅ Always shows latest data
- ✅ No refresh needed
- ✅ Works with large datasets
- ⚠️ Slightly slower visuals

### Import (Recommended for Performance)
- ✅ Faster visuals
- ✅ Works offline
- ⚠️ Needs scheduled refresh
- ⚠️ Data not real-time

---

## Sample DAX Measures

### Overall Performance Score
```dax
Overall Score = 
AVERAGE(FactPerformance[PerformanceScore])
```

### State Rank
```dax
State Rank = 
RANKX(
    ALL(DimState[StateName]),
    [Overall Score],
    ,
    DESC
)
```

### Performance Status
```dax
Performance Status = 
SWITCH(
    TRUE(),
    [Overall Score] >= 80, "Strong",
    [Overall Score] >= 60, "Moderate",
    "Needs Improvement"
)
```

---

## Quick Test Query

Run this in SQL Server Management Studio to verify data:

```sql
-- Test the executive dashboard view
SELECT TOP 10 
    StateAbbrev,
    OverallScore,
    NationalRank
FROM dbo.vw_ExecutiveDashboard
ORDER BY OverallScore DESC
```

---

## Troubleshooting

### "Cannot connect to server"
- Verify server name: `SPN-SQL01`
- Check network connectivity
- Ensure SQL Server is running

### "Login failed"
- Use Windows Authentication
- Verify you have access to the database
- Contact DBA if needed

### "No data in visuals"
- Check filters
- Verify data exists: Run test query above
- Refresh data model

---

## Next Steps After Connection

1. ✅ Create relationships (auto-detected)
2. ✅ Build executive summary page
3. ✅ Add state comparison page
4. ✅ Create trend analysis page
5. ✅ Publish to Power BI Service

---

**Need Help?**
- See `MIGRATION_COMPLETE.md` for full details
- See `SQL_SERVER_MIGRATION.md` for troubleshooting
- Run `python test_sqlserver_connection.py` to verify connection
