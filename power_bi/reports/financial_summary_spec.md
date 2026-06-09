# Financial Summary Dashboard — Power BI Report Specification

## Source Table
`data/cleaned/financial_data_cleaned.csv`

## Pages

---

### Page 1: Spending Overview

**Purpose**: Top-level budget view — total spend, category breakdown, and trends.

#### Visuals

| # | Visual Type | Title | Fields | Notes |
|---|------------|-------|--------|-------|
| 1 | Card | Total Spending | `SUM(Amount)` | Format: `$#,##0.00` |
| 2 | Card | Transaction Count | `DISTINCTCOUNT(TransactionID)` | Post-dedup count |
| 3 | Card | Avg Transaction Value | `DIVIDE([Total Spending], [Transaction Count])` | Format: `$#,##0.00` |
| 4 | Pie Chart | Spending by Category | Values: `SUM(Amount)`, Legend: `Category` | — |
| 5 | Clustered Column | Spending by Month | X: `MONTH(Date)`, Y: `SUM(Amount)` | Group by month name |
| 6 | Matrix | Category Summary | Rows: `Category`, Values: `COUNT(TransactionID)`, `SUM(Amount)`, `AVG(Amount)` | Sort by total desc |
| 7 | Slicer | Date Range | `Date` — Between, default last 90 days | — |
| 8 | Slicer | Category Filter | `Category` — Checkbox | — |
| 9 | Slicer | Account Filter | `Account` — Dropdown | — |

#### DAX Measures
```dax
Total Spending = SUM(Financial[Amount])
Transaction Count = DISTINCTCOUNT(Financial[TransactionID])
Avg Transaction = DIVIDE([Total Spending], [Transaction Count])
High Value % = DIVIDE(
    COUNTROWS(FILTER(Financial, Financial[TransactionType] = "High Value")),
    COUNTROWS(Financial)
)
Outlier Count = COUNTROWS(FILTER(Financial, Financial[AmountOutlier] = TRUE()))
Uncategorized Count = COUNTROWS(FILTER(Financial, Financial[Category] = "General"))
```

---

### Page 2: Transaction Analysis

**Purpose**: Payment method patterns, account allocation, and value tier distribution.

#### Visuals

| # | Visual Type | Title | Fields | Notes |
|---|------------|-------|--------|-------|
| 1 | Clustered Bar | Transactions by Payment Method | X: `PaymentMethod`, Y: `COUNT(TransactionID)`, Color: `Category` | — |
| 2 | Donut Chart | Transaction Value Tiers | Values: `COUNT(TransactionID)`, Legend: `TransactionType` | Low / Medium / High Value |
| 3 | Line Chart | Spending Trend (Weekly) | X: `Date` (by week), Y: `SUM(Amount)`, Color: `TransactionType` | — |
| 4 | Stacked Column | Spending by Account & Category | X: `Account`, Y: `SUM(Amount)`, Stack: `Category` | — |
| 5 | Table | All Transactions | `TransactionID`, `Date`, `Amount`, `Category`, `Description`, `Status`, `TransactionType` | Sortable, with conditional formatting |
| 6 | Slicer | Payment Method | `PaymentMethod` — Checkbox | — |
| 7 | Slicer | Transaction Type | `TransactionType` — Checkbox | — |

#### Conditional Formatting — Amount Column
| Rule | Color |
|------|-------|
| Amount > $100,000 | `#D13438` (red — outlier) |
| Amount > $5,000 | `#F7A128` (amber — high value) |
| Amount <= $5,000 | `#107C10` (green — normal) |

---

### Page 3: Data Quality Report

**Purpose**: Full audit of data issues detected and resolved during cleaning.

#### Visuals

| # | Visual Type | Title | Fields / Content | Notes |
|---|------------|-------|--------|-------|
| 1 | Gauge | Overall Data Quality | `% complete fields`, Target: 95% | — |
| 2 | Card | Duplicate Transactions Removed | Static: `3` | TransactionID-based dedup |
| 3 | Card | Auto-Categorized Transactions | `[Uncategorized Count]` | Category = "General" after auto-cat |
| 4 | Card | High-Value Outliers | `[Outlier Count]` | Amount > $100,000 |
| 5 | Card | Missing Amounts | Static: `2` | TXN009, TXN015 (filled with 0) |
| 6 | Clustered Bar | Issues by Type | X: Issue type, Y: Count | Manual data table |
| 7 | Table | Outlier Transactions | `TransactionID`, `Date`, `Amount`, `Category`, `Description` | Filter: `AmountOutlier = TRUE` |
| 8 | Table | Data Quality Issues Log | `TransactionID`, `Issue Type`, `Resolution` | See below |

#### Reference Table for Issues Log
| TransactionID | Issue Type | Resolution |
|---|---|---|
| TXN003 | Duplicate of TXN001 | Removed |
| TXN006 | Duplicate of TXN005 (diff date fmt) | Removed |
| TXN011 | Duplicate of TXN010 | Removed |
| TXN014 | Duplicate of TXN013 (diff date fmt) | Removed |
| TXN017 | Duplicate of TXN016 | Removed |
| TXN004 | Missing Category | Auto-categorized → Utilities |
| TXN009 | Missing Amount | Filled with 0, flagged |
| TXN015 | Missing Amount | Filled with 0, flagged |
| TXN007 | Missing Status | Filled → "Unknown" |
| TXN020 | Missing Description | Filled → "No description provided" |
| TXN018 | Amount outlier ($125,000) | Flagged (AmountOutlier = TRUE) |

---

## Formatting Standards

- **Theme**: Financial (crisp white, dark accent)
- **Font**: Segoe UI, 11pt data / 18pt titles
- **Currency**: `$#,##0.00`
- **Dates**: `DD MMM YYYY`
- **Colors**:
  - Completed: `#107C10` (green)
  - Pending: `#F7A128` (amber)
  - Unknown: `#767676` (gray)
  - Outlier: `#D13438` (red)

## Slicers (All Pages)
- `Date` — Date range
- `Category` — Multi-select dropdown
- `Account` — Dropdown
- `Status` — Checkbox (Completed / Pending / Unknown)
- `PaymentMethod` — Checkbox

## Refresh Schedule
Daily at **09:00 AM**
