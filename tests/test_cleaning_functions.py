"""
Unit tests for data_cleaning_functions.py
Run with: python -m pytest tests/ -v
"""

import sys
import os
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from io import StringIO

# Add project root to path so we can import the module
sys.path.insert(0, str(Path(__file__).parent.parent))
from data_cleaning_functions import (
    clean_sales_data,
    clean_hr_data,
    clean_iot_data,
    clean_financial_data,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _write_csv(tmp_path, filename, content):
    """Write a CSV string to tmp_path/data/raw/<filename> and return the path."""
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    p = raw_dir / filename
    p.write_text(content, encoding="utf-8")
    return p


def _patch_paths(monkeypatch, tmp_path):
    """Redirect DATA_RAW / DATA_CLEANED in the module to use tmp_path."""
    import data_cleaning_functions as mod
    monkeypatch.setattr(mod, "DATA_RAW", tmp_path / "data" / "raw")
    cleaned = tmp_path / "data" / "cleaned"
    cleaned.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(mod, "DATA_CLEANED", cleaned)


# ---------------------------------------------------------------------------
# Sales Tests
# ---------------------------------------------------------------------------

SALES_CSV = """OrderID,CustomerName,CustomerEmail,OrderDate,Amount,Product,Quantity,Status,Region,DuplicateFlag
1001,john smith,john.smith@email.com,2024-01-15,1250.50,Laptop,1,Completed,North,
1002,JANE DOE,jane@email.com,2024-01-16,3450.75,Monitor,2,Completed,South,
1001,john smith,john.smith@email.com,2024-01-15,1250.50,Laptop,1,Completed,North,DUPLICATE
1003,,alice@email.com,2024-01-17,1850.00,Keyboard,2,Pending,South,
1004,Mike Johnson,,2024-01-18,12500.00,Monitor,1,Completed,,OUTLIER
"""

class TestCleanSalesData:
    def test_duplicates_removed_by_order_id(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        # OrderID 1001 appears twice; only one should remain
        assert df["OrderID"].duplicated().sum() == 0
        assert len(df) == 4

    def test_missing_name_filled(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        assert "Unknown Customer" in df["CustomerName"].values

    def test_missing_email_filled(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        assert df["CustomerEmail"].isna().sum() == 0
        assert "no-email@unknown.com" in df["CustomerEmail"].values

    def test_missing_region_filled(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        assert "Unassigned" in df["Region"].values

    def test_customer_name_proper_case(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        assert "John Smith" in df["CustomerName"].values
        assert "Jane Doe" in df["CustomerName"].values

    def test_email_lowercased(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        assert all(df["CustomerEmail"] == df["CustomerEmail"].str.lower())

    def test_is_valid_email_flag(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        # all emails containing '@' and '.' should be True
        assert "IsValidEmail" in df.columns
        valid_row = df[df["CustomerEmail"] == "john.smith@email.com"]
        assert valid_row["IsValidEmail"].iloc[0] == True  # noqa: E712

    def test_outlier_flag_high_amount(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        assert "IsOutlier" in df.columns
        # OrderID 1004 has Amount 12500 > 10000
        outlier_row = df[df["OrderID"] == 1004]
        assert outlier_row["IsOutlier"].iloc[0] == True  # noqa: E712

    def test_order_date_parsed(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        assert pd.api.types.is_datetime64_any_dtype(df["OrderDate"])

    def test_processed_date_added(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "sales_data.csv", SALES_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_sales_data()
        assert "ProcessedDate" in df.columns
        assert df["ProcessedDate"].notna().all()


# ---------------------------------------------------------------------------
# HR Tests
# ---------------------------------------------------------------------------

HR_CSV = """EmployeeID,FullName,Department,Salary,HireDate,Email,Status,PhoneNumber,Manager
E001,John Smith,Sales,65000,2020-03-15,john.smith@company.com,Active,555-0101,Sarah Williams
E002,Jane Doe,Engineering,85000,2019-07-22,jane.doe@company.com,Active,555-0102,Mike Johnson
E001,john smith,sales,65000,2020-03-15,john.smith@company.com,Active,555-0101,Sarah Williams
E003,,HR,,2022-01-30,,Active,555-0103,
E004,Paula Martinez,Sales,150000,2010-02-01,paula@company.com,Active,555-0113,Manager
"""

class TestCleanHrData:
    def test_duplicates_removed_by_employee_id(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        assert df["EmployeeID"].duplicated().sum() == 0
        assert len(df) == 4

    def test_missing_name_filled(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        assert "Unknown Employee" in df["FullName"].values

    def test_salary_imputed_from_dept_avg(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        # E003 (HR dept) had no salary — should be imputed with fallback 70000
        e003 = df[df["EmployeeID"] == "E003"]
        assert e003["Salary"].iloc[0] == 70000.0

    def test_missing_manager_filled(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        assert df["Manager"].isna().sum() == 0
        assert "Unassigned" in df["Manager"].values

    def test_department_proper_case(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        assert "Sales" in df["Department"].values
        assert "Engineering" in df["Department"].values

    def test_salary_outlier_flag(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        assert "SalaryOutlier" in df.columns
        outlier_row = df[df["EmployeeID"] == "E004"]
        assert outlier_row["SalaryOutlier"].iloc[0] == True  # noqa: E712

    def test_years_of_service_calculated(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        assert "YearsOfService" in df.columns
        # E001 hired 2020-03-15 — years of service should be positive and < 100
        e001_yos = df[df["EmployeeID"] == "E001"]["YearsOfService"].iloc[0]
        assert 0 < e001_yos < 100

    def test_hire_date_parsed(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        assert pd.api.types.is_datetime64_any_dtype(df["HireDate"])

    def test_phone_special_chars_removed(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "hr_data.csv", HR_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_hr_data()
        # No hyphens, spaces, or parentheses should remain in phone numbers
        phones = df["PhoneNumber"].dropna()
        assert not phones.str.contains(r"[\s\-().]", regex=True).any()


# ---------------------------------------------------------------------------
# IoT Tests
# ---------------------------------------------------------------------------

IOT_CSV = """SensorID,Location,Timestamp,Temperature,Humidity,Pressure,Status,AlertFlag
S001,Warehouse_A,2024-01-15 08:00:00,22.5,45.2,1013.25,Online,
S002,Warehouse_B,2024-01-15 08:00:00,18.9,52.1,1012.80,Online,
S001,Warehouse_A,2024-01-15 08:00:00,22.5,45.2,1013.25,Online,
S003,Warehouse_C,2024-01-15 09:00:00,95.2,15.0,1013.50,Online,OUTLIER
S004,Warehouse_D,2024-01-15 09:00:00,,55.8,1013.00,Online,
S005,,2024-01-15 09:30:00,23.1,46.5,1013.20,Online,
"""

class TestCleanIotData:
    def test_duplicates_removed(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "iot_sensor_data.csv", IOT_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_iot_data()
        # S001 at the same timestamp appears twice
        assert len(df) == 5

    def test_missing_location_filled(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "iot_sensor_data.csv", IOT_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_iot_data()
        assert "Unknown Location" in df["Location"].values

    def test_temperature_outlier_flagged(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "iot_sensor_data.csv", IOT_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_iot_data()
        assert "TemperatureOutlier" in df.columns
        hot = df[df["SensorID"] == "S003"]
        assert hot["TemperatureOutlier"].iloc[0] == True  # noqa: E712

    def test_anomaly_detected_composite(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "iot_sensor_data.csv", IOT_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_iot_data()
        assert "AnomalyDetected" in df.columns
        hot = df[df["SensorID"] == "S003"]
        assert hot["AnomalyDetected"].iloc[0] == True  # noqa: E712

    def test_incomplete_quality_status_for_nulls(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "iot_sensor_data.csv", IOT_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_iot_data()
        # S004 has missing Temperature → DataQuality = Incomplete
        s004 = df[df["SensorID"] == "S004"]
        assert s004["DataQuality"].iloc[0] == "Incomplete"

    def test_valid_quality_status_for_normal(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "iot_sensor_data.csv", IOT_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_iot_data()
        # S002 is normal
        s002 = df[df["SensorID"] == "S002"]
        assert s002["DataQuality"].iloc[0] == "Valid"

    def test_timestamp_parsed(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "iot_sensor_data.csv", IOT_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_iot_data()
        assert pd.api.types.is_datetime64_any_dtype(df["Timestamp"])


# ---------------------------------------------------------------------------
# Financial Tests
# ---------------------------------------------------------------------------

FINANCIAL_CSV = """TransactionID,Date,Amount,Category,Description,Account,Status,PaymentMethod
TXN001,2024-01-15,1250.50,Office Supplies,Printer paper and toner,ACC-001,Completed,Credit Card
TXN002,2024-01-16,3450.75,Software License,Annual SaaS subscription,ACC-002,Completed,Bank Transfer
TXN001,2024-01-15,1250.50,Office Supplies,Printer paper and toner,ACC-001,Completed,Credit Card
TXN003,2024-01-17,2100.00,,Internet service bill,ACC-001,Pending,Auto-Pay
TXN004,2024-01-18,,Supplies,Office chair replacement,ACC-003,Pending,Purchase Order
TXN005,2024-01-19,125000.00,Equipment,Bulk server purchase,ACC-002,Completed,Wire Transfer
"""

class TestCleanFinancialData:
    def test_duplicates_removed_by_transaction_id(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        assert df["TransactionID"].duplicated().sum() == 0
        assert len(df) == 5

    def test_missing_category_auto_categorized(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        # TXN003 description contains 'internet' → should be Utilities
        txn003 = df[df["TransactionID"] == "TXN003"]
        assert txn003["Category"].iloc[0] == "Utilities"

    def test_missing_amount_filled_with_zero(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        assert df["Amount"].isna().sum() == 0

    def test_missing_status_filled(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        assert df["Status"].isna().sum() == 0

    def test_amount_outlier_flagged(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        assert "AmountOutlier" in df.columns
        txn005 = df[df["TransactionID"] == "TXN005"]
        assert txn005["AmountOutlier"].iloc[0] == True  # noqa: E712

    def test_transaction_type_high_value(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        # TXN005 = $125,000 → High Value
        txn005 = df[df["TransactionID"] == "TXN005"]
        assert txn005["TransactionType"].iloc[0] == "High Value"

    def test_transaction_type_medium_value(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        # TXN001 = $1,250 → Medium Value (> $1,000 and <= $5,000)
        txn001 = df[df["TransactionID"] == "TXN001"]
        assert txn001["TransactionType"].iloc[0] == "Medium Value"

    def test_transaction_type_low_value(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        # TXN004 has null Amount → filled to 0 → Low Value (<= $1,000)
        txn004 = df[df["TransactionID"] == "TXN004"]
        assert txn004["TransactionType"].iloc[0] == "Low Value"

    def test_category_proper_case(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        # Categories should be title-cased
        assert all(df["Category"] == df["Category"].str.title())

    def test_date_parsed(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        assert pd.api.types.is_datetime64_any_dtype(df["Date"])

    def test_processed_date_added(self, monkeypatch, tmp_path):
        _write_csv(tmp_path, "financial_data.csv", FINANCIAL_CSV)
        _patch_paths(monkeypatch, tmp_path)
        df = clean_financial_data()
        assert "ProcessedDate" in df.columns
