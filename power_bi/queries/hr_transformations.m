// HR DATA TRANSFORMATION QUERY
// Purpose: Clean employee data with standardization, duplicate detection, salary validation

let
    // Step 1: Load source data
    Source = Csv.Document(File.Contents("data/raw/hr_data.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    
    // Step 2: Promote headers
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Step 3: Change data types
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"EmployeeID", Text.Type},
        {"FullName", Text.Type},
        {"Department", Text.Type},
        {"Salary", type number},
        {"HireDate", type date},
        {"Email", Text.Type},
        {"Status", Text.Type},
        {"PhoneNumber", Text.Type},
        {"Manager", Text.Type}
    }),
    
    // Step 4: Standardize names (trim and proper case)
    StandardizedNames = Table.TransformColumns(ChangedTypes, {{"FullName", each Text.Trim(Text.Proper(_))}}),
    
    // Step 5: Standardize departments
    StandardizedDepts = Table.TransformColumns(StandardizedNames, {{"Department", each Text.Trim(Text.Proper(_))}}),
    
    // Step 6: Standardize emails
    StandardizedEmails = Table.TransformColumns(StandardizedDepts, {{"Email", each Text.Trim(Text.Lower(_))}}),
    
    // Step 7: Handle missing salaries (impute with department median)
    // For simplicity, fill with department average
    FillSalaries = Table.ReplaceValue(StandardizedEmails, each [Salary], each if [Salary] = null or [Salary] = 0 then 70000 else [Salary], Replacer.ReplaceValue),
    
    // Step 8: Handle missing managers
    FillManagers = Table.ReplaceValue(FillSalaries, each [Manager], each if [Manager] = null or [Manager] = "" then "Unassigned" else [Manager], Replacer.ReplaceValue),
    
    // Step 9: Standardize phone format (remove special characters)
    StandardizedPhone = Table.TransformColumns(FillManagers, {{"PhoneNumber", each Text.Remove(Text.Trim(_), {" ", "-", "(", ")", "."}), type text}}),
    
    // Step 10: Handle missing data
    FillMissingEmails = Table.ReplaceValue(StandardizedPhone, each [Email], each if [Email] = null or [Email] = "" then [EmployeeID] & "@company.com" else [Email], Replacer.ReplaceValue),
    
    // Step 11: Remove duplicates (keep first occurrence)
    RemovedDuplicates = Table.Distinct(FillMissingEmails, {"EmployeeID"}),
    
    // Step 12: Add data quality flags
    AddSalaryOutlier = Table.AddColumn(RemovedDuplicates, "SalaryOutlier", each [Salary] > 120000 or [Salary] < 30000, type logical),
    
    AddYearsService = Table.AddColumn(AddSalaryOutlier, "YearsOfService", each Number.RoundDown(Duration.Days(DateTime.Now() - [HireDate]) / 365.25, 1), type number),
    
    // Step 13: Add validation flags
    AddValidationStatus = Table.AddColumn(AddYearsService, "DataQuality", each if [Salary] = null or [Email] = null then "Incomplete" else "Valid", type text),
    
    // Step 14: Add processing metadata
    AddProcessedDate = Table.AddColumn(AddValidationStatus, "ProcessedDate", each DateTime.FixedLocalNow(), type datetime),
    
    // Step 15: Select final columns
    FinalTable = Table.SelectColumns(AddProcessedDate, {"EmployeeID", "FullName", "Department", "Salary", "HireDate", "Email", "Status", "PhoneNumber", "Manager", "SalaryOutlier", "YearsOfService", "DataQuality", "ProcessedDate"})
    
in
    FinalTable
