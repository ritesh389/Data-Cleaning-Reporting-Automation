"""
Individual dataset cleaning functions - can be run separately for testing

Usage:
    from clean_sales import clean_sales_data
    df = clean_sales_data()
"""

import sys
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

DATA_RAW = Path(__file__).parent / 'data' / 'raw'
DATA_CLEANED = Path(__file__).parent / 'data' / 'cleaned'


def clean_sales_data():
    """Clean and standardize sales data"""
    print("Cleaning SALES data...")
    
    df = pd.read_csv(DATA_RAW / 'sales_data.csv')
    original_count = len(df)
    
    # Step 1: Handle missing values
    df['CustomerName'] = df['CustomerName'].fillna('Unknown Customer')
    df['CustomerEmail'] = df['CustomerEmail'].fillna('no-email@unknown.com')
    df['Region'] = df['Region'].fillna('Unassigned')
    df['Amount'] = df['Amount'].fillna(0)
    
    # Convert OrderDate to datetime (handle mixed formats)
    df['OrderDate'] = pd.to_datetime(df['OrderDate'], format='mixed', errors='coerce')
    
    # Step 2: Standardize text fields
    df['CustomerName'] = df['CustomerName'].str.strip().str.title()
    df['CustomerEmail'] = df['CustomerEmail'].str.strip().str.lower()
    df['Region'] = df['Region'].str.strip().str.title()
    df['Product'] = df['Product'].str.strip()
    df['Status'] = df['Status'].str.strip().str.title()
    
    # Step 3: Remove duplicates.
    # Primary-key dedup (OrderID) catches exact re-submissions.
    # Secondary content-based dedup catches semantic duplicates where the same
    # order was logged twice with different IDs.
    df = df.drop_duplicates(subset=['OrderID'], keep='first')
    df = df.drop_duplicates(subset=['CustomerName', 'OrderDate', 'Amount', 'Product'], keep='first')
    duplicates = original_count - len(df)
    
    # Step 4: Add quality flags
    df['IsValidEmail'] = df['CustomerEmail'].str.contains('@', regex=False) & \
                         df['CustomerEmail'].str.contains('.', regex=False)
    df['IsOutlier'] = df['Amount'] > 10000
    df['ProcessedDate'] = datetime.now()
    
    # Step 5: Reorder columns
    df = df[['OrderID', 'CustomerName', 'CustomerEmail', 'OrderDate', 'Amount', 
             'Product', 'Quantity', 'Status', 'Region', 'IsValidEmail', 'IsOutlier', 'ProcessedDate']]
    
    print(f"  ✅ Removed {duplicates} duplicates: {original_count} → {len(df)} records")
    print(f"  ✅ Standardized all text fields")
    print(f"  ✅ Added quality validation flags")
    
    return df


def clean_hr_data():
    """Clean and standardize HR data"""
    print("Cleaning HR data...")
    
    df = pd.read_csv(DATA_RAW / 'hr_data.csv')
    original_count = len(df)
    
    # Step 1: Handle missing names
    df['FullName'] = df['FullName'].fillna('Unknown Employee')
    
    # Step 2: Impute missing salaries with department average
    dept_salaries = df[df['Salary'].notna() & (df['Salary'] > 0)].groupby('Department')['Salary'].mean()
    for dept in df['Department'].unique():
        if df.loc[df['Department'] == dept, 'Salary'].isna().any():
            avg_salary = dept_salaries.get(dept, 70000)
            df.loc[(df['Department'] == dept) & (df['Salary'].isna()), 'Salary'] = avg_salary
    
    df['Email'] = df['Email'].fillna(df['EmployeeID'] + '@company.com')
    df['Manager'] = df['Manager'].fillna('Unassigned')
    
    # Step 3: Convert HireDate
    df['HireDate'] = pd.to_datetime(df['HireDate'], format='mixed', errors='coerce')
    
    # Step 4: Standardize text fields
    df['FullName'] = df['FullName'].str.strip().str.title()
    df['Department'] = df['Department'].str.strip().str.title()
    df['Email'] = df['Email'].str.strip().str.lower()
    df['PhoneNumber'] = df['PhoneNumber'].str.replace(r'[\s\-().]', '', regex=True)
    df['Status'] = df['Status'].str.strip().str.title()
    
    # Step 5: Remove duplicates.
    # Primary-key dedup (EmployeeID) catches exact re-submissions.
    # Secondary content-based dedup catches semantic duplicates where the same
    # employee was recorded twice with different IDs.
    df = df.drop_duplicates(subset=['EmployeeID'], keep='first')
    df = df.drop_duplicates(subset=['FullName', 'Department', 'HireDate'], keep='first')
    duplicates = original_count - len(df)
    
    # Step 6: Add quality flags
    # HireDate is already datetime (converted above); no re-parsing needed
    df['SalaryOutlier'] = (df['Salary'] < 30000) | (df['Salary'] > 120000)
    df['YearsOfService'] = (pd.Timestamp.now() - df['HireDate']).dt.days / 365.25
    df['YearsOfService'] = df['YearsOfService'].round(1)
    df['ProcessedDate'] = datetime.now()
    
    # Step 7: Reorder columns
    df = df[['EmployeeID', 'FullName', 'Department', 'Salary', 'HireDate', 'Email', 
             'Status', 'PhoneNumber', 'Manager', 'SalaryOutlier', 'YearsOfService', 'ProcessedDate']]
    
    print(f"  ✅ Removed {duplicates} duplicates: {original_count} → {len(df)} records")
    print(f"  ✅ Imputed missing salaries with department averages")
    print(f"  ✅ Added salary outlier detection")
    
    return df


def clean_iot_data():
    """Clean and validate IoT sensor data"""
    print("Cleaning IoT sensor data...")
    
    df = pd.read_csv(DATA_RAW / 'iot_sensor_data.csv')
    original_count = len(df)
    
    # Step 1: Handle missing locations
    df['Location'] = df['Location'].fillna('Unknown Location')
    df['Location'] = df['Location'].str.strip().str.title()
    
    # Step 2: Convert timestamp
    df['Timestamp'] = pd.to_datetime(df['Timestamp'], format='%Y-%m-%d %H:%M:%S', errors='coerce')
    
    # Step 3: Detect temperature outliers (valid range: -40 to 60°C)
    df['TemperatureOutlier'] = (df['Temperature'] < -40) | (df['Temperature'] > 60)
    
    # Step 4: Detect humidity outliers (valid range: 0-100%)
    df['HumidityOutlier'] = (df['Humidity'] < 0) | (df['Humidity'] > 100)
    
    # Step 5: Detect pressure outliers (valid range: 950-1050 hPa)
    df['PressureOutlier'] = (df['Pressure'] < 950) | (df['Pressure'] > 1050)
    
    # Step 6: Flag any anomalies
    df['AnomalyDetected'] = df['TemperatureOutlier'] | df['HumidityOutlier'] | df['PressureOutlier']
    
    # Step 7: Remove exact duplicates
    df = df.drop_duplicates(subset=['SensorID', 'Location', 'Timestamp'], keep='first')
    duplicates = original_count - len(df)
    
    # Step 8: Data quality status
    def get_data_quality(row):
        if pd.isna(row['Temperature']) or pd.isna(row['Humidity']) or pd.isna(row['Pressure']):
            return 'Incomplete'
        elif row['AnomalyDetected']:
            return 'Anomaly'
        else:
            return 'Valid'
    
    df['DataQuality'] = df.apply(get_data_quality, axis=1)
    df['ProcessedDate'] = datetime.now()
    df['Status'] = df['Status'].str.strip().str.title()
    
    anomalies = df['AnomalyDetected'].sum()
    
    print(f"  ✅ Removed {duplicates} duplicates: {original_count} → {len(df)} readings")
    print(f"  ✅ Detected {anomalies} sensor anomalies (flagged, not imputed)")
    print(f"  ✅ Validated sensor ranges and physical constraints")
    
    return df


def clean_financial_data():
    """Clean and categorize financial transaction data"""
    print("Cleaning financial data...")
    
    df = pd.read_csv(DATA_RAW / 'financial_data.csv')
    original_count = len(df)
    
    # Step 1: Auto-categorize by keywords in description
    def auto_categorize(desc):
        if pd.isna(desc):
            return 'General'
        desc = str(desc).lower()
        keywords = {
            'Utilities': ['internet', 'electricity', 'water', 'gas'],
            'Travel': ['conference', 'hotel', 'flight', 'airline'],
            'Supplies': ['office', 'paper', 'chair', 'supplies', 'stationary'],
            'Equipment': ['computer', 'laptop', 'monitor', 'hardware', 'server'],
            'Consulting': ['consultant', 'service', 'professional']
        }
        for category, words in keywords.items():
            if any(word in desc for word in words):
                return category
        return 'General'
    
    df['Category'] = df['Category'].fillna(df['Description'].apply(auto_categorize))
    
    # Step 2: Fill missing descriptions and status
    df['Description'] = df['Description'].fillna('No description provided')
    df['Status'] = df['Status'].fillna('Unknown')
    df['Amount'] = df['Amount'].fillna(0)
    
    # Step 3: Convert Date
    df['Date'] = pd.to_datetime(df['Date'], format='mixed', errors='coerce')
    
    # Step 4: Standardize text fields
    df['Category'] = df['Category'].str.strip().str.title()
    df['Account'] = df['Account'].str.strip().str.upper()
    df['Status'] = df['Status'].str.strip().str.title()
    df['PaymentMethod'] = df['PaymentMethod'].str.strip().str.title()
    
    # Step 5: Remove duplicates.
    # Primary-key dedup (TransactionID) catches exact re-submissions.
    # Secondary content-based dedup catches semantic duplicates where the same
    # transaction was logged twice with different IDs.
    df = df.drop_duplicates(subset=['TransactionID'], keep='first')
    df = df.drop_duplicates(subset=['Amount', 'Description', 'Account', 'Date'], keep='first')
    duplicates = original_count - len(df)
    
    # Step 6: Classify transaction size
    def classify_amount(amt):
        if amt > 5000:
            return 'High Value'
        elif amt > 1000:
            return 'Medium Value'
        else:
            return 'Low Value'
    
    df['TransactionType'] = df['Amount'].apply(classify_amount)
    df['AmountOutlier'] = df['Amount'] > 100000
    df['ProcessedDate'] = datetime.now()
    
    # Step 7: Reorder columns
    df = df[['TransactionID', 'Date', 'Amount', 'Category', 'Description', 'Account', 
             'Status', 'PaymentMethod', 'AmountOutlier', 'TransactionType', 'ProcessedDate']]
    
    uncategorized = (df['Category'] == 'General').sum()
    
    print(f"  ✅ Removed {duplicates} duplicates: {original_count} → {len(df)} records")
    print(f"  ✅ Auto-categorized transactions by keywords")
    print(f"  ✅ Transactions needing review: {uncategorized} marked as 'General'")
    
    return df


def main():
    """Run all cleaning functions as a quick validation workflow."""
    print("\n" + "="*60)
    print("DATA CLEANING TEST SUITE")
    print("="*60 + "\n")

    sales = clean_sales_data()
    hr = clean_hr_data()
    iot = clean_iot_data()
    financial = clean_financial_data()

    print("\n" + "="*60)
    print("All cleaning functions executed successfully!")
    print(f"  Sales records: {len(sales)}")
    print(f"  HR records: {len(hr)}")
    print(f"  IoT readings: {len(iot)}")
    print(f"  Financial records: {len(financial)}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
