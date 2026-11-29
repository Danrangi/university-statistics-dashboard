# pages/2_Admissions_Enrolment.py
import streamlit as st
import pandas as pd
from utils.data_loader import init_session_state
from utils.visualisations import plot_grouped_bar, plot_donut, plot_top_universities

st.set_page_config(page_title="Admissions & Enrolment", page_icon="👥", layout="wide")
init_session_state()

uni_df = st.session_state["uni_df"]
stat_cols = st.session_state["stat_cols"]

st.title(" Student Admissions & Enrolment Analysis")
st.markdown("Detailed breakdown of New Entrants (UTME/DE), Undergraduate Enrolment (100–600L), and Postgraduate Enrolment.")

# Sidebar Filters
st.sidebar.header("Filter Data")
owners = sorted(uni_df["owner"].unique())
zones = sorted(uni_df["gpzone"].unique())
sel_owners = st.sidebar.multiselect("Ownership", owners, default=owners)
sel_zones = st.sidebar.multiselect("Geopolitical Zone", zones, default=zones)

df = uni_df[(uni_df["owner"].isin(sel_owners)) & (uni_df["gpzone"].isin(sel_zones))]

# Top Metrics
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total New Entrants (Admissions)", f"{df['Total_Admissions'].sum():,}")
c2.metric("Undergraduate Enrolment", f"{df['Total_UG_Enrolment'].sum():,}")
c3.metric("Postgraduate Enrolment", f"{df['Total_PG_Enrolment'].sum():,}")
c4.metric("Combined Total Enrolment", f"{df['Total_Enrolment'].sum():,}")

st.divider()

# --- TABS FOR CLEAN NAVIGATION ---
tab1, tab2, tab3 = st.tabs(["1️ New Entrants (Admissions)", "2️ Undergraduate Enrolment (100-600L)", "3️ Postgraduate Enrolment"])

with tab1:
    st.subheader("New Entrants Breakdown (UTME vs Direct Entry)")
    utme_male = df["NewEntrantsUTMEMaleFT"].sum() + df["NewEntrantsUTMEMalePT"].sum()
    utme_female = df["NewEntrantsUTMEFemaleFT"].sum() + df["NewEntrantsUTMEFemalePT"].sum()
    de_male = df["NewEntrantsDEMaleFT"].sum() + df["NewEntrantsDEMalePT"].sum()
    de_female = df["NewEntrantsDEFemaleFT"].sum() + df["NewEntrantsDEFemalePT"].sum()

    adm_summary = pd.DataFrame({
        "Entry Route": ["UTME", "Direct Entry (DE)"],
        "Male": [utme_male, de_male],
        "Female": [utme_female, de_female]
    })

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(
            plot_grouped_bar(adm_summary, "Entry Route", ["Male", "Female"], "Admissions by Entry Route & Gender", "Entry Route"),
            use_container_width=True
        )
    with col2:
        ft_adm = df[["NewEntrantsUTMEMaleFT", "NewEntrantsUTMEFemaleFT", "NewEntrantsDEMaleFT", "NewEntrantsDEFemaleFT"]].sum().sum()
        pt_adm = df[["NewEntrantsUTMEMalePT", "NewEntrantsUTMEFemalePT", "NewEntrantsDEMalePT", "NewEntrantsDEFemalePT"]].sum().sum()
        st.plotly_chart(
            plot_donut(["Full-Time (FT)", "Part-Time (PT)"], [ft_adm, pt_adm], "New Entrants by Study Mode"),
            use_container_width=True
        )

with tab2:
    st.subheader("Undergraduate Enrolment Across Academic Levels (100L – 600L)")
    levels = ["100", "200", "300", "400", "500", "600"]
    level_rows = []
    for lvl in levels:
        m_total = df[f"FTEnrol_{lvl}_Male"].sum() + df[f"PTEnrol_{lvl}_Male"].sum()
        f_total = df[f"FTEnrol_{lvl}_Female"].sum() + df[f"PTEnrol_{lvl}_Female"].sum()
        ft_total = df[f"FTEnrol_{lvl}_Male"].sum() + df[f"FTEnrol_{lvl}_Female"].sum()
        pt_total = df[f"PTEnrol_{lvl}_Male"].sum() + df[f"PTEnrol_{lvl}_Female"].sum()
        level_rows.append({"Level": f"{lvl} Level", "Male": m_total, "Female": f_total, "Full-Time": ft_total, "Part-Time": pt_total})

    lvl_df = pd.DataFrame(level_rows)

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(
            plot_grouped_bar(lvl_df, "Level", ["Male", "Female"], "UG Enrolment by Level & Gender", "Academic Level"),
            use_container_width=True
        )
    with col2:
        st.plotly_chart(
            plot_grouped_bar(lvl_df, "Level", ["Full-Time", "Part-Time"], "UG Enrolment by Level & Study Mode", "Academic Level"),
            use_container_width=True
        )

with tab3:
    st.subheader("Postgraduate Enrolment (PGD, Masters, PhD)")
    # Note: Handles 'PTPGEnrol_Master_Male' singular header gracefully
    pg_rows = [
        {
            "Qualification": "PGD",
            "Male": df["FTPGEnrol_PGD_Male"].sum() + df["PTPGEnrol_PGD_Male"].sum(),
            "Female": df["FTPGEnrol_PGD_Female"].sum() + df["PTPGEnrol_PGD_Female"].sum(),
        },
        {
            "Qualification": "Masters",
            "Male": df["FTPGEnrol_Masters_Male"].sum() + df["PTPGEnrol_Master_Male"].sum(),
            "Female": df["FTPGEnrol_Masters_Female"].sum() + df["PTPGEnrol_Masters_Female"].sum(),
        },
        {
            "Qualification": "PhD",
            "Male": df["FTPGEnrol_PhD_Male"].sum() + df["PTPGEnrol_PhD_Male"].sum(),
            "Female": df["FTPGEnrol_PhD_Female"].sum() + df["PTPGEnrol_PhD_Female"].sum(),
        }
    ]
    pg_df = pd.DataFrame(pg_rows)

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(
            plot_grouped_bar(pg_df, "Qualification", ["Male", "Female"], "PG Enrolment by Qualification & Gender", "Qualification"),
            use_container_width=True
        )
    with col2:
        pg_df["Total"] = pg_df["Male"] + pg_df["Female"]
        st.plotly_chart(
            plot_donut(pg_df["Qualification"], pg_df["Total"], "Postgraduate Enrolment Share"),
            use_container_width=True
        )

st.divider()
st.plotly_chart(
    plot_top_universities(df, "Total_Enrolment", "Top 10 Universities by Combined Enrolment", top_n=10),
    use_container_width=True
)