"""Builds the two .ipynb notebooks AND executes every cell, embedding the real
outputs (text, tables and charts) so they display on GitHub without re-running.
Run:  python3 build_notebooks.py   (from this folder)
"""
import ast
import base64
import contextlib
import io
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(True)}


def run_cell(cell, ns, counter):
    src = "".join(cell["source"])
    buf, outputs = io.StringIO(), []
    tree = ast.parse(src)
    last = None
    if tree.body and isinstance(tree.body[-1], ast.Expr):
        last = ast.Expression(tree.body.pop().value)
    with contextlib.redirect_stdout(buf):
        exec(compile(tree, "<cell>", "exec"), ns)
        value = eval(compile(last, "<cell>", "eval"), ns) if last else None
    if buf.getvalue():
        outputs.append({"output_type": "stream", "name": "stdout", "text": buf.getvalue().splitlines(True)})
    if value is not None:
        outputs.append({"output_type": "execute_result", "execution_count": counter, "metadata": {},
                        "data": {"text/plain": repr(value).splitlines(True)}})
    for num in plt.get_fignums():
        fig = plt.figure(num)
        img = io.BytesIO()
        fig.savefig(img, format="png", dpi=90, bbox_inches="tight")
        outputs.append({"output_type": "display_data", "metadata": {},
                        "data": {"image/png": base64.b64encode(img.getvalue()).decode(), "text/plain": ["<Figure>"]}})
    plt.close("all")
    cell["outputs"], cell["execution_count"] = outputs, counter


def build(name, cells):
    ns, n = {"__name__": "__notebook__"}, 0
    for c in cells:
        if c["cell_type"] == "code":
            n += 1
            run_cell(c, ns, n)
    nb = {"cells": cells, "nbformat": 4, "nbformat_minor": 4,
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python"}}}
    with open(name, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1)
    print("built", name, f"({n} code cells)")


# ======================= NumPy notebook =======================
numpy_cells = [
 md("# NumPy Analysis Notebook\n**Student Record and Academic Management System - Academic Performance Analytics**\n\nThis notebook uses **NumPy only for the calculations** (Pandas is used just to read the CSV). Dataset: `data/students_cleaned.csv` (120 synthetic students, 5 subjects)."),
 code("""
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../src")
from config import SUBJECTS

df = pd.read_csv("../data/students_cleaned.csv")
marks = df[SUBJECTS].to_numpy()            # 2-D array: students x subjects
names = df["name"].to_numpy()
attended = df["classes_attended"].to_numpy()
total = df["total_classes"].to_numpy()
print("marks matrix shape:", marks.shape, "| dtype:", marks.dtype)
marks[:3]
"""),
 md("## 1. Mean, median, maximum, minimum, standard deviation - per subject (`axis=0`)"),
 code("""
stats = {
    "Mean":   np.mean(marks, axis=0),
    "Median": np.median(marks, axis=0),
    "Max":    np.max(marks, axis=0),
    "Min":    np.min(marks, axis=0),
    "Std":    np.std(marks, axis=0, ddof=1),   # sample standard deviation
}
print(f"{'':8}" + "".join(f"{s:>18}" for s in SUBJECTS))
for label, values in stats.items():
    print(f"{label:<8}" + "".join(f"{v:>18.2f}" for v in values))
"""),
 md("## 2. Student averages (`axis=1`), class average and topper"),
 code("""
averages = np.mean(marks, axis=1)
print("Class average       :", round(averages.mean(), 2))
print("Class median        :", round(np.median(averages), 2))
print("Std deviation       :", round(averages.std(ddof=1), 2))
best = averages.argmax()
print(f"Highest scorer      : {names[best]} ({averages[best]:.2f})")
worst = averages.argmin()
print(f"Lowest scorer       : {names[worst]} ({averages[worst]:.2f})")
"""),
 md("## 3. Top 5 students with `argsort`"),
 code("""
top5 = np.argsort(-averages)[:5]
for rank, i in enumerate(top5, 1):
    print(rank, names[i], round(averages[i], 2))
"""),
 md("## 4. Attendance percentage (vectorised)"),
 code("""
attendance_pct = np.round(100 * attended / total, 2)
print("Mean attendance      :", attendance_pct.mean().round(2), "%")
print("Min / Max attendance :", attendance_pct.min(), "/", attendance_pct.max())
low = attendance_pct < 75
print("Students below 75%   :", low.sum())
"""),
 md("## 5. Boolean masks: students who may need support"),
 code("""
at_risk = (averages < 50) | (attendance_pct < 75)
print("Students needing support:", at_risk.sum(), "of", len(averages))
print("  low marks only        :", ((averages < 50) & ~low).sum())
print("  low attendance only   :", (~(averages < 50) & low).sum())
print("  both                  :", ((averages < 50) & low).sum())
"""),
 md("## 6. Standardised scores (z-scores) - unusually high/low performers"),
 code("""
z = (averages - averages.mean()) / averages.std(ddof=1)
print("Students with z > +1.5 :", names[z > 1.5].tolist())
print("Students with z < -1.5 :", names[z < -1.5].tolist())
"""),
 md("## 7. Correlation between attendance and marks"),
 code("""
r = np.corrcoef(attendance_pct, averages)[0, 1]
print(f"Pearson r (attendance vs average) = {r:.3f}")
print("Subject correlation matrix (rounded):")
np.corrcoef(marks, rowvar=False).round(2)
"""),
 md("## 8. Grade distribution with `np.histogram` and `np.digitize`"),
 code("""
bins = [0, 50, 60, 70, 80, 90, 100.01]
counts, _ = np.histogram(averages, bins=bins)
for label, c in zip(["F", "D", "C", "B", "A", "A+"], counts):
    print(f"{label:>2}: {c}")
print("Total:", counts.sum())
"""),
 md("## 9. Manual verification (testing)\nThe first student's average is recomputed by hand from the raw row."),
 code("""
row = marks[0]
manual = (row[0] + row[1] + row[2] + row[3] + row[4]) / 5
print("Marks:", row, "-> by hand:", round(manual, 2), "| NumPy:", round(averages[0], 2))
assert abs(manual - averages[0]) < 1e-9
print("Verified")
"""),
 md("## 10. Visualisation"),
 code("""
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
ax[0].bar([s.replace("_", " ") for s in SUBJECTS], stats["Mean"], yerr=stats["Std"], capsize=4, color="#3b6fb6")
ax[0].set(title="Mean marks per subject (error bar = std)", ylabel="Marks", ylim=(0, 100))
ax[0].tick_params(axis="x", rotation=20)
ax[1].hist(averages, bins=12, color="#7a5fb0", edgecolor="white")
ax[1].axvline(averages.mean(), color="red", ls="--")
ax[1].set(title="Distribution of student averages", xlabel="Average", ylabel="Students")
plt.tight_layout()
"""),
]

# ======================= Pandas notebook =======================
pandas_cells = [
 md("# Pandas Analysis Notebook\n**Student Record and Academic Management System - Academic Performance Analytics**\n\nImport -> inspect -> clean -> filter/sort/group/aggregate -> grades and attendance -> exploratory analysis -> visualisation."),
 code("""
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
sys.path.insert(0, "../src")
import clean_data as cd
import analysis as an
from config import SUBJECTS, GRADE_ORDER
sns.set_theme(style="whitegrid")

raw = pd.read_csv("../data/students_raw.csv")
raw.head()
"""),
 md("## 1. Data inspection"),
 code("""
print("Shape:", raw.shape)
raw.info()
"""),
 code("""
print("Missing values per column:")
print(raw.isna().sum()[raw.isna().sum() > 0])
print("\\nDuplicate rows:", raw.duplicated().sum())
print("Duplicate student_ids:", raw["student_id"].duplicated().sum())
print("\\nDepartment labels as stored:", sorted(raw["department"].unique()))
raw[SUBJECTS].describe().round(1)
"""),
 md("Findings: duplicate rows, missing marks, a Maths minimum below 0 / maximum above 100, inconsistent department labels (`cse`, `' ECE '`) and padded names."),
 md("## 2. Data cleaning"),
 code("""
df, log = cd.clean(raw)
for k, v in log.items():
    print(f"{k:<28}{v}")
"""),
 code("""
print("Missing values after cleaning:", int(df.isna().sum().sum()))
print("Department labels:", sorted(df["department"].unique()))
df.head()
"""),
 md("## 3. Filtering and sorting"),
 code("""
cse_sem4 = df[(df["department"] == "CSE") & (df["semester"] == 4)]
print("CSE students in semester 4:", len(cse_sem4))
high = df[df["average"] >= 85].sort_values("average", ascending=False)
print("Students with average >= 85:", len(high))
high[["student_id", "name", "department", "average", "grade"]].head()
"""),
 md("## 4. Grouping and aggregation"),
 code("""
df.groupby("department").agg(students=("student_id", "count"),
                            avg_marks=("average", "mean"),
                            best=("average", "max"),
                            avg_attendance=("attendance_pct", "mean")).round(2)
"""),
 code("""
an.semester_performance(df)
"""),
 md("## 5. Grade calculation"),
 code("""
print(df["grade"].value_counts().reindex(GRADE_ORDER))
pd.crosstab(df["department"], df["grade"])
"""),
 md("## 6. Subject performance analysis"),
 code("""
an.subject_summary(df)
"""),
 code("""
an.semester_subject_trend(df)
"""),
 md("## 7. Attendance analysis"),
 code("""
print(df["attendance_pct"].describe().round(2))
print()
an.attendance_bands(df)
"""),
 code("""
print("Correlation attendance vs average:", round(df["attendance_pct"].corr(df["average"]), 3))
df.groupby(pd.cut(df["attendance_pct"], [0, 75, 90, 100.01], right=False, labels=["<75%", "75-89%", "90%+"]),
           observed=True)["average"].agg(["count", "mean"]).round(2)
"""),
 md("## 8. Exploratory data analysis - answering the project questions"),
 code("""
print("Q1. Which students scored the highest marks?")
print(an.toppers(df).to_string(index=False))
print("\\nQ2. Class average:", round(df["average"].mean(), 2))
subj = an.subject_summary(df)
print("Q3. Highest-average subject:", subj.index[0], round(subj['mean'].iloc[0], 2))
support = an.needs_support(df)
print("Q4. Students needing support:", len(support))
print(support.head(8).to_string(index=False))
"""),
 code("""
print("Q5. Grade distribution")
print(an.grade_distribution(df).to_string())
print("\\nQ6. Attendance bands")
print(an.attendance_bands(df).to_string())
sem = an.semester_performance(df)
print("\\nQ7. Best semester:", int(sem['average'].idxmax()), "with average", sem['average'].max())
"""),
 code("""
for line in an.insights(df):
    print("-", line)
"""),
 md("## 9. Visualisation with Matplotlib and Seaborn"),
 code("""
fig, axes = plt.subplots(2, 2, figsize=(13, 9))
sns.countplot(data=df, x="grade", order=GRADE_ORDER, ax=axes[0, 0], color="#4c8bc9")
axes[0, 0].set_title("Grade distribution (count plot)")
long = df.melt(value_vars=SUBJECTS, var_name="Subject", value_name="Marks")
sns.boxplot(data=long, x="Subject", y="Marks", ax=axes[0, 1], color="#9ccc9c")
axes[0, 1].set_title("Marks by subject (box plot)")
axes[0, 1].tick_params(axis="x", rotation=20)
sns.histplot(df["average"], bins=12, kde=True, ax=axes[1, 0], color="#7a5fb0")
axes[1, 0].set_title("Average marks (histogram)")
sem_trend = an.semester_subject_trend(df)
sem_trend.mean(axis=1).plot(marker="o", ax=axes[1, 1])
axes[1, 1].set(title="Overall semester trend (line graph)", xlabel="Semester", ylabel="Mean marks")
axes[1, 1].set_xticks(list(sem_trend.index))
plt.tight_layout()
"""),
 code("""
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
grades = df["grade"].value_counts().reindex(GRADE_ORDER)
axes[0].pie(grades, labels=grades.index, autopct="%1.0f%%", startangle=90, counterclock=False)
axes[0].set_title("Grade share (pie chart)")
sns.heatmap(df[SUBJECTS + ["attendance_pct", "average"]].corr(), annot=True, fmt=".2f", cmap="coolwarm", ax=axes[1])
axes[1].set_title("Correlation heatmap")
plt.tight_layout()
"""),
 md("## 10. Export\nThe full dashboard is produced by `src/main.py` (see `outputs/dashboard.png` and `outputs/dashboard.html`)."),
 code("""
df.to_csv("../data/students_cleaned.csv", index=False)
print("Cleaned dataset saved:", df.shape)
"""),
]

if __name__ == "__main__":
    build("01_numpy_analysis.ipynb", numpy_cells)
    build("02_pandas_analysis.ipynb", pandas_cells)
