# IoT Monitoring Dashboard — Power BI Report Specification

## Source Table
`data/cleaned/iot_sensor_data_cleaned.csv`

## Pages

---

### Page 1: Real-Time Sensor Status

**Purpose**: Live overview of all warehouse sensors — readings, status, and health.

#### Visuals

| # | Visual Type | Title | Fields | Notes |
|---|------------|-------|--------|-------|
| 1 | Card | Total Sensors | `DISTINCTCOUNT(SensorID)` | — |
| 2 | Card | Online Sensors | `CALCULATE(DISTINCTCOUNT(IoT[SensorID]), IoT[Status] = "Online")` | Green if 100%, red otherwise |
| 3 | Card | Active Anomalies | `[Anomaly Count]` | Red background if > 0 |
| 4 | Card | Avg Temperature (°C) | `AVERAGE(Temperature)` | Format: `0.0 °C` |
| 5 | Clustered Bar | Temperature by Location | X: `Location`, Y: `AVG(Temperature)` | Color red if `TemperatureOutlier = TRUE` |
| 6 | Clustered Bar | Humidity by Location | X: `Location`, Y: `AVG(Humidity)` | Reference line at 0% and 100% |
| 7 | Gauge | System Uptime | Value: `[System Uptime %]`, Target: 100% | — |
| 8 | Table | Sensor Status Summary | `SensorID`, `Location`, `Status`, `Temperature`, `Humidity`, `Pressure`, `DataQuality` | Conditional formatting on DataQuality |
| 9 | Slicer | Location Filter | `Location` — Multi-select | — |

#### DAX Measures
```dax
Anomaly Count = COUNTROWS(FILTER(IoT, IoT[AnomalyDetected] = TRUE()))
System Uptime % = DIVIDE(
    CALCULATE(COUNTROWS(IoT), IoT[Status] = "Online"),
    COUNTROWS(IoT)
)
Incomplete Readings = COUNTROWS(FILTER(IoT, IoT[DataQuality] = "Incomplete"))
```

#### Conditional Formatting — DataQuality Column
| Value | Background Color |
|-------|-----------------|
| Valid | `#107C10` (green) |
| Anomaly | `#D13438` (red) |
| Incomplete | `#F7A128` (amber) |

---

### Page 2: Anomaly Analysis

**Purpose**: Deep-dive into sensor anomalies, trends, and alert history.

#### Visuals

| # | Visual Type | Title | Fields | Notes |
|---|------------|-------|--------|-------|
| 1 | Line Chart | Temperature Trend | X: `Timestamp`, Y: `Temperature`, Legend: `SensorID` | Add constant reference lines at -40°C and 60°C |
| 2 | Line Chart | Humidity Trend | X: `Timestamp`, Y: `Humidity` | Add reference lines at 0% and 100% |
| 3 | Line Chart | Pressure Trend | X: `Timestamp`, Y: `Pressure` | Add reference lines at 950 and 1050 hPa |
| 4 | Table | Anomaly Events | `SensorID`, `Location`, `Timestamp`, `Temperature`, `Humidity`, `Pressure`, `AnomalyDetected` | Filter: `AnomalyDetected = TRUE`, sort by Timestamp desc |
| 5 | Table | Incomplete Readings | `SensorID`, `Location`, `Timestamp`, `DataQuality` | Filter: `DataQuality = "Incomplete"` |
| 6 | Card | Temperature Outliers | `COUNTROWS(FILTER(IoT, IoT[TemperatureOutlier] = TRUE()))` | — |
| 7 | Card | Humidity Outliers | `COUNTROWS(FILTER(IoT, IoT[HumidityOutlier] = TRUE()))` | — |
| 8 | Card | Pressure Outliers | `COUNTROWS(FILTER(IoT, IoT[PressureOutlier] = TRUE()))` | — |
| 9 | Slicer | Time Range | `Timestamp` — Between | Default: last 24 hours |

#### Known Anomalies (from data)
| SensorID | Location | Issue | Value |
|---|---|---|---|
| S006 | Warehouse_F | Temperature outlier | 95.2°C (limit: 60°C) |
| S010 | Warehouse_I | Temperature outlier | -50.0°C (limit: -40°C) |
| S004 | Warehouse_D | Missing temperature | NULL |
| S007 | Warehouse_G | Missing humidity | NULL |
| S009 | Warehouse_H | Missing pressure | NULL |
| S003 | Warehouse_C | Missing timestamp | NULL (row excluded) |

---

## Formatting Standards

- **Theme**: Dark mode (dark background, neon status indicators)
- **Font**: Segoe UI, 11pt data / 18pt titles
- **Temperature**: `0.0 °C`
- **Humidity**: `0.0%`
- **Pressure**: `0.0 hPa`
- **Colors**:
  - Online / Valid: `#107C10` (green)
  - Offline: `#F7A128` (amber)
  - Anomaly: `#D13438` (red)
  - Incomplete: `#767676` (gray)

## Slicers (All Pages)
- `Location` — Multi-select dropdown
- `Status` — Checkbox (Online / Offline)
- `Timestamp` — Date/time range

## Refresh Schedule
Every **15 minutes** via Power BI Service (DirectQuery or dataset API push)
