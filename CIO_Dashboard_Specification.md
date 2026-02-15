# CIO Executive Dashboard - Specification
## State Unemployment Insurance Tax Performance

---

## 🎯 Dashboard Purpose

**Primary User:** State CIO  
**Primary Goal:** Quick performance assessment + optional peer comparison  
**Time to Insight:** < 30 seconds  

---

## 📐 Dashboard Layout (Single Page)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  STATE UNEMPLOYMENT INSURANCE TAX PERFORMANCE                               │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │ MY STATE: [California ▼]          QUARTER: Q2 2025                   │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─── AT A GLANCE ───────────────────────────────────────────────────────┐ │
│  │                                                                        │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────┐ │ │
│  │  │   OVERALL    │  │   NATIONAL   │  │    TREND     │  │ REGIONAL │ │ │
│  │  │   SCORE      │  │     RANK     │  │   (vs Prev)  │  │   RANK   │ │ │
│  │  │              │  │              │  │              │  │          │ │ │
│  │  │    68.4      │  │    #3        │  │   ↑ +2.1    │  │   #2     │ │ │
│  │  │   🟡 Moderate│  │   of 52      │  │  Improving   │  │  of 12   │ │ │
│  │  │              │  │              │  │              │  │          │ │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────┘ │ │
│  │                                                                        │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  ┌─── PERFORMANCE BY CATEGORY ──────────────────────────────────────────┐ │
│  │                                                                        │ │
│  │  Collections                ████████████████░░░░  72.9  🟢 Strong    │ │
│  │  Status Determination       ████████████████████  81.7  🟢 Strong    │ │
│  │  Report Delinquency         ██████████████░░░░░░  69.0  🟡 Moderate  │ │
│  │  Field Audits               ██████████░░░░░░░░░░  49.8  🔴 Needs ⚠   │ │
│  │                                                                        │ │
│  │  [Click any category to see detailed measures]                        │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  ┌─── PEER COMPARISON ──────────────────┐  ┌─── TREND (Last 8 Qtrs) ────┐ │
│  │                                       │  │                             │ │
│  │  YOUR STATE vs TOP 5 PERFORMERS      │  │   85 ┤     ╱──╲            │ │
│  │                                       │  │   75 ┤   ╱      ╲──        │ │
│  │  1. Texas         85.2  ████████     │  │   65 ┤ ╱                   │ │
│  │  2. N. Carolina   78.4  ██████       │  │   55 ┤╱                    │ │
│  │  3. California    68.4  ████  ◄ YOU  │  │      └────────────────────  │ │
│  │  4. Ohio          65.1  ███          │  │      Q3  Q1  Q3  Q1  Q3     │ │
│  │  5. Maryland      58.3  ██           │  │      '23 '24 '24 '25 '25    │ │
│  │                                       │  │                             │ │
│  │  [Show All States]                   │  │  ─── Overall  ─── Target    │ │
│  └───────────────────────────────────────┘  └─────────────────────────────┘ │
│                                                                             │
│  ┌─── KEY INSIGHTS ─────────────────────────────────────────────────────┐ │
│  │                                                                        │ │
│  │  ✅ STRENGTHS                        ⚠️  AREAS FOR IMPROVEMENT        │ │
│  │  • Status Determination (81.7)      • Field Audits (49.8)            │ │
│  │  • Collections improving (+3.2)     • Below regional average (-2.3)  │ │
│  │                                                                        │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  [📊 View Detailed Metrics]  [📈 Full Trend Analysis]  [🗺️ Regional Map]  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🎨 Visual Specifications

### Section 1: AT A GLANCE (Top KPIs)

#### Visual 1.1: Overall Score Card
**Type:** Card with Gauge  
**Data Source:** `vw_ExecutiveDashboard`  
**Measure:** `Overall Performance Score`

**Configuration:**
- **Number:** 68.4 (large, 48pt, bold)
- **Gauge:** 0-100 scale
  - Red zone: 0-59
  - Yellow zone: 60-79
  - Green zone: 80-100
- **Status Text:** "🟡 Moderate" (based on score)
- **Background:** White card with subtle shadow
- **Size:** 200px × 180px

**DAX for Status:**
```dax
Status Icon = 
SWITCH(
    TRUE(),
    [Overall Performance Score] >= 80, "🟢 Strong",
    [Overall Performance Score] >= 60, "🟡 Moderate",
    "🔴 Needs Improvement"
)
```

#### Visual 1.2: National Rank Card
**Type:** Card  
**Data Source:** `vw_ExecutiveDashboard`  
**Measure:** `National Rank`

**Configuration:**
- **Main Number:** "#3" (48pt, bold)
- **Context:** "of 52" (18pt, gray)
- **Icon:** 🏆 if top 5, 📊 otherwise
- **Background:** White card
- **Size:** 200px × 180px

#### Visual 1.3: Trend Card
**Type:** Card with Sparkline  
**Measure:** `QoQ Change`

**Configuration:**
- **Main Number:** "+2.1" (48pt, green if positive, red if negative)
- **Arrow:** ↑ or ↓ based on direction
- **Text:** "Improving" or "Declining"
- **Mini Sparkline:** Last 4 quarters
- **Size:** 200px × 180px

#### Visual 1.4: Regional Rank Card
**Type:** Card  
**Measure:** `Regional Rank`

**Configuration:**
- **Main Number:** "#2" (48pt)
- **Context:** "of 12" (region size)
- **Region Name:** "West" (small text)
- **Size:** 150px × 180px

---

### Section 2: PERFORMANCE BY CATEGORY

#### Visual 2.1: Category Performance Bars
**Type:** Horizontal Bar Chart  
**Data Source:** `vw_ExecutiveDashboard`

**Configuration:**
- **Y-Axis:** Category names (Collections, Status Determination, etc.)
- **X-Axis:** Score (0-100)
- **Bars:** 
  - Width: 40px
  - Rounded corners
  - Conditional formatting:
    - Green (80-100): #28a745
    - Yellow (60-79): #ffc107
    - Red (0-59): #dc3545
- **Data Labels:** 
  - Score value (bold, 14pt)
  - Status text (🟢/🟡/🔴 + text)
- **Reference Line:** At 80 (Strong threshold), dashed gray
- **Size:** Full width × 250px
- **Interactivity:** Click to drill through to category details

**DAX for Category Scores:**
```dax
Collections Score = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    DimMeasure[MeasureCategory] = "Collections"
)

Field Audits Score = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    DimMeasure[MeasureCategory] = "Field Audits"
)

Report Delinquency Score = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    DimMeasure[MeasureCategory] = "Report Delinquency"
)

Status Determination Score = 
CALCULATE(
    AVERAGE(FactPerformance[PerformanceScore]),
    DimMeasure[MeasureCategory] = "Status Determination"
)
```

---

### Section 3: PEER COMPARISON

#### Visual 3.1: Top States Ranking
**Type:** Table with Conditional Formatting  
**Data Source:** `vw_ExecutiveDashboard`

**Configuration:**
- **Columns:**
  1. Rank (30px, right-aligned)
  2. State Name (150px, left-aligned)
  3. Score (60px, right-aligned)
  4. Bar (100px, data bar)
- **Rows:** Top 5 states + selected state (if not in top 5)
- **Highlight:** Selected state row in light blue
- **Arrow:** ◄ YOU indicator for selected state
- **Font:** 
  - Selected state: Bold
  - Others: Regular
- **Size:** 400px × 250px
- **Button:** "Show All States" expands to full table

**DAX for Highlighting:**
```dax
Is Selected State = 
SELECTEDVALUE(DimState[StateName]) = [Selected State Parameter]

Row Background = 
IF([Is Selected State], "#E3F2FD", "#FFFFFF")
```

---

### Section 4: TREND ANALYSIS

#### Visual 4.1: Performance Trend Line Chart
**Type:** Line Chart  
**Data Source:** `vw_StatePerformanceTrends`

**Configuration:**
- **X-Axis:** Quarter (last 8 quarters)
- **Y-Axis:** Performance Score (40-100 range)
- **Lines:**
  - Overall Score (thick, blue, #007bff)
  - Target Line (dashed, gray, at 80)
  - Optional: Category lines (thin, different colors)
- **Markers:** Circles on data points
- **Tooltips:** 
  - Quarter
  - Score
  - Change from previous
  - Rank at that time
- **Size:** 400px × 250px

**DAX for Trend:**
```dax
Trend Data = 
CALCULATE(
    [Overall Performance Score],
    DATESINPERIOD(
        DimDate[QuarterStartDate],
        LASTDATE(DimDate[QuarterStartDate]),
        -8,
        QUARTER
    )
)
```

---

### Section 5: KEY INSIGHTS

#### Visual 5.1: Insights Text Box
**Type:** Dynamic Text Box  
**Data Source:** Calculated measures

**Configuration:**
- **Two Columns:**
  - Left: ✅ STRENGTHS (green header)
  - Right: ⚠️ AREAS FOR IMPROVEMENT (orange header)
- **Content:** Auto-generated based on data
  - Top 2 categories (score > 75)
  - Bottom 2 categories (score < 65)
  - Significant trends (change > 5 points)
  - Peer comparisons (vs regional average)
- **Size:** Full width × 120px

**DAX for Insights:**
```dax
Top Category = 
TOPN(
    1,
    SUMMARIZE(
        FactPerformance,
        DimMeasure[MeasureCategory],
        "Score", [Overall Performance Score]
    ),
    [Score],
    DESC
)

Bottom Category = 
TOPN(
    1,
    SUMMARIZE(
        FactPerformance,
        DimMeasure[MeasureCategory],
        "Score", [Overall Performance Score]
    ),
    [Score],
    ASC
)

Strengths Text = 
"• " & [Top Category] & " (" & FORMAT([Top Category Score], "0.0") & ")" & 
UNICHAR(10) &
"• Collections improving (+" & FORMAT([Collections QoQ Change], "0.0") & ")"

Improvements Text = 
"• " & [Bottom Category] & " (" & FORMAT([Bottom Category Score], "0.0") & ")" &
UNICHAR(10) &
"• Below regional average (" & FORMAT([vs Regional Average], "+0.0;-0.0") & ")"
```

---

## 🎛️ Filters & Slicers

### State Selector (Top of Page)
**Type:** Dropdown Slicer  
**Field:** `DimState[StateName]`  
**Default:** Based on user (RLS) or "California"  
**Style:** 
- Large dropdown (300px wide)
- Label: "MY STATE:"
- Font: 16pt, bold

### Quarter Selector (Top of Page)
**Type:** Dropdown Slicer  
**Field:** `DimDate[QuarterName]`  
**Default:** Latest quarter
**Style:**
- Dropdown (150px wide)
- Label: "QUARTER:"
- Font: 16pt

---

## 🎨 Color Scheme

### Performance Colors
- **Strong (80-100):** #28a745 (Green)
- **Moderate (60-79):** #ffc107 (Amber)
- **Needs Improvement (0-59):** #dc3545 (Red)

### Category Colors
- **Collections:** #007bff (Blue)
- **Field Audits:** #6f42c1 (Purple)
- **Report Delinquency:** #fd7e14 (Orange)
- **Status Determination:** #20c997 (Teal)

### UI Colors
- **Background:** #f8f9fa (Light gray)
- **Cards:** #ffffff (White)
- **Text Primary:** #212529 (Dark gray)
- **Text Secondary:** #6c757d (Medium gray)
- **Borders:** #dee2e6 (Light gray)
- **Selected State:** #e3f2fd (Light blue)

---

## 📱 Responsive Behavior

### Desktop (1920×1080)
- Full layout as shown above
- All visuals visible
- No scrolling needed

### Tablet (1024×768)
- Stack sections vertically
- Reduce card sizes slightly
- Maintain all functionality

### Mobile (375×667)
- Create separate mobile layout
- Show only: Overall Score, Rank, Top Category, Bottom Category
- "View Full Dashboard" button

---

## 🔗 Drill-Through Pages

### Page 2: Category Details
**Trigger:** Click on any category bar  
**Shows:**
- All measures in that category
- State vs National comparison
- Trend for each measure
- Peer rankings for category

### Page 3: All States Comparison
**Trigger:** "Show All States" button  
**Shows:**
- Full 52-state ranking table
- Sortable by any column
- Filter by region
- Sparklines for each state

### Page 4: Regional Map
**Trigger:** "🗺️ Regional Map" button  
**Shows:**
- US map colored by performance
- Click state to select
- Regional averages
- Geographic patterns

---

## 📊 Data Refresh Strategy

### For DirectQuery
- Real-time data (no refresh needed)
- Slightly slower visuals
- Best for: Frequently updated data

### For Import Mode
- Scheduled refresh: Daily at 6 AM
- Faster visuals
- Best for: Quarterly data updates

**Recommendation:** Use **Import Mode** since data updates quarterly

---

## 🚀 Implementation Steps

### Step 1: Connect to Data (5 min)
1. Open Power BI Desktop
2. Get Data → SQL Server
3. Server: `SPN-SQL01`
4. Database: `UI_PBI_ADDITIONAL_TEXT`
5. Select: `vw_ExecutiveDashboard`, `vw_StatePerformanceTrends`
6. Load data

### Step 2: Create Measures (10 min)
1. Copy DAX from `PowerBI_DAX_Measures.txt`
2. Create new measures in Power BI
3. Organize in display folders:
   - Performance Scores
   - Rankings
   - Trends
   - Insights

### Step 3: Build Visuals (30 min)
1. Add page title and slicers
2. Create 4 KPI cards (Section 1)
3. Add category bar chart (Section 2)
4. Add peer comparison table (Section 3)
5. Add trend line chart (Section 4)
6. Add insights text box (Section 5)

### Step 4: Format & Style (15 min)
1. Apply color scheme
2. Set fonts and sizes
3. Add borders and shadows
4. Align visuals to grid
5. Test interactions

### Step 5: Add Drill-Through (10 min)
1. Create Category Details page
2. Create All States page
3. Set up drill-through actions
4. Add back buttons

### Step 6: Test & Publish (10 min)
1. Test with different states
2. Verify all calculations
3. Check mobile layout
4. Publish to Power BI Service
5. Set up scheduled refresh

**Total Time:** ~80 minutes

---

## ✅ Success Criteria

A successful CIO dashboard should:

- [ ] Load in < 3 seconds
- [ ] Show state performance at a glance
- [ ] Enable quick peer comparison
- [ ] Highlight strengths and weaknesses
- [ ] Allow drill-down to details
- [ ] Work on desktop and tablet
- [ ] Update automatically (if scheduled)
- [ ] Be intuitive (no training needed)

---

## 📋 Quick Reference

**Data Source:** SQL Server  
**Server:** SPN-SQL01  
**Database:** UI_PBI_ADDITIONAL_TEXT  
**Primary View:** vw_ExecutiveDashboard  
**DAX Measures:** PowerBI_DAX_Measures.txt  
**Page Size:** 16:9 (1920×1080)  
**Theme:** Custom (see color scheme above)

---

**Ready to build?** Follow the implementation steps above and you'll have a CIO-ready dashboard in about 80 minutes!
