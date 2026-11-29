# pages/4_University_Explorer.py
import streamlit as st
import plotly.express as px
from utils.data_loader import init_session_state

st.set_page_config(page_title="University Explorer", page_icon="🏛️", layout="wide")
init_session_state()

uni_df = st.session_state["uni_df"]
dept_df = st.session_state["dept_df"]
stat_cols = st.session_state["stat_cols"]

st.title(" University & Departmental Explorer")
st.markdown("Inspect individual university totals and drill down into each university's departmental records (Tasks 2 & 3).")

# --- SIDEBAR FILTERS TO NARROW DOWN UNIVERSITY LIST ---
st.sidebar.header("Filter Universities")
status_opt = st.sidebar.radio("Submission Status", ["All", "Submitted Only", "Not Submitted Only"])

filtered_unis = uni_df.copy()
if status_opt == "Submitted Only":
    filtered_unis = filtered_unis[filtered_unis["Submission_Status"] == "Submitted"]
elif status_opt == "Not Submitted Only":
    filtered_unis = filtered_unis[filtered_unis["Submission_Status"] == "Not Submitted"]

# Dropdown to pick a specific university
uni_names = sorted(filtered_unis["university"].unique())
if not uni_names:
    st.warning("No universities match the selected filter.")
    st.stop()

selected_uni_name = st.selectbox("🔎 Select a University to Inspect:", uni_names)

# Get the single university row
uni_row = uni_df[uni_df["university"] == selected_uni_name].iloc[0]
uni_id = int(uni_row["UniversityID"])

# --- UNIVERSITY PROFILE HEADER ---
st.divider()
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("University ID", f"{uni_id}")
col2.metric("Ownership", uni_row["owner"])
col3.metric("Geopolitical Zone", uni_row["gpzone"])
col4.metric("Submission Status", uni_row["Submission_Status"])
col5.metric("Departments Submitted", f"{int(uni_row['Departments_Submitted']):,}")

# If university did NOT submit data, show a clear alert and stop
if uni_row["Submission_Status"] == "Not Submitted":
    st.warning(
        f" **{selected_uni_name}** has not submitted departmental statistical records. "
        "All 80 statistical fields for this institution are currently recorded as **0**."
    )
    st.stop()

# --- UNIVERSITY AGGREGATED TOTALS (Task 2) ---
st.subheader(" University-Level Aggregated Totals")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Total Admissions", f"{int(uni_row['Total_Admissions']):,}")
m2.metric("UG Enrolment", f"{int(uni_row['Total_UG_Enrolment']):,}")
m3.metric("PG Enrolment", f"{int(uni_row['Total_PG_Enrolment']):,}")
m4.metric("Total Enrolment", f"{int(uni_row['Total_Enrolment']):,}")
m5.metric("Total Graduates", f"{int(uni_row['Total_Graduates']):,}")

# Filter departmental records for this specific university (Task 3)
uni_depts = dept_df[dept_df["UniversityID"] == uni_id].copy()

# Show warning if this university has flagged duplicate/suspicious departments
flagged_count = int(uni_depts["Flag_For_Review"].sum())
if flagged_count > 0:
    st.error(
        f" This university has **{flagged_count}** departmental record(s) flagged for review "
        "(e.g., repeated department names with different figures)."
    )

st.divider()

# --- DEPARTMENTAL VISUALISATION ---
st.subheader(f" Departmental Breakdown for {selected_uni_name}")

col_chart1, col_chart2 = st.columns(2)
with col_chart1:
    top_enrol_depts = uni_depts.nlargest(15, "Total_Enrolment").sort_values("Total_Enrolment", ascending=True)
    fig_dept_enrol = px.bar(
        top_enrol_depts,
        x="Total_Enrolment",
        y="Programme",
        color="Flag_For_Review",
        orientation="h",
        title="Top Departments by Total Enrolment",
        color_discrete_map={False: "#3498db", True: "#e74c3c"}
    )
    st.plotly_chart(fig_dept_enrol, use_container_width=True)

with col_chart2:
    top_grad_depts = uni_depts.nlargest(15, "Total_Graduates").sort_values("Total_Graduates", ascending=True)
    fig_dept_grad = px.bar(
        top_grad_depts,
        x="Total_Graduates",
        y="Programme",
        color="Flag_For_Review",
        orientation="h",
        title="Top Departments by Total Graduates",
        color_discrete_map={False: "#2ecc71", True: "#e74c3c"}
    )
    st.plotly_chart(fig_dept_grad, use_container_width=True)

# --- PRESERVED DEPARTMENTAL RECORDS TABLE (Task 3) ---
st.subheader(" Individual Departmental Records")

view_mode = st.radio(
    "Select Table View:",
    ["Summary View (Key Totals)", "Full 84-Column Statistical View", "Flagged Records Only"],
    horizontal=True
)

search_prog = st.text_input(" Search Department / Programme by name:", "")
if search_prog:
    uni_depts = uni_depts[uni_depts["Programme"].str.contains(search_prog, case=False, na=False)]

if view_mode == "Summary View (Key Totals)":
    summary_cols = [
        "UniversityID", "Programme", "ProgrammeClass", "RoleID",
        "Flag_For_Review", "Review_Reason",
        "Total_Admissions", "Total_UG_Enrolment", "Total_PG_Enrolment",
        "Total_Enrolment", "Total_UG_Graduates", "Total_PG_Graduates", "Total_Graduates"
    ]
    st.dataframe(uni_depts[summary_cols], use_container_width=True, hide_index=True)

elif view_mode == "Full 84-Column Statistical View":
    full_cols = ["UniversityID", "Programme", "ProgrammeClass", "RoleID", "Flag_For_Review", "Review_Reason"] + stat_cols
    st.dataframe(uni_depts[full_cols], use_container_width=True, hide_index=True)

else:
    flagged_only = uni_depts[uni_depts["Flag_For_Review"] == True]
    if len(flagged_only) == 0:
        st.success(" No flagged departmental records for this university!")
    else:
        summary_cols = [
            "UniversityID", "Programme", "ProgrammeClass", "RoleID",
            "Review_Reason", "Total_Admissions", "Total_Enrolment", "Total_Graduates"
        ] + stat_cols
        st.dataframe(flagged_only[summary_cols], use_container_width=True, hide_index=True)