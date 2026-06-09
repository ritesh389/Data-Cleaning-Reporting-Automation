# HR Dashboard — Power BI Report Specification

## Source Table
`data/cleaned/hr_data_cleaned.csv`

## Pages

---

### Page 1: Headcount & Organization

**Purpose**: Overview of workforce size, structure, and department distribution.

#### Visuals

| # | Visual Type | Title | Fields | Notes |
|---|------------|-------|--------|-------|
| 1 | Card | Total Employees | `DISTINCTCOUNT(EmployeeID)` | Post-dedup count |
| 2 | Card | Active Employees | `CALCULATE(DISTINCTCOUNT(HR[EmployeeID]), HR[Status] = "Active")` | — |
| 3 | Card | Number of Departments | `DISTINCTCOUNT(Department)` | — |
| 4 | Treemap | Headcount by Department | Size: `COUNT(EmployeeID)`, Color: `AVG(Salary)`, Legend: `Department` | Hover shows avg salary |
| 5 | Matrix | Department Summary | Rows: `Department`, Values: `COUNT(EmployeeID)`, `AVG(Salary)`, `MAX(Manager)` | — |
| 6 | Slicer | Department Filter | `Department` — Dropdown | — |
| 7 | Slicer | Status Filter | `Status` — Checkbox | — |

#### DAX Measures
```dax
Headcount = DISTINCTCOUNT(HR[EmployeeID])
Active Headcount = CALCULATE([Headcount], HR[Status] = "Active")
Avg Salary = AVERAGE(HR[Salary])
Salary Outlier Count = COUNTROWS(FILTER(HR, HR[SalaryOutlier] = TRUE()))
```

---

### Page 2: Compensation Analysis

**Purpose**: Salary distribution, outlier identification, and tenure correlation.

#### Visuals

| # | Visual Type | Title | Fields | Notes |
|---|------------|-------|--------|-------|
| 1 | Clustered Column | Salary Distribution | X: Salary bands ($10K bins), Y: `COUNT(EmployeeID)` | Manually binned with DAX |
| 2 | Clustered Bar | Avg Salary by Department | X: `Department`, Y: `AVG(Salary)` | Sort descending |
| 3 | Scatter Chart | Salary vs Years of Service | X: `YearsOfService`, Y: `Salary`, Color: `Department` | Shows experience premium |
| 4 | Card | Salary Outliers | `[Salary Outlier Count]` | Threshold: <$30K or >$120K |
| 5 | Table | Outlier Employees | Columns: `EmployeeID`, `FullName`, `Department`, `Salary`, `SalaryOutlier` | Filter: `SalaryOutlier = TRUE` |

#### DAX — Salary Banding
```dax
Salary Band =
SWITCH(
    TRUE(),
    HR[Salary] < 40000, "Under $40K",
    HR[Salary] < 60000, "$40K–$60K",
    HR[Salary] < 80000, "$60K–$80K",
    HR[Salary] < 100000, "$80K–$100K",
    HR[Salary] < 120000, "$100K–$120K",
    "Over $120K (Outlier)"
)
```

---

### Page 3: Data Quality Report

**Purpose**: Audit trail of data issues found and corrected in the HR dataset.

#### Visuals

| # | Visual Type | Title | Fields / Content | Notes |
|---|------------|-------|--------|-------|
| 1 | Gauge | Data Completeness | `% of non-null fields`, Target: 95% | — |
| 2 | Card | Duplicates Removed | Static: `3` (E003, E006, E011 etc.) | EmployeeID-based dedup |
| 3 | Card | Salaries Imputed | Static: `2` (dept average imputation) | E005, E015 |
| 4 | Card | Format Issues Fixed | Static: `8` (casing, phone, email) | — |
| 5 | Clustered Bar | Issues by Type | X: Issue Category, Y: Count | Manual data table |
| 6 | Table | Data Issues Log | Columns: `EmployeeID`, `FullName`, `Issue Type`, `Resolution` | Static reference table |

#### Reference Table for Issues Log
| EmployeeID | FullName | Issue Type | Resolution |
|---|---|---|---|
| E003 | John Smith (dup) | Duplicate record | Removed (kept E001) |
| E006 | Sarah Williams (dup) | Duplicate + casing | Removed (kept E005) |
| E011 | David Wilson (dup) | Duplicate + date format | Removed (kept E010) |
| E014 | James Taylor (dup) | Duplicate + casing | Removed (kept E013) |
| E005 | Sarah Williams | Missing salary | Imputed from Sales dept avg |
| E015 | Rachel Green | Missing salary | Imputed from Operations dept avg |
| E004 | Mike Johnson | Missing email | Generated: E004@company.com |
| E007 | Robert Brown | Missing phone | Left blank (no available data) |
| E018 | Paula Martinez | Salary outlier | Flagged (SalaryOutlier = TRUE) |

---

## Formatting Standards

- **Theme**: Corporate (dark navy header, white cards)
- **Font**: Segoe UI, 11pt data / 18pt titles
- **Currency**: `$#,##0`
- **Colors**:
  - Active: `#107C10` (green)
  - Inactive / On Leave: `#F7A128` (amber)
  - Outlier: `#D13438` (red)

## Slicers (All Pages)
- `Department` — Dropdown
- `Status` — Checkbox (Active / Inactive / OnLeave)
- `HireDate` — Date range (for tenure filtering)

## Refresh Schedule
Weekly on **Monday at 07:00 AM**
