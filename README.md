# University Statistics and Analytics Dashboard

An end-to-end Python data processing pipeline and interactive web application designed to clean, validate, aggregate, analyse, and visualise university statistical submissions.

## Overview

Universities submit statistical records at the departmental (programme) level covering student admissions, undergraduate enrolment, postgraduate enrolment, and graduation outputs. Raw submissions frequently contain missing values, inconsistent formatting, exact duplicate entries, or conflicting departmental records. 

This platform automates the data engineering workflow and provides an interactive analytics dashboard to inspect institutional compliance, university-level aggregates, and individual departmental records.

---

## Key Features and Capabilities

1. **Automated Data Validation and Cleaning**
   - Verifies that incoming datasets conform to the required 84-column schema (4 identification columns and 80 statistical columns).
   - Standardizes programme names and converts missing or non-numeric statistical entries to zero (`0`).
   - Identifies and removes exact duplicate departmental records within the same university while preserving identical department names across different institutions.
   - Flags conflicting duplicate records (same university and department name with different statistical figures) and negative values for manual audit.

2. **University-Level Aggregation**
   - Dynamically aggregates all 80 statistical fields by `UniversityID`.
   - Computes high-level institutional indicators across five core domains: New Entrants (Admissions), Undergraduate Enrolment, Postgraduate Enrolment, Undergraduate Graduates, and Postgraduate Graduates, segmented by gender and study mode (Full-Time vs. Part-Time).

3. **Departmental Record Preservation**
   - Retains cleaned individual departmental records alongside university-level totals, allowing granular inspection of every programme within an institution.

4. **Submission Compliance Tracking**
   - Merges processed departmental aggregations against the Master List of Registered Universities.
   - Automatically identifies submitting and non-submitting universities across ownership categories (Federal, State, Private) and geopolitical zones (NC, NE, NW, SE, SS, SW).

5. **Interactive Visualisations and Analytics**
   - Provides interactive charts for admissions routes (UTME vs. Direct Entry), academic levels (100L to 600L), postgraduate qualifications (PGD, Masters, PhD), and undergraduate degree classifications (First Class, Second Class Upper/Lower, Third Class, Pass, Unclassified).

6. **Dynamic Data Uploads**
   - Allows users to download a standardized 84-column Excel template and upload new university departmental submissions directly through the browser.
   - Validates, cleans, recalculates totals, and updates the live dashboard state immediately.

7. **Multi-Format Reporting**
   - Exports a consolidated multi-sheet Excel workbook (`.xlsx`) and individual CSV files for University Totals, Cleaned Departmental Records, Non-Submitting Universities, and Flagged Audit Records.

---

## Dataset Architecture

The system operates on two relational datasets located in the `sample_data/` directory:

1. **Departmental Statistics Dataset (`Programme Data.xlsx`)**
   - **Identification Columns (4):** `UniversityID`, `Programme`, `ProgrammeClass`, `RoleID`
   - **Statistical Columns (80):**
     - *New Entrants (8 columns):* UTME and Direct Entry (DE) by Male/Female and Full-Time/Part-Time.
     - *Undergraduate Enrolment (24 columns):* 100 Level to 600 Level by Male/Female and Full-Time/Part-Time.
     - *Postgraduate Enrolment (12 columns):* PGD, Masters, and PhD by Male/Female and Full-Time/Part-Time.
     - *Undergraduate Graduates (24 columns):* First Class (`1`), Second Class Upper (`2_1`), Second Class Lower (`2_2`), Third Class (`3`), Pass (`Ps`), and Unclassified (`Unclass`) by Male/Female and Full-Time/Part-Time.
     - *Postgraduate Graduates (12 columns):* PGD, Masters, and PhD outputs by Male/Female and Full-Time/Part-Time.

2. **University Master List (`Universities.xlsx`)**
   - **Columns (4):** `universityid`, `university`, `owner` (Federal, State, Private), `gpzone` (Geopolitical Zone).

---

## Baseline Data Processing Summary

When executed against the baseline sample datasets, the pipeline produces the following audit metrics:

- **Total Registered Universities:** 277
- **Submitting Universities:** 72 (26.0% compliance)
- **Non-Submitting Universities:** 205
- **Initial Raw Departmental Rows:** 2,634
- **Exact Duplicate Rows Removed:** 23
- **Cleaned Departmental Records Retained:** 2,611
- **Conflicting / Suspicious Records Flagged for Review:** 457

---

## Repository Structure

```text
university-statistics-dashboard/
│
├── app.py                          # Main application entry point and executive summary
│
├── pages/
│   ├── 1_Overview.py               # National compliance, ownership, and geopolitical analysis
│   ├── 2_Admissions_Enrolment.py   # UTME/DE admissions, UG (100-600L), and PG enrolment
│   ├── 3_Graduation_Analysis.py    # Degree class breakdowns and postgraduate outputs
│   ├── 4_University_Explorer.py    # Single-university profile and departmental drill-down
│   ├── 5_Upload_Data.py            # New departmental file validator, cleaner, and uploader
│   └── 6_Reports.py                # Multi-sheet Excel (.xlsx) and CSV report generator
│
├── utils/
│   ├── data_loader.py              # File ingestion and Streamlit session state management
│   ├── data_cleaner.py             # Text standardization, deduplication, and anomaly flagging
│   ├── data_processor.py           # Pattern-based column grouping, summation, and merging
│   ├── data_validator.py           # Schema verification for 84-column and master datasets
│   └── visualisations.py           # Reusable Plotly chart builders
│
├── sample_data/
│   ├── Programme Data.xlsx         # Departmental statistical submissions
│   ├── Universities.xlsx           # Master list of registered universities
│   └── README.md
│
├── requirements.txt                # Python package dependencies
├── .gitignore                      # Git exclusion rules
└── README.md                       # Project documentation
