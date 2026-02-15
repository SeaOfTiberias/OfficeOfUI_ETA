# Power BI Quick Reference Card
## US DOL UI Tax Performance Dashboard

---

## 🎯 ESSENTIAL DAX FORMULAS (Copy & Paste Ready)

### Core KPIs

```dax
Overall Score = AVERAGE(FactPerformance[PerformanceScore])
```

```dax
National Rank = 
VAR CurrentScore = [Overall Score]
VAR AllScores = 
    CALCULATETABLE(
        ADDCOLUMNS(VALUES(DimState[StateKey]), "Score", [Overall Score]),
        ALL(DimState), DimState[IsNational] = 0
    )
RETURN COUNTROWS(FILTER(AllScores, [Score] > CurrentScore)) + 1
```

```dax
Status Determination Score = 
CALCULATE([Overall Score], DimMeasure[MeasureCategory] = "Status Determination")
```

```dax
Collections Score = 
CALCULATE([Overall Score], DimMeasure[MeasureCategory] = "Collections")
```

```dax
Field Audits Score = 
CALCULATE([Overall Score], DimMeasure[MeasureCategory] = "Field Audits")
```

```dax
Report Delinquency Score = 
CALCULATE([Overall Score], DimMeasure[MeasureCategory] = "Report Delinquency")
```

### Performance Status

```dax
Category Status = 
SWITCH(TRUE(),
    [Overall Score] >= 70, "STRONG",
    [Overall Score] >= 50, "NEEDS ATTENTION",
    "CRITICAL"
)
```

```dax
Status Color = 
SWITCH([Category Status],
    "STRONG", "#28a745",
    "NEEDS ATTENTION", "#ffc107",
    "CRITICAL", "#dc3545"
)
```

### Trend Analysis

```dax
QoQ Change = 
VAR Current = [Overall Score]
VAR Previous = CALCULATE([Overall Score], DATEADD(DimDate[QuarterName], -1, QUARTER))
RETURN Current - Previous
```

```dax
YoY Change = 
VAR Current = [Overall Score]
VAR Previous = CALCULATE([Overall Score], DATEADD(DimDate[QuarterName], -4, QUARTER))
RETURN Current - Previous
```

---

## 📊 DASHBOARD LAYOUT SUMMARY

### Page 1: Executive Overview
- **Top**: State & Quarter slicers
- **Row 1**: 4 KPI cards (Overall Score, National Rank, Regional Rank, Total States)
- **Row 2**: Category performance bars (4 categories with scores and status)
- **Row 3**: Two tables side-by-side (Top 5 Strengths | Top 5 Improvements)

### Page 2: State Comparison
- **Top**: Quarter slicer
- **Main**: Table showing all states with rankings and category scores
- **Bottom**: Clustered bar chart comparing states

### Page 3: Performance Trends
- **Top**: State & Category slicers
- **Main**: Line chart showing score over time
- **Bottom**: QoQ and YoY change cards

---

## 🎨 COLOR CODES

### Performance Levels
- **Strong (70-100)**: `#28a745` (Green)
- **Needs Attention (50-69)**: `#ffc107` (Yellow)
- **Critical (0-49)**: `#dc3545` (Red)

### Categories
- **Status Determination**: `#007bff` (Blue)
- **Collections**: `#6f42c1` (Purple)
- **Field Audits**: `#fd7e14` (Orange)
- **Report Delinquency**: `#20c997` (Teal)

---

## 📋 CONDITIONAL FORMATTING RULES

### For Score Columns:
```
If [PerformanceScore] >= 70
    Background: #28a745 (Green)
    Font: White

If [PerformanceScore] >= 50 AND < 70
    Background: #ffc107 (Yellow)
    Font: Black

If [PerformanceScore] < 50
    Background: #dc3545 (Red)
    Font: White
```

### For Rank Columns:
```
If [National Rank] = 1
    Icon: ⭐ (Star)
    Font: Bold, Green

If [National Rank] <= 3
    Font: Bold, Green

If [National Rank] >= (Total - 2)
    Font: Bold, Red
```

---

## 🔌 DATABASE CONNECTION

**Path**: `database/ui_tax_performance.db`

**Tables to Import**:
- ✅ FactPerformance
- ✅ DimState
- ✅ DimDate
- ✅ DimMeasure

**Relationships** (Auto-detected):
- FactPerformance[StateKey] → DimState[StateKey]
- FactPerformance[DateKey] → DimDate[DateKey]
- FactPerformance[MeasureKey] → DimMeasure[MeasureKey]

---

## 📊 VISUAL RECOMMENDATIONS

| What to Show | Use This Visual | Settings |
|--------------|----------------|----------|
| Overall Score | **Card** | Large font, conditional color |
| Category Scores | **Horizontal Bar** | Data labels, conditional colors |
| State Rankings | **Table** | Conditional formatting |
| Trends Over Time | **Line Chart** | Markers, data labels |
| State Comparison | **Clustered Bar** | Sort by score descending |
| Top/Bottom Lists | **Table** | Icons, conditional formatting |

---

## ⚡ QUICK TIPS

1. **Slicers**: Add State and Quarter slicers to every page
2. **Sync Slicers**: Sync slicers across all pages for consistency
3. **Bookmarks**: Create bookmarks for each state for quick navigation
4. **Drill-through**: Enable drill-through from summary to detail pages
5. **Tooltips**: Add custom tooltips with sparklines
6. **Mobile**: Create mobile layouts for executive access

---

## 📈 SAMPLE DATA POINTS

**California (2025 Q2)**:
- Overall Score: 61.4
- National Rank: #1
- Status Determination: 79.7 (STRONG)
- Collections: 61.4 (NEEDS ATTENTION)
- Field Audits: 60.6 (NEEDS ATTENTION)
- Report Delinquency: 44.0 (CRITICAL)

**Top Strength**: Contributions Paid Timely (73.2, Rank #1)
**Top Weakness**: Contrib Past Due 9 Months (30.8, Rank #4)

---

## 🎯 EXECUTIVE SUMMARY FORMAT

```
====================================
STATE PERFORMANCE SUMMARY
====================================

Overall Score:        XX.X/100
National Rank:        #X of X
Region:              [Region]
Quarter:             YYYY QX

CATEGORY SCORES
------------------------------------
Status Determination   XX.X  [STATUS]
Collections           XX.X  [STATUS]
Field Audits          XX.X  [STATUS]
Report Delinquency    XX.X  [STATUS]

TOP STRENGTHS (Top 5)
TOP IMPROVEMENTS (Bottom 5)
```

---

## 📁 FILE REFERENCES

- **Design Guide**: `POWER_BI_DESIGN_GUIDE.md` (Full details)
- **Database Schema**: `database/schema.sql`
- **Sample Reports**: `reports/Executive_Summary_*.txt`
- **Data Dictionary**: See `DimMeasure` table

---

**Last Updated**: February 13, 2026
**Version**: 1.0
