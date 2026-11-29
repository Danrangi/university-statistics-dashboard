# app.py
import streamlit as st
from utils.data_loader import init_session_state

st.set_page_config(
    page_title="University Statistics Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    st.title("🎓 University Statistics & Analytics Dashboard")
    st.markdown(
        """
        Welcome to the **University Statistical Data Processing & Analytics Platform**. 
        This application cleans raw departmental submissions, aggregates university-level figures, 
        identifies non-submitting institutions, and provides interactive visual analytics.
        """
    )

    # Initialize and process data
    try:
        init_session_state()
    except Exception as e:
        st.error(f"⚠️ Error loading data: {e}")
        st.stop()

    uni_df = st.session_state["uni_df"]
    dept_df = st.session_state["dept_df"]
    summary = st.session_state["cleaning_summary"]

    st.divider()
    st.subheader("📊 Executive System Status")

    # Top-level KPI Cards
    total_unis = len(uni_df)
    submitted_unis = int((uni_df["Submission_Status"] == "Submitted").sum())
    non_submitted_unis = total_unis - submitted_unis
    submission_rate = (submitted_unis / total_unis * 100) if total_unis > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Registered Universities", f"{total_unis:,}")
    col2.metric("Submitting Universities", f"{submitted_unis:,}", f"{submission_rate:.1f}% compliance")
    col3.metric("Non-Submitting Universities", f"{non_submitted_unis:,}")
    col4.metric("Cleaned Departmental Records", f"{len(dept_df):,}")

    st.divider()
    st.subheader("🧹 Automated Data Cleaning Summary (Task 1)")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Initial Raw Departmental Rows", f"{summary['initial_rows']:,}")
    c2.metric("Exact Duplicates Removed", f"{summary['exact_duplicates_removed']:,}")
    c3.metric("Valid Cleaned Rows Retained", f"{summary['cleaned_rows']:,}")
    c4.metric("Flagged Records (Needs Review)", f"{summary['flagged_for_review']:,}")

    if summary['flagged_for_review'] > 0:
        with st.expander("🔍 Click to inspect Flagged Departmental Records"):
            flagged_df = dept_df[dept_df["Flag_For_Review"] == True]
            st.dataframe(
                flagged_df[['UniversityID', 'university', 'Programme', 'Review_Reason', 'Total_Admissions', 'Total_Enrolment', 'Total_Graduates']],
                use_container_width=True
            )

    st.info("👈 **Use the sidebar on the left** to navigate through Overview, Admissions & Enrolment, Graduation Analysis, University Explorer, Data Upload, and Reports.")

if __name__ == "__main__":
    main()