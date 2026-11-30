# Analysis Methodology, Algorithms, Flowcharts and Pseudocode

**Workflow:** Revisit system → analytical questions → algorithms → flowcharts → pseudocode → NumPy → Pandas → EDA → visualisation → dashboard → testing → documentation.

## Analytical questions and where they are answered
| Question | Function | Result (this dataset) |
|---|---|---|
| Highest marks? | `analysis.toppers` | Diya Nair 96.90 |
| Class average? | `analysis.kpis` | 70.11 |
| Best subject? | `analysis.subject_summary` | English 74.07 |
| Students needing support? | `analysis.needs_support` | 41 |
| Grade distribution? | `analysis.grade_distribution` | A+ 8, A 19, B 36, C 30, D 21, F 6 |
| Attendance distribution? | `analysis.attendance_bands` | <60 %: 2, 60-74 %: 38, 75-89 %: 66, 90+ %: 14 |
| Best semester? | `analysis.semester_performance` | Semester 4 (74.35) |

## Algorithms
1. **Read records:** open CSV → if missing, report error → parse into table.
2. **Calculate averages:** for each student, mean of 5 subjects; class average = mean of student averages.
3. **Identify toppers:** sort by average descending, take first N.
4. **Grade distribution:** assign a grade to each average with cut-offs; count per grade.
5. **Attendance analysis:** percentage = attended / held × 100; band the values; flag < 75 %.
6. **Subject-wise performance:** mean/median/std/min/max per subject; rank by mean.
7. **Summary report:** collect KPIs and insights, write text and CSV files.

## Flowcharts
### Importing datasets and data cleaning
```mermaid
flowchart TD
    A([Start]) --> B{CSV exists?}
    B -- No --> X[/Error: run generator/] --> Z([End])
    B -- Yes --> C[Read CSV into DataFrame]
    C --> D[Inspect: shape, nulls, duplicates]
    D --> E[Strip and upper-case text]
    E --> F[Drop duplicate student_id]
    F --> G[Marks outside 0-100 become missing]
    G --> H[Fill missing with department median]
    H --> I[Cap attended at classes held]
    I --> J[Compute total, average, grade, attendance %]
    J --> K[/Save cleaned CSV/] --> Z
```
### Marks calculation and grade assignment
```mermaid
flowchart TD
    A([Start]) --> B[For each student: average = mean of 5 subjects]
    B --> C{average >= 90?}
    C -- Yes --> G1[A+]
    C -- No --> D{>= 80?}
    D -- Yes --> G2[A]
    D -- No --> E{>= 70?}
    E -- Yes --> G3[B]
    E -- No --> F{>= 60?}
    F -- Yes --> G4[C]
    F -- No --> H{>= 50?}
    H -- Yes --> G5[D]
    H -- No --> G6[F]
```
### Performance analysis and dashboard generation
```mermaid
flowchart TD
    A([Cleaned data]) --> B[KPIs: total, mean, top scorer, attendance]
    A --> C[Group by subject / semester / department]
    A --> D[Grade and attendance distributions]
    A --> E[Flag students needing support]
    B --> F[Insight text]
    C --> F
    D --> F
    E --> F
    C --> G[Draw 12 charts]
    D --> G
    F --> H[Compose dashboard PNG and HTML]
    G --> H
    H --> I[/Export reports and CSVs/]
```

## Pseudocode
```
READ CSV
    TRY df ← read_csv(path) CATCH FileNotFound → report error, STOP

COMPUTE CLASS STATISTICS
    FOR EACH subject: mean, median, std, min, max
    average[i] ← mean(marks of student i)
    class_average ← mean(average)

IDENTIFY HIGH PERFORMERS
    sorted ← sort students by average DESC
    RETURN first N

CREATE VISUALISATIONS
    FOR EACH chart_function IN charts
        create figure; chart_function(df, axes); save PNG
    compose dashboard grid: KPI tiles + chart axes + insight text

EXPORT REPORTS
    write subject/semester/department summaries to CSV
    write insights + tables to summary_report.txt
```
