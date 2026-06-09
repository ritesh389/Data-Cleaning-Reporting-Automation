// FINANCIAL DATA TRANSFORMATION QUERY
// Purpose: Clean transaction data with categorization, duplicate removal, amount validation

let
    // Step 1: Load source data
    Source = Csv.Document(File.Contents("data/raw/financial_data.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    
    // Step 2: Promote headers
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Step 3: Change data types
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"TransactionID", Text.Type},
        {"Date", type date},
        {"Amount", type number},
        {"Category", Text.Type},
        {"Description", Text.Type},
        {"Account", Text.Type},
        {"Status", Text.Type},
        {"PaymentMethod", Text.Type}
    }),
    
    // Step 4: Standardize text fields
    StandardizedCategory = Table.TransformColumns(ChangedTypes, {{"Category", each Text.Trim(Text.Proper(_))}}),
    
    StandardizedDescription = Table.TransformColumns(StandardizedCategory, {{"Description", each Text.Trim(_)}}),
    
    StandardizedAccount = Table.TransformColumns(StandardizedDescription, {{"Account", each Text.Trim(Text.Upper(_))}}),
    
    StandardizedStatus = Table.TransformColumns(StandardizedAccount, {{"Status", each Text.Trim(Text.Proper(_))}}),
    
    StandardizedPayment = Table.TransformColumns(StandardizedStatus, {{"PaymentMethod", each Text.Trim(Text.Proper(_))}}),
    
    // Step 5: Handle missing categories (categorize by description keywords)
    FillCategories = Table.AddColumn(StandardizedPayment, "Category_Filled", each
        if [Category] <> null and [Category] <> "" then [Category]
        else if Text.Contains([Description], "Internet") then "Utilities"
        else if Text.Contains([Description], "Conference") then "Travel"
        else "General", type text),
    
    // Step 6: Handle missing descriptions
    FillDescriptions = Table.ReplaceValue(FillCategories, each [Description], each if [Description] = null or [Description] = "" then "No description provided" else [Description], Replacer.ReplaceValue),
    
    // Step 7: Handle missing amounts
    FillAmounts = Table.ReplaceValue(FillDescriptions, each [Amount], each if [Amount] = null or [Amount] = 0 then 0 else [Amount], Replacer.ReplaceValue),
    
    // Step 8: Handle missing status
    FillStatus = Table.ReplaceValue(FillAmounts, each [Status], each if [Status] = null or [Status] = "" then "Unknown" else [Status], Replacer.ReplaceValue),
    
    // Step 9: Detect outliers (transactions > 100,000)
    AddOutlierFlag = Table.AddColumn(FillStatus, "AmountOutlier", each [Amount] > 100000, type logical),
    
    // Step 10: Remove exact duplicates
    RemovedDuplicates = Table.Distinct(AddOutlierFlag, {"TransactionID"}),
    
    // Step 11: Add transaction type
    AddTransactionType = Table.AddColumn(RemovedDuplicates, "TransactionType", each if [Amount] > 5000 then "High Value" else if [Amount] > 1000 then "Medium Value" else "Low Value", type text),
    
    // Step 12: Add data quality status
    AddDataQuality = Table.AddColumn(AddTransactionType, "DataQuality", each 
        if [Amount] = null or [Amount] = 0 then "Incomplete"
        else if [Category_Filled] = "General" then "Uncategorized"
        else if [Status] = "Unknown" then "Incomplete"
        else "Valid", type text),
    
    // Step 13: Add processing metadata
    AddProcessedDate = Table.AddColumn(AddDataQuality, "ProcessedDate", each DateTime.FixedLocalNow(), type datetime),
    
    // Step 14: Remove old Category column and rename
    RemoveOldCategory = Table.RemoveColumns(AddProcessedDate, {"Category"}),
    
    RenameCategory = Table.RenameColumns(RemoveOldCategory, {{"Category_Filled", "Category"}}),
    
    // Step 15: Select final columns
    FinalTable = Table.SelectColumns(RenameCategory, {"TransactionID", "Date", "Amount", "Category", "Description", "Account", "Status", "PaymentMethod", "AmountOutlier", "TransactionType", "DataQuality", "ProcessedDate"})
    
in
    FinalTable
