# Dashboard Guide and User Manual

## What the dashboard shows
| Area | Content |
|---|---|
| Top tiles | Total students · Average marks · Highest scorer · Average attendance and number below 75 % |
| Row 1 | Grade distribution · Grade share · Subject averages · Department averages |
| Row 2 | Semester trend · Subject box plots · Average-marks histogram · Attendance histogram |
| Row 3 | Attendance vs marks · Correlation heatmap · Top 10 students · Semester box plots |
| Bottom | Seven auto-generated academic insights |

`outputs/dashboard.png` - static image for reports/slides. `outputs/dashboard.html` - responsive page (open in any browser; it also shows pass rate and all 12 charts).

## How to run
1. Install Python 3.12 (the version used for development) and the libraries: `pip install -r requirements.txt`.
2. `cd unit5_analytics && python3 src/main.py`.
3. Open `outputs/dashboard.html` or `outputs/dashboard.png`. Read `outputs/summary_report.txt` for the text summary and the CSV files for detailed tables.

## Using your own data
Save a CSV as `data/students_raw.csv` with columns `student_id, name, department, semester, Maths, Physics, Chemistry, English, Computer_Science, classes_attended, total_classes` (edit `SUBJECTS` in `src/config.py` to change subjects), then run `main.py`. The cleaning step fixes text case/padding, duplicates, out-of-range marks, missing marks and impossible attendance, and writes `docs/03_data_cleaning_report.md` for your file.

## Reading the results
* **Students needing support** = average below 50 or attendance below 75 %; the `reason` column says which.
* The red dashed line in attendance charts marks the 75 % minimum.

## Troubleshooting
| Message | Fix |
|---|---|
| `students_raw.csv not found - run generate_dataset.py first` | Run `python3 src/generate_dataset.py` or add your CSV |
| `ModuleNotFoundError` | Install the libraries in `requirements.txt` |
| Empty charts | Check that marks columns are numeric |
