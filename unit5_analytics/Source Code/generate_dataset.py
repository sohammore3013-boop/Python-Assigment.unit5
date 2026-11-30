"""generate_dataset.py - create a reproducible synthetic student dataset with
realistic data-quality problems (duplicates, missing values, invalid marks,
inconsistent text, impossible attendance) for the cleaning exercise.

NOTE: the data is synthetic (seed 42). It is NOT real student data.
"""
import os

import numpy as np
import pandas as pd

from config import RAW_CSV, SUBJECTS

FIRST = ["Aarav", "Diya", "Ishaan", "Meera", "Rohan", "Sneha", "Kabir", "Ananya", "Vikram", "Priya",
         "Arjun", "Kavya", "Rahul", "Neha", "Siddharth", "Tara", "Aditya", "Riya", "Karan", "Pooja"]
LAST = ["Sharma", "Patil", "Deshmukh", "Iyer", "Nair", "Singh", "Kulkarni", "Reddy", "Joshi", "Mehta"]
DEPTS = {"CSE": 4, "ECE": 0, "MECH": -3, "CIVIL": -2}      # department effect on marks
SUBJECT_MEAN = {"Maths": 68, "Physics": 64, "Chemistry": 70, "English": 74, "Computer_Science": 72}
SEM_EFFECT = {1: -3, 2: 0, 3: 2, 4: 5}                      # later semesters do a bit better


def generate(seed=42, per_semester=30):
    rng = np.random.default_rng(seed)
    rows, sid = [], 1000
    for sem in (1, 2, 3, 4):
        for _ in range(per_semester):
            sid += 1
            dept = rng.choice(list(DEPTS))
            ability = rng.normal(0, 12)                       # student's overall ability
            marks = {s: float(np.clip(SUBJECT_MEAN[s] + DEPTS[dept] + SEM_EFFECT[sem]
                                      + ability + rng.normal(0, 7), 0, 100)) for s in SUBJECTS}
            total = int(rng.integers(55, 66))
            att_rate = np.clip(0.80 + 0.004 * ability + rng.normal(0, 0.08), 0.35, 1.0)
            rows.append({"student_id": sid, "name": f"{rng.choice(FIRST)} {rng.choice(LAST)}",
                         "department": dept, "semester": sem,
                         **{s: round(m, 1) for s, m in marks.items()},
                         "classes_attended": int(round(att_rate * total)), "total_classes": total})
    df = pd.DataFrame(rows)

    # ---- inject data-quality problems ----
    for idx, subj in zip(rng.choice(len(df), 6, replace=False), rng.choice(SUBJECTS, 6)):
        df.loc[idx, subj] = np.nan                                      # 6 missing marks
    for idx, val in zip(rng.choice(len(df), 3, replace=False), (105.0, -3.0, 250.0)):
        df.loc[idx, "Maths"] = val                                      # 3 impossible marks
    for idx in rng.choice(len(df), 8, replace=False):                   # messy text
        df.loc[idx, "department"] = rng.choice([df.loc[idx, "department"].lower(),
                                                f" {df.loc[idx, 'department']} "])
    for idx in rng.choice(len(df), 4, replace=False):
        df.loc[idx, "name"] = f"  {df.loc[idx, 'name']} "
    for idx in rng.choice(len(df), 2, replace=False):                   # attended > total
        df.loc[idx, "classes_attended"] = df.loc[idx, "total_classes"] + 3
    dupes = df.sample(3, random_state=seed)
    df = pd.concat([df, dupes], ignore_index=True)                      # 3 duplicate rows
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


if __name__ == "__main__":
    os.makedirs(os.path.dirname(RAW_CSV), exist_ok=True)
    data = generate()
    data.to_csv(RAW_CSV, index=False)
    print(f"Wrote {len(data)} rows to {RAW_CSV}")
