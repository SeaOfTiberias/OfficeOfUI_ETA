# Power BI Dashboard Design Guide
## US DOL Unemployment Insurance Tax Performance System

This guide will help you replicate the executive reports in Power BI with interactive dashboards.

---

## 📊 Dashboard Structure

### **Recommended Dashboard Pages:**

1. **Executive Overview** - High-level KPIs and current state
2. **State Comparison** - Compare all states side-by-side
3. **Performance Trends** - Historical analysis over time
4. **Detailed Metrics** - Drill-down into specific measures
5. **Regional Analysis** - Regional benchmarking

---

## 🔌 Step 1: Connect to Database

### Connection Steps:
1. Open Power BI Desktop
2. **Get Data** → **More** → **Database** → **SQLite**
3. Browse to: `database/ui_tax_performance.db`
4. Select these tables:
   - ✅ **FactPerformance** (main fact table)
   - ✅ **DimState** (state dimension)
   - ✅ **DimDate** (date dimension)
   - ✅ **DimMeasure** (measure definitions)
5. Click **Load**

### Verify Relationships:
Power BI should auto-detect these relationships:
- `FactPerformance[StateKey]` → `DimState[StateKey]`
- `FactPerformance[DateKey]` → `DimDate[DateKey]`
- `FactPerformance[MeasureKey]` → `DimMeasure[MeasureKey]`

---

## 📐 Page 1: Executive Overview

### Layout Design:

```
┌─────────────────────────────────────────────────────────────────────────┐
│  US DOL UNEMPLOYMENT INSURANCE TAX PERFORMANCE                          │
│  [State Slicer: CA ▼]  [Quarter: 2025 Q2 ▼]                           │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────────┬──────────────────┬──────────────────┬───────────────┐
│  Overall Score   │  National Rank   │  Regional Rank   │  Total States │
│     61.4         │      #1          │      #1          │      6        │
│    /100          │   out of 6       │   out of 1       │               │
└──────────────────┴──────────────────┴──────────────────┴───────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  CATEGORY PERFORMANCE SCORES                                            │
│                                                                         │
│  Status Determination    ████████████████░░░░  79.7  [STRONG]          │
│  Collections             ████████████░░░░░░░░  61.4  [NEEDS ATTENTION] │
│  Field Audits            ████████████░░░░░░░░  60.6  [NEEDS ATTENTION] │
│  Report Delinquency      ████████░░░░░░░░░░░░  44.0  [CRITICAL]        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────┬────────────────────────────────────────┐
│  TOP 5 STRENGTHS               │  TOP 5 AREAS FOR IMPROVEMENT           │
│                                │                                        │
│  1. Contributions Paid Timely  │  1. Contrib Past Due 12 Months         │
│     Score: 73.2  Rank: #1      │     Score: 48.2  Rank: #4              │
│                                │                                        │
│  2. Contrib Past Due ≤6 Mo     │  2. Contrib Past Due 9 Months          │
│     Score: 98.8  Rank: #1      │     Score: 30.8  Rank: #4              │
│                                │                                        │
│  3. Reimbursement Paid Timely  │  3. Contrib Past Due >15 Months        │
│     Score: 90.8  Rank: #1      │     Score: 61.0  Rank: #4              │
│                                │                                        │
└────────────────────────────────┴────────────────────────────────────────┘
```

### DAX Measures for Page 1:

```dax
// ============================================================================
// CORE MEASURES
// ============================================================================

// Overall Performance Score (Average of all performance scores for selected state/quarter)
Overall Score = 
AVERAGE(FactPerformance[PerformanceScore])

// National Rank (Rank among all states for selected quarter)
National Rank = 
VAR CurrentStateScore = [Overall Score]
VAR AllStatesScores = 
    CALCULATETABLE(
        ADDCOLUMNS(
            VALUES(DimState[StateKey]),
            "StateScore", [Overall Score]
        ),
        ALL(DimState),
        DimState[IsNational] = 0
    )
RETURN
    COUNTROWS(
        FILTER(
            AllStatesScores,
            [StateScore] > CurrentStateScore
        )
    ) + 1

// Total States (Count of non-national states)
Total States = 
CALCULATE(
    DISTINCTCOUNT(DimState[StateKey]),
    DimState[IsNational] = 0,
    ALL(DimState)
)

// Regional Rank
Regional Rank = 
VAR CurrentRegion = SELECTEDVALUE(DimState[Region])
VAR CurrentStateScore = [Overall Score]
VAR RegionalScores = 
    CALCULATETABLE(
        ADDCOLUMNS(
            VALUES(DimState[StateKey]),
            "StateScore", [Overall Score]
        ),
        DimState[Region] = CurrentRegion,
        DimState[IsNational] = 0
    )
RETURN
    COUNTROWS(
        FILTER(
            RegionalScores,
            [StateScore] > CurrentStateScore
        )
    ) + 1

// ============================================================================
// CATEGORY SCORES
// ============================================================================

// Status Determination Score
Status Determination Score = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    DimMeasure[MeasureCategory] = "Status Determination"
)

// Collections Score
Collections Score = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    DimMeasure[MeasureCategory] = "Collections"
)

// Field Audits Score
Field Audits Score = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    DimMeasure[MeasureCategory] = "Field Audits"
)

// Report Delinquency Score
Report Delinquency Score = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    DimMeasure[MeasureCategory] = "Report Delinquency"
)

// ============================================================================
// PERFORMANCE STATUS
// ============================================================================

// Category Status (Returns STRONG, NEEDS ATTENTION, or CRITICAL)
Category Status = 
VAR Score = [Overall Score]
RETURN
    SWITCH(
        TRUE(),
        Score >= 70, "STRONG",
        Score >= 50, "NEEDS ATTENTION",
        "CRITICAL"
    )

// Status Color (For conditional formatting)
Status Color = 
VAR Status = [Category Status]
RETURN
    SWITCH(
        Status,
        "STRONG", "#28a745",        // Green
        "NEEDS ATTENTION", "#ffc107", // Yellow
        "CRITICAL", "#dc3545"        // Red
    )

// ============================================================================
// VARIANCE ANALYSIS
// ============================================================================

// Variance from National Average
Variance from National = 
VAR StateValue = AVERAGE(FactPerformance[StateValue])
VAR NationalValue = AVERAGE(FactPerformance[NationalValue])
RETURN
    IF(
        NOT(ISBLANK(StateValue)) && NOT(ISBLANK(NationalValue)),
        (StateValue - NationalValue) * 100,
        BLANK()
    )

// Variance Indicator (↑ or ↓)
Variance Indicator = 
VAR Variance = [Variance from National]
VAR Direction = SELECTEDVALUE(DimMeasure[DesiredDirection])
RETURN
    SWITCH(
        TRUE(),
        ISBLANK(Variance), "",
        Direction = "Higher is Better" && Variance > 0, "↑",
        Direction = "Higher is Better" && Variance < 0, "↓",
        Direction = "Lower is Better" && Variance > 0, "↓",
        Direction = "Lower is Better" && Variance < 0, "↑",
        "→"
    )
```

---

## 📊 Page 2: State Comparison

### Layout Design:

```
┌─────────────────────────────────────────────────────────────────────────┐
│  STATE-BY-STATE COMPARISON                                              │
│  [Quarter: 2025 Q2 ▼]  [Category: All ▼]                              │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  OVERALL RANKINGS                                                       │
│                                                                         │
│  Rank  State              Region      Overall  Status  Collections     │
│  ──────────────────────────────────────────────────────────────────────│
│   #1   California         West         61.4    79.7      61.4          │
│   #2   Texas              South        57.0    68.2      58.3          │
│   #3   North Carolina     South        56.8    72.1      55.9          │
│   #4   Ohio               Midwest      54.2    65.4      52.8          │
│   #5   South Carolina     South        52.9    64.5      56.4          │
│   #6   Maryland           South        49.6    59.0      50.3          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  CATEGORY COMPARISON (Clustered Bar Chart)                              │
│                                                                         │
│  California     ████████████████████                                    │
│  Texas          ██████████████████                                      │
│  N. Carolina    ██████████████████                                      │
│  Ohio           █████████████████                                       │
│  S. Carolina    ████████████████                                        │
│  Maryland       ███████████████                                         │
│                 0    20    40    60    80    100                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### DAX Measures for Page 2:

```dax
// ============================================================================
// RANKING MEASURES
// ============================================================================

// Rank by Category
Rank by Category = 
VAR CurrentCategory = SELECTEDVALUE(DimMeasure[MeasureCategory])
VAR CurrentStateScore = 
    CALCULATE(
        AVERAGE(FactPerformance[PerformanceScore]),
        DimMeasure[MeasureCategory] = CurrentCategory
    )
VAR AllStatesScores = 
    CALCULATETABLE(
        ADDCOLUMNS(
            VALUES(DimState[StateKey]),
            "CategoryScore", 
            CALCULATE(
                AVERAGE(FactPerformance[PerformanceScore]),
                DimMeasure[MeasureCategory] = CurrentCategory
            )
        ),
        ALL(DimState),
        DimState[IsNational] = 0
    )
RETURN
    COUNTROWS(
        FILTER(
            AllStatesScores,
            [CategoryScore] > CurrentStateScore
        )
    ) + 1

// ============================================================================
// COMPARISON MEASURES
// ============================================================================

// Gap to Leader (Difference from #1 ranked state)
Gap to Leader = 
VAR CurrentScore = [Overall Score]
VAR LeaderScore = 
    CALCULATE(
        MAX([Overall Score]),
        ALL(DimState),
        DimState[IsNational] = 0
    )
RETURN
    LeaderScore - CurrentScore

// Gap to National Average
Gap to National Avg = 
VAR StateScore = [Overall Score]
VAR NationalScore = 
    CALCULATE(
        AVERAGE(FactPerformance[PerformanceScore]),
        ALL(DimState)
    )
RETURN
    StateScore - NationalScore
```

---

## 📈 Page 3: Performance Trends

### Layout Design:

```
┌─────────────────────────────────────────────────────────────────────────┐
│  PERFORMANCE TRENDS OVER TIME                                           │
│  [State: California ▼]  [Category: All ▼]                              │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  OVERALL SCORE TREND (Line Chart)                                       │
│                                                                         │
│  100 │                                                                  │
│   80 │        ●───●───●───●───●───●                                     │
│   60 │    ●───                                                          │
│   40 │                                                                  │
│   20 │                                                                  │
│    0 │─────────────────────────────────────────────────────────────────│
│      2021Q1  2021Q3  2022Q1  2022Q3  2023Q1  2023Q3  2024Q1  2024Q3    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  CATEGORY TRENDS (Multi-line Chart)                                     │
│                                                                         │
│  ── Status Determination    ── Collections                              │
│  ── Field Audits           ── Report Delinquency                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────┬────────────────────────────────────────┐
│  QUARTER-OVER-QUARTER CHANGE   │  YEAR-OVER-YEAR CHANGE                 │
│                                │                                        │
│  Current: 61.4                 │  Current: 61.4                         │
│  Previous: 59.8                │  Previous: 58.2                        │
│  Change: +1.6 (↑)              │  Change: +3.2 (↑)                      │
│                                │                                        │
└────────────────────────────────┴────────────────────────────────────────┘
```

### DAX Measures for Page 3:

```dax
// ============================================================================
// TREND ANALYSIS
// ============================================================================

// Previous Quarter Score
Previous Quarter Score = 
VAR CurrentQuarter = SELECTEDVALUE(DimDate[DateKey])
VAR PreviousQuarter = CurrentQuarter - 1
RETURN
    CALCULATE(
        [Overall Score],
        DimDate[DateKey] = PreviousQuarter
    )

// Quarter-over-Quarter Change
QoQ Change = 
VAR Current = [Overall Score]
VAR Previous = [Previous Quarter Score]
RETURN
    IF(
        NOT(ISBLANK(Previous)),
        Current - Previous,
        BLANK()
    )

// QoQ Change %
QoQ Change % = 
VAR Change = [QoQ Change]
VAR Previous = [Previous Quarter Score]
RETURN
    IF(
        NOT(ISBLANK(Previous)) && Previous <> 0,
        DIVIDE(Change, Previous) * 100,
        BLANK()
    )

// Year-over-Year Score
YoY Score = 
VAR CurrentYear = SELECTEDVALUE(DimDate[Year])
VAR CurrentQuarter = SELECTEDVALUE(DimDate[Quarter])
VAR PreviousYear = CurrentYear - 1
RETURN
    CALCULATE(
        [Overall Score],
        DimDate[Year] = PreviousYear,
        DimDate[Quarter] = CurrentQuarter
    )

// Year-over-Year Change
YoY Change = 
VAR Current = [Overall Score]
VAR Previous = [YoY Score]
RETURN
    IF(
        NOT(ISBLANK(Previous)),
        Current - Previous,
        BLANK()
    )

// Trend Direction (↑ ↓ →)
Trend Direction = 
VAR Change = [QoQ Change]
RETURN
    SWITCH(
        TRUE(),
        ISBLANK(Change), "",
        Change > 0.5, "↑",
        Change < -0.5, "↓",
        "→"
    )

// Moving Average (4 quarters)
4Q Moving Average = 
AVERAGEX(
    DATESINPERIOD(
        DimDate[QuarterName],
        LASTDATE(DimDate[QuarterName]),
        -4,
        QUARTER
    ),
    [Overall Score]
)
```

---

## 🎨 Visual Design Recommendations

### Color Palette:

```
Performance Levels:
- Strong (70-100):        #28a745 (Green)
- Needs Attention (50-69): #ffc107 (Yellow/Amber)
- Critical (0-49):        #dc3545 (Red)

Categories:
- Status Determination:   #007bff (Blue)
- Collections:            #6f42c1 (Purple)
- Field Audits:          #fd7e14 (Orange)
- Report Delinquency:    #20c997 (Teal)

Neutral:
- Background:            #f8f9fa (Light Gray)
- Text:                  #212529 (Dark Gray)
- Borders:               #dee2e6 (Medium Gray)
```

### Visual Types by Use Case:

| Metric | Recommended Visual | Why |
|--------|-------------------|-----|
| Overall Score | **Card** or **Gauge** | Clear, immediate impact |
| Category Scores | **Horizontal Bar Chart** | Easy comparison |
| Rankings | **Table** with conditional formatting | Detailed view |
| Trends | **Line Chart** | Show change over time |
| State Comparison | **Clustered Bar Chart** | Side-by-side comparison |
| Distribution | **Box Plot** or **Histogram** | Show spread |
| Top/Bottom 5 | **Table** with icons | Highlight extremes |

---

## 🎯 Page 4: Detailed Metrics

### Layout Design:

```
┌─────────────────────────────────────────────────────────────────────────┐
│  DETAILED PERFORMANCE METRICS                                           │
│  [State: California ▼]  [Quarter: 2025 Q2 ▼]  [Category: All ▼]       │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  MEASURE DETAILS (Table with conditional formatting)                    │
│                                                                         │
│  Measure Name                    State   National  Variance  Score Rank│
│  ──────────────────────────────────────────────────────────────────────│
│  New Status Determination 90d    96.8%   87.8%     +9.0%    73.2   #1  │
│  Contributions Paid Timely       94.1%   91.5%     +2.6%    65.4   #2  │
│  Field Audit Coverage            12.5%   15.2%     -2.7%    45.3   #4  │
│  ...                                                                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────┬────────────────────────────────────────┐
│  PERFORMANCE DISTRIBUTION      │  MEASURE BREAKDOWN BY CATEGORY         │
│  (Histogram)                   │  (Donut Chart)                         │
│                                │                                        │
│  Count of Measures by Score    │  Status Determination: 4 measures      │
│                                │  Collections: 16 measures              │
│                                │  Field Audits: 5 measures              │
│                                │  Report Delinquency: 6 measures        │
│                                │                                        │
└────────────────────────────────┴────────────────────────────────────────┘
```

### DAX Measures for Page 4:

```dax
// ============================================================================
// DETAILED METRICS
// ============================================================================

// State Value (formatted)
State Value Formatted = 
VAR Value = SELECTEDVALUE(FactPerformance[StateValue])
RETURN
    IF(
        NOT(ISBLANK(Value)),
        FORMAT(Value / 100, "0.0%"),
        "N/A"
    )

// National Value (formatted)
National Value Formatted = 
VAR Value = SELECTEDVALUE(FactPerformance[NationalValue])
RETURN
    IF(
        NOT(ISBLANK(Value)),
        FORMAT(Value / 100, "0.0%"),
        "N/A"
    )

// Measure Count
Measure Count = 
DISTINCTCOUNT(FactPerformance[MeasureKey])

// Measures Above National
Measures Above National = 
CALCULATE(
    DISTINCTCOUNT(FactPerformance[MeasureKey]),
    FactPerformance[VarianceFromNational] > 0
)

// % Measures Above National
% Above National = 
DIVIDE(
    [Measures Above National],
    [Measure Count],
    0
)
```

---

## 📋 Page 5: Regional Analysis

### Layout Design:

```
┌─────────────────────────────────────────────────────────────────────────┐
│  REGIONAL PERFORMANCE ANALYSIS                                          │
│  [Quarter: 2025 Q2 ▼]                                                  │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  REGIONAL AVERAGE SCORES (Map or Bar Chart)                             │
│                                                                         │
│  South      ████████████████  54.8                                      │
│  West       ████████████████████  61.4                                  │
│  Midwest    ████████████████  54.2                                      │
│  Northeast  (No data)                                                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  STATES BY REGION (Table)                                               │
│                                                                         │
│  Region   State              Overall  Status  Collections  Field Audits │
│  ──────────────────────────────────────────────────────────────────────│
│  South    Texas               57.0    68.2      58.3         48.9       │
│           North Carolina      56.8    72.1      55.9         45.2       │
│           South Carolina      52.9    64.5      56.4         40.1       │
│           Maryland            49.6    59.0      50.3         42.3       │
│                                                                         │
│  West     California          61.4    79.7      61.4         60.6       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### DAX Measures for Page 5:

```dax
// ============================================================================
// REGIONAL ANALYSIS
// ============================================================================

// Regional Average Score
Regional Average = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    ALLEXCEPT(DimState, DimState[Region])
)

// Regional Rank
Regional Rank within Region = 
VAR CurrentRegion = SELECTEDVALUE(DimState[Region])
VAR CurrentScore = [Overall Score]
VAR RegionalStates = 
    CALCULATETABLE(
        ADDCOLUMNS(
            VALUES(DimState[StateKey]),
            "StateScore", [Overall Score]
        ),
        DimState[Region] = CurrentRegion,
        DimState[IsNational] = 0
    )
RETURN
    COUNTROWS(
        FILTER(
            RegionalStates,
            [StateScore] > CurrentScore
        )
    ) + 1

// States in Region
States in Region = 
CALCULATE(
    DISTINCTCOUNT(DimState[StateKey]),
    ALLEXCEPT(DimState, DimState[Region]),
    DimState[IsNational] = 0
)
```

---

## 🎨 Formatting Tips

### Conditional Formatting Rules:

**For Performance Scores:**
```
Rules:
- If value >= 70: Background = Green (#28a745), Font = White
- If value >= 50 AND < 70: Background = Yellow (#ffc107), Font = Black
- If value < 50: Background = Red (#dc3545), Font = White
```

**For Rankings:**
```
Rules:
- If rank = 1: Icon = ⭐ (Gold Star)
- If rank <= 3: Font = Bold, Color = Green
- If rank >= (Total States - 2): Font = Bold, Color = Red
```

**For Variance:**
```
Rules:
- If variance > 5%: Icon = ↑ (Green)
- If variance < -5%: Icon = ↓ (Red)
- Otherwise: Icon = → (Gray)
```

---

## 📊 Sample Report Output

Here's the actual California report that was generated:

```
====================================================================================================
EXECUTIVE SUMMARY: California Unemployment Insurance Tax Performance
Report Date: February 12, 2026
Reporting Period: 2025 Q2
====================================================================================================

OVERALL PERFORMANCE
----------------------------------------------------------------------------------------------------
Overall Score:              61.4/100
National Ranking:           #1 out of 4 states
Region:                     West

CATEGORY PERFORMANCE SCORES
----------------------------------------------------------------------------------------------------
Collections                      61.4/100  [NEEDS ATTENTION]
Field Audits                     60.6/100  [NEEDS ATTENTION]
Report Delinquency               44.0/100  [CRITICAL]
Status Determination             79.7/100  [STRONG]

TOP 5 STRENGTHS
----------------------------------------------------------------------------------------------------
Measure                                                           Score       Rank     vs National
----------------------------------------------------------------------------------------------------
Contributions Paid Timely                                          73.2         #1           +6.6%
Contributions Past Due for 6 Months or less                        98.8         #1          -19.4%
Reimbursement Paid Timely                                          90.8         #1          +15.4%
Reimbursements Past Due for 6 Months or less                       67.0         #1           -8.5%
Unpaid Contributions Due                                           63.4         #1           -1.7%

TOP 5 AREAS FOR IMPROVEMENT
----------------------------------------------------------------------------------------------------
Measure                                                           Score       Rank     vs National
----------------------------------------------------------------------------------------------------
Contributions Past Due for 12 Months                               48.2         #4           +5.9%
Contributions Past Due for 9 Months                                30.8         #4           +9.6%
Contributions Past Due for over 15 Months                          61.0         #4           -0.5%
Reimbursements Past Due for 12 Months                              61.0         #4           -0.5%
Reimbursements Past Due for 9 Months                               58.4         #4           +0.8%
```

---

## 🚀 Quick Start Checklist

- [ ] Connect Power BI to SQLite database
- [ ] Verify relationships between tables
- [ ] Create DAX measures (copy from above)
- [ ] Build Executive Overview page
- [ ] Add State Comparison page
- [ ] Create Performance Trends page
- [ ] Add slicers for State and Quarter
- [ ] Apply conditional formatting
- [ ] Test with different states
- [ ] Publish to Power BI Service

---

## 💡 Pro Tips

1. **Use Bookmarks** - Create bookmarks for each state to quickly switch views
2. **Drill-through Pages** - Allow users to drill from summary to detailed metrics
3. **Tooltips** - Add custom tooltips showing trend sparklines
4. **Mobile Layout** - Create mobile-optimized layouts for executives on-the-go
5. **Scheduled Refresh** - Set up automatic refresh when new data is loaded
6. **Row-Level Security** - If needed, restrict states to specific users

---

**Need Help?** Refer to:
- Database schema: `database/schema.sql`
- Sample reports: `reports/Executive_Summary_*.txt`
- Data dictionary: See DimMeasure table for measure definitions
