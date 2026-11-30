"""config.py - shared paths and constants for the analytics project."""
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_CSV = os.path.join(BASE, "data", "students_raw.csv")
CLEAN_CSV = os.path.join(BASE, "data", "students_cleaned.csv")
OUT_DIR = os.path.join(BASE, "outputs")
CHART_DIR = os.path.join(OUT_DIR, "charts")
DOC_DIR = os.path.join(BASE, "docs")

SUBJECTS = ["Maths", "Physics", "Chemistry", "English", "Computer_Science"]
GRADE_ORDER = ["A+", "A", "B", "C", "D", "F"]
PASS_AVERAGE = 50        # average below this -> needs support
MIN_ATTENDANCE = 75      # attendance % below this -> needs support
