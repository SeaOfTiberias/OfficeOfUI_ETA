# US DOL Unemployment Insurance Tax Performance System

A modern, C-suite ready analytics solution for tracking and comparing state unemployment insurance tax performance metrics.

## Overview

This system transforms manually downloaded US Department of Labor (DOL) unemployment insurance data into executive-level insights using a star schema database and automated reporting.

### Key Features

✅ **Star Schema Database** - Proper dimensional modeling for fast, flexible analysis  
✅ **Executive Dashboards** - C-suite ready metrics and KPIs  
✅ **State Comparisons** - Easy benchmarking against national and regional peers  
✅ **Performance Scoring** - Normalized 0-100 scores for all metrics  
✅ **Automated Reporting** - Generate executive summaries with one command  
✅ **Excel Exports** - Detailed data exports for further analysis  

## Project Structure

```
OfficeOfUI_ETA/
├── database/
│   ├── schema.sql                    # Star schema database definition
│   └── ui_tax_performance.db         # SQLite database (legacy)
├── DataFiles/
│   ├── master_ui_tax_metrics.csv     # Source data (from HTML parsing)
│   ├── fact_state.csv                # State reference data
│   └── *.html                        # Raw HTML files from DOL website
├── reports/                          # Generated reports (created by scripts)
│   ├── Executive_Summary_*.txt       # State-specific summaries
│   ├── National_Comparison_*.txt     # All-state comparison
│   └── *.xlsx                        # Excel exports
├── etl_load_data.py                  # ETL pipeline to load database
├── generate_reports.py               # Executive report generation
├── migrate_to_sqlserver.py           # SQL Server migration script
├── db_config.py                      # Database configuration
├── MIGRATION_COMPLETE.md             # Migration summary
├── POWER_BI_CONNECTION.md            # Power BI connection guide
├── SQL_SERVER_MIGRATION.md           # Detailed migration guide
├── IMPLEMENTATION_PLAN.md            # Detailed implementation guide
└── README.md                         # This file
```

## Database Location

**Current Database:** SQL Server  
**Server:** SPN-SQL01  
**Database:** UI_PBI_ADDITIONAL_TEXT  
**Schema:** dbo  

> **Note:** The system was migrated from SQLite to SQL Server on February 12, 2026 for better Power BI integration. See `MIGRATION_COMPLETE.md` for details.

## Quick Start

### Prerequisites

- Python 3.8+
- Required packages (see requirements.txt)

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Run the ETL pipeline:**
```bash
python etl_load_data.py
```

This will:
- Create the SQLite database
- Load all dimension tables
- Transform and load performance metrics
- Calculate performance scores and rankings

3. **Generate executive reports:**
```bash
python generate_reports.py
```

This will create:
- Executive summaries for each tracked state
- National comparison report
- Excel exports for detailed analysis

## Database Schema

### Dimension Tables

**DimState** - State information
- StateKey (PK)
- StateName, StateAbbrev, Region
- IsNational (flag for national aggregate)

**DimDate** - Time dimension
- DateKey (PK)
- Year, Quarter, QuarterName
- FiscalYear, FiscalQuarter

**DimMeasure** - Performance measure definitions
- MeasureKey (PK)
- MeasureName, MeasureCategory
- DesiredDirection, BenchmarkThreshold, Weight

### Fact Table

**FactPerformance** - Core performance metrics
- StateKey, DateKey, MeasureKey (FKs)
- StateValue, NationalValue
- VarianceFromNational
- PerformanceScore (0-100 normalized)
- RankAmongStates

### Executive Views

- `vw_ExecutiveDashboard` - Current quarter summary with category scores
- `vw_StatePerformanceTrends` - Historical trends by category
- `vw_StateRankingsByCategory` - Rankings within each category
- `vw_TopBottomPerformers` - Top 5 and bottom 5 states
- `vw_VarianceAnalysis` - State vs national comparisons

## Performance Metrics

### Categories

1. **Status Determination** (4 measures)
   - New status determination timeliness
   - Successor status determination timeliness

2. **Report Delinquency** (6 measures)
   - Contributory and reimbursing report compliance

3. **Collections** (16 measures)
   - Contribution and reimbursement payment timeliness
   - Past due aging analysis

4. **Field Audits** (5 measures)
   - Audit coverage and effectiveness
   - Wage discovery and misclassification detection

### Performance Scoring

Each metric receives a **0-100 performance score** based on:
- Comparison to national average
- Direction (higher/lower is better)
- Meeting benchmark thresholds
- Weighted importance

**Score Interpretation:**
- 80-100: **Strong** (Green)
- 60-79: **Moderate** (Yellow)
- 0-59: **Needs Improvement** (Red)

## Usage Examples

### Query the Database

```python
import sqlite3
import pandas as pd

conn = sqlite3.connect('database/ui_tax_performance.db')

# Get latest quarter executive dashboard
dashboard = pd.read_sql("SELECT * FROM vw_ExecutiveDashboard", conn)
print(dashboard)

# Get California's performance trends
trends = pd.read_sql("""
    SELECT * FROM vw_StatePerformanceTrends 
    WHERE StateAbbrev = 'CA'
    ORDER BY Year, Quarter
""", conn)
print(trends)

conn.close()
```

### Generate Custom Report

```python
from generate_reports import ExecutiveAnalytics

analytics = ExecutiveAnalytics()
analytics.connect()

# Generate report for specific state
analytics.generate_executive_summary_report('CA')

# Export to Excel
analytics.export_to_excel('CA')

analytics.close()
```

### Run ETL for New Data

```python
from etl_load_data import UITaxPerformanceETL

etl = UITaxPerformanceETL()
etl.run_full_etl()
```

## Tracked States

Currently tracking 7 states:
- **Alabama (AL)** - South
- **California (CA)** - West
- **Maryland (MD)** - South
- **North Carolina (NC)** - South
- **Ohio (OH)** - Midwest
- **South Carolina (SC)** - South
- **Texas (TX)** - South


## Data Source

**US Department of Labor**  
Employment & Training Administration  
Tax Performance System - Computed Measures Data Compilation  
https://oui.doleta.gov/unemploy/ranking.asp

**Data Coverage:**
- Time Period: 2021 Q1 - 2025 Q3
- Frequency: Quarterly
- Metrics: 31 performance measures per state


## Power BI Integration

The star schema database is now hosted on SQL Server for native Power BI integration:

**Connection Details:**
- **Server:** SPN-SQL01
- **Database:** UI_PBI_ADDITIONAL_TEXT
- **Authentication:** Windows Authentication

### Quick Start

1. **Connect to SQL Server:**
   - Get Data → SQL Server
   - Server: `SPN-SQL01`
   - Database: `UI_PBI_ADDITIONAL_TEXT`
   - Choose DirectQuery or Import mode

2. **Import tables:**
   - FactPerformance (fact table)
   - DimState, DimDate, DimMeasure (dimensions)
   - Executive views (pre-aggregated)

3. **Benefits:**
   - ✅ Native Power BI support (no third-party connectors)
   - ✅ DirectQuery support for real-time data
   - ✅ Fast refresh times
   - ✅ Multi-user concurrent access
   - ✅ Enterprise security (RLS support)
   - ✅ Works seamlessly with Power BI Service

**For detailed connection instructions, see `POWER_BI_CONNECTION.md`**

## Maintenance

### Adding New Quarter Data

When new quarterly data is available from the DOL website, follow these steps:

**Step 1: Download HTML files**
- Go to https://oui.doleta.gov/unemploy/ranking.asp
- Download new HTML files for each state
- Save them to `DataFiles/` directory
- Naming format: `Computed Measures - Data Compilation - [StateName]- [YYYY] Q[#].html`

**Step 2: Parse HTML files to update master CSV**
```bash
cd DataFiles
python import_usdol_tps_data.py
cd ..
```
This will:
- Parse all HTML files in the DataFiles directory
- Extract state, year, quarter, and measure data
- Generate/update `master_ui_tax_metrics.csv`

**Step 3: Load data into SQLite database**
```bash
python etl_load_data.py
```
This will:
- Create/update the SQLite database schema
- Load dimension tables (states, dates, measures)
- Transform and load fact table with performance metrics
- Calculate performance scores and rankings

**Step 4: Migrate to SQL Server (for Power BI)**
```bash
python migrate_to_sqlserver.py
```
This will:
- Connect to SQL Server (SPN-SQL01)
- Drop and recreate all tables
- Migrate all data from SQLite to SQL Server
- Verify data integrity

**Step 5: Refresh Power BI**
- Open your Power BI dashboard
- Click "Refresh" to pull the latest data from SQL Server

**Step 6: Generate executive reports (optional)**
```bash
python generate_reports.py
```
This will create:
- Executive summaries for each tracked state
- National comparison report
- Excel exports for detailed analysis

### Adding New States

**Step 1: Add state to reference file**
- Edit `DataFiles/fact_state.csv`
- Add new row: `StateName,StateAbbrev,Region`
- Example: `Alabama,AL,South`

**Step 2: Download HTML files for the state**
- Download all available quarters from DOL website
- Save to `DataFiles/` directory

**Step 3-6: Follow the same steps as "Adding New Quarter Data" above**
- Parse HTML files
- Load to SQLite
- Migrate to SQL Server
- Refresh Power BI
- Generate reports

### Quick Reference Commands

```bash
# Complete data refresh workflow:
cd DataFiles && python import_usdol_tps_data.py && cd ..
python etl_load_data.py
python migrate_to_sqlserver.py
python generate_reports.py
```

### Troubleshooting

**Issue: "view already exists" error**
- Fixed in schema.sql with DROP VIEW IF EXISTS statements
- Simply re-run: `python etl_load_data.py`

**Issue: New state/quarter not showing in Power BI**
- Verify data is in SQLite: `python check_both_databases.py`
- If SQLite has data but SQL Server doesn't: `python migrate_to_sqlserver.py`
- Refresh Power BI dashboard after migration

**Issue: HTML parsing fails**
- Check HTML file naming format matches expected pattern
- Verify HTML structure matches other files
- Check for special characters in state names


## Future Enhancements

- [ ] Automated web scraping from DOL website
- [ ] Scheduled ETL jobs
- [ ] Email alerts for new data
- [ ] Predictive analytics and forecasting
- [ ] Interactive web dashboard
- [ ] API for programmatic access

## Support

For questions or issues, please refer to:
- `IMPLEMENTATION_PLAN.md` - Detailed implementation guide
- Database schema: `database/schema.sql`
- ETL logic: `etl_load_data.py`
- Reporting logic: `generate_reports.py`

## License

Internal use only - Sagitec Solutions

---

**Last Updated:** February 2026  
**Version:** 1.0
