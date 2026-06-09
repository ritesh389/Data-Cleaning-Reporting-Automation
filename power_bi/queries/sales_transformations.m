// SALES DATA TRANSFORMATION QUERY
// Purpose: Clean and standardize sales data with duplicate removal, date formatting, email validation

let
    // Step 1: Load source data
    Source = Csv.Document(File.Contents("data/raw/sales_data.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    
    // Step 2: Promote headers
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Step 3: Change data types
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"OrderID", Int64.Type},
        {"CustomerName", Text.Type},
        {"CustomerEmail", Text.Type},
        {"OrderDate", type date},
        {"Amount", type number},
        {"Product", Text.Type},
        {"Quantity", Int64.Type},
        {"Status", Text.Type},
        {"Region", Text.Type},
        {"DuplicateFlag", Text.Type}
    }),
    
    // Step 4: Handle missing values
    FillMissingNames = Table.ReplaceValue(ChangedTypes, each [CustomerName], each if [CustomerName] = null then "Unknown Customer" else [CustomerName], Replacer.ReplaceValue),
    
    FillMissingEmails = Table.ReplaceValue(FillMissingNames, each [CustomerEmail], each if [CustomerEmail] = null then "no-email@unknown.com" else [CustomerEmail], Replacer.ReplaceValue),
    
    FillMissingRegions = Table.ReplaceValue(FillMissingEmails, each [Region], each if [Region] = null or [Region] = "" then "Unassigned" else [Region], Replacer.ReplaceValue),
    
    FillMissingAmounts = Table.ReplaceValue(FillMissingRegions, each [Amount], each if [Amount] = null then 0 else [Amount], Replacer.ReplaceValue),
    
    // Step 5: Standardize customer names (trim and proper case)
    StandardizedNames = Table.TransformColumns(FillMissingAmounts, {{"CustomerName", each Text.Trim(Text.Proper(_))}}),
    
    // Step 6: Standardize emails (trim and lowercase)
    StandardizedEmails = Table.TransformColumns(StandardizedNames, {{"CustomerEmail", each Text.Trim(Text.Lower(_))}}),
    
    // Step 7: Standardize regions (proper case)
    StandardizedRegions = Table.TransformColumns(StandardizedEmails, {{"Region", each Text.Trim(Text.Proper(_))}}),
    
    // Step 8: Remove duplicates (keep first occurrence)
    RemovedDuplicates = Table.Distinct(StandardizedRegions, {"OrderID", "CustomerName", "OrderDate", "Amount"}),
    
    // Step 9: Add data quality flags
    AddQualityFlags = Table.AddColumn(RemovedDuplicates, "IsValidEmail", each Text.Contains([CustomerEmail], "@") and Text.Contains([CustomerEmail], "."), type logical),
    
    AddOutlierFlag = Table.AddColumn(AddQualityFlags, "IsOutlier", each [Amount] > 10000, type logical),
    
    // Step 10: Add processing metadata
    AddProcessedDate = Table.AddColumn(AddOutlierFlag, "ProcessedDate", each DateTime.FixedLocalNow(), type datetime),
    
    // Step 11: Reorder and select final columns
    FinalTable = Table.SelectColumns(AddProcessedDate, {"OrderID", "CustomerName", "CustomerEmail", "OrderDate", "Amount", "Product", "Quantity", "Status", "Region", "IsValidEmail", "IsOutlier", "ProcessedDate"})
    
in
    FinalTable
