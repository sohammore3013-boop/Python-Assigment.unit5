"""analysis.py - exploratory data analysis with Pandas."""
import pandas as pd

from config import GRADE_ORDER, MIN_ATTENDANCE, PASS_AVERAGE, SUBJECTS


def kpis(df):
    top = df.loc[df["average"].idxmax()]
    return {"total_students": int(len(df)), "average_marks": round(float(df["average"].mean()), 2),
            "median_marks": round(float(df["average"].median()), 2),
            "highest_scorer": f"{top['name']} ({top['student_id']})", "highest_average": float(top["average"]),
            "avg_attendance": round(float(df["attendance_pct"].mean()), 2),
            "below_75_attendance": int((df["attendance_pct"] < MIN_ATTENDANCE).sum()),
            "pass_rate": round(float((df["average"] >= PASS_AVERAGE).mean() * 100), 1)}


def subject_summary(df):
    s = df[SUBJECTS].agg(["mean", "median", "std", "min", "max"]).T.round(2)
    return s.sort_values("mean", ascending=False)


def grade_distribution(df):
    return df["grade"].value_counts().reindex(GRADE_ORDER, fill_value=0)


def toppers(df, n=5):
    return df.nlargest(n, "average")[["student_id", "name", "department", "semester", "average", "grade"]]


def needs_support(df):
    """Students with average < 50 OR attendance < 75 %, with the reason."""
    low = df[(df["average"] < PASS_AVERAGE) | (df["attendance_pct"] < MIN_ATTENDANCE)].copy()
    low["reason"] = low.apply(lambda r: " & ".join(
        x for x, flag in (("low marks", r["average"] < PASS_AVERAGE),
                          ("low attendance", r["attendance_pct"] < MIN_ATTENDANCE)) if flag), axis=1)
    return low.sort_values("average")[["student_id", "name", "department", "semester",
                                       "average", "attendance_pct", "reason"]]


def semester_performance(df):
    return df.groupby("semester").agg(students=("student_id", "count"), average=("average", "mean"),
                                      attendance=("attendance_pct", "mean")).round(2)


def semester_subject_trend(df):
    return df.groupby("semester")[SUBJECTS].mean().round(2)


def department_performance(df):
    return df.groupby("department").agg(students=("student_id", "count"), average=("average", "mean"),
                                        attendance=("attendance_pct", "mean")).round(2).sort_values("average", ascending=False)


def attendance_bands(df):
    bands = pd.cut(df["attendance_pct"], bins=[0, 60, 75, 90, 100.01], right=False,
                   labels=["<60%", "60-74%", "75-89%", "90-100%"])
    return bands.value_counts().sort_index()


def correlations(df):
    return df[SUBJECTS + ["attendance_pct", "average"]].corr().round(2)


def insights(df):
    """Plain-English findings generated from the data."""
    k, subj, sem, dept = kpis(df), subject_summary(df), semester_performance(df), department_performance(df)
    support = needs_support(df)
    corr = df["attendance_pct"].corr(df["average"])
    strength = "strong" if abs(corr) >= .5 else "moderate" if abs(corr) >= .3 else "weak"
    return [
        f"{k['total_students']} students; class average {k['average_marks']}, median {k['median_marks']}; pass rate {k['pass_rate']}%.",
        f"Highest scorer: {k['highest_scorer']} with an average of {k['highest_average']}.",
        f"Strongest subject: {subj.index[0]} (mean {subj['mean'].iloc[0]}); weakest: {subj.index[-1]} (mean {subj['mean'].iloc[-1]}).",
        f"Best semester: {int(sem['average'].idxmax())} (avg {sem['average'].max()}); lowest: {int(sem['average'].idxmin())} (avg {sem['average'].min()}).",
        f"Best department: {dept.index[0]} (avg {dept['average'].iloc[0]}); lowest: {dept.index[-1]} (avg {dept['average'].iloc[-1]}).",
        f"{len(support)} students ({len(support) / len(df):.0%}) need academic support (average < {PASS_AVERAGE} or attendance < {MIN_ATTENDANCE}%).",
        f"Attendance and marks show a {strength} positive relationship (r = {corr:.2f}).",
    ]


def export_reports(df, out_dir):
    """Write summary CSVs and a text report to out_dir."""
    import os
    os.makedirs(out_dir, exist_ok=True)
    subject_summary(df).to_csv(os.path.join(out_dir, "subject_summary.csv"))
    semester_performance(df).to_csv(os.path.join(out_dir, "semester_performance.csv"))
    department_performance(df).to_csv(os.path.join(out_dir, "department_performance.csv"))
    toppers(df, 10).to_csv(os.path.join(out_dir, "top_10_students.csv"), index=False)
    needs_support(df).to_csv(os.path.join(out_dir, "students_needing_support.csv"), index=False)
    path = os.path.join(out_dir, "summary_report.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("ACADEMIC PERFORMANCE SUMMARY\n" + "=" * 60 + "\n")
        f.write("\n".join(f"- {line}" for line in insights(df)))
        f.write("\n\nGRADE DISTRIBUTION\n" + grade_distribution(df).to_string())
        f.write("\n\nSUBJECT SUMMARY\n" + subject_summary(df).to_string())
        f.write("\n\nSEMESTER PERFORMANCE\n" + semester_performance(df).to_string())
        f.write("\n\nTOP 5 STUDENTS\n" + toppers(df).to_string(index=False) + "\n")
    return path
