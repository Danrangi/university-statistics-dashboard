# utils/data_validator.py

REQUIRED_ID_COLS = ['UniversityID', 'Programme', 'ProgrammeClass', 'RoleID']
REQUIRED_MASTER_COLS = ['universityid', 'university', 'owner', 'gpzone']

def validate_departmental_dataframe(df):
    """
    Checks if the uploaded/loaded departmental dataframe has the required structure.
    Returns (is_valid: bool, message: str, stat_cols: list)
    """
    # 1. Check if the 4 ID columns exist
    missing_id_cols = [col for col in REQUIRED_ID_COLS if col not in df.columns]
    if missing_id_cols:
        return False, f"Missing required ID columns: {missing_id_cols}", []

    # 2. Identify the statistical columns (all columns except the 4 ID columns)
    stat_cols = [col for col in df.columns if col not in REQUIRED_ID_COLS]

    # 3. Check if we have the expected 80 statistical columns
    if len(stat_cols) != 80:
        return False, f"Expected 80 statistical columns, but found {len(stat_cols)}.", stat_cols

    return True, "Dataset structure is valid (84 columns verified).", stat_cols


def validate_master_dataframe(df):
    """
    Checks if the master university list has the 4 required columns.
    """
    # Standardize column names to lowercase just in case
    cols_lower = [c.strip().lower() for c in df.columns]
    missing = [col for col in REQUIRED_MASTER_COLS if col not in cols_lower]
    
    if missing:
        return False, f"Master list is missing columns: {missing}"
    
    return True, "Master list structure is valid."