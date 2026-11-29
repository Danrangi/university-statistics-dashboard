# utils/data_cleaner.py
import pandas as pd
from utils.data_validator import REQUIRED_ID_COLS

def clean_departmental_data(df):
    """
    Cleans the departmental dataframe:
    1. Standardizes text in 'Programme'
    2. Fills missing values in the 80 stat columns with 0
    3. Removes exact duplicate rows within the same university
    4. Flags conflicting duplicate rows and negative values for review
    
    Returns:
        cleaned_df (pd.DataFrame), cleaning_summary (dict)
    """
    df = df.copy()
    
    # Identify the 80 statistical columns dynamically
    stat_cols = [col for col in df.columns if col not in REQUIRED_ID_COLS]
    
    # 1. Clean ID and Text columns
    df['UniversityID'] = pd.to_numeric(df['UniversityID'], errors='coerce').fillna(-1).astype(int)
    df['Programme'] = df['Programme'].astype(str).str.strip().str.title()
    
    # 2. Clean the 80 statistical columns (convert blanks/text to 0, ensure integer)
    for col in stat_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)
        
    # 3. Remove EXACT duplicates (same UniversityID, same Programme, same 80 numbers)
    initial_rows = len(df)
    df = df.drop_duplicates(subset=['UniversityID', 'Programme'] + stat_cols, keep='first').copy()
    exact_dups_removed = initial_rows - len(df)
    
    # 4. Flag INCONSISTENT duplicates (same UniversityID & Programme, but DIFFERENT numbers)
    inconsistent_dups = df.duplicated(subset=['UniversityID', 'Programme'], keep=False)
    
    # 5. Flag rows with negative numbers (suspicious data)
    has_negatives = (df[stat_cols] < 0).any(axis=1)
    
    # Create Review columns
    df['Flag_For_Review'] = inconsistent_dups | has_negatives
    df['Review_Reason'] = 'Valid'
    df.loc[inconsistent_dups, 'Review_Reason'] = 'Duplicate Programme (Different Figures)'
    df.loc[has_negatives, 'Review_Reason'] = 'Contains Negative Values'
    df.loc[inconsistent_dups & has_negatives, 'Review_Reason'] = 'Duplicate Programme & Negative Values'
    
    # Create a summary report dictionary to show on the dashboard
    cleaning_summary = {
        "initial_rows": initial_rows,
        "cleaned_rows": len(df),
        "exact_duplicates_removed": exact_dups_removed,
        "flagged_for_review": int(df['Flag_For_Review'].sum()),
        "stat_cols": stat_cols
    }
    
    return df, cleaning_summary