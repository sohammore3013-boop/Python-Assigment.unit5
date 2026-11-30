# Exploratory Data Analysis Report
*(All numbers come from `outputs/summary_report.txt`; the dataset is synthetic - see dataset description.)*

## Performance summary
120 students, class average **70.11** (median 70.68, std 12.17). Pass rate (average ≥ 50) **95 %**. Highest scorer **Diya Nair (ECE, semester 4) - 96.90**; lowest average 44.76.

## Grade distribution
A+ 8 (7 %) · A 19 (16 %) · B 36 (30 %) · C 30 (25 %) · D 21 (18 %) · F 6 (5 %). B is the most common grade.

## Subject-wise averages
| Subject | Mean | Median | Std |
|---|---|---|---|
| English | 74.07 | 74.85 | 14.03 |
| Computer Science | 72.33 | 71.55 | 13.99 |
| Chemistry | 71.60 | 72.75 | 14.37 |
| Maths | 67.93 | 66.75 | 13.72 |
| Physics | 64.63 | 64.75 | 12.41 |
Physics is the weakest subject and has the lowest single mark (26.4).

## Semester and department trends
| Semester | Average | Attendance |
|---|---|---|
| 1 | 66.83 | 78.88 |
| 2 | 70.55 | 80.34 |
| 3 | 68.71 | 76.50 |
| 4 | **74.35** | 79.93 |
Semester 4 performed best. Semester 3 dipped below semester 2 overall (68.71 vs 70.55): Maths, Chemistry, English and Computer Science fell and Physics stayed flat (64.31). By department: CSE 73.26, ECE 71.16, CIVIL 71.01, MECH 65.25.

## Attendance
Mean attendance 78.91 %. Bands: < 60 % → 2 students, 60-74 % → 38, 75-89 % → 66, 90-100 % → 14. **40 students (33 %) are below the 75 % minimum.** Correlation between attendance and average marks: **r = 0.37** (moderate positive).

## Students requiring improvement
41 students (34 %): 35 for low attendance only, 1 for low marks only, 5 for both. Full list: `outputs/students_needing_support.csv`.

## Correlation heatmap
Subjects correlate strongly with each other (0.68-0.79) and with the average (0.85-0.91), meaning a student who does well in one subject usually does well in all. Attendance correlates weakly-to-moderately with each subject (0.29-0.38).

## Caution
Correlation is not causation, and because the data is simulated the department/semester gaps reflect parameters chosen in the generator.
