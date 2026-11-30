# NumPy and Pandas Implementation

## NumPy (`src/numpy_analysis.py`, `notebooks/01_numpy_analysis.ipynb`)
| Task | NumPy tool |
|---|---|
| Mean / median / max / min | `np.mean`, `np.median`, `np.max`, `np.min` (`axis=0` per subject, `axis=1` per student) |
| Standard deviation | `np.std(..., ddof=1)` (sample) |
| Attendance % | vectorised `100 * attended / total` with `np.minimum` cap |
| Top N | `np.argsort(-values)[:n]` |
| At-risk students | boolean masks `(avg < 50) | (att < 75)` |
| Outliers | z-scores |
| Relationships | `np.corrcoef` |
| Distribution | `np.histogram` |
Missing values are ignored in `describe_marks`; empty input raises `ValueError`.

## Pandas (`src/clean_data.py`, `src/analysis.py`, `notebooks/02_pandas_analysis.ipynb`)
| Task | Pandas tool |
|---|---|
| Import / inspect | `read_csv`, `info`, `isna().sum()`, `duplicated()`, `describe()` |
| Cleaning | `str.strip/upper`, `drop_duplicates`, `Series.where(between)`, `fillna(groupby.transform('median'))` |
| Filtering / sorting | boolean indexing, `sort_values`, `nlargest` |
| Grouping / aggregation | `groupby(...).agg(...)` by department, semester |
| Grade calculation | `pd.cut` into an ordered `Categorical` |
| Attendance analysis | derived `attendance_pct`, banding with `pd.cut`, `corr` |
| Subject performance | `df[SUBJECTS].agg([...])`, `melt` for plotting |
