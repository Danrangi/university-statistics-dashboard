# pages/1_Overview.py
import streamlit as st
from utils.data_loader import init_session_state
from utils.visualisations import (
    plot_submission_by_category,
    plot_donut,
    plot_top_universities
)

st.set_page_config(page_title="Overview | University Dashboard", page_icon="📈", layout="wide")
init_session_state()

uni_df = st.session_state["uni_df"]

st.title("National Overview & Submission Compliance")
st.markdown("Overview of university submissions, institutional ownership, geopolitical zones, and overall student numbers.")

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filter Overview")
owners = sorted(uni_df["owner"].unique())
zones = sorted(uni_df["gpzone"].unique())

selected_owners = st.sidebar.multiselect("Ownership Type", owners, default=owners)
selected_zones = st.sidebar.multiselect("Geopolitical Zone", zones, default=zones)

filtered_uni = uni_df[
    (uni_df["owner"].isin(selected_owners)) &
    (uni_df["gpzone"].isin(selected_zones))
]

# --- TOP KPI METRICS ---
total_u = len(filtered_uni)
sub_u = int((filtered_uni["Submission_Status"] == "Submitted").sum())
not_sub_u = total_u - sub_u

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Universities (Filtered)", f"{total_u:,}")
c2.metric("Submitted", f"{sub_u:,}")
c3.metric("Not Submitted", f"{not_sub_u:,}")
c4.metric("Total Enrolment (UG + PG)", f"{filtered_uni['Total_Enrolment'].sum():,}")
c5.metric("Total Graduates (UG + PG)", f"{filtered_uni['Total_Graduates'].sum():,}")

st.divider()

# --- ROW 1: SUBMISSION COMPLIANCE CHARTS ---
col_left, col_right = st.columns(2)
with col_left:
    fig_owner = plot_submission_by_category(
        filtered_uni, "owner", "Submission Compliance by Ownership (Federal, State, Private)"
    )
    st.plotly_chart(fig_owner, use_container_width=True)

with col_right:
    fig_zone = plot_submission_by_category(
        filtered_uni, "gpzone", "Submission Compliance by Geopolitical Zone"
    )
    st.plotly_chart(fig_zone, use_container_width=True)

st.divider()

# --- ROW 2: STUDENT TOTALS & TOP UNIVERSITIES ---
col_a, col_b = st.columns([1, 2])
with col_a:
    owner_enrol = filtered_uni.groupby("owner", as_index=False)["Total_Enrolment"].sum()
    fig_donut = plot_donut(
        owner_enrol["owner"],
        owner_enrol["Total_Enrolment"],
        "Share of Total Enrolment by Ownership"
    )
    st.plotly_chart(fig_donut, use_container_width=True)

with col_b:
    fig_top = plot_top_universities(
        filtered_uni, "Total_Enrolment", "Top 10 Submitting Universities by Total Enrolment", top_n=10
    )
    st.plotly_chart(fig_top, use_container_width=True)

st.divider()

# --- ROW 3: NON-SUBMITTING vs SUBMITTING TABLE (Task 4) ---
st.subheader("University Submission Directory")
status_filter = st.radio(
    "Filter by Submission Status:",
    ["All Universities", "Submitted Only", "Not Submitted Only"],
    horizontal=True
)

display_df = filtered_uni.copy()
if status_filter == "Submitted Only":
    display_df = display_df[display_df["Submission_Status"] == "Submitted"]
elif status_filter == "Not Submitted Only":
    display_df = display_df[display_df["Submission_Status"] == "Not Submitted"]

cols_to_show = [
    "UniversityID", "university", "owner", "gpzone", "Submission_Status",
    "Departments_Submitted", "Total_Admissions", "Total_Enrolment", "Total_Graduates"
]
st.dataframe(display_df[cols_to_show], use_container_width=True, hide_index=True)