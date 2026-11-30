"""Tests for Unit 5: imported data, statistics (vs manual calculation), cleaning, charts, reports."""
import math
import os
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import analysis as an
import clean_data as cd
import numpy_analysis as na
from config import CHART_DIR, CLEAN_CSV, OUT_DIR, RAW_CSV, SUBJECTS


class TestNumpyAgainstManualCalculation(unittest.TestCase):
    def test_describe(self):
        # marks 60,70,80,90: mean 75, median 75, sample variance = (225+25+25+225)/3 = 166.67
        s = na.describe_marks([60, 70, 80, 90])
        self.assertEqual((s["count"], s["mean"], s["median"], s["max"], s["min"]), (4, 75, 75, 90, 60))
        self.assertAlmostEqual(s["std"], math.sqrt(500 / 3))

    def test_nan_ignored_and_empty_rejected(self):
        self.assertEqual(na.describe_marks([50, np.nan, 70])["mean"], 60)
        with self.assertRaises(ValueError):
            na.describe_marks([np.nan])

    def test_attendance(self):
        np.testing.assert_array_equal(na.attendance_percentage([45, 30, 55], [50, 60, 50]), [90, 50, 100])
        with self.assertRaises(ValueError):
            na.attendance_percentage([1], [0])

    def test_matrix_helpers(self):
        m = [[60, 80], [70, 90], [50, 100]]
        np.testing.assert_allclose(na.student_averages(m), [70, 80, 75])
        self.assertEqual(na.subject_statistics(m, ["A", "B"])["A"]["mean"], 60)
        self.assertEqual(list(na.top_n([70, 80, 75], 2)), [1, 2])
        self.assertAlmostEqual(na.correlation([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertAlmostEqual(float(np.mean(na.z_scores([1, 2, 3]))), 0.0)


class TestCleaning(unittest.TestCase):
    def raw(self):
        return pd.DataFrame({
            "student_id": [1, 2, 2, 3, 4], "name": [" A ", "B", "B", "C", "D"],
            "department": ["cse", " CSE ", " CSE ", "CSE", "ECE"], "semester": [1, 1, 1, 1, 1],
            "Maths": [80, 60, 60, 150.0, 70], "Physics": [70, np.nan, np.nan, 50, 60],
            "Chemistry": [60, 60, 60, 60, 60], "English": [90, 90, 90, 90, 90],
            "Computer_Science": [50, 50, 50, 50, 50],
            "classes_attended": [40, 50, 50, 60, 30], "total_classes": [50, 50, 50, 50, 60]})

    def test_each_cleaning_step(self):
        df, log = cd.clean(self.raw())
        self.assertEqual(log["duplicates_removed"], 1)
        self.assertEqual(log["invalid_marks"]["Maths"], 1)
        self.assertEqual(log["attendance_capped"], 1)
        self.assertEqual(log["missing_marks_after_fill"], 0)
        self.assertEqual(list(df["department"]), ["CSE", "CSE", "CSE", "ECE"])
        self.assertEqual(df.loc[0, "name"], "A")
        # student 3's Maths (150) -> NaN -> median of CSE Maths (80, 60) = 70
        self.assertEqual(df.loc[df.student_id == 3, "Maths"].iloc[0], 70.0)
        # student 2's Physics (missing) -> median of CSE Physics (70, 50) = 60
        self.assertEqual(df.loc[df.student_id == 2, "Physics"].iloc[0], 60.0)
        # student 3 attended 60 > 50 -> capped to 50 -> 100 %
        self.assertEqual(df.loc[df.student_id == 3, "attendance_pct"].iloc[0], 100.0)
        # student 1 average = (80+70+60+90+50)/5 = 70 -> grade B ; attendance 40/50 = 80 %
        r = df.loc[df.student_id == 1].iloc[0]
        self.assertEqual((r["average"], r["grade"], r["attendance_pct"]), (70.0, "B", 80.0))

    def test_original_not_modified(self):
        raw = self.raw()
        before = raw.copy()
        cd.clean(raw)
        pd.testing.assert_frame_equal(raw, before)

    def test_grade_boundaries(self):
        g = cd.assign_grade(pd.Series([100, 90, 89.99, 80, 70, 60, 50, 49.99, 0]))
        self.assertEqual(list(g), ["A+", "A+", "A", "A", "B", "C", "D", "F", "F"])

    def test_missing_file_message(self):
        with self.assertRaises(FileNotFoundError):
            cd.load_raw("/nonexistent/file.csv")


class TestImportedAndCleanedDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = pd.read_csv(RAW_CSV)
        cls.df = cd.load_clean()

    def test_import_shapes(self):
        self.assertEqual(self.raw.shape, (123, 11))
        self.assertEqual(len(self.df), 120)
        self.assertEqual(self.raw["student_id"].duplicated().sum(), 3)

    def test_cleaned_data_is_valid(self):
        d = self.df
        self.assertEqual(int(d[SUBJECTS].isna().sum().sum()), 0)
        self.assertTrue(d[SUBJECTS].stack().between(0, 100).all())
        self.assertTrue(d["attendance_pct"].between(0, 100).all())
        self.assertTrue(d["student_id"].is_unique)
        self.assertEqual(set(d["department"]), {"CSE", "ECE", "MECH", "CIVIL"})

    def test_averages_match_manual_numpy_calculation(self):
        manual = np.round(np.mean(self.df[SUBJECTS].to_numpy(), axis=1), 2)
        np.testing.assert_allclose(self.df["average"], manual)

    def test_kpis_match_manual(self):
        k = an.kpis(self.df)
        self.assertEqual(k["total_students"], 120)
        self.assertAlmostEqual(k["average_marks"], round(self.df["average"].mean(), 2))
        top = self.df.loc[self.df["average"].to_numpy().argmax()]
        self.assertIn(str(top["student_id"]), k["highest_scorer"])
        self.assertEqual(k["below_75_attendance"], int((self.df["attendance_pct"] < 75).sum()))

    def test_grade_distribution_sums_to_total(self):
        self.assertEqual(int(an.grade_distribution(self.df).sum()), 120)
        self.assertEqual(int(an.semester_performance(self.df)["students"].sum()), 120)

    def test_needs_support_rule(self):
        s = an.needs_support(self.df)
        manual = ((self.df["average"] < 50) | (self.df["attendance_pct"] < 75)).sum()
        self.assertEqual(len(s), manual)
        self.assertTrue(s["reason"].str.len().gt(0).all())

    def test_subject_summary_sorted_and_correct(self):
        s = an.subject_summary(self.df)
        self.assertTrue(s["mean"].is_monotonic_decreasing)
        self.assertAlmostEqual(s.loc["Maths", "mean"], round(self.df["Maths"].mean(), 2))

    def test_insights_text(self):
        lines = an.insights(self.df)
        self.assertEqual(len(lines), 7)
        self.assertTrue(all(isinstance(x, str) and x for x in lines))


class TestOutputs(unittest.TestCase):
    def test_charts_and_dashboard_exist(self):
        charts = [f for f in os.listdir(CHART_DIR) if f.endswith(".png")]
        self.assertEqual(len(charts), 12)
        for f in charts + ["../dashboard.png", "../dashboard.html", "../summary_report.txt"]:
            self.assertGreater(os.path.getsize(os.path.join(CHART_DIR, f)), 1000, f)

    def test_exports_exist(self):
        for name in ("subject_summary.csv", "semester_performance.csv", "department_performance.csv",
                     "top_10_students.csv", "students_needing_support.csv"):
            self.assertTrue(os.path.exists(os.path.join(OUT_DIR, name)), name)


if __name__ == "__main__":
    unittest.main(verbosity=1)
