# Power Query Implementation Guide

## Overview
This guide explains how to implement and customize the Power Query transformations in Power BI.

---

## What is Power Query?

Power Query is ETL (Extract, Transform, Load) functionality in Power BI that:
- **Extracts** data from various sources (CSV, Excel, SQL, APIs)
- **Transforms** data through cleaning and standardization operations
- **Loads** cleaned data into Power BI data model

**Language**: M (also called Power Query Formula Language)

---

## File Structure

### Power Query M Files Location
```
power_bi/queries/
├── sales_transformations.m
├── hr_transformations.m
├── iot_transformations.m
└── financial_transformations.m
```

---

## How to Use Power Query Scripts in Power BI

### Method 1: Direct Copy-Paste (Recommended)

1. **Open Power BI Desktop**
2. **Home** → **Get Data** → **Text/CSV**
3. Select your CSV file (e.g., `data/raw/sales_data.csv`)
4. Click **Transform Data** (opens Power Query Editor)
5. In Power Query Editor window:
   - **Home** → **Advanced Editor**
   - Select all existing code (Ctrl+A)
   - Delete it
   - Paste content from `power_bi/queries/sales_transformations.m`
   - Click **Done**
6. Review the preview pane
7. Click **Close & Load** to import

### Method 2: Manual Import
If copy-paste doesn't work (path issues):
1. Keep default query structure
2. Manually recreate each transformation step
3. Use Advanced Editor to verify M syntax

---

## Power Query M Language Basics

### 1. Variable Declaration & Piping
```m
let
    // Declare variables using 'let...in'
    variable_name = expression,
    next_step = Table.FunctionName(variable_name, parameters)
in
    final_output  // What gets returned
```

**Example**:
```m
let
    Source = Csv.Document(...),
    Headers = Table.PromoteHeaders(Source),
    Typed = Table.TransformColumnTypes(Headers, {...})
in
    Typed
```

### 2. Common Functions Used

#### Data Loading
```m
Csv.Document(File.Contents("path/file.csv"), [Delimiter=","])
```
Loads CSV with specified delimiter

#### Header Management
```m
Table.PromoteHeaders(table, [PromoteAllScalars=true])
```
Converts first row to column headers

#### Type Conversion
```m
Table.TransformColumnTypes(table, {
    {"ColumnName", Int64.Type},
    {"DateColumn", type date},
    {"AmountColumn", type number}
})
```
Ensures correct data types

#### Text Manipulation
```m
Text.Trim(text)              // Remove leading/trailing spaces
Text.Lower(text)             // Convert to lowercase
Text.Upper(text)             // Convert to uppercase
Text.Proper(text)            // Proper case (Title Case)
Text.Contains(text, "word")  // Check if contains substring
Text.Remove(text, chars)     // Remove specific characters
```

#### Value Replacement
```m
Table.ReplaceValue(table, 
    oldValue,           // What to find
    newValue,           // What to replace with
    Replacer.ReplaceValue,
    {"ColumnName"})    // Which columns
```

#### Duplicate Removal
```m
Table.Distinct(table, 
    {"Column1", "Column2"})  // Columns defining uniqueness
```

#### Column Operations
```m
Table.AddColumn(table, "NewColumn", each EXPRESSION, type text)
Table.RemoveColumns(table, {"Col1", "Col2"})
Table.RenameColumns(table, {{"OldName", "NewName"}})
Table.SelectColumns(table, {"Col1", "Col2"})
```

#### Conditional Logic
```m
each if [ColumnName] = null then "replacement" else [ColumnName]
```

---

## Step-by-Step Example: Sales Data Transformation

### Step 1: Load CSV
```m
Source = Csv.Document(File.Contents("data/raw/sales_data.csv"), 
    [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None])
```
- **Delimiter**: Column separator (comma)
- **Columns**: Number of expected columns
- **Encoding**: UTF-8 (65001)

### Step 2: Promote Headers
```m
PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
```
Converts row 1 to column names

### Step 3: Set Data Types
```m
ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
    {"OrderID", Int64.Type},
    {"CustomerName", Text.Type},
    {"OrderDate", type date},
    {"Amount", type number}
})
```

### Step 4: Clean Missing Names
```m
FillMissingNames = Table.ReplaceValue(ChangedTypes, 
    each [CustomerName], 
    each if [CustomerName] = null then "Unknown Customer" else [CustomerName], 
    Replacer.ReplaceValue)
```

### Step 5: Standardize Formatting
```m
StandardizedNames = Table.TransformColumns(FillMissingNames, 
    {{"CustomerName", each Text.Trim(Text.Proper(_))}})
```

### Step 6: Remove Duplicates
```m
RemovedDuplicates = Table.Distinct(StandardizedNames, 
    {"OrderID", "CustomerName", "OrderDate", "Amount"})
```

### Step 7: Add Quality Flags
```m
AddQualityFlags = Table.AddColumn(RemovedDuplicates, 
    "IsValidEmail", 
    each Text.Contains([CustomerEmail], "@") and Text.Contains([CustomerEmail], "."), 
    type logical)
```

### Step 8: Select Final Columns
```m
FinalTable = Table.SelectColumns(AddQualityFlags, 
    {"OrderID", "CustomerName", "CustomerEmail", "OrderDate", "Amount", ...})
```

---

## Customizing the Transformations

### Change File Path
```m
// Original
Source = Csv.Document(File.Contents("data/raw/sales_data.csv"), ...)

// Modified
Source = Csv.Document(File.Contents("C:/your/new/path/sales_data.csv"), ...)
```

### Adjust Outlier Thresholds
```m
// Original - Flag sales > $10,000
AddOutlierFlag = Table.AddColumn(..., each [Amount] > 10000, ...)

// Modified - Flag sales > $5,000
AddOutlierFlag = Table.AddColumn(..., each [Amount] > 5000, ...)
```

### Add New Validation Column
```m
// Insert after other columns
AddNewValidation = Table.AddColumn(PreviousStep, 
    "CustomValidation", 
    each if [SomeColumn] = "value" then "Valid" else "Invalid", 
    type text)
```

### Change Imputation Value
```m
// Original - use "Unknown Customer"
FillMissingNames = Table.ReplaceValue(..., ..., 
    each if [CustomerName] = null then "Unknown Customer" else [CustomerName], ...)

// Modified - use Employee ID
FillMissingNames = Table.ReplaceValue(..., ..., 
    each if [CustomerName] = null then [EmployeeID] else [CustomerName], ...)
```

---

## Debugging Power Query

### Common Errors

#### Error: "File not found"
**Cause**: Incorrect file path  
**Solution**: 
- Use absolute paths: `"C:/Users/Name/Documents/data.csv"`
- Verify file exists at specified location
- Check for typos in filename

#### Error: "Type conversion failed"
**Cause**: Data doesn't match expected type  
**Solution**:
- Check source data for non-numeric characters in numeric fields
- Adjust type or add conditional logic
- Use `try-catch` pattern: `try EXPRESSION otherwise null`

#### Error: "Expression.Error: The column 'ColumnName' was not found"
**Cause**: Column name mismatch  
**Solution**:
- Verify column name in CSV matches M code
- Use correct case (case-sensitive in some contexts)
- Check if column was renamed in previous step

#### Missing Values After Transformation
**Cause**: Null values not handled  
**Solution**:
- Add explicit null checks: `if [Column] = null then "value" else [Column]`
- Use `Table.ReplaceValue()` for bulk operations

### Testing
1. **Check Preview Pane**: Review data before loading
2. **Verify Row Count**: Ensure duplicates were actually removed
3. **Sample Values**: Click on cells to inspect transformed data
4. **Applied Steps**: Click each step to see intermediate results

---

## Performance Optimization

### Best Practices

#### 1. Remove Unused Columns Early
```m
// Good - removes immediately after load
FinalTable = Table.SelectColumns(Source, {"Col1", "Col2", "Col3"})

// Less efficient - carries unneeded columns through entire pipeline
```

#### 2. Filter Data Before Expensive Operations
```m
// Good - filter first
Filtered = Table.SelectRows(Source, each [Status] = "Active"),
Distinct = Table.Distinct(Filtered, ...)

// Less efficient - remove duplicates from full dataset
```

#### 3. Use Vectorized Operations Over Loops
```m
// Good - vectorized
Table.TransformColumns(table, {{"Column", each Text.Lower(_)}})

// Less efficient - would need to use row-by-row loops (if possible)
```

#### 4. Combine Transformations
```m
// Good - combine multiple operations
StandardizedNames = Table.TransformColumns(Source, {
    {"Name", each Text.Trim(Text.Proper(_))},
    {"Email", each Text.Lower(_)}
})

// Less efficient - separate steps for each column
```

---

## Advanced Techniques

### Conditional Column Creation
```m
Table.AddColumn(source, "NewCol",
    each
        if [Column1] = "Value1" then "Result1"
        else if [Column1] = "Value2" then "Result2"
        else "Other",
    type text)
```

### Multi-column Grouping
```m
Table.Group(source, {"Column1", "Column2"}, 
    {{"Count", each Table.RowCount(_), type integer}})
```

### Date Arithmetic
```m
Table.AddColumn(source, "DaysOld",
    each Number.RoundDown(Duration.Days(DateTime.Now() - [DateColumn]) / 365.25, 1),
    type number)
```

### Fuzzy Matching for Duplicates
```m
Table.Group(source, {"Approx_Name"}, 
    {{"All", each _, type table}})
// Then identify near-duplicates for manual review
```

---

## Comparing the Four Transformations

| Aspect | Sales | HR | IoT | Financial |
|--------|-------|----|----|-----------|
| **Outlier Method** | Static threshold | Range check | Physical limits | Extreme value |
| **Imputation** | Default values | Statistical | Flagged only | Auto-categorize |
| **Duplicate Key** | OrderID+Date+Amount | EmployeeID | SensorID+Timestamp | TransactionID |
| **Quality Focus** | Email validation | Salary analysis | Anomaly detection | Categorization |

---

## References

- [Official M Language Reference](https://docs.microsoft.com/en-us/powerquery-m/)
- [Power BI Community Forum](https://community.powerbi.com/)
- [Advanced Power Query Examples](https://www.ednatech.com/power-query-tutorial/)

---

**Version**: 1.0  
**Last Updated**: June 2026

