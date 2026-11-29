# pages/5_Upload_Data.py
import io
import pandas as pd
import streamlit as st
from utils.data_loader import init_session_state, load_initial_datasets
from utils.data_validator import validate_departmental_dataframe, REQUIRED_ID_COLS
from utils.data_cleaner import clean_departmental_data
from utils.data_processor import process_university_and_departmental_data

st.set_page_config(page_title="Upload Data", page_icon="📤", layout="wide")
init_session_state()

st.title(" Upload & Validate University Departmental Data")
st.markdown(
    """
    Upload a new university departmental Excel (`.xlsx`) or CSV file (Task 7). 
    The system will automatically:
    1. **Validate** that all 84 required headers are present.
    2. **Clean** the data (remove exact duplicates, fill missing numbers with `0`, and flag suspicious records).
    3. **Recalculate** the university totals and update the live dashboard.
    """
)

stat_cols = st.session_state["stat_cols"]
all_84_cols = REQUIRED_ID_COLS + stat_cols

# --- TEMPLATE DOWNLOADER ---
with st.expander(" Need the 84-column template? Click here to download a blank Excel template"):
    template_df = pd.DataFrame(columns=all_84_cols)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        template_df.to_excel(writer, index=False, sheet_name="Departmental_Template")
    st.download_button(
        label="⬇ Download 84-Column Excel Template (.xlsx)",
        data=buffer.getvalue(),
        file_name="University_Departmental_Template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

st.divider()

# --- FILE UPLOADER ---
uploaded_file = st.file_uploader("Upload Departmental Excel or CSV File", type=["xlsx", "xls", "csv"])

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith(".csv"):
            new_raw_df = pd.read_csv(uploaded_file)
        else:
            new_raw_df = pd.read_excel(uploaded_file)
    except Exception as e:
        st.error(f" Could not read file: {e}")
        st.stop()

    # 1. Validate structure
    is_valid, val_msg, _ = validate_departmental_dataframe(new_raw_df)
    if not is_valid:
        st.error(f" **Validation Failed:** {val_msg}")
        st.stop()

    st.success(f" **Validation Passed:** {val_msg}")

    # 2. Preview cleaning on the uploaded file
    cleaned_upload_df, upload_summary = clean_departmental_data(new_raw_df)

    st.subheader(" Uploaded File Cleaning Preview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows in Uploaded File", f"{upload_summary['initial_rows']:,}")
    c2.metric("Exact Duplicates Removed", f"{upload_summary['exact_duplicates_removed']:,}")
    c3.metric("Clean Rows Ready", f"{upload_summary['cleaned_rows']:,}")
    c4.metric("Flagged Rows in Upload", f"{upload_summary['flagged_for_review']:,}")

    uploaded_unis = cleaned_upload_df["UniversityID"].unique().tolist()
    st.info(f"**University ID(s) detected in upload:** `{uploaded_unis}`")

    st.dataframe(cleaned_upload_df.head(20), use_container_width=True, hide_index=True)

    # 3. Choose how to update the dashboard
    update_mode = st.radio(
        "How should the system apply this upload to existing records for the same UniversityID?",
        [
            "Replace existing records for the uploaded UniversityID(s) with this new submission",
            "Append to existing records and re-run duplicate detection"
        ]
    )

    if st.button(" Apply Upload & Update Dashboard Data", type="primary"):
        current_dept_df = st.session_state["dept_df"][all_84_cols].copy()
        new_raw_84 = new_raw_df[all_84_cols].copy()

        if "Replace" in update_mode:
            # Remove old rows for the uploaded UniversityID(s), then add the new rows
            current_dept_df = current_dept_df[~current_dept_df["UniversityID"].isin(uploaded_unis)]
            combined_raw = pd.concat([current_dept_df, new_raw_84], ignore_index=True)
        else:
            combined_raw = pd.concat([current_dept_df, new_raw_84], ignore_index=True)

        # Re-clean and re-process the combined dataset
        new_cleaned_dept, new_summary = clean_departmental_data(combined_raw)
        master_df = st.session_state["master_df"]
        updated_dept_df, updated_uni_df, _ = process_university_and_departmental_data(
            new_cleaned_dept, master_df, stat_cols
        )

        # Update session state so all pages reflect the new upload immediately
        st.session_state["dept_df"] = updated_dept_df
        st.session_state["uni_df"] = updated_uni_df
        st.session_state["cleaning_summary"] = new_summary

        st.success(" Dashboard data updated! All charts, university totals, and reports now include your uploaded data.")

st.divider()
if st.button(" Reset Dashboard to Original Sample Data"):
    load_initial_datasets.clear()
    del st.session_state["data_initialized"]
    init_session_state()
    st.success("Dashboard has been reset to the original dataset.")