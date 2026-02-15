# Maryland & South Carolina Reports - Issue Resolution

## Problem Identified

Maryland and South Carolina were **not skipped** - they have data in the database (527 records each). However, their executive reports weren't being generated due to a **data availability mismatch**.

## Root Cause

**Different states have data through different quarters:**
- **CA, NC, OH, TX**: Have data through **2025 Q2** (18 quarters)
- **MD, SC**: Have data through **2025 Q1** (17 quarters)

The original report generator was looking for the **global latest quarter** (2025 Q2), which meant:
- ✅ CA, NC, OH, TX had data for 2025 Q2 → Reports generated
- ❌ MD, SC had no data for 2025 Q2 → Reports skipped (empty dataset)

## Solution Implemented

Modified the `get_latest_quarter_data()` method in `generate_reports.py` to use **each state's latest available quarter** instead of the global latest.

### Before (Problematic Query):
```sql
WITH LatestQuarter AS (
    SELECT MAX(DateKey) as LatestDateKey FROM DimDate 
    WHERE DateKey IN (SELECT DISTINCT DateKey FROM FactPerformance)
)
-- Uses same quarter for ALL states
WHERE f.DateKey = (SELECT LatestDateKey FROM LatestQuarter)
```

### After (Fixed Query):
```sql
WITH StateLatestQuarter AS (
    SELECT 
        f.StateKey,
        MAX(f.DateKey) as LatestDateKey  -- Latest for EACH state
    FROM FactPerformance f
    GROUP BY f.StateKey
)
-- Uses each state's latest available quarter
JOIN StateLatestQuarter slq ON f.StateKey = slq.StateKey 
    AND f.DateKey = slq.LatestDateKey
```

## Results

✅ **All 6 states now have executive reports:**
- California (2025 Q2)
- Maryland (2025 Q1) ← **NOW INCLUDED**
- North Carolina (2025 Q2)
- Ohio (2025 Q2)
- South Carolina (2025 Q1) ← **NOW INCLUDED**
- Texas (2025 Q2)

## Maryland Performance Summary

```
OVERALL PERFORMANCE
----------------------------------
Overall Score:              49.6/100
National Ranking:           #6 out of 6 states
Region:                     South
Reporting Period:           2025 Q1

CATEGORY PERFORMANCE SCORES
----------------------------------
Status Determination         59.0/100  [NEEDS ATTENTION]
Collections                  50.3/100  [NEEDS ATTENTION]
Report Delinquency           46.8/100  [CRITICAL]
Field Audits                 42.3/100  [CRITICAL]

KEY INSIGHTS
----------------------------------
  • [-] Overall performance is CRITICAL. Immediate action required.
  • [-] Bottom 5 national performer - benchmark against top states.
```

## South Carolina Performance Summary

```
OVERALL PERFORMANCE
----------------------------------
Overall Score:              52.9/100
National Ranking:           #5 out of 6 states
Region:                     South
Reporting Period:           2025 Q1

CATEGORY PERFORMANCE SCORES
----------------------------------
Status Determination         64.5/100  [NEEDS ATTENTION]
Collections                  56.4/100  [NEEDS ATTENTION]
Report Delinquency           50.5/100  [NEEDS ATTENTION]
Field Audits                 40.1/100  [CRITICAL]
```

## Files Generated

### Executive Summaries
- ✅ `Executive_Summary_CA_20260212.txt` (2025 Q2)
- ✅ `Executive_Summary_MD_20260212.txt` (2025 Q1) ← **NEW**
- ✅ `Executive_Summary_NC_20260212.txt` (2025 Q2)
- ✅ `Executive_Summary_OH_20260212.txt` (2025 Q2)
- ✅ `Executive_Summary_SC_20260212.txt` (2025 Q1) ← **NEW**
- ✅ `Executive_Summary_TX_20260212.txt` (2025 Q2)

### Excel Exports
- ✅ `State_Analysis_MD_*.xlsx` ← **NEW**
- ✅ `State_Analysis_SC_*.xlsx` ← **NEW**

## Data Completeness

| State | Quarters | Latest Quarter | Records |
|-------|----------|----------------|---------|
| California | 18 | 2025 Q2 | 558 |
| Maryland | 17 | 2025 Q1 | 527 |
| North Carolina | 18 | 2025 Q2 | 558 |
| Ohio | 18 | 2025 Q2 | 558 |
| South Carolina | 17 | 2025 Q1 | 527 |
| Texas | 18 | 2025 Q2 | 558 |

**Total**: 3,286 records across 6 states

## Next Steps

1. ✅ **Reports Complete** - All 6 states now have executive summaries
2. **Data Update** - When 2025 Q2 data becomes available for MD and SC:
   - Update `master_ui_tax_metrics.csv`
   - Run `python etl_load_data.py`
   - Run `python generate_reports.py`
3. **Power BI** - Connect to database and build dashboards
4. **Distribution** - Share reports with state CIOs

## Lesson Learned

When working with time-series data from multiple sources, always account for:
- **Data availability differences** between entities
- **Reporting lag** (some states may report later than others)
- **Flexible queries** that handle missing periods gracefully

The fix ensures the system is **robust** and will work correctly even when states have different data availability.

---

**Status**: ✅ **RESOLVED**  
**All 6 tracked states now have complete executive reports!**
