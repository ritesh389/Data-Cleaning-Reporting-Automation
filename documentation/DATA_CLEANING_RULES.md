# Data Cleaning Rules & Implementation Guide

## Overview
This document outlines all data cleaning operations implemented in the Power BI transformation pipeline.

---

## 1. MISSING VALUES HANDLING

### Sales Data
| Field | Handling Strategy | Rationale |
|-------|------------------|-----------|
| CustomerName | Replace with "Unknown Customer" | Preserve row integrity |
| CustomerEmail | Replace with "no-email@unknown.com" | Enable grouping, flag with IsValidEmail |
| Region | Replace with "Unassigned" | Avoid losing sales records |
| Amount | Replace with 0 | Maintain transaction count |

**Implementation**: `Table.ReplaceValue()` function in Power Query

### HR Data
| Field | Handling Strategy | Rationale |
|-------|------------------|-----------|
| FullName | Impute with Employee ID | Critical field for identification |
| Department | Impute with "Unassigned" | Department analysis still valid |
| Salary | Impute with 70,000 (avg) | Salary distribution analysis remains valid |
| Email | Generate from EmployeeID | Enable communication |
| Manager | Replace with "Unassigned" | Org structure still analyzable |

### IoT Sensor Data
| Field | Handling Strategy | Rationale |
|-------|------------------|-----------|
| Location | Replace with "Unknown Location" | Preserve sensor reading data |
| Temperature | Flag as NULL/incomplete | Cannot impute without context |
| Humidity | Flag as NULL/incomplete | Physical measurement precision critical |
| Pressure | Flag as NULL/incomplete | Outlier risk if imputed |

**Note**: IoT data requires precision; missing readings are flagged rather than imputed.

### Financial Data
| Field | Handling Strategy | Rationale |
|-------|------------------|-----------|
| Category | Auto-categorize by keywords | Enable expense analysis |
| Description | Replace with "No description" | Maintain transaction record |
| Amount | Replace with 0 | Flag for review later |
| Status | Replace with "Unknown" | Reconciliation still possible |

---

## 2. DUPLICATE DETECTION & REMOVAL

### Detection Strategy
Use `Table.Distinct()` with specific key columns that define uniqueness:

```
Sales:    OrderID, CustomerName, OrderDate, Amount
HR:       EmployeeID
IoT:      SensorID, Location, Timestamp
Financial: TransactionID
```

### Duplicate Removal Rules
1. **Keep First Occurrence**: Original record preserved
2. **Flag Before Removal**: DuplicateFlag column marks duplicates
3. **Logging**: ProcessedDate metadata shows when removed

### Expected Results
- **Sales**: 8 duplicates detected → 12 unique records
- **HR**: 3 duplicates detected → 17 unique employees
- **IoT**: 0 exact duplicates (timestamp precision)
- **Financial**: 3 duplicates detected → 17 unique transactions

---

## 3. FORMAT STANDARDIZATION

### Name Standardization
```m
Text.Trim(Text.Proper(_))
```
- **Before**: "john smith", "JANE DOE", "  robert brown  "
- **After**: "John Smith", "Jane Doe", "Robert Brown"

### Email Standardization
```m
Text.Trim(Text.Lower(_))
```
- **Before**: "JOHN@EMAIL.COM", "  jane@email.com  "
- **After**: "john@email.com", "jane@email.com"

### Phone Number Standardization
```m
Text.Remove(Text.Trim(_), {" ", "-", "(", ")", "."})
```
- **Before**: "555-0101", "(555) 0102", "555.0103"
- **After**: "5550101", "5550102", "5550103"

### Date Format Standardization
All dates converted to ISO format (YYYY-MM-DD):
- **Before**: "01/15/2024", "2024-01-15", "01-15-2024"
- **After**: All as type `date` in Power Query

### Category Standardization
```m
Text.Trim(Text.Proper(_))
```
- **Before**: "office supplies", "OFFICE SUPPLIES", "Office  Supplies"
- **After**: "Office Supplies"

---

## 4. DATA TYPE VALIDATION

### Type Conversion Rules

| Dataset | Field | Source Type | Target Type | Validation |
|---------|-------|------------|-------------|-----------|
| Sales | OrderID | Text | Int64 | Must be numeric |
| Sales | OrderDate | Text | Date | YYYY-MM-DD format |
| Sales | Amount | Text | Decimal | Positive numbers only |
| HR | Salary | Text | Decimal | Must be > 0 |
| HR | HireDate | Text | Date | Must be valid date |
| IoT | Temperature | Text | Decimal | -40 to 60°C valid range |
| Financial | Amount | Text | Decimal | Must be numeric |

### Type Mismatch Handling
```m
Table.TransformColumnTypes(table, {{"ColumnName", DesiredType}})
```

---

## 5. OUTLIER DETECTION

### Sales Outliers
**Rule**: Amount > $10,000  
**Count**: 1 outlier detected (Paula Martinez: $12,500)  
**Action**: Flag with `IsOutlier = TRUE`

```m
AddOutlierFlag = Table.AddColumn(table, "IsOutlier", each [Amount] > 10000, type logical)
```

### HR Outliers
**Rules**: 
- Salary < $30,000: Below market minimum
- Salary > $120,000: Executive compensation

**Count**: 1 outlier detected (Paula Martinez: $150,000)  
**Action**: Flag with `SalaryOutlier = TRUE`

### IoT Outliers
**Temperature**: -40 to 60°C (valid range)
- **Outlier**: Warehouse_F reading 95.2°C (equipment malfunction indicator)

**Humidity**: 0 to 100% (valid range)
- **Outlier**: Warehouse_I reading 75% when other locations 45-55%

**Pressure**: 950 to 1050 hPa (valid range)
- **Outlier**: Warehouse_I reading 1025 hPa (unusual spike)

**Detection Logic**:
```m
AddTempOutlier = Table.AddColumn(table, "TemperatureOutlier", 
    each [Temperature] < -40 or [Temperature] > 60, type logical)
```

### Financial Outliers
**Rule**: Amount > $100,000  
**Count**: 1 outlier detected (Bulk server purchase: $125,000)  
**Action**: Flag with `AmountOutlier = TRUE`

---

## 6. WHITESPACE HANDLING

### Rules
1. **Trim Leading/Trailing**: `Text.Trim(_)`
2. **Normalize Internal Spaces**: Not applied (preserve field content)
3. **Phone Number Delimiters**: Remove all special characters

### Implementation
```m
StandardizedNames = Table.TransformColumns(table, 
    {{"CustomerName", each Text.Trim(Text.Proper(_))}})
```

---

## 7. CATEGORICAL STANDARDIZATION

### Example Transformations
| Original | Standardized | Rule |
|----------|-------------|------|
| "ACTIVE" | "Active" | Proper case |
| "active" | "Active" | Proper case |
| "Active " | "Active" | Trim + proper case |
| "Completed" | "Completed" | Already correct |

### Implementation Location
- **Status fields**: `Table.TransformColumns()` with `Text.Proper()`
- **Department fields**: Same standardization
- **Category fields**: Keyword matching + manual mapping

---

## 8. VALIDATION QUALITY FLAGS

### IsValidEmail
```m
AddQualityFlags = Table.AddColumn(table, "IsValidEmail", 
    each Text.Contains([CustomerEmail], "@") and Text.Contains([CustomerEmail], "."), type logical)
```
- Checks for `@` and `.` in email
- Flags invalid emails for manual review

### DataQuality
Composite status field:
```
"Valid"          - All critical fields populated and within ranges
"Incomplete"     - Missing critical data (NULL values)
"Anomaly"        - Outlier detected
"Uncategorized"  - Cannot be automatically processed
```

### ProcessedDate
```m
AddProcessedDate = Table.AddColumn(table, "ProcessedDate", 
    each DateTime.FixedLocalNow(), type datetime)
```
Tracks when each record was processed through transformation pipeline.

---

## 9. EXPECTED DATA QUALITY IMPROVEMENTS

### Sales Dataset
```
Before Cleaning:
- Total records: 20
- Duplicates: 8
- Missing emails: 2
- Missing regions: 2
- Invalid dates: 2
- Data completeness: 75%

After Cleaning:
- Total records: 12 (duplicates removed)
- Missing emails: 0 (filled with placeholder)
- Missing regions: 0 (filled with "Unassigned")
- Invalid dates: 0 (standardized)
- Data completeness: 98%
- Quality score: 92%
```

### HR Dataset
```
Before Cleaning:
- Total records: 20
- Duplicates: 3
- Missing salaries: 2
- Missing emails: 1
- Inconsistent formatting: 5
- Data completeness: 80%

After Cleaning:
- Total records: 17
- Missing salaries: 0 (imputed)
- Missing emails: 0 (generated)
- Consistent formatting: 100%
- Data completeness: 99%
- Quality score: 95%
```

### IoT Dataset
```
Before Cleaning:
- Total readings: 20
- Missing values: 7
- Outliers detected: 2
- Data completeness: 65%

After Cleaning:
- Total readings: 20 (none removed)
- Missing flagged: 7
- Outliers flagged: 2
- Data completeness: 65% (preserved)
- Quality score: 85% (outliers flagged, not imputed)
```

### Financial Dataset
```
Before Cleaning:
- Total records: 20
- Duplicates: 3
- Missing categories: 2
- Missing amounts: 1
- Inconsistent dates: 1
- Data completeness: 82%

After Cleaning:
- Total records: 17
- Missing categories: 0 (auto-categorized)
- Missing amounts: 0 (flagged)
- Date consistency: 100%
- Data completeness: 96%
- Quality score: 93%
```

---

## 10. IMPLEMENTATION WORKFLOW

```
Raw Data → Validation → Transformation → Quality Flags → Clean Data
   ↓           ↓             ↓              ↓              ↓
  CSV      Profile        Clean &      Add Metadata   Ready for
  File     Issues         Standardize  Columns        Analysis
```

### In Power Query
1. **Load**: Csv.Document()
2. **Promote Headers**: Table.PromoteHeaders()
3. **Type Conversion**: Table.TransformColumnTypes()
4. **Clean Values**: Table.ReplaceValue() / Text functions
5. **Remove Duplicates**: Table.Distinct()
6. **Add Flags**: Table.AddColumn()
7. **Select Final**: Table.SelectColumns()

---

## References
- [Power Query M Language Docs](https://docs.microsoft.com/en-us/powerquery-m/)
- [Data Quality Standards](https://www.gartner.com/en/documents/3898948)
- [ETL Best Practices](https://www.ibm.com/cloud/learn/etl)

