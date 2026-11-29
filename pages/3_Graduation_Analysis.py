# pages/3_Graduation_Analysis.py
import streamlit as st
import pandas as pd
from utils.data_loader import init_session_state
from utils.visualisations import plot_grouped_bar, plot_donut, plot_top_universities

st.set_page_config(page_title="Graduation Analysis", page_icon="🎓", layout="wide")
init_session_state()

uni_df = st.session_state["uni_df"]

st.title(" Graduation Output Analysis")
st.markdown("Analysis of Undergraduate degree classifications (First Class to Unclassified) and Postgraduate graduations.")

# Sidebar Filters
st.sidebar.header("Filter Graduates")
owners = sorted(uni_df["owner"].unique())
zones = sorted(uni_df["gpzone"].unique())
sel_owners = st.sidebar.multiselect("Ownership", owners, default=owners)
sel_zones = st.sidebar.multiselect("Geopolitical Zone", zones, default=zones)

df = uni_df[(uni_df["owner"].isin(sel_owners)) & (uni_df["gpzone"].isin(sel_zones))]

# Top Metrics
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Graduates (UG + PG)", f"{df['Total_Graduates'].sum():,}")
c2.metric("Undergraduate Graduates", f"{df['Total_UG_Graduates'].sum():,}")
c3.metric("Postgraduate Graduates", f"{df['Total_PG_Graduates'].sum():,}")
first_class_total = (
    df["FTGraduateOP_1_M"].sum() + df["FTGraduateOP_1_F"].sum() +
    df["PTGraduateOP_1_M"].sum() + df["PTGraduateOP_1_F"].sum()
)
c4.metric("First Class Graduates", f"{first_class_total:,}")

st.divider()

# --- UNDERGRADUATE DEGREE CLASSIFICATIONS ---
st.subheader(" Undergraduate Graduates by Degree Classification")

degree_classes = [
    ("First Class", "1"),
    ("Second Class Upper (2:1)", "2_1"),
    ("Second Class Lower (2:2)", "2_2"),
    ("Third Class", "3"),
    ("Pass", "Ps"),
    ("Unclassified", "Unclass")
]

grad_rows = []
for label, code in degree_classes:
    m_count = df[f"FTGraduateOP_{code}_M"].sum() + df[f"PTGraduateOP_{code}_M"].sum()
    f_count = df[f"FTGraduateOP_{code}_F"].sum() + df[f"PTGraduateOP_{code}_F"].sum()
    grad_rows.append({
        "Degree Class": label,
        "Male": m_count,
        "Female": f_count,
        "Total": m_count + f_count
    })

grad_class_df = pd.DataFrame(grad_rows)

col1, col2 = st.columns([3, 2])
with col1:
    st.plotly_chart(
        plot_grouped_bar(grad_class_df, "Degree Class", ["Male", "Female"], "UG Graduates by Class of Degree & Gender", "Class of Degree"),
        use_container_width=True
    )
with col2:
    st.plotly_chart(
        plot_donut(grad_class_df["Degree Class"], grad_class_df["Total"], "Share of UG Degree Classifications"),
        use_container_width=True
    )

st.divider()

# --- POSTGRADUATE GRADUATES ---
st.subheader(" Postgraduate Graduates (PGD, Masters, PhD)")
pg_grad_rows = [
    {
        "Qualification": "PGD",
        "Male": df["FTPGOP_PGD_M"].sum() + df["PTPGOP_PGD_M"].sum(),
        "Female": df["FTPGOP_PGD_F"].sum() + df["PTPGOP_PGD_F"].sum(),
    },
    {
        "Qualification": "Masters",
        "Male": df["FTPGOP_Masters_M"].sum() + df["PTPGOP_Masters_M"].sum(),
        "Female": df["FTPGOP_Masters_F"].sum() + df["PTPGOP_Masters_F"].sum(),
    },
    {
        "Qualification": "PhD",
        "Male": df["FTPGOP_PhD_M"].sum() + df["PTPGOP_PhD_M"].sum(),
        "Female": df["FTPGOP_PhD_F"].sum() + df["PTPGOP_PhD_F"].sum(),
    }
]
pg_grad_df = pd.DataFrame(pg_grad_rows)

col_a, col_b = st.columns(2)
with col_a:
    st.plotly_chart(
        plot_grouped_bar(pg_grad_df, "Qualification", ["Male", "Female"], "Postgraduate Graduates by Qualification & Gender", "Qualification"),
        use_container_width=True
    )
with col_b:
    st.plotly_chart(
        plot_top_universities(df, "Total_Graduates", "Top 10 Universities by Total Graduates", top_n=10),
        use_container_width=True
    )