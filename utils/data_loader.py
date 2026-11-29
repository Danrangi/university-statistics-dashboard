# utils/data_loader.py
import os
import pandas as pd
import streamlit as st
from utils.data_validator import validate_departmental_dataframe, validate_master_dataframe
from utils.data_cleaner import clean_departmental_data
from utils.data_processor import process_university_and_departmental_data

# Define paths to your two Excel files inside sample_data/
SAMPLE_DIR = "sample_data"
DEPT_FILE_PATH = os.path.join(SAMPLE_DIR, "Programme Data.xlsx")
MASTER_FILE_PATH = os.path.join(SAMPLE_DIR, "Universities.xlsx")


def find_file(base_name):
    """Helper to find the file even if the extension is .xlsx, .xls, or .csv"""
    for ext in [".xlsx", ".xls", ".csv", ""]:
        candidate = os.path.join(SAMPLE_DIR, base_name + ext)
        if os.path.exists(candidate):
            return candidate
    return os.path.join(SAMPLE_DIR, base_name + ".xlsx")


@st.cache_data(show_spinner="Loading and processing university datasets...")
def load_initial_datasets():
    """
    Reads the initial Excel files from sample_data/, cleans them,
    and returns the processed dataframes.
    """
    dept_path = find_file("Programme Data")
    master_path = find_file("Universities")

    if not os.path.exists(dept_path):
        raise FileNotFoundError(f"Could not find '{dept_path}'. Please check the filename in sample_data/.")
    if not os.path.exists(master_path):
        raise FileNotFoundError(f"Could not find '{master_path}'. Please check the filename in sample_data/.")

    # Read files
    raw_dept_df = pd.read_excel(dept_path) if not dept_path.endswith('.csv') else pd.read_csv(dept_path)
    raw_master_df = pd.read_excel(master_path) if not master_path.endswith('.csv') else pd.read_csv(master_path)

    # Validate
    is_valid_dept, msg_dept, stat_cols = validate_departmental_dataframe(raw_dept_df)
    if not is_valid_dept:
        raise ValueError(f"Programme Data Validation Error: {msg_dept}")

    is_valid_master, msg_master = validate_master_dataframe(raw_master_df)
    if not is_valid_master:
        raise ValueError(f"Universities Master List Validation Error: {msg_master}")

    # Clean Departmental Data
    cleaned_dept_df, cleaning_summary = clean_departmental_data(raw_dept_df)

    # Process & Merge with Master List
    dept_df, uni_df, master_df = process_university_and_departmental_data(
        cleaned_dept_df, raw_master_df, stat_cols
    )

    return dept_df, uni_df, master_df, cleaning_summary


def init_session_state():
    """
    Ensures data is loaded into st.session_state so that all pages share the same
    cleaned dataset, and any new uploads on Page 5 immediately update the dashboard.
    """
    if "data_initialized" not in st.session_state:
        dept_df, uni_df, master_df, cleaning_summary = load_initial_datasets()
        st.session_state["dept_df"] = dept_df
        st.session_state["uni_df"] = uni_df
        st.session_state["master_df"] = master_df
        st.session_state["cleaning_summary"] = cleaning_summary
        st.session_state["stat_cols"] = cleaning_summary["stat_cols"]
        st.session_state["data_initialized"] = True