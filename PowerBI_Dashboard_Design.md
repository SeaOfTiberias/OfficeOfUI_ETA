# Power BI Dashboard Design Guide
## UI Tax Performance System

---

## 📊 Recommended Dashboard Structure

### Dashboard 1: Executive Overview
**Purpose:** High-level C-suite summary  
**Audience:** Executives, State CIOs

**Layout:**
```
┌─────────────────────────────────────────────────────────────┐
│  EXECUTIVE PERFORMANCE DASHBOARD                            │
│  [State Selector Dropdown]                    [Q2 2025]     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Overall  │  │ National │  │  Trend   │  │ Regional │   │
│  │  Score   │  │   Rank   │  │   QoQ    │  │   Rank   │   │
│  │   68.4   │  │   #3/52  │  │  ↑ +2.1  │  │   #2/12  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│                                                              │
│  CATEGORY PERFORMANCE                                        │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Collections          ████████████░░░░  72.9  [STRONG]  │ │
│  │ Status Determination ████████████████░  81.7  [STRONG]  │ │
│  │ Report Delinquency   ███████████░░░░░  69.0  [MODERATE]│ │
│  │ Field Audits         ████████░░░░░░░░  49.8  [NEEDS ⚠]│ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  STATE RANKINGS                    PERFORMANCE TREND        │
│  ┌──────────────────────┐         ┌──────────────────────┐ │
│  │ 1. TX    85.2 ████   │         │      Line Chart      │ │
│  │ 2. NC    78.4 ███    │         │   (Last 8 Quarters)  │ │
│  │ 3. CA    68.4 ██     │         │                      │ │
│  │ 4. OH    65.1 ██     │         │                      │ │
│  │ 5. MD    58.3 █      │         │                      │ │
│  └──────────────────────┘         └──────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**Visuals:**
1. **KPI Cards** (4 cards)
   - Overall Performance Score (with gauge)
   - National Rank
   - QoQ Change (with trend arrow)
   - Regional Rank

2. **Category Bar Chart** (horizontal bars)
   - X-axis: Performance Score (0-100)
   - Y-axis: Category names
   - Color: Conditional formatting (Green/Yellow/Red)
   - Data labels: Score + Status text

3. **State Rankings Table**
   - Columns: Rank, State, Score, Sparkline
   - Conditional formatting on Score
   - Top 10 states shown

4. **Trend Line Chart**
   - X-axis: Quarter
   - Y-axis: Performance Score
   - Multiple lines for each category
   - Reference line at 80 (Strong threshold)

---

### Dashboard 2: State Comparison
**Purpose:** Compare states side-by-side  
**Audience:** Analysts, Program Managers

**Layout:**
```
┌─────────────────────────────────────────────────────────────┐
│  STATE COMPARISON DASHBOARD                                  │
│  [State 1: CA ▼]  vs  [State 2: TX ▼]      [Q2 2025]       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  CALIFORNIA              vs              TEXAS               │
│  ┌──────────┐                          ┌──────────┐         │
│  │   68.4   │                          │   85.2   │         │
│  │  Rank #3 │                          │  Rank #1 │         │
│  └──────────┘                          └──────────┘         │
│                                                              │
│  CATEGORY COMPARISON                                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │                     CA        TX                       │ │
│  │ Collections         72.9 ◄──► 88.5                     │ │
│  │ Field Audits        49.8 ◄──► 78.2                     │ │
│  │ Report Delinquency  69.0 ◄──► 82.1                     │ │
│  │ Status Determination 81.7 ◄──► 89.4                     │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  DETAILED METRICS                                            │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Measure Name              CA      TX    Variance       │ │
│  │ New Status Determination  85.2    92.1   -6.9         │ │
│  │ Contribution Timeliness   78.4    86.3   -7.9         │ │
│  │ ... (scrollable table)                                 │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**Visuals:**
1. **Comparison Cards** (2 large cards)
   - Overall score with gauge
   - Rank badge
   - State name and flag/icon

2. **Diverging Bar Chart**
   - Categories on Y-axis
   - Bars extending left (State 1) and right (State 2)
   - Color coded by state

3. **Detailed Comparison Table**
   - All 31 measures
   - Side-by-side values
   - Variance column
   - Conditional formatting
   - Drill-through to details

---

### Dashboard 3: Trend Analysis
**Purpose:** Historical performance tracking  
**Audience:** Analysts, Forecasters

**Layout:**
```
┌─────────────────────────────────────────────────────────────┐
│  PERFORMANCE TRENDS                                          │
│  [State: All ▼]  [Category: All ▼]  [Time: Last 8 Qtrs ▼]  │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  OVERALL TREND                                               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ 100 ┤                                                   │ │
│  │  80 ┤─────────────────────────────── [Strong]          │ │
│  │  60 ┤─────────────────────────────── [Moderate]        │ │
│  │  40 ┤        ╱╲    ╱╲                                  │ │
│  │  20 ┤      ╱    ╲╱    ╲                                │ │
│  │   0 ┼──────────────────────────────────────────        │ │
│  │     Q1'21  Q3'21  Q1'22  Q3'22  Q1'23  Q3'23           │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  CATEGORY TRENDS                  QUARTER OVER QUARTER      │
│  ┌──────────────────────┐         ┌──────────────────────┐ │
│  │  Small multiples     │         │  Waterfall Chart     │ │
│  │  (4 mini charts)     │         │  Showing changes     │ │
│  │                      │         │                      │ │
│  └──────────────────────┘         └──────────────────────┘ │
│                                                              │
│  TOP MOVERS                                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Biggest Improvements      │  Biggest Declines          │ │
│  │ • TX Collections +8.2     │  • MD Field Audits -5.3    │ │
│  │ • NC Status Det. +6.1     │  • SC Collections -4.2     │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**Visuals:**
1. **Main Trend Line Chart**
   - Multiple states/categories
   - Reference lines for thresholds
   - Forecast line (optional)
   - Tooltips with details

2. **Small Multiples** (Category trends)
   - One chart per category
   - Same scale for comparison
   - Sparklines

3. **Waterfall Chart**
   - QoQ changes
   - Shows contribution of each category
   - Positive/negative colors

4. **Top Movers Table**
   - Biggest improvements (green)
   - Biggest declines (red)
   - Change values with arrows

---

### Dashboard 4: Geographic View
**Purpose:** Regional performance patterns  
**Audience:** Regional managers, Executives

**Layout:**
```
┌─────────────────────────────────────────────────────────────┐
│  GEOGRAPHIC PERFORMANCE                                      │
│  [Category: All ▼]                           [Q2 2025]      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │                                                         │ │
│  │              US MAP (Filled Map Visual)                │ │
│  │                                                         │ │
│  │        States colored by performance score             │ │
│  │        Green (80+), Yellow (60-79), Red (<60)          │ │
│  │                                                         │ │
│  │        Click state to drill through                    │ │
│  │                                                         │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  REGIONAL SUMMARY                                            │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Region    States  Avg Score  Top State  Bottom State  │ │
│  │ West         13      72.4       AZ          NV        │ │
│  │ South        16      68.2       TX          LA        │ │
│  │ Midwest      12      65.8       MN          IL        │ │
│  │ Northeast    11      71.3       MA          RI        │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**Visuals:**
1. **Filled Map**
   - States colored by score
   - Tooltips with details
   - Click to drill-through

2. **Regional Summary Table**
   - Aggregated by region
   - Best/worst performers
   - Average scores

---

## 🎨 Design Guidelines

### Color Palette

**Performance Scores:**
- 🟢 Strong (80-100): `#28a745` (Green)
- 🟡 Moderate (60-79): `#ffc107` (Amber)
- 🔴 Needs Improvement (0-59): `#dc3545` (Red)

**Categories:**
- Collections: `#007bff` (Blue)
- Field Audits: `#6f42c1` (Purple)
- Report Delinquency: `#fd7e14` (Orange)
- Status Determination: `#20c997` (Teal)

**Background:**
- Canvas: `#f8f9fa` (Light gray)
- Cards: `#ffffff` (White)
- Headers: `#343a40` (Dark gray)

### Typography

**Fonts:**
- Headers: **Segoe UI Bold**, 18-24pt
- Body: **Segoe UI**, 10-12pt
- Numbers: **Segoe UI Semibold**, 14-16pt

**Number Formatting:**
- Scores: `0.0` (e.g., 68.4)
- Percentages: `0.0%` (e.g., 12.5%)
- Ranks: `#0` (e.g., #3)
- Changes: `+0.0;-0.0` (e.g., +2.1, -1.5)

### Visual Best Practices

1. **Cards/KPIs:**
   - Large numbers (24-36pt)
   - Context below (rank, change)
   - Icons for quick recognition
   - Conditional formatting

2. **Bar Charts:**
   - Horizontal for categories (easier to read labels)
   - Vertical for time series
   - Data labels on bars
   - Gridlines minimal

3. **Line Charts:**
   - Max 5 lines for readability
   - Different line styles if needed
   - Markers on data points
   - Reference lines for thresholds

4. **Tables:**
   - Conditional formatting on scores
   - Sparklines for trends
   - Alternating row colors
   - Freeze headers

---

## 📋 Data Model Relationships

```
DimState (1) ──────→ (*) FactPerformance
DimDate (1) ───────→ (*) FactPerformance
DimMeasure (1) ────→ (*) FactPerformance
```

**Relationship Settings:**
- All relationships: One-to-Many
- Cross-filter direction: Single (from dimension to fact)
- Make active: Yes
- Assume referential integrity: Yes (for DirectQuery performance)

---

## 🔧 Performance Optimization

### For DirectQuery Mode

1. **Use aggregations:**
   - Create aggregate tables for common queries
   - Use views for pre-calculated metrics

2. **Limit visuals per page:**
   - Max 10-15 visuals per dashboard
   - Use bookmarks for alternate views

3. **Optimize DAX:**
   - Use variables to avoid recalculation
   - Filter early in calculations
   - Avoid complex iterators

### For Import Mode

1. **Reduce data volume:**
   - Import only needed columns
   - Filter to recent quarters
   - Remove unused tables

2. **Optimize data types:**
   - Use smallest appropriate type
   - Remove high-cardinality columns

3. **Create calculated columns sparingly:**
   - Prefer measures over calculated columns
   - Use query folding when possible

---

## 📱 Mobile Layout

Create mobile-optimized layouts for each dashboard:

**Portrait Layout:**
- Stack KPIs vertically
- Single column for charts
- Simplified tables (fewer columns)
- Larger touch targets

**Key Metrics for Mobile:**
1. Overall Score (large card)
2. National Rank
3. Top 3 categories (mini bars)
4. Trend (small line chart)

---

## 🔐 Row-Level Security (RLS)

For state-specific access:

```dax
-- Create role: "State Users"
-- DAX Filter on DimState:
[StateAbbrev] = USERNAME()

-- Or for email-based:
[StateAbbrev] = 
SWITCH(
    USERPRINCIPALNAME(),
    "user@ca.gov", "CA",
    "user@tx.gov", "TX",
    BLANK()
)
```

---

## 📊 Recommended Visuals by Use Case

| Use Case | Visual Type | Why |
|----------|-------------|-----|
| Overall score | Card with gauge | Quick status at a glance |
| Category scores | Horizontal bar | Easy comparison |
| Rankings | Table with bars | Shows position + value |
| Trends | Line chart | Shows change over time |
| Comparison | Clustered bar | Side-by-side comparison |
| Geographic | Filled map | Regional patterns |
| Distribution | Histogram | Score distribution |
| Correlation | Scatter plot | Relationship between metrics |

---

## 🚀 Publishing Checklist

Before publishing to Power BI Service:

- [ ] Test all filters and slicers
- [ ] Verify drill-through works
- [ ] Check mobile layout
- [ ] Test RLS (if applicable)
- [ ] Optimize performance
- [ ] Add report descriptions
- [ ] Set up scheduled refresh
- [ ] Configure data source credentials
- [ ] Test sharing permissions
- [ ] Create app workspace

---

## 📖 Next Steps

1. **Connect to SQL Server** (see POWER_BI_CONNECTION.md)
2. **Import DAX measures** (from PowerBI_DAX_Measures.txt)
3. **Build Executive Dashboard** (start with Dashboard 1)
4. **Test with stakeholders**
5. **Iterate based on feedback**
6. **Publish to Power BI Service**
7. **Set up scheduled refresh**

---

**Questions?**
- DAX Measures: See `PowerBI_DAX_Measures.txt`
- Connection: See `POWER_BI_CONNECTION.md`
- Data Model: See `database/schema.sql`
