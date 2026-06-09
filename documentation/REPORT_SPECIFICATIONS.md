# Power BI Report Specifications & Dashboard Design

## Overview
This document defines the structure, visualizations, and KPIs for each Power BI report dashboard.

---

## Report 1: Sales Dashboard

### Purpose
Monitor sales performance, customer behavior, and regional trends with data quality insights.

### Pages

#### Page 1: Sales Overview
**Layout**: 3 columns × 3 rows  
**Visualizations**:

1. **Card - Total Sales**
   - Field: `Amount` (sum)
   - Format: Currency ($)
   - Size: Large
   - Position: Top-left

2. **Card - Total Orders**
   - Field: `OrderID` (count distinct)
   - Format: Integer
   - Size: Large
   - Position: Top-center

3. **Card - Avg Order Value**
   - Measure: `SUM(Amount) / COUNT(OrderID)`
   - Format: Currency ($)
   - Position: Top-right

4. **Pie Chart - Sales by Region**
   - Values: `Amount` (sum)
   - Legend: `Region`
   - Size: 2×2
   - Position: Middle-left
   - Insight: Regional distribution

5. **Bar Chart - Top 10 Customers**
   - Values: `Amount` (sum)
   - Axis: `CustomerName`
   - Sort: Descending
   - Size: 2×2
   - Position: Middle-center

6. **Table - Orders by Status**
   - Columns: Status, Count, Total Amount
   - Grouping: Status
   - Size: 2×2
   - Position: Middle-right

7. **KPI - Data Completeness**
   - Format: 100% (gauge)
   - Target: 95%
   - Position: Bottom-left

8. **Text Box - Date Generated**
   - Content: "Report Date: [TODAY]"
   - Position: Bottom-center

9. **Slicer - Date Range**
   - Field: `OrderDate`
   - Type: Between
   - Position: Bottom-right

#### Page 2: Sales Trends
**Layout**: 2 columns × 2 rows

1. **Line Chart - Monthly Sales Trend**
   - Y-Axis: `Amount` (sum)
   - X-Axis: `OrderDate` (month)
   - Legend: `Status`
   - Size: 4×2
   - Insight: Trend over time

2. **Column Chart - Product Performance**
   - Y-Axis: `Amount` (sum)
   - X-Axis: `Product`
   - Size: 4×2
   - Insight: Which products generate most revenue

3. **Combo Chart - Orders & Revenue**
   - Column: Order count
   - Line: Total amount
   - X-Axis: `Region`
   - Size: 4×2
   - Insight: Order volume vs revenue by region

4. **Scatter Chart - Amount vs Quantity**
   - X-Axis: `Quantity`
   - Y-Axis: `Amount`
   - Color: `Status`
   - Size: 4×2
   - Insight: Price per unit analysis

#### Page 3: Data Quality Report
**Layout**: Single column

1. **Title**: "Sales Data Quality Dashboard"
   - Font: Bold, Size 28

2. **Gauge Chart - Overall Quality Score**
   - Measure: `COUNT([IsValidEmail]=TRUE) / COUNT(*) * 100`
   - Min: 0%, Target: 95%, Max: 100%
   - Size: 3×3
   - Position: Left

3. **KPI - Valid Email Rate**
   - Value: `% with valid emails`
   - Format: Percentage
   - Size: 1×1

4. **KPI - Duplicate Rate (removed)**
   - Value: `8 duplicates removed from 20 records`
   - Size: 1×1

5. **KPI - Outliers Detected**
   - Value: `1 high-value order detected ($12,500)`
   - Size: 1×1

6. **Table - Data Quality Issues**
   - Columns: OrderID, Issue Type, Severity
   - Severity: High/Medium/Low
   - Size: Full width

7. **Text Box - Summary**
   - Content: Key findings from data quality analysis

---

## Report 2: HR Dashboard

### Purpose
Analyze employee data, compensation trends, and organizational structure with quality metrics.

### Pages

#### Page 1: Headcount & Organization
**Layout**: 2 columns × 2 rows

1. **Card - Total Employees**
   - Field: `COUNT(DISTINCT EmployeeID)`
   - Current: 17 (post-deduplication)
   - Position: Top-left

2. **Card - Active Employees**
   - Field: `COUNT(Status = "Active")`
   - Position: Top-center

3. **Card - Departments**
   - Field: `COUNT(DISTINCT Department)`
   - Position: Top-right

4. **Treemap - Employees by Department**
   - Size: `Count`
   - Color: Average Salary
   - Legend: Department
   - Size: 4×3
   - Position: Lower half

5. **Table - Department Summary**
   - Columns: Department, Headcount, Avg Salary, Manager
   - Grouping: By department
   - Size: 4×2

6. **Slicer - Department Filter**
   - Field: `Department`
   - Type: Dropdown
   - Position: Top-right

#### Page 2: Compensation Analysis
**Layout**: 2 columns × 2 rows

1. **Histogram - Salary Distribution**
   - Values: `Salary` (bins of $10K)
   - Size: 4×2
   - Insight: Range distribution

2. **Box Plot - Salary by Department**
   - Values: `Salary`
   - Category: `Department`
   - Size: 4×2
   - Insight: Outliers and quartiles per department

3. **Scatter - Salary vs Years of Service**
   - X-Axis: `YearsOfService`
   - Y-Axis: `Salary`
   - Color: `Department`
   - Size: 4×2
   - Insight: Experience premium

4. **Card - Salary Outliers**
   - Value: Count where `SalaryOutlier = TRUE`
   - Display: 1 outlier (Paula Martinez: $150K)
   - Size: 4×1

#### Page 3: Data Quality Report
**Layout**: Single column

1. **Title**: "HR Data Quality Dashboard"

2. **Gauge - Data Completeness Score**
   - Measure: `COUNT(NOT NULL Salary) / COUNT(*) * 100`
   - Target: 95%

3. **Table - Data Issues**
   - Issues found:
     - 3 exact duplicates removed
     - 2 missing salary values (imputed)
     - 5 formatting inconsistencies (corrected)

4. **Text Box - Quality Summary**
   - Missing critical fields: 0
   - Inconsistent formatting: Fixed
   - Data quality: 95%

5. **Bar Chart - Issues by Type**
   - Categories: Duplicates, Missing Data, Format Issues
   - Values: Count

---

## Report 3: IoT Monitoring Dashboard

### Purpose
Real-time sensor monitoring, anomaly detection, and equipment health status.

### Pages

#### Page 1: Real-time Sensor Status
**Layout**: 3 columns × 2 rows

1. **Map Visual - Sensor Locations**
   - Latitude/Longitude from Location mapping
   - Color: Status (Online/Offline)
   - Tooltip: Latest readings
   - Size: 6×3

2. **Clustered Bar - Current Temperature by Location**
   - X: Location
   - Y: Temperature (latest)
   - Color: Anomaly flag (red if outlier)
   - Size: 3×2

3. **Clustered Bar - Humidity by Location**
   - X: Location
   - Y: Humidity (latest)
   - Size: 3×2

4. **Gauge - Average Facility Temperature**
   - Value: AVG(Temperature) across all sensors
   - Target: 22°C ± 5°C
   - Size: 2×2

5. **Gauge - System Health**
   - Value: `COUNT(Online) / COUNT(*) * 100`
   - Target: 100% uptime
   - Size: 2×2

6. **Table - Sensor Status Summary**
   - Columns: SensorID, Location, Status, LastReading, TimeUpdated
   - Size: Full width

#### Page 2: Anomaly Analysis
**Layout**: 2 columns × 2 rows

1. **Line Chart - Temperature Trend**
   - X-Axis: Timestamp
   - Y-Axis: Temperature (all sensors)
   - Highlight: Readings > 60°C (red band)
   - Size: 4×2

2. **Line Chart - Humidity Trend**
   - X-Axis: Timestamp
   - Y-Axis: Humidity
   - Highlight: > 100% or < 0% (anomaly band)
   - Size: 4×2

3. **Table - Anomaly Events**
   - Columns: SensorID, Timestamp, Temperature, Humidity, Pressure, AnomalyFlag
   - Filter: AnomalyDetected = TRUE
   - Sort: Most recent first
   - Size: Full width

4. **KPI - Active Anomalies**
   - Value: 2 anomalies detected
   - Detail: Warehouse_F (temp), Warehouse_I (humidity+pressure)

5. **Slicer - Location Filter**
   - Field: Location
   - Position: Top

---

## Report 4: Financial Summary Dashboard

### Purpose
Track spending patterns, budget analysis, and transaction categorization with data quality insights.

### Pages

#### Page 1: Spending Overview
**Layout**: 3 columns × 2 rows

1. **Card - Total Spending**
   - Field: `SUM(Amount)`
   - Format: Currency ($)
   - Value: $54,769.54 (or similar)

2. **Card - Transaction Count**
   - Field: `COUNT(TransactionID)`
   - Value: 17 (post-deduplication)

3. **Card - Avg Transaction**
   - Measure: `SUM(Amount) / COUNT(*)`
   - Format: Currency

4. **Pie Chart - Spending by Category**
   - Values: `SUM(Amount)`
   - Legend: `Category`
   - Size: 2×2
   - Insight: Budget allocation

5. **Column Chart - Monthly Spending**
   - X-Axis: `MONTH(Date)`
   - Y-Axis: `SUM(Amount)`
   - Size: 2×2

6. **Table - Top Spending Categories**
   - Columns: Category, Count, Total Amount, Avg Amount
   - Sort: Total descending
   - Size: 2×2

7. **Slicer - Date Range**
   - Field: `Date`
   - Type: Between
   - Default: Last 90 days

8. **Slicer - Category Filter**
   - Field: `Category`

#### Page 2: Transaction Analysis
**Layout**: 2 columns × 2 rows

1. **Clustered Bar - Spending by Payment Method**
   - X: `PaymentMethod`
   - Y: `COUNT(*)`
   - Color: By category
   - Size: 3×2

2. **Scatter - Amount vs Frequency**
   - X: `COUNT(*) by Category`
   - Y: `AVG(Amount) by Category`
   - Size: Category bubble
   - Size: 3×2

3. **Line Chart - Spending Trend**
   - X: `Date` (by week)
   - Y: `SUM(Amount)`
   - Color: `TransactionType`
   - Size: 4×2

4. **Stacked Column - Amount by Account & Category**
   - X: `Account`
   - Y: `SUM(Amount)`
   - Stack: `Category`
   - Size: 4×2

#### Page 3: Data Quality Report
**Layout**: Single column

1. **Title**: "Financial Data Quality Dashboard"

2. **Gauge - Overall Data Quality**
   - Measure: % valid transactions
   - Target: 95%

3. **KPI - Duplicate Transactions Removed**
   - Value: 3 duplicates detected & removed
   - Detail: Exact duplicates from original 20 records

4. **KPI - Uncategorized Transactions**
   - Value: 2 transactions auto-categorized
   - Detail: Now properly categorized

5. **KPI - High-Value Outliers**
   - Value: 1 outlier ($125,000 server purchase)
   - Flagged for review

6. **Table - Data Quality Issues**
   - Issue Type, Count, Resolution
   - Examples:
     - Missing category: 2 (auto-categorized)
     - Missing amount: 1 (flagged)
     - Missing status: 1 (marked unknown)

7. **Text Box - Summary**
   - Data completeness: 96%
   - Duplicates handled: Yes
   - Quality score: 93%

---

## Common Dashboard Elements

### Slicers (All Reports)
- Date range selector
- Category/Department/Location filter
- Status filter
- Optional: Manual search

### Page Navigation
- Breadcrumb or tabs showing current page
- "Next Page" / "Previous Page" buttons (optional)

### Formatting Standards
- Color scheme: Blue (positive), Orange (warning), Red (critical)
- Font: Segoe UI, Size 11 for data, 16+ for titles
- Borders: Subtle gray
- Cell formatting: Thousands separator, 2 decimal places for currency

### Interactivity
- **Click-through**: Clicking pie slices filters related charts
- **Drill-down**: Double-click to see detail
- **Hover tooltips**: Show detailed information
- **Cross-filtering**: All visuals respond to slicer selections

---

## Calculated Measures

Create these in Power BI data model:

```DAX
// Sales Dashboard
Total Sales = SUM(Sales[Amount])
Total Orders = DISTINCTCOUNT(Sales[OrderID])
Avg Order Value = [Total Sales] / [Total Orders]
Valid Email % = CALCULATE(COUNTIF(Sales[IsValidEmail], TRUE)) / COUNTROWS(Sales)

// HR Dashboard
Headcount = DISTINCTCOUNT(HR[EmployeeID])
Avg Salary = AVERAGE(HR[Salary])
Salary Outliers = CALCULATE(COUNTIF(HR[SalaryOutlier], TRUE))
Years Service = DATEDIFF(HR[HireDate], TODAY(), YEAR)

// IoT Dashboard
Avg Temperature = AVERAGE(IoT[Temperature])
System Uptime % = CALCULATE(COUNTIF(IoT[Status], "Online")) / COUNTROWS(IoT)
Anomaly Count = CALCULATE(COUNTIF(IoT[AnomalyDetected], TRUE))

// Financial Dashboard
Total Spending = SUM(Financial[Amount])
Transaction Count = DISTINCTCOUNT(Financial[TransactionID])
High Value % = CALCULATE(COUNTIF(Financial[TransactionType], "High Value")) / COUNTROWS(Financial)
Uncategorized % = CALCULATE(COUNTIF(Financial[DataQuality], "Uncategorized")) / COUNTROWS(Financial)
```

---

## Export & Distribution

### Export Options
- **PDF**: File → Export as PDF (maintain formatting)
- **PowerPoint**: File → Export to PowerPoint (create slides)
- **Excel**: Export visual data (via context menu)
- **Image**: Screenshot individual charts

### Sharing
1. Publish to Power BI Service
2. Share dashboard with stakeholders
3. Set up automatic refresh (daily recommended)
4. Enable subscriptions for email delivery

### Refresh Schedule
- **Sales**: Daily at 6 AM
- **HR**: Weekly (Monday morning)
- **IoT**: Real-time (or every 15 minutes)
- **Financial**: Daily at 9 AM

---

**Version**: 1.0  
**Last Updated**: June 2026

