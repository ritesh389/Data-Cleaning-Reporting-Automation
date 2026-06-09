import json
from pathlib import Path

import streamlit as st

import run_all_cleaning

PROJECT_ROOT = Path(__file__).parent
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_CLEANED = PROJECT_ROOT / "data" / "cleaned"
METRICS_FILE = DATA_CLEANED / "data_quality_metrics.json"

st.set_page_config(page_title="Data Cleaning Dashboard", layout="wide")

st.title("Data Cleaning & Reporting Dashboard")
st.write("Run the cleaning pipeline, inspect output files, and review data quality metrics.")

with st.sidebar:
    st.header("Actions")
    run_button = st.button("Run cleaning pipeline")
    st.write("\n")
    st.markdown("**Output locations**")
    st.write(f"- Raw data: `{DATA_RAW}`")
    st.write(f"- Cleaned data: `{DATA_CLEANED}`")

if run_button:
    with st.spinner("Running the data cleaning pipeline..."):
        try:
            metrics_file, metrics = run_all_cleaning.run_pipeline()
            st.success("Cleaning completed successfully.")
            st.write(f"Metrics saved to: `{metrics_file}`")
        except Exception as error:
            st.error(f"Pipeline failed: {error}")
            st.stop()
else:
    metrics = None

st.subheader("Raw datasets")
if DATA_RAW.exists():
    raw_files = sorted(DATA_RAW.glob("*.csv"))
    if raw_files:
        for path in raw_files:
            st.write(f"- `{path.name}`")
    else:
        st.info("No raw dataset files found.")
else:
    st.error("Raw data folder not found.")

st.subheader("Cleaned output files")
if DATA_CLEANED.exists():
    cleaned_files = sorted(DATA_CLEANED.glob("*.csv"))
    if cleaned_files:
        for path in cleaned_files:
            st.write(f"- `{path.name}`")
            with open(path, "rb") as f:
                st.download_button("Download " + path.name, f.read(), file_name=path.name)
    else:
        st.info("No cleaned output files available yet.")
else:
    st.info("Cleaned data folder not found yet.")

if METRICS_FILE.exists():
    try:
        with open(METRICS_FILE, "r", encoding="utf-8") as f:
            metrics = json.load(f)
    except Exception as error:
        st.error(f"Could not read metrics file: {error}")
        metrics = None

if metrics:
    st.subheader("Data Quality Metrics")
    st.json(metrics)
    for dataset_name, dataset_metrics in metrics.items():
        st.markdown(f"### {dataset_name.title()}")
        metric_table = {
            key: value
            for key, value in dataset_metrics.items()
        }
        st.write(metric_table)
else:
    st.info("Run the pipeline to generate data quality metrics.")
