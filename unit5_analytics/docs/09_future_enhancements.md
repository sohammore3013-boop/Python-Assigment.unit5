# Future Enhancement Plan
1. **Connect to the Unit 3/4 system:** export records from `CSVStorage` directly into the analytics pipeline.
2. **Interactive dashboard:** Streamlit or Plotly Dash with filters for semester, department and subject.
3. **Predictive analytics:** simple regression/classification to flag at-risk students earlier (e.g. from attendance and first-test marks).
4. **Longitudinal tracking:** one row per student per semester to follow individual progress.
5. **Automated reports:** per-student PDF reports and scheduled e-mail summaries.
6. **Richer data:** assignments, internal vs external exams, teacher/course information.
7. **Data validation layer:** schema checks (e.g. pandera) and unit-tested cleaning rules for every new data source.
8. **Fairness review:** check that "needs support" rules do not unfairly target a group before using them for decisions.
