# utils/data_processor.py
import pandas as pd

def get_column_groups(stat_cols):
    """
    Uses naming conventions in the 80 statistical columns to group them
    into logical categories for easy analysis and charting.
    """
    groups = {
        # 1. Main 5 Categories
        "admissions": [c for c in stat_cols if c.startswith("NewEntrants")],
        "ug_enrol": [c for c in stat_cols if c.startswith(("FTEnrol_", "PTEnrol_"))],
        "pg_enrol": [c for c in stat_cols if c.startswith(("FTPGEnrol_", "PTPGEnrol_"))],
        "ug_grad": [c for c in stat_cols if c.startswith(("FTGraduateOP_", "PTGraduateOP_"))],
        "pg_grad": [c for c in stat_cols if c.startswith(("FTPGOP_", "PTPGOP_"))],
        
        # 2. Gender Breakdowns (Enrolment)
        "male_enrol": [c for c in stat_cols if "Enrol" in c and c.endswith("_Male")],
        "female_enrol": [c for c in stat_cols if "Enrol" in c and c.endswith("_Female")],
        
        # 3. Gender Breakdowns (Admissions)
        "male_admissions": [c for c in stat_cols if c.startswith("NewEntrants") and "Male" in c],
        "female_admissions": [c for c in stat_cols if c.startswith("NewEntrants") and "Female" in c],
        
        # 4. Gender Breakdowns (Graduates)
        "male_grad": [c for c in stat_cols if ("GraduateOP" in c or "PGOP" in c) and c.endswith("_M")],
        "female_grad": [c for c in stat_cols if ("GraduateOP" in c or "PGOP" in c) and c.endswith("_F")],
        
        # 5. Study Mode Breakdowns (Full-Time vs Part-Time Enrolment)
        "ft_enrol": [c for c in stat_cols if c.startswith(("FTEnrol_", "FTPGEnrol_"))],
        "pt_enrol": [c for c in stat_cols if c.startswith(("PTEnrol_", "PTPGEnrol_"))],
    }
    return groups


def add_summary_metrics(df, stat_cols):
    """
    Adds calculated summary columns (Total Admissions, Total Enrolment, Total Graduates, etc.)
    to either the Departmental dataframe or the University dataframe.
    """
    df = df.copy()
    groups = get_column_groups(stat_cols)
    
    # Category Totals
    df['Total_Admissions'] = df[groups['admissions']].sum(axis=1)
    df['Total_UG_Enrolment'] = df[groups['ug_enrol']].sum(axis=1)
    df['Total_PG_Enrolment'] = df[groups['pg_enrol']].sum(axis=1)
    df['Total_Enrolment'] = df['Total_UG_Enrolment'] + df['Total_PG_Enrolment']
    
    df['Total_UG_Graduates'] = df[groups['ug_grad']].sum(axis=1)
    df['Total_PG_Graduates'] = df[groups['pg_grad']].sum(axis=1)
    df['Total_Graduates'] = df['Total_UG_Graduates'] + df['Total_PG_Graduates']
    
    # Gender & Mode Totals
    df['Male_Admissions'] = df[groups['male_admissions']].sum(axis=1)
    df['Female_Admissions'] = df[groups['female_admissions']].sum(axis=1)
    
    df['Male_Enrolment'] = df[groups['male_enrol']].sum(axis=1)
    df['Female_Enrolment'] = df[groups['female_enrol']].sum(axis=1)
    
    df['Male_Graduates'] = df[groups['male_grad']].sum(axis=1)
    df['Female_Graduates'] = df[groups['female_grad']].sum(axis=1)
    
    df['FT_Enrolment'] = df[groups['ft_enrol']].sum(axis=1)
    df['PT_Enrolment'] = df[groups['pt_enrol']].sum(axis=1)
    
    return df


def process_university_and_departmental_data(cleaned_dept_df, master_df, stat_cols):
    """
    1. Standardizes Master List columns.
    2. Enriches Departmental Data with University Name, Owner, and Geopolitical Zone.
    3. Aggregates the 80 statistical columns by UniversityID.
    4. Merges with the Master List so non-submitting universities are identified and included with 0s.
    """
    # Standardize master_df column names to lowercase
    master_df = master_df.copy()
    master_df.columns = [c.strip().lower() for c in master_df.columns]
    master_df['universityid'] = pd.to_numeric(master_df['universityid'], errors='coerce').fillna(-1).astype(int)
    master_df['university'] = master_df['university'].astype(str).str.strip()
    master_df['owner'] = master_df['owner'].astype(str).str.strip().str.title()
    master_df['gpzone'] = master_df['gpzone'].astype(str).str.strip().str.upper()

    # Add summary metrics to the departmental dataset
    dept_with_metrics = add_summary_metrics(cleaned_dept_df, stat_cols)

    # Merge university details into departmental dataset so we know which university each row belongs to
    dept_enriched_df = pd.merge(
        dept_with_metrics,
        master_df,
        left_on='UniversityID',
        right_on='universityid',
        how='left'
    )
    # In case a department has a UniversityID not in the master list
    dept_enriched_df['university'] = dept_enriched_df['university'].fillna('Unknown University')
    dept_enriched_df['owner'] = dept_enriched_df['owner'].fillna('Unknown')
    dept_enriched_df['gpzone'] = dept_enriched_df['gpzone'].fillna('Unknown')

    # --- AGGREGATE TO UNIVERSITY LEVEL ---
    # 1. Sum the 80 statistical columns per UniversityID
    uni_stats_sum = cleaned_dept_df.groupby('UniversityID', as_index=False)[stat_cols].sum()

    # 2. Count how many programmes and flagged rows each university has
    uni_meta = cleaned_dept_df.groupby('UniversityID', as_index=False).agg(
        Departments_Submitted=('Programme', 'count'),
        Flagged_Records=('Flag_For_Review', 'sum')
    )

    # 3. Combine the sums and counts
    uni_agg = pd.merge(uni_meta, uni_stats_sum, on='UniversityID', how='inner')

    # 4. Left-join with the Master List so ALL universities appear (even those with 0 submissions)
    uni_full_df = pd.merge(
        master_df,
        uni_agg,
        left_on='universityid',
        right_on='UniversityID',
        how='left'
    )

    # 5. Mark Submission Status before filling zeros
    uni_full_df['Submission_Status'] = uni_full_df['Departments_Submitted'].apply(
        lambda x: 'Submitted' if pd.notnull(x) and x > 0 else 'Not Submitted'
    )

    # 6. Fill missing values for non-submitting universities with 0
    uni_full_df['UniversityID'] = uni_full_df['universityid']
    uni_full_df['Departments_Submitted'] = uni_full_df['Departments_Submitted'].fillna(0).astype(int)
    uni_full_df['Flagged_Records'] = uni_full_df['Flagged_Records'].fillna(0).astype(int)

    for col in stat_cols:
        uni_full_df[col] = uni_full_df[col].fillna(0).astype(int)

    # 7. Calculate high-level summary metrics for each university
    uni_full_df = add_summary_metrics(uni_full_df, stat_cols)

    return dept_enriched_df, uni_full_df, master_df