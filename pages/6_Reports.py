# pages/6_Reports.py
import io
import pandas as pd
import streamlit as st
from utils.data_loader import init_session_state

st.set_page_config(page_title="Reports & Exports", page_icon="📥", layout="wide")
init_session_state()

uni_df = st.session_state["uni_df"]
dept_df = st.session_state["dept_df"]

st.title(" Download Processed Reports & Datasets")
st.markdown("Filter and export the cleaned departmental dataset, university aggregated totals, compliance lists, and data quality reports.")

# Prepare subsets
non_submitting_df = uni_df[uni_df["Submission_Status"] == "Not Submitted"][
    ["UniversityID", "university", "owner", "gpzone", "Submission_Status"]
]
flagged_depts_df = dept_df[dept_df["Flag_For_Review"] == True]

# --- 1. MASTER MULTI-SHEET EXCEL WORKBOOK ---
st.subheader(" 1. Complete Multi-Sheet Excel Workbook (.xlsx)")
st.markdown(
    """
    Download a single Excel workbook containing **4 organized worksheets**:
    * `University_Totals`: All 277 universities with their aggregated 80 statistical columns and summary totals.
    * `Cleaned_Departments`: All cleaned departmental records.
    * `Non_Submitting_Universities`: Institutions that have not submitted data.
    * `Flagged_For_Review`: Suspicious departmental records requiring data quality review.
    """
)

@st.cache_data
def generate_excel_workbook(u_df, d_df, non_sub_df, flag_df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        u_df.to_excel(writer, index=False, sheet_name="University_Totals")
        d_df.to_excel(writer, index=False, sheet_name="Cleaned_Departments")
        non_sub_df.to_excel(writer, index=False, sheet_name="Non_Submitting_Unis")
        flag_df.to_excel(writer, index=False, sheet_name="Flagged_For_Review")
    return output.getvalue()

excel_bytes = generate_excel_workbook(uni_df, dept_df, non_submitting_df, flagged_depts_df)

st.download_button(
    label=" Download Complete Processed Workbook (.xlsx)",
    data=excel_bytes,
    file_name="Processed_University_Statistics_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    type="primary"
)

st.divider()

# --- 2. INDIVIDUAL CSV DOWNLOADS ---
st.subheader(" 2. Individual Dataset Exports (CSV)")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown("**University Aggregated Totals**")
    st.caption(f"{len(uni_df):,} universities")
    st.download_button(
        " University Totals (.csv)",
        data=uni_df.to_csv(index=False).encode("utf-8"),
        file_name="university_aggregated_totals.csv",
        mime="text/csv"
    )

with c2:
    st.markdown("**Cleaned Departmental Records**")
    st.caption(f"{len(dept_df):,} departments")
    st.download_button(
        " Departmental Data (.csv)",
        data=dept_df.to_csv(index=False).encode("utf-8"),
        file_name="cleaned_departmental_records.csv",
        mime="text/csv"
    )

with c3:
    st.markdown("**Non-Submitting Universities**")
    st.caption(f"{len(non_submitting_df):,} institutions")
    st.download_button(
        " Non-Submitting List (.csv)",
        data=non_submitting_df.to_csv(index=False).encode("utf-8"),
        file_name="non_submitting_universities.csv",
        mime="text/csv"
    )

with c4:
    st.markdown("**Flagged Records (Review)**")
    st.caption(f"{len(flagged_depts_df):,} flagged rows")
    st.download_button(
        "⬇ Flagged Records (.csv)",
        data=flagged_depts_df.to_csv(index=False).encode("utf-8"),
        file_name="flagged_departmental_records.csv",
        mime="text/csv"
    )

st.divider()

# --- 3. INTERACTIVE CUSTOM REPORT PREVIEW ---
st.subheader(" Preview Datasets Before Downloading")
preview_choice = st.selectbox(
    "Select dataset to preview:",
    [
        "University Aggregated Totals (277 rows)",
        "Cleaned Departmental Dataset (2,611 rows)",
        "Non-Submitting Universities (205 rows)",
        "Flagged Departmental Records (457 rows)"
    ]
)

if "University Aggregated" in preview_choice:
    st.dataframe(uni_df, use_container_width=True, hide_index=True)
elif "Cleaned Departmental" in preview_choice:
    st.dataframe(dept_df, use_container_width=True, hide_index=True)
elif "Non-Submitting" in preview_choice:
    st.dataframe(non_submitting_df, use_container_width=True, hide_index=True)
else:
    st.dataframe(flagged_depts_df, use_container_width=True, hide_index=True)