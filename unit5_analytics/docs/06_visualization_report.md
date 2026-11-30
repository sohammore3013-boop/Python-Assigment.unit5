# Data Visualization Report

12 charts are saved in `outputs/charts/` and 12 panels are combined into `outputs/dashboard.png`. Libraries: Matplotlib (figure layout, bars, pie, line) and Seaborn (box, histogram, heatmap, regression).

| Required chart type | Chart | Shows | Function (`src/dashboard.py`) |
|---|---|---|---|
| Count plot / bar | Grade distribution | Students per grade | `grade_count` |
| Pie chart | Grade share | Percentage per grade | `grade_pie` |
| Bar chart | Subject averages | Mean marks, ranked | `subject_bar` |
| Bar chart | Department averages | Mean per department | `department_bar` |
| Bar chart | Top 10 students | Student marks | `top_students_bar` |
| Box plot | Marks by subject | Spread, outliers | `subject_box` |
| Box plot | Averages by semester | Semester spread | `semester_box` |
| Histogram | Student averages / attendance | Distribution with mean and 75 % line | `marks_hist`, `attendance_hist` |
| Line graph | Semester trend | Subject means across semesters | `semester_line` |
| Heatmap | Correlation | Subject/attendance relationships | `correlation_heatmap` |
| Scatter + fit | Attendance vs marks | Relationship, regression line | `attendance_vs_marks` |

**Design choices:** consistent grade colours (green = high, red = fail); reference lines for the mean and the 75 % attendance minimum; value labels on bars; axes start at 0 for bar charts.
**Required visualisations covered:** grade distribution ✔ · subject performance ✔ · attendance comparison ✔ · student marks ✔ · class averages ✔ · semester trends ✔.
