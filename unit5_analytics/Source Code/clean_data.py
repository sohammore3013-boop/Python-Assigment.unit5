"""clean_data.py - data inspection and cleaning with Pandas."""
import pandas as pd

from config import CLEAN_CSV, GRADE_ORDER, RAW_CSV, SUBJECTS


def load_raw(path=RAW_CSV):
    """Read the raw CSV. Raises FileNotFoundError with a helpful message."""
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        raise FileNotFoundError(f"{path} not found - run generate_dataset.py first") from None


def assign_grade(average):
    """Vectorised grade assignment (A+ >= 90 ... F < 50)."""
    return pd.cut(average, bins=[float("-inf"), 50, 60, 70, 80, 90, float("inf")],
                  labels=["F", "D", "C", "B", "A", "A+"], right=False)


def clean(raw):
    """Return (cleaned_dataframe, log_dict). Every step is counted for the cleaning report."""
    log = {"rows_raw": len(raw)}
    df = raw.copy()

    # 1. standardise text
    before = (df["department"].astype(str) != df["department"].astype(str).str.strip().str.upper()).sum() \
        + (df["name"] != df["name"].str.strip()).sum()
    df["department"] = df["department"].str.strip().str.upper()
    df["name"] = df["name"].str.strip()
    log["text_fixed"] = int(before)

    # 2. duplicates (same student_id)
    n = len(df)
    df = df.drop_duplicates(subset="student_id", keep="first")
    log["duplicates_removed"] = n - len(df)

    # 3. impossible marks -> missing
    invalid = {s: int(((df[s] < 0) | (df[s] > 100)).sum()) for s in SUBJECTS}
    for s in SUBJECTS:
        df[s] = df[s].where(df[s].between(0, 100))
    log["invalid_marks"] = invalid

    # 4. missing marks -> median of the same subject within the department
    log["missing_marks_before_fill"] = {s: int(df[s].isna().sum()) for s in SUBJECTS}
    for s in SUBJECTS:
        df[s] = df[s].fillna(df.groupby("department")[s].transform("median"))
    log["missing_marks_after_fill"] = int(df[SUBJECTS].isna().sum().sum())

    # 5. attendance cannot exceed classes held
    bad = df["classes_attended"] > df["total_classes"]
    log["attendance_capped"] = int(bad.sum())
    df.loc[bad, "classes_attended"] = df.loc[bad, "total_classes"]

    # 6. derived columns
    df["total_marks"] = df[SUBJECTS].sum(axis=1).round(1)
    df["average"] = df[SUBJECTS].mean(axis=1).round(2)
    df["grade"] = pd.Categorical(assign_grade(df["average"]).astype(str), categories=GRADE_ORDER, ordered=True)
    df["attendance_pct"] = (100 * df["classes_attended"] / df["total_classes"]).round(2)

    df = df.sort_values("student_id").reset_index(drop=True)
    log["rows_clean"] = len(df)
    return df, log


def save_clean(df, path=CLEAN_CSV):
    df.to_csv(path, index=False)
    return path


def inspect(df):
    """Text summary used in the data-inspection step."""
    return {"shape": df.shape, "missing": df.isna().sum().to_dict(),
            "duplicates": int(df.duplicated().sum()), "dtypes": df.dtypes.astype(str).to_dict()}


def load_clean(path=CLEAN_CSV):
    """Load the cleaned CSV and restore the ordered 'grade' category."""
    df = pd.read_csv(path)
    df["grade"] = pd.Categorical(df["grade"], categories=GRADE_ORDER, ordered=True)
    return df
