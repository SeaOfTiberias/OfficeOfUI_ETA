# Quick Visual Guide: Top 5 Strengths & Weaknesses

## 🎯 THE EASIEST METHOD (Recommended)

### Step 1: Create the Table
```
Power BI Desktop
└─ Visualizations Pane
   └─ Click "Table" icon 📊
```

### Step 2: Add Fields
```
Fields Pane (right side)
└─ Drag these to the table:
   
   ✓ DimMeasure[MeasureName]           → Rows
   ✓ FactPerformance[PerformanceScore] → Values
   ✓ FactPerformance[RankAmongStates]  → Values
   ✓ FactPerformance[VarianceFromNational] → Values
```

### Step 3: Apply Top 5 Filter
```
Filters Pane (right side)
└─ Under "Filters on this visual"
   └─ Drag: FactPerformance[PerformanceScore]
      
      Filter type: ▼ Top N
      
      Show items: ▼ Top
      Value: [5]
      
      By value: ▼ FactPerformance[PerformanceScore]
      
      [Apply filter]
```

### Step 4: Sort the Table
```
Click on "RankAmongStates" column header
└─ Click again to sort ascending (↑)
   Result: #1 appears at top
```

### Step 5: Rename Columns
```
Select each column → Format → Column headers
└─ Rename:
   • MeasureName → "Measure"
   • PerformanceScore → "Score"
   • RankAmongStates → "Rank"
   • VarianceFromNational → "vs National"
```

### Step 6: Format Score Column
```
Select "Score" column
└─ Format → Conditional formatting → Background color
   
   Rules:
   ┌─────────────────────────────────────┐
   │ If >= 70  → Green   (#28a745)      │
   │ If >= 50  → Yellow  (#ffc107)      │
   │ If < 50   → Red     (#dc3545)      │
   └─────────────────────────────────────┘
```

### Step 7: Add Title
```
Format → General → Title
└─ Text: "TOP 5 STRENGTHS"
   Font size: 14
   Font color: #212529
   Background: Off
```

---

## 🔄 For Top 5 Weaknesses

### Just Duplicate and Change Filter!

1. **Copy the Strengths table** (Ctrl+C, Ctrl+V)

2. **Change the filter:**
   ```
   Filters Pane
   └─ FactPerformance[PerformanceScore]
      
      Show items: ▼ Bottom  ← CHANGE THIS
      Value: [5]
      
      [Apply filter]
   ```

3. **Change title:**
   ```
   Format → General → Title
   └─ Text: "TOP 5 AREAS FOR IMPROVEMENT"
   ```

4. **Change sort:**
   ```
   Click "RankAmongStates" column
   └─ Sort descending (↓)
      Result: Worst rank at top
   ```

---

## 📊 What You'll See

### Top 5 Strengths (California Example)
```
┌──────────────────────────────────────────────────────────────┐
│ TOP 5 STRENGTHS                                              │
├──────────────────────────────────────────────────────────────┤
│ Measure                          Score   Rank   vs National  │
├──────────────────────────────────────────────────────────────┤
│ Contributions Paid Timely         73.2    #1      +6.6%     │ ← Green
│ Contrib Past Due ≤6 Mo            98.8    #1     -19.4%     │ ← Green
│ Reimbursement Paid Timely         90.8    #1     +15.4%     │ ← Green
│ Reimb Past Due ≤6 Mo              67.0    #1      -8.5%     │ ← Yellow
│ Unpaid Contributions Due          63.4    #1      -1.7%     │ ← Yellow
└──────────────────────────────────────────────────────────────┘
```

### Top 5 Weaknesses (California Example)
```
┌──────────────────────────────────────────────────────────────┐
│ TOP 5 AREAS FOR IMPROVEMENT                                  │
├──────────────────────────────────────────────────────────────┤
│ Measure                          Score   Rank   vs National  │
├──────────────────────────────────────────────────────────────┤
│ Contrib Past Due 12 Months        48.2    #4      +5.9%     │ ← Red
│ Contrib Past Due 9 Months         30.8    #4      +9.6%     │ ← Red
│ Contrib Past Due >15 Months       61.0    #4      -0.5%     │ ← Yellow
│ Reimb Past Due 12 Months          61.0    #4      -0.5%     │ ← Yellow
│ Reimb Past Due 9 Months           58.4    #4      +0.8%     │ ← Yellow
└──────────────────────────────────────────────────────────────┘
```

---

## 🎨 Visual Formatting Checklist

### For Both Tables:

- [ ] **Grid lines**: Minimal or None
- [ ] **Text size**: 10pt (body), 11pt (headers)
- [ ] **Font**: Segoe UI or similar
- [ ] **Alternating rows**: Light gray (#f8f9fa)
- [ ] **Header background**: Medium gray (#e9ecef)
- [ ] **Header font**: Bold
- [ ] **Column alignment**:
  - Measure: Left
  - Score: Right
  - Rank: Center
  - vs National: Right

---

## 🔍 Troubleshooting

### ❌ Problem: Table shows more than 5 rows
**Solution:** Check that the filter is applied to "Filters on this visual", not page-level or report-level filters.

### ❌ Problem: Wrong measures showing as "top"
**Solution:** Verify you're filtering by `PerformanceScore`, not `RankAmongStates`.

### ❌ Problem: Table is empty
**Solution:** Make sure you have a State and Quarter selected in your slicers.

### ❌ Problem: Colors not showing
**Solution:** Apply conditional formatting to the VALUES, not the column header.

---

## 🎯 Final Layout on Dashboard

```
┌─────────────────────────────────────────────────────────────────┐
│  [State: California ▼]  [Quarter: 2025 Q2 ▼]                   │
└─────────────────────────────────────────────────────────────────┘

┌────────────────────────────┬────────────────────────────────────┐
│  TOP 5 STRENGTHS           │  TOP 5 AREAS FOR IMPROVEMENT       │
│                            │                                    │
│  Measure          Score    │  Measure          Score            │
│  ─────────────────────     │  ─────────────────────             │
│  Contrib Timely    73.2    │  Past Due 12 Mo    48.2            │
│  Past Due ≤6 Mo    98.8    │  Past Due 9 Mo     30.8            │
│  Reimb Timely      90.8    │  Past Due >15 Mo   61.0            │
│  Reimb ≤6 Mo       67.0    │  Reimb 12 Mo       61.0            │
│  Unpaid Contrib    63.4    │  Reimb 9 Mo        58.4            │
│                            │                                    │
└────────────────────────────┴────────────────────────────────────┘
```

---

## ⚡ Time Estimate

- **First time setup**: 10-15 minutes
- **Once you know the steps**: 2-3 minutes
- **Copying for weaknesses**: 30 seconds

---

## 💾 Save as Template

Once you've created these tables perfectly:

1. **Select both tables** (Ctrl+Click)
2. **Right-click** → **Group**
3. **Right-click group** → **Copy**
4. **Paste on other pages** as needed

This keeps your formatting consistent across all pages!

---

**That's it!** You now have professional Top 5 Strengths and Weaknesses tables that automatically update based on your State and Quarter selections. 🎉
