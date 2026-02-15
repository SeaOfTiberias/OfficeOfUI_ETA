# SQL Server Migration Guide

## Overview

This guide documents the migration of the UI Tax Performance database from SQLite to SQL Server.

**Target Server:** SPN-SQL01  
**Target Database:** UI_PBI_ADDITIONAL_TEXT  
**Migration Date:** February 12, 2026

---

## Why Migrate to SQL Server?

### Issues with SQLite in Power BI
- ❌ Limited Power BI support (requires third-party connectors)
- ❌ No native DirectQuery support
- ❌ Poor performance with large datasets
- ❌ Limited concurrent user support
- ❌ No enterprise security features

### Benefits of SQL Server
- ✅ Native Power BI integration
- ✅ DirectQuery and Import modes supported
- ✅ Enterprise-grade performance
- ✅ Multi-user concurrent access
- ✅ Row-level security (RLS) support
- ✅ Scheduled refresh capabilities
- ✅ Better integration with Azure and Power BI Service

---

## Migration Steps

### Prerequisites

1. **Install ODBC Driver for SQL Server**
   ```powershell
   # Download and install from:
   # https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
   ```

2. **Verify SQL Server Access**
   - Ensure you have Windows Authentication access to SPN-SQL01
   - Verify database UI_PBI_ADDITIONAL_TEXT exists
   - Confirm you have CREATE TABLE permissions

3. **Install Python Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Step 1: Run Migration Script

```bash
python migrate_to_sqlserver.py
```

**What this script does:**
1. Connects to both SQLite and SQL Server
2. Creates all tables in SQL Server (DimState, DimDate, DimMeasure, FactPerformance)
3. Migrates all data (preserving keys and relationships)
4. Creates all 6 executive views
5. Verifies data integrity
6. Provides migration summary

**Expected Output:**
```
================================================================================
SQLite to SQL Server Migration
================================================================================
Source: database\ui_tax_performance.db
Target: SPN-SQL01/UI_PBI_ADDITIONAL_TEXT
================================================================================
✓ Connected to SQLite database
✓ Connected to SQL Server
✓ Schema created successfully
✓ 3,286 rows migrated to FactPerformance
✓ All views created successfully
✓ Migration Completed Successfully!
```

### Step 2: Update Database Configuration

The `db_config.py` file is already configured to use SQL Server by default:

```python
DATABASE_TYPE = 'sqlserver'  # Already set
```

If you need to switch back to SQLite for testing:
```python
DATABASE_TYPE = 'sqlite'
```

### Step 3: Test the Migration

Run the verification script:

```bash
python check_db.py
```

This will verify:
- All tables exist
- Data counts match
- Views are working
- Relationships are intact

---

## Database Schema

### Tables Created

1. **DimState** - State dimension (52 states)
   - StateKey (Primary Key)
   - StateName, StateAbbrev
   - Region, IsNational

2. **DimDate** - Date dimension (20 quarters)
   - DateKey (Primary Key)
   - Year, Quarter, QuarterName
   - FiscalYear, FiscalQuarter

3. **DimMeasure** - Performance measures (31 measures)
   - MeasureKey (Primary Key)
   - MeasureName, MeasureCategory
   - DesiredDirection, BenchmarkThreshold

4. **FactPerformance** - Performance metrics (3,286 records)
   - PerformanceKey (Primary Key)
   - StateKey, DateKey, MeasureKey (Foreign Keys)
   - StateValue, NationalValue
   - PerformanceScore, RankAmongStates

5. **ETLAuditLog** - ETL audit trail
   - LogKey (Primary Key)
   - LoadDate, SourceFile
   - RecordsProcessed, Status

### Views Created

1. **vw_LatestQuarterSummary** - Current quarter performance
2. **vw_StatePerformanceTrends** - Historical trends
3. **vw_StateRankingsByCategory** - Category-based rankings
4. **vw_TopBottomPerformers** - Top 5 and Bottom 5 states
5. **vw_VarianceAnalysis** - Variance from national averages
6. **vw_ExecutiveDashboard** - Executive summary view

---

## Connecting Power BI to SQL Server

### Method 1: Direct Connection (Recommended)

1. Open Power BI Desktop
2. Click **Get Data** → **SQL Server**
3. Enter connection details:
   - **Server:** `SPN-SQL01`
   - **Database:** `UI_PBI_ADDITIONAL_TEXT`
   - **Data Connectivity mode:** DirectQuery (for real-time) or Import
4. Click **OK**
5. Select tables:
   - FactPerformance
   - DimState
   - DimDate
   - DimMeasure
   - All views (vw_*)
6. Click **Load**

### Method 2: Using Views (Simplified)

For executive dashboards, you can connect directly to views:

1. Get Data → SQL Server
2. Select only the views you need:
   - `vw_ExecutiveDashboard` - For executive summary
   - `vw_StatePerformanceTrends` - For trend analysis
   - `vw_StateRankingsByCategory` - For rankings

**Benefits:**
- Pre-calculated metrics
- Simpler data model
- Faster report development
- No need to create relationships

### Connection String

For advanced scenarios, use this connection string:

```
Server=SPN-SQL01;Database=UI_PBI_ADDITIONAL_TEXT;Trusted_Connection=True;
```

---

## Updating ETL Scripts

### Current ETL Script (etl_load_data.py)

The ETL script needs to be updated to use SQL Server. Here's what changes:

**Before (SQLite):**
```python
import sqlite3
conn = sqlite3.connect('database/ui_tax_performance.db')
```

**After (SQL Server):**
```python
from db_config import get_connection
conn = get_connection()  # Automatically uses SQL Server
```

### Key Differences

1. **Auto-increment columns:**
   - SQLite: `AUTOINCREMENT`
   - SQL Server: `IDENTITY(1,1)`

2. **Current timestamp:**
   - SQLite: `CURRENT_TIMESTAMP`
   - SQL Server: `GETDATE()`

3. **LIMIT clause:**
   - SQLite: `SELECT * FROM table LIMIT 10`
   - SQL Server: `SELECT TOP 10 * FROM table`

4. **Parameter placeholders:**
   - SQLite: `?`
   - SQL Server: `?` (same, but pyodbc handles it differently)

The `db_config.py` module handles these differences automatically.

---

## Testing Checklist

### Database Verification

- [ ] All tables exist in SQL Server
- [ ] Row counts match SQLite database
- [ ] All views are created and working
- [ ] Foreign key relationships are intact
- [ ] Indexes are created

### Data Integrity

- [ ] DimState has 52 states
- [ ] DimDate has 20 quarters (2021 Q1 - 2025 Q2)
- [ ] DimMeasure has 31 measures
- [ ] FactPerformance has 3,286 records
- [ ] No NULL values in key columns

### Application Testing

- [ ] ETL script runs successfully
- [ ] Report generation works
- [ ] Power BI connects successfully
- [ ] All visualizations display correctly
- [ ] Performance is acceptable

### Power BI Testing

- [ ] DirectQuery mode works
- [ ] Import mode works
- [ ] All measures calculate correctly
- [ ] Filters work as expected
- [ ] Drill-through works
- [ ] Export to Excel works

---

## Performance Optimization

### Indexing Strategy

The migration script creates these indexes:

**DimState:**
- `idx_state_abbrev` on StateAbbrev
- `idx_state_region` on Region

**DimDate:**
- `idx_date_year_quarter` on (Year, Quarter)
- `idx_date_fiscal` on (FiscalYear, FiscalQuarter)

**DimMeasure:**
- `idx_measure_category` on MeasureCategory
- `idx_measure_active` on IsActive

**FactPerformance:**
- `idx_fact_state` on StateKey
- `idx_fact_date` on DateKey
- `idx_fact_measure` on MeasureKey
- `idx_fact_composite` on (StateKey, DateKey, MeasureKey)

### Query Optimization Tips

1. **Use views for common queries** - Pre-calculated aggregations
2. **Enable DirectQuery** - For real-time data
3. **Partition large tables** - If data grows significantly
4. **Update statistics** - Run `UPDATE STATISTICS` regularly
5. **Monitor query performance** - Use SQL Server Profiler

---

## Troubleshooting

### Issue: Cannot connect to SQL Server

**Error:** `[Microsoft][ODBC Driver 17 for SQL Server] Login failed`

**Solutions:**
1. Verify Windows Authentication is enabled
2. Check SQL Server allows remote connections
3. Ensure firewall allows SQL Server traffic
4. Verify database exists: `UI_PBI_ADDITIONAL_TEXT`

### Issue: ODBC Driver not found

**Error:** `[Microsoft][ODBC Driver Manager] Data source name not found`

**Solution:**
1. Download ODBC Driver 17 for SQL Server
2. Install from: https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
3. Restart Python/Power BI after installation

### Issue: Permission denied

**Error:** `CREATE TABLE permission denied`

**Solution:**
1. Request `db_ddladmin` role on database
2. Or request `CREATE TABLE` permission
3. Contact database administrator

### Issue: Data mismatch

**Error:** Row counts don't match

**Solution:**
1. Re-run migration script
2. Check ETL audit log for errors
3. Verify source SQLite database is current

### Issue: Views not working

**Error:** `Invalid object name 'dbo.vw_ExecutiveDashboard'`

**Solution:**
1. Verify views were created: `SELECT * FROM sys.views`
2. Re-run view creation section of migration script
3. Check for SQL syntax errors in view definitions

---

## Rollback Plan

If you need to revert to SQLite:

1. **Update db_config.py:**
   ```python
   DATABASE_TYPE = 'sqlite'
   ```

2. **Verify SQLite database exists:**
   ```bash
   ls database/ui_tax_performance.db
   ```

3. **Test connection:**
   ```bash
   python check_db.py
   ```

4. **Update Power BI:**
   - Remove SQL Server connection
   - Add SQLite connection (requires third-party connector)

---

## Maintenance

### Regular Tasks

**Daily:**
- Monitor ETL job success
- Check error logs

**Weekly:**
- Review query performance
- Update statistics if needed

**Monthly:**
- Archive old audit logs
- Review and optimize slow queries
- Check database size and growth

### Backup Strategy

**SQL Server handles backups automatically**, but verify:

1. Database is included in backup plan
2. Backup retention meets requirements
3. Test restore procedure periodically

### Adding New Data

The process remains the same:

```bash
# 1. Update source CSV
# 2. Run ETL
python etl_load_data.py

# 3. Generate reports
python generate_reports.py
```

The ETL script will automatically use SQL Server based on `db_config.py`.

---

## Next Steps

### Immediate (After Migration)

1. ✅ Run migration script
2. ✅ Verify data integrity
3. ✅ Test Power BI connection
4. ✅ Update documentation

### Short Term (1-2 weeks)

1. **Rebuild Power BI dashboards** with SQL Server connection
2. **Train users** on new connection method
3. **Monitor performance** and optimize as needed
4. **Document any issues** and solutions

### Long Term (1-3 months)

1. **Implement Row-Level Security (RLS)** for state-specific access
2. **Set up scheduled refresh** in Power BI Service
3. **Create data warehouse** for historical analysis
4. **Implement change data capture (CDC)** for incremental loads

---

## Support Contacts

**Database Issues:**
- SQL Server DBA team
- Server: SPN-SQL01

**Application Issues:**
- Review this documentation
- Check ETL audit logs
- Examine error messages

**Power BI Issues:**
- Power BI administrator
- Microsoft Power BI support

---

## Appendix: SQL Server vs SQLite Comparison

| Feature | SQLite | SQL Server |
|---------|--------|------------|
| **Power BI Support** | Limited (3rd party) | Native |
| **DirectQuery** | No | Yes |
| **Concurrent Users** | Limited | Unlimited |
| **Max Database Size** | 281 TB (theoretical) | 524 PB |
| **Security** | File-based | Enterprise (RLS, encryption) |
| **Performance** | Good for small data | Excellent at scale |
| **Backup** | File copy | Enterprise backup tools |
| **Cost** | Free | License required |
| **Maintenance** | Minimal | Regular DBA tasks |

---

## Conclusion

The migration to SQL Server provides:

✅ **Better Power BI integration** - Native support, DirectQuery  
✅ **Improved performance** - Optimized for analytics  
✅ **Enterprise features** - Security, backup, monitoring  
✅ **Scalability** - Ready for growth  
✅ **Multi-user support** - Concurrent access  

The database structure remains identical, ensuring all existing reports and analyses continue to work with minimal changes.

---

**Document Version:** 1.0  
**Last Updated:** February 12, 2026  
**Status:** ✅ Ready for Migration
