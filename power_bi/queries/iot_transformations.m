// IOT SENSOR DATA TRANSFORMATION QUERY
// Purpose: Clean sensor readings with outlier detection, missing value handling, timestamp validation

let
    // Step 1: Load source data
    Source = Csv.Document(File.Contents("data/raw/iot_sensor_data.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    
    // Step 2: Promote headers
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Step 3: Change data types
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"SensorID", Text.Type},
        {"Location", Text.Type},
        {"Timestamp", type datetime},
        {"Temperature", type number},
        {"Humidity", type number},
        {"Pressure", type number},
        {"Status", Text.Type},
        {"AlertFlag", Text.Type}
    }),
    
    // Step 4: Standardize location names
    StandardizedLocations = Table.TransformColumns(ChangedTypes, {{"Location", each Text.Trim(Text.Proper(_))}}),
    
    // Step 5: Handle missing locations
    FillLocations = Table.ReplaceValue(StandardizedLocations, each [Location], each if [Location] = null or [Location] = "" then "Unknown Location" else [Location], Replacer.ReplaceValue),
    
    // Step 6: Handle missing temperature
    FillTemperature = Table.ReplaceValue(FillLocations, each [Temperature], each if [Temperature] = null then Number.From(null) else [Temperature], Replacer.ReplaceValue),
    
    // Step 7: Handle missing humidity
    FillHumidity = Table.ReplaceValue(FillTemperature, each [Humidity], each if [Humidity] = null then Number.From(null) else [Humidity], Replacer.ReplaceValue),
    
    // Step 8: Handle missing pressure
    FillPressure = Table.ReplaceValue(FillHumidity, each [Pressure], each if [Pressure] = null then Number.From(null) else [Pressure], Replacer.ReplaceValue),
    
    // Step 9: Outlier detection - Temperature (valid range: -40 to 60°C)
    AddTempOutlier = Table.AddColumn(FillPressure, "TemperatureOutlier", each [Temperature] < -40 or [Temperature] > 60, type logical),
    
    // Step 10: Outlier detection - Humidity (valid range: 0-100%)
    AddHumidityOutlier = Table.AddColumn(AddTempOutlier, "HumidityOutlier", each [Humidity] < 0 or [Humidity] > 100, type logical),
    
    // Step 11: Outlier detection - Pressure (valid range: 950-1050 hPa)
    AddPressureOutlier = Table.AddColumn(AddHumidityOutlier, "PressureOutlier", each [Pressure] < 950 or [Pressure] > 1050, type logical),
    
    // Step 12: Flag any anomalies
    AddAnomalyFlag = Table.AddColumn(AddPressureOutlier, "AnomalyDetected", each [TemperatureOutlier] = true or [HumidityOutlier] = true or [PressureOutlier] = true, type logical),
    
    // Step 13: Remove exact duplicates
    RemovedDuplicates = Table.Distinct(AddAnomalyFlag, {"SensorID", "Location", "Timestamp"}),
    
    // Step 14: Add data quality status
    AddDataQuality = Table.AddColumn(RemovedDuplicates, "DataQuality", each if [Temperature] = null or [Humidity] = null or [Pressure] = null then "Incomplete" else if [AnomalyDetected] then "Anomaly" else "Valid", type text),
    
    // Step 15: Add processing metadata
    AddProcessedDate = Table.AddColumn(AddDataQuality, "ProcessedDate", each DateTime.FixedLocalNow(), type datetime),
    
    // Step 16: Select final columns
    FinalTable = Table.SelectColumns(AddProcessedDate, {"SensorID", "Location", "Timestamp", "Temperature", "Humidity", "Pressure", "Status", "TemperatureOutlier", "HumidityOutlier", "PressureOutlier", "AnomalyDetected", "DataQuality", "ProcessedDate"})
    
in
    FinalTable
