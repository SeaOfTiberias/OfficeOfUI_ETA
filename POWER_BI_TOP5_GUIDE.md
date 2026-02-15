# Power BI: Top 5 Strengths & Weaknesses Guide

## 🎯 Goal
Display the top 5 performing measures (strengths) and bottom 5 performing measures (weaknesses) for a selected state and quarter.

---

## 📊 Method 1: Using Visual-Level Filters (RECOMMENDED - Easiest)

This is the simplest approach and works great for tables.

### Step-by-Step Instructions:

#### **For Top 5 Strengths:**

1. **Add a Table Visual** to your canvas
2. **Add these fields to the table:**
   - `DimMeasure[MeasureName]` (Rows)
   - `FactPerformance[PerformanceScore]` (Values)
   - `FactPerformance[RankAmongStates]` (Values)
   - `FactPerformance[VarianceFromNational]` (Values)

3. **Apply Visual-Level Filter:**
   - In the **Filters** pane, find "Filters on this visual"
   - Drag `FactPerformance[RankAmongStates]` to the filter area
   - Select **"Top N"** filter type
   - Set to **"Top 5"**
   - **"By value"**: Select `FactPerformance[PerformanceScore]`
   - Click **Apply filter**

4. **Sort the table:**
   - Click on the `RankAmongStates` column header
   - Sort **ascending** (so #1 is at top)

5. **Format the table:**
   - Rename columns: "Measure", "Score", "Rank", "vs National"
   - Apply conditional formatting (see below)

#### **For Top 5 Weaknesses:**

1. **Duplicate the Strengths table** (copy/paste)
2. **Modify the Visual-Level Filter:**
   - Change from **"Top 5"** to **"Bottom 5"**
   - **"By value"**: Keep as `FactPerformance[PerformanceScore]`
   - Click **Apply filter**

3. **Sort the table:**
   - Sort by `RankAmongStates` **descending** (worst at top)

---

## 📊 Method 2: Using DAX Measures (More Flexible)

This method gives you more control and works with any visual type.

### DAX Measures to Create:

```dax
// ============================================================================
// TOP/BOTTOM IDENTIFICATION
// ============================================================================

// Rank by Performance Score (within selected state/quarter)
Measure Rank by Score = 
RANKX(
    ALLSELECTED(DimMeasure[MeasureName]),
    [PerformanceScore],
    ,
    DESC,
    DENSE
)

// Is Top 5 Strength (Boolean)
Is Top 5 Strength = 
VAR CurrentRank = [Measure Rank by Score]
RETURN
    IF(CurrentRank <= 5, 1, 0)

// Is Top 5 Weakness (Boolean)
Is Top 5 Weakness = 
VAR TotalMeasures = COUNTROWS(ALLSELECTED(DimMeasure[MeasureName]))
VAR CurrentRank = [Measure Rank by Score]
RETURN
    IF(CurrentRank > TotalMeasures - 5, 1, 0)

// ============================================================================
// DISPLAY MEASURES
// ============================================================================

// Top 5 Strengths - Performance Score
Top 5 Strengths Score = 
IF([Is Top 5 Strength] = 1, [PerformanceScore], BLANK())

// Top 5 Weaknesses - Performance Score
Top 5 Weaknesses Score = 
IF([Is Top 5 Weakness] = 1, [PerformanceScore], BLANK())

// ============================================================================
// FORMATTED DISPLAY VALUES
// ============================================================================

// Rank Display (with # symbol)
Rank Display = 
VAR Rank = SELECTEDVALUE(FactPerformance[RankAmongStates])
RETURN
    IF(NOT(ISBLANK(Rank)), "#" & FORMAT(Rank, "0"), "N/A")

// Variance Display (with + or - and %)
Variance Display = 
VAR Variance = SELECTEDVALUE(FactPerformance[VarianceFromNational])
RETURN
    IF(
        NOT(ISBLANK(Variance)),
        FORMAT(Variance, "+0.0%;-0.0%"),
        "N/A"
    )

// Score Display (formatted)
Score Display = 
VAR Score = [PerformanceScore]
RETURN
    IF(NOT(ISBLANK(Score)), FORMAT(Score, "0.0"), "N/A")
```

### How to Use These Measures:

#### **For Top 5 Strengths Table:**

1. **Add a Table Visual**
2. **Add these fields:**
   - `DimMeasure[MeasureName]`
   - `Top 5 Strengths Score` (this will auto-filter)
   - `FactPerformance[RankAmongStates]`
   - `FactPerformance[VarianceFromNational]`

3. **The table will automatically show only top 5** because the measure returns BLANK() for others

4. **Sort by** `RankAmongStates` ascending

#### **For Top 5 Weaknesses Table:**

1. **Add a Table Visual**
2. **Add these fields:**
   - `DimMeasure[MeasureName]`
   - `Top 5 Weaknesses Score` (this will auto-filter)
   - `FactPerformance[RankAmongStates]`
   - `FactPerformance[VarianceFromNational]`

3. **Sort by** `RankAmongStates` descending

---

## 📊 Method 3: Using TOPN Function (Most Powerful)

Create calculated tables that update based on slicers.

### DAX for Top 5 Strengths Table:

```dax
Top 5 Strengths Table = 
VAR SelectedState = SELECTEDVALUE(DimState[StateKey])
VAR SelectedQuarter = SELECTEDVALUE(DimDate[DateKey])
VAR AllMeasures = 
    CALCULATETABLE(
        ADDCOLUMNS(
            VALUES(DimMeasure[MeasureName]),
            "Score", [PerformanceScore],
            "Rank", SELECTEDVALUE(FactPerformance[RankAmongStates]),
            "Variance", SELECTEDVALUE(FactPerformance[VarianceFromNational])
        ),
        FactPerformance[StateKey] = SelectedState,
        FactPerformance[DateKey] = SelectedQuarter
    )
VAR Top5 = 
    TOPN(
        5,
        AllMeasures,
        [Score],
        DESC
    )
RETURN
    Top5
```

### DAX for Top 5 Weaknesses Table:

```dax
Top 5 Weaknesses Table = 
VAR SelectedState = SELECTEDVALUE(DimState[StateKey])
VAR SelectedQuarter = SELECTEDVALUE(DimDate[DateKey])
VAR AllMeasures = 
    CALCULATETABLE(
        ADDCOLUMNS(
            VALUES(DimMeasure[MeasureName]),
            "Score", [PerformanceScore],
            "Rank", SELECTEDVALUE(FactPerformance[RankAmongStates]),
            "Variance", SELECTEDVALUE(FactPerformance[VarianceFromNational])
        ),
        FactPerformance[StateKey] = SelectedState,
        FactPerformance[DateKey] = SelectedQuarter
    )
VAR Bottom5 = 
    TOPN(
        5,
        AllMeasures,
        [Score],
        ASC  // Ascending = lowest scores
    )
RETURN
    Bottom5
```

**Note:** This method creates calculated tables, which are more advanced. Use Method 1 or 2 for simplicity.

---

## 🎨 Conditional Formatting for Tables

### Apply to the "Score" Column:

1. **Select the Score column** in your table
2. **Format** → **Conditional formatting** → **Background color**
3. **Format style**: Rules
4. **Add rules:**

```
Rule 1:
If value >= 70
Background: #28a745 (Green)
Font color: White

Rule 2:
If value >= 50 and value < 70
Background: #ffc107 (Yellow)
Font color: Black

Rule 3:
If value < 50
Background: #dc3545 (Red)
Font color: White
```

### Apply to the "Rank" Column:

1. **Select the Rank column**
2. **Format** → **Conditional formatting** → **Icons**
3. **Icon style**: Shapes
4. **Rules:**

```
If value = 1: ⭐ (Star icon, Gold)
If value <= 3: ● (Circle, Green)
If value >= 4: ● (Circle, Red)
```

### Apply to the "Variance" Column:

1. **Select the Variance column**
2. **Format** → **Conditional formatting** → **Font color**
3. **Rules:**

```
If value > 5: Green (#28a745)
If value < -5: Red (#dc3545)
Otherwise: Gray (#6c757d)
```

---

## 📋 Complete Example Setup

### **Top 5 Strengths Table:**

**Visual Type:** Table

**Fields:**
| Field | Display Name | Format |
|-------|-------------|--------|
| DimMeasure[MeasureName] | Measure | Left-aligned |
| FactPerformance[PerformanceScore] | Score | 0.0, Conditional formatting |
| FactPerformance[RankAmongStates] | Rank | #0, Icon conditional formatting |
| FactPerformance[VarianceFromNational] | vs National | +0.0%;-0.0%, Font color formatting |

**Filter:**
- Visual-level filter: Top 5 by PerformanceScore

**Sort:**
- Sort by: RankAmongStates, Ascending

**Style:**
- Grid style: Minimal
- Text size: 10pt
- Header: Bold, 11pt
- Alternating row colors: Light gray

---

### **Top 5 Weaknesses Table:**

**Visual Type:** Table

**Fields:** (Same as Strengths)

**Filter:**
- Visual-level filter: Bottom 5 by PerformanceScore

**Sort:**
- Sort by: RankAmongStates, Descending (worst first)

**Style:** (Same as Strengths)

---

## 🎯 Alternative: Using RANKX in a Single Table

If you want ONE table that shows both strengths and weaknesses:

```dax
// Create a calculated column in DimMeasure
Strength/Weakness Category = 
VAR MeasureRank = 
    RANKX(
        ALL(DimMeasure),
        CALCULATE(AVERAGE(FactPerformance[PerformanceScore])),
        ,
        DESC
    )
VAR TotalMeasures = COUNTROWS(ALL(DimMeasure))
RETURN
    SWITCH(
        TRUE(),
        MeasureRank <= 5, "Top 5 Strength",
        MeasureRank > TotalMeasures - 5, "Top 5 Weakness",
        "Other"
    )
```

Then filter the table to show only "Top 5 Strength" or "Top 5 Weakness".

---

## 💡 Recommended Approach

**For most users, I recommend Method 1 (Visual-Level Filters)** because:

✅ Easiest to implement  
✅ No complex DAX required  
✅ Works perfectly with slicers  
✅ Easy to maintain  
✅ Performs well  

**Steps Summary:**

1. Create two table visuals (one for strengths, one for weaknesses)
2. Add fields: MeasureName, PerformanceScore, RankAmongStates, VarianceFromNational
3. Apply visual-level filter: Top 5 / Bottom 5 by PerformanceScore
4. Sort by RankAmongStates
5. Apply conditional formatting
6. Done! ✅

---

## 🔍 Testing Your Setup

**Test with California (2025 Q2):**

**Expected Top 5 Strengths:**
1. Contributions Paid Timely - Score: 73.2, Rank: #1
2. Contributions Past Due ≤6 Months - Score: 98.8, Rank: #1
3. Reimbursement Paid Timely - Score: 90.8, Rank: #1
4. Reimbursements Past Due ≤6 Months - Score: 67.0, Rank: #1
5. Unpaid Contributions Due - Score: 63.4, Rank: #1

**Expected Top 5 Weaknesses:**
1. Contributions Past Due 12 Months - Score: 48.2, Rank: #4
2. Contributions Past Due 9 Months - Score: 30.8, Rank: #4
3. Contributions Past Due >15 Months - Score: 61.0, Rank: #4
4. Reimbursements Past Due 12 Months - Score: 61.0, Rank: #4
5. Reimbursements Past Due 9 Months - Score: 58.4, Rank: #4

If your tables show these values, you've set it up correctly! ✅

---

## 📸 Visual Layout Example

```
┌────────────────────────────────────────────────────────────────────┐
│  TOP 5 STRENGTHS                                                   │
├────────────────────────────────────────────────────────────────────┤
│  Measure                              Score    Rank    vs National │
│  ────────────────────────────────────────────────────────────────  │
│  Contributions Paid Timely             73.2    ⭐#1       +6.6%   │
│  Contrib Past Due ≤6 Months            98.8    ⭐#1      -19.4%   │
│  Reimbursement Paid Timely             90.8    ⭐#1      +15.4%   │
│  Reimb Past Due ≤6 Months              67.0    ⭐#1       -8.5%   │
│  Unpaid Contributions Due              63.4    ⭐#1       -1.7%   │
└────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────┐
│  TOP 5 AREAS FOR IMPROVEMENT                                       │
├────────────────────────────────────────────────────────────────────┤
│  Measure                              Score    Rank    vs National │
│  ────────────────────────────────────────────────────────────────  │
│  Contrib Past Due 12 Months            48.2     #4        +5.9%   │
│  Contrib Past Due 9 Months             30.8     #4        +9.6%   │
│  Contrib Past Due >15 Months           61.0     #4        -0.5%   │
│  Reimb Past Due 12 Months              61.0     #4        -0.5%   │
│  Reimb Past Due 9 Months               58.4     #4        +0.8%   │
└────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start Checklist

- [ ] Create "Top 5 Strengths" table visual
- [ ] Add fields: MeasureName, PerformanceScore, RankAmongStates, VarianceFromNational
- [ ] Apply visual filter: Top 5 by PerformanceScore
- [ ] Sort by RankAmongStates ascending
- [ ] Apply conditional formatting to Score column
- [ ] Duplicate table for "Top 5 Weaknesses"
- [ ] Change filter to Bottom 5 by PerformanceScore
- [ ] Sort by RankAmongStates descending
- [ ] Test with California data
- [ ] Verify results match expected values

---

**You're all set!** This will give you dynamic Top 5 Strengths and Weaknesses that update automatically when you change the State or Quarter slicer. 🎯
