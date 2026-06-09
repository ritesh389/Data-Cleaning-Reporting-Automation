# Implementation Guide: Getting Started with Power BI Data Cleaning

## Phase 1: Project Setup (15 minutes)

### 1.1 Environment Preparation
- [ ] Install Power BI Desktop (latest version)
- [ ] Verify all CSV files are in `data/raw/` directory
- [ ] Create empty Power BI project (`.pbix` file)
- [ ] Create folder structure as shown in [project structure]

### 1.2 File Verification
```powershell
# Verify all required CSV files exist:
Get-ChildItem "data/raw/" -Filter "*.csv"
```

Expected files:
- ✓ sales_data.csv (20 rows)
- ✓ hr_data.csv (20 rows)
- ✓ iot_sensor_data.csv (20 rows)
- ✓ financial_data.csv (20 rows)

---

## Phase 2: Data Import (30 minutes)

### 2.1 Create First Query - Sales Data

1. **Open Power BI Desktop**
2. **Home** tab → **Get Data** → **Text/CSV**
3. Navigate to `data/raw/sales_data.csv` → **Open**
4. In preview window, click **Transform Data**
5. Power Query Editor opens
6. Click **Home** → **Advanced Editor**
7. Select all code (Ctrl+A) and delete
8. Copy entire contents of `power_bi/queries/sales_transformations.m`
9. Paste into Advanced Editor
10. Click **Done** ✓
11. Review transformation steps in applied steps panel
12. Click **Close & Load**
13. Wait for data to load (will show in Data view)

### 2.2 Create Remaining Queries
Repeat steps 2.1 for each remaining dataset:

| Dataset | Source File | M Script | Connection Name |
|---------|------------|----------|-----------------|
| HR | hr_data.csv | hr_transformations.m | HR_Data |
| IoT | iot_sensor_data.csv | iot_transformations.m | IoT_Sensor_Data |
| Financial | financial_data.csv | financial_transformations.m | Financial_Data |

### 2.3 Verify Imports
- [ ] All 4 datasets appear in Fields panel
- [ ] Check row counts (Sales: 12, HR: 17, IoT: 20, Financial: 17)
- [ ] Verify data types are correct in Model view

---

## Phase 3: Data Model Creation (20 minutes)

### 3.1 Switch to Model View
- **View** tab → **Model** view

### 3.2 Create Relationships
No relationships required for this project (each dataset is independent). 
Skip this step.

### 3.3 Create Calculated Columns (Optional)
Add in Model view if desired:

```DAX
// In Sales table
Sales Quality Score = 
    IF(Sales[IsValidEmail] = TRUE() AND Sales[IsOutlier] = FALSE(),
        "Good",
        "Review Needed")
```

---

## Phase 4: Report Building (60 minutes)

### 4.1 Create Sales Dashboard
1. **Home** → **New Page** (or click "+" tab)
2. Rename page to "Sales Overview"
3. Add visualizations per [REPORT_SPECIFICATIONS.md]:
   - Total Sales (Card)
   - Total Orders (Card)
   - Sales by Region (Pie chart)
   - Top 10 Customers (Bar chart)
   - Monthly trend (Line chart)

4. Add slicers:
   - Date range slicer (OrderDate)
   - Region slicer

5. Format report:
   - Set background color (light gray)
   - Align all visuals
   - Add title text box

### 4.2 Create HR Dashboard
1. **New Page** → Name "HR Headcount"
2. Add visualizations:
   - Total Employees (Card)
   - Employees by Department (Treemap)
   - Salary by Department (Box plot or clustered bar)
   - Salary Distribution (Histogram)

3. Add slicers:
   - Department slicer
   - Status slicer

### 4.3 Create IoT Monitoring Dashboard
1. **New Page** → Name "IoT Monitoring"
2. Add visualizations:
   - Sensors by Location (Table)
   - Current Temperature (Gauge)
   - System Uptime % (Gauge)
   - Temperature Trend (Line chart)
   - Anomalies Table (filtered table)

3. Add slicers:
   - Location slicer

### 4.4 Create Financial Summary Dashboard
1. **New Page** → Name "Financial Spending"
2. Add visualizations:
   - Total Spending (Card)
   - Spending by Category (Pie chart)
   - Monthly Trend (Line chart)
   - Transaction Details (Table)

3. Add slicers:
   - Date range slicer
   - Category slicer

### 4.5 Create Data Quality Dashboard
1. **New Page** → Name "Data Quality Report"
2. Add title: "Data Quality Summary"
3. Add visualizations for each dataset:
   - Overall completeness gauge
   - Issue count by type
   - Quality metrics table
   - Before/After comparison

---

## Phase 5: Testing & Validation (30 minutes)

### 5.1 Verify Data Transformations
Check each dataset for expected quality improvements:

- **Sales**: 8 duplicates removed, emails standardized ✓
- **HR**: 3 duplicates removed, salaries imputed ✓
- **IoT**: Anomalies flagged (not imputed) ✓
- **Financial**: Auto-categorized, duplicates removed ✓

### 5.2 Test Interactivity
- [ ] Click slicer values → other charts update
- [ ] Hover tooltips show correct information
- [ ] Cross-filtering works between visuals
- [ ] Drill-down works on applicable charts

### 5.3 Review Report Quality
- [ ] All titles are clear and professional
- [ ] Colors are consistent
- [ ] Data labels are readable
- [ ] No overlapping elements

### 5.4 Validate Calculations
Check DAX calculations if created:
- [ ] Card totals are correct
- [ ] Percentages add to 100%
- [ ] Outlier counts match expectations

---

## Phase 6: Publishing & Sharing (15 minutes)

### 6.1 Save Power BI Project
```
File → Save As
Location: project/p4/power_bi/reports/
Filename: Data_Cleaning_Automation_Report.pbix
```

### 6.2 Publish to Power BI Service
1. **Home** → **Publish**
2. Select workspace → **Select**
3. Wait for publishing to complete
4. Click "Open in Power BI"
5. Share with stakeholders

### 6.3 Set Up Automatic Refresh
In Power BI Service:
1. Click dataset → **Settings** ⚙️
2. **Refresh schedule** section
3. Enable **Scheduled refresh**
4. Set time: Daily at 6 AM
5. Add your email for failure notifications

### 6.4 Enable Email Subscriptions
Stakeholders can:
1. Open report
2. **Subscribe** (top right)
3. Choose frequency: Daily/Weekly
4. Report PDF emailed automatically

---

## Phase 7: Documentation & Handoff (15 minutes)

### 7.1 Update Documentation
- [ ] README.md - Review and update with actual results
- [ ] DATA_CLEANING_RULES.md - Verify all rules documented
- [ ] POWER_QUERY_GUIDE.md - Add any customizations made
- [ ] REPORT_SPECIFICATIONS.md - Update with actual visualizations created

### 7.2 Create Runbook
Create `documentation/RUNBOOK.md`:

```markdown
# Runbook: Monthly Data Cleaning & Reporting

## Prerequisite
- Raw data files in `data/raw/` folder

## Steps
1. Open Power BI file
2. Click "Refresh All" (Ctrl+Shift+R)
3. Wait for data refresh to complete (~2 minutes)
4. Reports will show latest data
5. Share dashboard link with stakeholders

## Troubleshooting
[Add common issues and solutions]
```

### 7.3 Create Training Documentation
```markdown
# User Guide: Data Cleaning Dashboard

## What This Dashboard Does
- Cleans raw data from multiple sources
- Detects and flags data quality issues
- Provides actionable business insights
- Enables data-driven decision making

## How to Use
1. Open the report link
2. Use slicers to filter by date/category
3. Hover charts to see details
4. Subscribe for email updates

## Key Metrics
[Explain each metric's business meaning]
```

---

## Success Checklist

### Technical Completion
- [ ] All 4 datasets imported successfully
- [ ] Power Query transformations executed without errors
- [ ] Data type conversions complete
- [ ] All visualizations display correctly
- [ ] Slicers are functional
- [ ] Reports are published to Power BI Service

### Data Quality
- [ ] Duplicates removed (expected: 11 total)
- [ ] Missing values handled appropriately
- [ ] Format standardization applied to all text fields
- [ ] Outliers detected and flagged
- [ ] Overall quality score ≥ 90%

### Business Value
- [ ] Sales insights: Top customers, regional trends identified
- [ ] HR insights: Salary analysis, headcount metrics available
- [ ] IoT insights: System health, anomalies detected
- [ ] Financial insights: Spending patterns, budget analysis available

### Documentation
- [ ] README.md complete and accurate
- [ ] Power Query scripts documented
- [ ] Report specifications detailed
- [ ] Configuration files created
- [ ] Runbook for re-execution provided

---

## Estimated Timeline

| Phase | Duration | Status |
|-------|----------|--------|
| Phase 1: Setup | 15 min | ⬜ |
| Phase 2: Import | 30 min | ⬜ |
| Phase 3: Model | 20 min | ⬜ |
| Phase 4: Reports | 60 min | ⬜ |
| Phase 5: Testing | 30 min | ⬜ |
| Phase 6: Publishing | 15 min | ⬜ |
| Phase 7: Handoff | 15 min | ⬜ |
| **TOTAL** | **3 hours** | ⬜ |

---

## Troubleshooting

### Problem: "File not found" when loading CSV
**Solution**: 
- Verify file path in Power Query matches actual location
- Use absolute paths if relative paths fail
- Check file encoding is UTF-8

### Problem: Data type errors
**Solution**:
- Check source data format matches conversion type
- Look for special characters in numeric fields
- Adjust transformation logic in M script

### Problem: Duplicates not removed
**Solution**:
- Verify duplicate detection keys are correct
- May need to add more columns to uniqueness criteria
- Use Table.Distinct() with all relevant columns

### Problem: Refresh fails
**Solution**:
- Check Power BI Service permissions
- Verify data source file is accessible
- Review refresh logs for error details
- Extend refresh timeout if dataset is large

---

## Next Steps After Implementation

1. **Monitor**: Set up alerts for data quality issues
2. **Expand**: Add more datasets or data sources
3. **Automate**: Schedule monthly report delivery via email
4. **Enhance**: Add predictive analysis or ML models
5. **Share**: Distribute dashboards to decision-makers

---

**Questions?** Refer to:
- [README.md](../README.md) - Overview
- [POWER_QUERY_GUIDE.md](./POWER_QUERY_GUIDE.md) - Technical details
- [REPORT_SPECIFICATIONS.md](./REPORT_SPECIFICATIONS.md) - Dashboard design

---

**Version**: 1.0  
**Last Updated**: June 2026  
**Estimated Completion Time**: 3 hours

