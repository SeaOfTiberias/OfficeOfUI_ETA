-- ============================================================================
-- US DOL Unemployment Insurance Tax Performance System
-- Star Schema Database Design
-- ============================================================================

-- Drop existing tables if they exist
DROP TABLE IF EXISTS FactPerformance;
DROP TABLE IF EXISTS DimMeasure;
DROP TABLE IF EXISTS DimDate;
DROP TABLE IF EXISTS DimState;

-- ============================================================================
-- DIMENSION TABLES
-- ============================================================================

-- DimState: State dimension with geographic information
CREATE TABLE DimState (
    StateKey INTEGER PRIMARY KEY AUTOINCREMENT,
    StateName VARCHAR(50) NOT NULL,
    StateAbbrev VARCHAR(2) NOT NULL,
    Region VARCHAR(20),
    IsNational BOOLEAN DEFAULT 0,
    CreatedDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(StateAbbrev)
);

CREATE INDEX idx_state_abbrev ON DimState(StateAbbrev);
CREATE INDEX idx_state_region ON DimState(Region);

-- DimDate: Date dimension for time-based analysis
CREATE TABLE DimDate (
    DateKey INTEGER PRIMARY KEY AUTOINCREMENT,
    Year INTEGER NOT NULL,
    Quarter INTEGER NOT NULL CHECK(Quarter BETWEEN 1 AND 4),
    QuarterName VARCHAR(10) NOT NULL,
    QuarterStartDate DATE,
    QuarterEndDate DATE,
    FiscalYear INTEGER,
    FiscalQuarter INTEGER,
    CreatedDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(Year, Quarter)
);

CREATE INDEX idx_date_year_quarter ON DimDate(Year, Quarter);
CREATE INDEX idx_date_fiscal ON DimDate(FiscalYear, FiscalQuarter);

-- DimMeasure: Performance measure definitions
CREATE TABLE DimMeasure (
    MeasureKey INTEGER PRIMARY KEY AUTOINCREMENT,
    MeasureName VARCHAR(200) NOT NULL,
    MeasureCategory VARCHAR(50) NOT NULL,
    MeasureType VARCHAR(20) NOT NULL,
    DesiredDirection VARCHAR(20) NOT NULL,
    BenchmarkThreshold DECIMAL(10,2),
    Weight DECIMAL(5,2) DEFAULT 1.0,
    Description TEXT,
    IsActive BOOLEAN DEFAULT 1,
    CreatedDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(MeasureName)
);

CREATE INDEX idx_measure_category ON DimMeasure(MeasureCategory);
CREATE INDEX idx_measure_active ON DimMeasure(IsActive);

-- ============================================================================
-- FACT TABLE
-- ============================================================================

-- FactPerformance: Core performance metrics fact table
CREATE TABLE FactPerformance (
    PerformanceKey INTEGER PRIMARY KEY AUTOINCREMENT,
    StateKey INTEGER NOT NULL,
    DateKey INTEGER NOT NULL,
    MeasureKey INTEGER NOT NULL,
    StateValue DECIMAL(10,2),
    NationalValue DECIMAL(10,2),
    VarianceFromNational DECIMAL(10,2),
    PerformanceScore DECIMAL(5,2),
    RankAmongStates INTEGER,
    CreatedDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    UpdatedDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (StateKey) REFERENCES DimState(StateKey),
    FOREIGN KEY (DateKey) REFERENCES DimDate(DateKey),
    FOREIGN KEY (MeasureKey) REFERENCES DimMeasure(MeasureKey),
    UNIQUE(StateKey, DateKey, MeasureKey)
);

CREATE INDEX idx_fact_state ON FactPerformance(StateKey);
CREATE INDEX idx_fact_date ON FactPerformance(DateKey);
CREATE INDEX idx_fact_measure ON FactPerformance(MeasureKey);
CREATE INDEX idx_fact_composite ON FactPerformance(StateKey, DateKey, MeasureKey);

-- ============================================================================
-- VIEWS FOR EXECUTIVE REPORTING
-- ============================================================================

-- Drop existing views if they exist
DROP VIEW IF EXISTS vw_LatestQuarterSummary;
DROP VIEW IF EXISTS vw_StatePerformanceTrends;
DROP VIEW IF EXISTS vw_StateRankingsByCategory;
DROP VIEW IF EXISTS vw_TopBottomPerformers;
DROP VIEW IF EXISTS vw_VarianceAnalysis;
DROP VIEW IF EXISTS vw_ExecutiveDashboard;

-- View: Latest Quarter Performance Summary
CREATE VIEW vw_LatestQuarterSummary AS
SELECT 
    s.StateName,
    s.StateAbbrev,
    d.QuarterName,
    m.MeasureCategory,
    COUNT(*) as MeasureCount,
    AVG(f.PerformanceScore) as AvgPerformanceScore,
    AVG(f.VarianceFromNational) as AvgVarianceFromNational
FROM FactPerformance f
JOIN DimState s ON f.StateKey = s.StateKey
JOIN DimDate d ON f.DateKey = d.DateKey
JOIN DimMeasure m ON f.MeasureKey = m.MeasureKey
WHERE d.DateKey = (SELECT MAX(DateKey) FROM DimDate)
    AND s.IsNational = 0
GROUP BY s.StateName, s.StateAbbrev, d.QuarterName, m.MeasureCategory;

-- View: State Performance Trends
CREATE VIEW vw_StatePerformanceTrends AS
SELECT 
    s.StateName,
    s.StateAbbrev,
    d.Year,
    d.Quarter,
    d.QuarterName,
    m.MeasureCategory,
    AVG(f.PerformanceScore) as AvgPerformanceScore,
    AVG(f.VarianceFromNational) as AvgVarianceFromNational,
    COUNT(*) as MeasureCount
FROM FactPerformance f
JOIN DimState s ON f.StateKey = s.StateKey
JOIN DimDate d ON f.DateKey = d.DateKey
JOIN DimMeasure m ON f.MeasureKey = m.MeasureKey
WHERE s.IsNational = 0
GROUP BY s.StateName, s.StateAbbrev, d.Year, d.Quarter, d.QuarterName, m.MeasureCategory
ORDER BY d.Year, d.Quarter, s.StateName, m.MeasureCategory;

-- View: State Rankings by Category
CREATE VIEW vw_StateRankingsByCategory AS
WITH CategoryScores AS (
    SELECT 
        f.StateKey,
        f.DateKey,
        m.MeasureCategory,
        AVG(f.PerformanceScore) as CategoryScore
    FROM FactPerformance f
    JOIN DimMeasure m ON f.MeasureKey = m.MeasureKey
    GROUP BY f.StateKey, f.DateKey, m.MeasureCategory
)
SELECT 
    s.StateName,
    s.StateAbbrev,
    d.QuarterName,
    cs.MeasureCategory,
    cs.CategoryScore,
    RANK() OVER (PARTITION BY cs.DateKey, cs.MeasureCategory ORDER BY cs.CategoryScore DESC) as CategoryRank
FROM CategoryScores cs
JOIN DimState s ON cs.StateKey = s.StateKey
JOIN DimDate d ON cs.DateKey = d.DateKey
WHERE s.IsNational = 0;

-- View: Top and Bottom Performers
CREATE VIEW vw_TopBottomPerformers AS
WITH OverallScores AS (
    SELECT 
        f.StateKey,
        f.DateKey,
        AVG(f.PerformanceScore) as OverallScore
    FROM FactPerformance f
    GROUP BY f.StateKey, f.DateKey
),
RankedStates AS (
    SELECT 
        s.StateName,
        s.StateAbbrev,
        d.QuarterName,
        os.OverallScore,
        RANK() OVER (PARTITION BY os.DateKey ORDER BY os.OverallScore DESC) as StateRank,
        COUNT(*) OVER (PARTITION BY os.DateKey) as TotalStates
    FROM OverallScores os
    JOIN DimState s ON os.StateKey = s.StateKey
    JOIN DimDate d ON os.DateKey = d.DateKey
    WHERE s.IsNational = 0
)
SELECT 
    StateName,
    StateAbbrev,
    QuarterName,
    OverallScore,
    StateRank,
    CASE 
        WHEN StateRank <= 5 THEN 'Top 5'
        WHEN StateRank > TotalStates - 5 THEN 'Bottom 5'
        ELSE 'Middle'
    END as PerformanceTier
FROM RankedStates
WHERE StateRank <= 5 OR StateRank > TotalStates - 5;

-- View: Variance Analysis
CREATE VIEW vw_VarianceAnalysis AS
SELECT 
    s.StateName,
    s.StateAbbrev,
    d.QuarterName,
    m.MeasureName,
    m.MeasureCategory,
    f.StateValue,
    f.NationalValue,
    f.VarianceFromNational,
    CASE 
        WHEN m.DesiredDirection = 'Higher is Better' AND f.VarianceFromNational > 0 THEN 'Above National'
        WHEN m.DesiredDirection = 'Higher is Better' AND f.VarianceFromNational < 0 THEN 'Below National'
        WHEN m.DesiredDirection = 'Lower is Better' AND f.VarianceFromNational < 0 THEN 'Better than National'
        WHEN m.DesiredDirection = 'Lower is Better' AND f.VarianceFromNational > 0 THEN 'Worse than National'
        ELSE 'At National Average'
    END as PerformanceStatus
FROM FactPerformance f
JOIN DimState s ON f.StateKey = s.StateKey
JOIN DimDate d ON f.DateKey = d.DateKey
JOIN DimMeasure m ON f.MeasureKey = m.MeasureKey
WHERE s.IsNational = 0;

-- View: Executive Dashboard Summary
CREATE VIEW vw_ExecutiveDashboard AS
WITH LatestQuarter AS (
    SELECT MAX(DateKey) as LatestDateKey FROM DimDate
),
StateScores AS (
    SELECT 
        f.StateKey,
        AVG(CASE WHEN m.MeasureCategory = 'Status Determination' THEN f.PerformanceScore END) as StatusDeterminationScore,
        AVG(CASE WHEN m.MeasureCategory = 'Report Delinquency' THEN f.PerformanceScore END) as ReportDelinquencyScore,
        AVG(CASE WHEN m.MeasureCategory = 'Collections' THEN f.PerformanceScore END) as CollectionsScore,
        AVG(CASE WHEN m.MeasureCategory = 'Field Audits' THEN f.PerformanceScore END) as FieldAuditsScore,
        AVG(f.PerformanceScore) as OverallScore
    FROM FactPerformance f
    JOIN DimMeasure m ON f.MeasureKey = m.MeasureKey
    WHERE f.DateKey = (SELECT LatestDateKey FROM LatestQuarter)
    GROUP BY f.StateKey
)
SELECT 
    s.StateName,
    s.StateAbbrev,
    s.Region,
    d.QuarterName as CurrentQuarter,
    ROUND(ss.StatusDeterminationScore, 2) as StatusDeterminationScore,
    ROUND(ss.ReportDelinquencyScore, 2) as ReportDelinquencyScore,
    ROUND(ss.CollectionsScore, 2) as CollectionsScore,
    ROUND(ss.FieldAuditsScore, 2) as FieldAuditsScore,
    ROUND(ss.OverallScore, 2) as OverallScore,
    RANK() OVER (ORDER BY ss.OverallScore DESC) as NationalRank
FROM StateScores ss
JOIN DimState s ON ss.StateKey = s.StateKey
JOIN DimDate d ON d.DateKey = (SELECT LatestDateKey FROM LatestQuarter)
WHERE s.IsNational = 0
ORDER BY ss.OverallScore DESC;

-- ============================================================================
-- METADATA AND AUDIT TABLES
-- ============================================================================

-- Drop existing audit table if it exists
DROP TABLE IF EXISTS ETLAuditLog;

-- ETL Audit Log
CREATE TABLE ETLAuditLog (
    LogKey INTEGER PRIMARY KEY AUTOINCREMENT,
    LoadDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    SourceFile VARCHAR(255),
    RecordsProcessed INTEGER,
    RecordsInserted INTEGER,
    RecordsUpdated INTEGER,
    RecordsRejected INTEGER,
    Status VARCHAR(20),
    ErrorMessage TEXT
);

CREATE INDEX idx_etl_loaddate ON ETLAuditLog(LoadDate);
CREATE INDEX idx_etl_status ON ETLAuditLog(Status);
