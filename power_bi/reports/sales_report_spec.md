# Sales Dashboard — Power BI Report Specification

## Source Table
`data/cleaned/sales_data_cleaned.csv`

## Pages

---

### Page 1: Sales Overview

**Purpose**: High-level KPIs and regional/customer distribution at a glance.

#### Visuals

| # | Visual Type | Title | Fields | Notes |
|---|------------|-------|--------|-------|
| 1 | Card | Total Sales | `SUM(Amount)` | Format: `$#,##0.00` |
| 2 | Card | Total Orders | `DISTINCTCOUNT(OrderID)` | Format: integer |
| 3 | Card | Avg Order Value | `[Total Sales] / [Total Orders]` | Format: `$#,##0.00` |
| 4 | Pie Chart | Sales by Region | Values: `SUM(Amount)`, Legend: `Region` | Excludes "Unassigned" in filter |
| 5 | Bar Chart | Top 10 Customers | X: `CustomerName`, Y: `SUM(Amount)`, Top N filter: 10 | Sort descending |
| 6 | Matrix | Orders by Status | Rows: `Status`, Values: `COUNT(OrderID)`, `SUM(Amount)` | — |
| 7 | Gauge | Data Completeness | Value: `[Valid Email %]`, Target: 95%, Max: 100% | — |
| 8 | Slicer | Date Range | `OrderDate` (Between type) | Default: All |

#### DAX Measures (create in model)
```dax
Total Sales = SUM(Sales[Amount])
Total Orders = DISTINCTCOUNT(Sales[OrderID])
Avg Order Value = DIVIDE([Total Sales], [Total Orders])
Valid Email % = DIVIDE(COUNTROWS(FILTER(Sales, Sales[IsValidEmail] = TRUE())), COUNTROWS(Sales))
```

---

### Page 2: Sales Trends

**Purpose**: Time-series analysis and product performance.

#### Visuals

| # | Visual Type | Title | Fields | Notes |
|---|------------|-------|--------|-------|
| 1 | Line Chart | Monthly Sales Trend | X: `OrderDate` (Month), Y: `SUM(Amount)`, Legend: `Status` | Enable drill-down to day |
| 2 | Clustered Column | Revenue by Product | X: `Product`, Y: `SUM(Amount)` | Sort descending |
| 3 | Combo Chart | Orders & Revenue by Region | Column: `COUNT(OrderID)`, Line: `SUM(Amount)`, X: `Region` | Dual Y-axis |
| 4 | Scatter Chart | Quantity vs Amount | X: `Quantity`, Y: `Amount`, Color: `Status` | Show outlier annotation |

---

### Page 3: Data Quality Report

**Purpose**: Transparency into data issues found and resolved.

#### Visuals

| # | Visual Type | Title | Fields / Content | Notes |
|---|------------|-------|--------|-------|
| 1 | Gauge | Email Validity Rate | Value: `[Valid Email %]`, Target: 95% | — |
| 2 | Card | Duplicate Orders Removed | Static: `5` | From OrderID-based dedup |
| 3 | Card | High-Value Outliers | `COUNTROWS(FILTER(Sales, Sales[IsOutlier] = TRUE()))` | Amount > $10,000 |
| 4 | Card | Missing Values Resolved | Static: `5` (email, region, amount) | — |
| 5 | Table | Outlier Orders | Columns: `OrderID`, `CustomerName`, `Amount`, `IsOutlier` | Filter: `IsOutlier = TRUE` |
| 6 | Table | Invalid Email Records | Columns: `OrderID`, `CustomerName`, `CustomerEmail`, `IsValidEmail` | Filter: `IsValidEmail = FALSE` |

---

## Formatting Standards

- **Theme**: Professional (blue primary, white background)
- **Font**: Segoe UI, 11pt data / 18pt titles
- **Currency**: `$#,##0.00`
- **Dates**: `MMM YYYY` for charts, `YYYY-MM-DD` for tables
- **Colors**:
  - Valid / On Track: `#0078D4` (blue)
  - Warning: `#F7A128` (amber)
  - Outlier / Critical: `#D13438` (red)

## Slicers (All Pages)
- `OrderDate` — Date range
- `Region` — Multi-select dropdown
- `Status` — Multi-select checkbox
- `Product` — Single-select dropdown

## Refresh Schedule
Daily at **06:00 AM** (via Power BI Service scheduled refresh)
