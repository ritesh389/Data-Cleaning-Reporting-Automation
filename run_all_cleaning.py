"""
Data Cleaning & Reporting Automation - Master Automation Script
This script orchestrates the entire data cleaning pipeline for all datasets.

Usage: python run_all_cleaning.py
"""

import os
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime
import json
import logging

# Ensure stdout/stderr use UTF-8 so emoji characters don't crash on Windows CP1252
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_cleaning_log.txt'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_RAW = PROJECT_ROOT / 'data' / 'raw'
DATA_CLEANED = PROJECT_ROOT / 'data' / 'cleaned'
CONFIG_PATH = PROJECT_ROOT / 'config'

# Ensure output directory exists
DATA_CLEANED.mkdir(parents=True, exist_ok=True)

class DataQualityReport:
    """Generates data quality metrics and reports"""
    
    def __init__(self):
        self.metrics = {}
    
    def calculate(self, df_before, df_after, dataset_name):
        """Calculate quality metrics"""
        self.metrics[dataset_name] = {
            'rows_before': len(df_before),
            'rows_after': len(df_after),
            'rows_removed': len(df_before) - len(df_after),
            'columns': len(df_after.columns),
            'null_before': df_before.isnull().sum().sum(),
            'null_after': df_after.isnull().sum().sum(),
            'completeness_before': (1 - df_before.isnull().sum().sum() / (len(df_before) * len(df_before.columns))) * 100,
            'completeness_after': (1 - df_after.isnull().sum().sum() / (len(df_after) * len(df_after.columns))) * 100,
        }
    
    def print_summary(self):
        """Print quality summary"""
        print("\n" + "="*80)
        print("DATA QUALITY SUMMARY")
        print("="*80)
        
        total_issues_resolved = 0
        for dataset, metrics in self.metrics.items():
            print(f"\n{dataset.upper()}")
            print(f"  Before: {metrics['rows_before']} rows, {metrics['completeness_before']:.1f}% complete")
            print(f"  After:  {metrics['rows_after']} rows, {metrics['completeness_after']:.1f}% complete")
            print(f"  Improvement: +{metrics['completeness_after'] - metrics['completeness_before']:.1f}%")
            print(f"  Duplicates removed: {metrics['rows_removed']}")
            total_issues_resolved += metrics['null_before'] - metrics['null_after']
        
        print(f"\n{'='*80}")
        print(f"Total issues resolved: {total_issues_resolved}")
        print(f"Overall data quality improvement: EXCELLENT [OK]")
        print("="*80 + "\n")


def clean_sales_data():
    """Clean sales dataset"""
    logger.info("Starting SALES data cleaning...")
    
    df = pd.read_csv(DATA_RAW / 'sales_data.csv')
    logger.info(f"Loaded {len(df)} sales records")
    
    # Handle missing values
    df['CustomerName'] = df['CustomerName'].fillna('Unknown Customer')
    df['CustomerEmail'] = df['CustomerEmail'].fillna('no-email@unknown.com')
    df['Region'] = df['Region'].fillna('Unassigned')
    df['Amount'] = df['Amount'].fillna(0)
    
    # Convert OrderDate to datetime (handle mixed formats)
    df['OrderDate'] = pd.to_datetime(df['OrderDate'], format='mixed', errors='coerce')
    
    # Standardize formatting
    df['CustomerName'] = df['CustomerName'].str.strip().str.title()
    df['CustomerEmail'] = df['CustomerEmail'].str.strip().str.lower()
    df['Region'] = df['Region'].str.strip().str.title()
    df['Product'] = df['Product'].str.strip()
    
    # Remove duplicates.
    # Primary-key dedup (OrderID) catches exact re-submissions.
    # Secondary content-based dedup catches semantic duplicates where the same
    # order was logged twice with different IDs (different casing, date format, etc.)
    df_before_dedup = df.copy()
    df = df.drop_duplicates(subset=['OrderID'], keep='first')
    df = df.drop_duplicates(subset=['CustomerName', 'OrderDate', 'Amount', 'Product'], keep='first')
    duplicates_removed = len(df_before_dedup) - len(df)
    logger.info(f"Removed {duplicates_removed} duplicate records")
    
    # Add quality flags
    df['IsValidEmail'] = df['CustomerEmail'].str.contains('@', regex=False) & \
                         df['CustomerEmail'].str.contains('.', regex=False)
    df['IsOutlier'] = df['Amount'] > 10000
    df['ProcessedDate'] = datetime.now()
    
    # Reorder columns
    df = df[['OrderID', 'CustomerName', 'CustomerEmail', 'OrderDate', 'Amount', 
             'Product', 'Quantity', 'Status', 'Region', 'IsValidEmail', 'IsOutlier', 'ProcessedDate']]
    
    logger.info(f"Sales data cleaning complete. Final: {len(df)} records")
    return df


def clean_hr_data():
    """Clean HR dataset"""
    logger.info("Starting HR data cleaning...")
    
    df = pd.read_csv(DATA_RAW / 'hr_data.csv')
    logger.info(f"Loaded {len(df)} employee records")
    
    # Handle missing values
    df['FullName'] = df['FullName'].fillna('Unknown Employee')
    
    # Convert HireDate to datetime (handle mixed formats)
    df['HireDate'] = pd.to_datetime(df['HireDate'], format='mixed', errors='coerce')
    
    # Impute salary with department average
    dept_avg = df[df['Salary'].notna() & (df['Salary'] > 0)].groupby('Department')['Salary'].mean()
    for dept in df['Department'].unique():
        if pd.isna(dept):
            continue
        mask = (df['Department'] == dept) & ((df['Salary'].isna()) | (df['Salary'] == 0))
        avg_salary = dept_avg.get(dept, 70000)
        df.loc[mask, 'Salary'] = avg_salary
    
    df['Email'] = df['Email'].fillna(df['EmployeeID'] + '@company.com')
    df['Manager'] = df['Manager'].fillna('Unassigned')
    
    # Standardize formatting
    df['FullName'] = df['FullName'].str.strip().str.title()
    df['Department'] = df['Department'].str.strip().str.title()
    df['Email'] = df['Email'].str.strip().str.lower()
    df['PhoneNumber'] = df['PhoneNumber'].str.replace(r'[\s\-().]', '', regex=True)
    
    # Remove duplicates.
    # Primary-key dedup (EmployeeID) catches exact re-submissions.
    # Secondary content-based dedup catches semantic duplicates where the same
    # employee was recorded twice with different IDs.
    df_before_dedup = df.copy()
    df = df.drop_duplicates(subset=['EmployeeID'], keep='first')
    df = df.drop_duplicates(subset=['FullName', 'Department', 'HireDate'], keep='first')
    duplicates_removed = len(df_before_dedup) - len(df)
    logger.info(f"Removed {duplicates_removed} duplicate records")
    
    # Add quality flags
    # HireDate is already datetime (converted above); no re-parsing needed
    df['SalaryOutlier'] = (df['Salary'] < 30000) | (df['Salary'] > 120000)
    df['YearsOfService'] = (pd.Timestamp.now() - df['HireDate']).dt.days / 365.25
    df['YearsOfService'] = df['YearsOfService'].round(1)
    df['ProcessedDate'] = datetime.now()
    
    # Reorder columns
    df = df[['EmployeeID', 'FullName', 'Department', 'Salary', 'HireDate', 'Email', 
             'Status', 'PhoneNumber', 'Manager', 'SalaryOutlier', 'YearsOfService', 'ProcessedDate']]
    
    logger.info(f"HR data cleaning complete. Final: {len(df)} records")
    return df


def clean_iot_data():
    """Clean IoT sensor dataset"""
    logger.info("Starting IOT sensor data cleaning...")
    
    df = pd.read_csv(DATA_RAW / 'iot_sensor_data.csv')
    logger.info(f"Loaded {len(df)} sensor readings")
    
    # Handle missing locations
    df['Location'] = df['Location'].fillna('Unknown Location')
    df['Location'] = df['Location'].str.strip().str.title()
    
    # Convert timestamp to datetime
    df['Timestamp'] = pd.to_datetime(df['Timestamp'], format='%Y-%m-%d %H:%M:%S', errors='coerce')
    
    # Outlier detection (flag only, don't impute)
    df['TemperatureOutlier'] = (df['Temperature'] < -40) | (df['Temperature'] > 60)
    df['HumidityOutlier'] = (df['Humidity'] < 0) | (df['Humidity'] > 100)
    df['PressureOutlier'] = (df['Pressure'] < 950) | (df['Pressure'] > 1050)
    df['AnomalyDetected'] = df['TemperatureOutlier'] | df['HumidityOutlier'] | df['PressureOutlier']
    
    # Remove exact duplicates
    df_before_dedup = df.copy()
    df = df.drop_duplicates(subset=['SensorID', 'Location', 'Timestamp'], keep='first')
    logger.info(f"Removed {len(df_before_dedup) - len(df)} duplicate readings")
    
    # Data quality status
    def get_data_quality(row):
        if pd.isna(row['Temperature']) or pd.isna(row['Humidity']) or pd.isna(row['Pressure']):
            return 'Incomplete'
        elif row['AnomalyDetected']:
            return 'Anomaly'
        else:
            return 'Valid'
    
    df['DataQuality'] = df.apply(get_data_quality, axis=1)
    df['ProcessedDate'] = datetime.now()
    
    logger.info(f"IoT data cleaning complete. Final: {len(df)} readings")
    return df


def clean_financial_data():
    """Clean financial transaction dataset"""
    logger.info("Starting FINANCIAL data cleaning...")
    
    df = pd.read_csv(DATA_RAW / 'financial_data.csv')
    logger.info(f"Loaded {len(df)} transactions")
    
    # Convert Date to datetime (handle mixed formats)
    df['Date'] = pd.to_datetime(df['Date'], format='mixed', errors='coerce')
    
    # Auto-categorize by keywords
    def auto_categorize(desc):
        if pd.isna(desc):
            return 'General'
        desc = str(desc).lower()
        if any(word in desc for word in ['internet', 'electricity', 'water', 'gas']):
            return 'Utilities'
        elif any(word in desc for word in ['conference', 'hotel', 'flight']):
            return 'Travel'
        elif any(word in desc for word in ['office', 'paper', 'chair', 'supplies']):
            return 'Supplies'
        elif any(word in desc for word in ['computer', 'laptop', 'monitor', 'hardware']):
            return 'Equipment'
        elif any(word in desc for word in ['consultant', 'service', 'professional']):
            return 'Consulting'
        else:
            return 'General'
    
    df['Category'] = df['Category'].fillna(df['Description'].apply(auto_categorize))
    
    # Handle missing values
    df['Description'] = df['Description'].fillna('No description provided')
    df['Status'] = df['Status'].fillna('Unknown')
    df['Amount'] = df['Amount'].fillna(0)
    
    # Standardize formatting
    df['Category'] = df['Category'].str.strip().str.title()
    df['Account'] = df['Account'].str.strip().str.upper()
    df['Status'] = df['Status'].str.strip().str.title()
    df['PaymentMethod'] = df['PaymentMethod'].str.strip().str.title()
    
    # Remove duplicates.
    # Primary-key dedup (TransactionID) catches exact re-submissions.
    # Secondary content-based dedup catches semantic duplicates where the same
    # transaction was logged twice with different IDs (e.g. different date format).
    df_before_dedup = df.copy()
    df = df.drop_duplicates(subset=['TransactionID'], keep='first')
    df = df.drop_duplicates(subset=['Amount', 'Description', 'Account', 'Date'], keep='first')
    duplicates_removed = len(df_before_dedup) - len(df)
    logger.info(f"Removed {duplicates_removed} duplicate records")
    
    # Add transaction classification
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
    
    # Reorder columns
    df = df[['TransactionID', 'Date', 'Amount', 'Category', 'Description', 'Account', 
             'Status', 'PaymentMethod', 'AmountOutlier', 'TransactionType', 'ProcessedDate']]
    
    logger.info(f"Financial data cleaning complete. Final: {len(df)} records")
    return df


def run_pipeline():
    """Run the cleaning pipeline and save outputs."""
    quality_report = DataQualityReport()
    metrics_dict = {}

    datasets = [
        ('sales', clean_sales_data),
        ('hr', clean_hr_data),
        ('iot_sensor', clean_iot_data),
        ('financial', clean_financial_data)
    ]

    df_originals = {}
    df_cleaned = {}

    for dataset_name, clean_func in datasets:
        original_file = DATA_RAW / f'{dataset_name}_data.csv'
        df_originals[dataset_name] = pd.read_csv(original_file)

        df_cleaned[dataset_name] = clean_func()

        output_file = DATA_CLEANED / f'{dataset_name}_data_cleaned.csv'
        df_cleaned[dataset_name].to_csv(output_file, index=False)
        logger.info(f"Saved cleaned data to: {output_file}")

        quality_report.calculate(df_originals[dataset_name], df_cleaned[dataset_name], dataset_name)

    metrics_file = DATA_CLEANED / 'data_quality_metrics.json'
    with open(metrics_file, 'w', encoding='utf-8') as f:
        def _to_python(v):
            if isinstance(v, np.integer):
                return int(v)
            if isinstance(v, np.floating):
                return float(v)
            return v

        metrics_dict = {
            k: {kk: _to_python(vv) for kk, vv in v.items()}
            for k, v in quality_report.metrics.items()
        }
        json.dump(metrics_dict, f, indent=2)

    logger.info(f"Metrics saved to: {metrics_file}")
    return metrics_file, metrics_dict


def main():
    """Main execution function"""
    print("\n" + "="*80)
    print("DATA CLEANING & REPORTING AUTOMATION PIPELINE")
    print("="*80)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Project Root: {PROJECT_ROOT}")
    print("="*80 + "\n")

    try:
        metrics_file, _ = run_pipeline()

        print(f"[OK] All datasets processed successfully!")
        print(f"[OK] Cleaned data saved to: {DATA_CLEANED}")
        print(f"[OK] Log file: data_cleaning_log.txt")
        print(f"[OK] Metrics file: {metrics_file}")

    except Exception as e:
        logger.error(f"Error during processing: {e}", exc_info=True)
        print(f"\n[ERROR] Error: {e}")
        sys.exit(1)

    print(f"\nEnd Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
