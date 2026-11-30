# Testing Report - Unit 5

`python3 tests/test_unit5.py` → **18 tests, 18 passed** (also run with `-W error::FutureWarning`).

| Area | Tests | Method |
|---|---|---|
| NumPy statistics | 4 | Compared to hand calculations: marks 60,70,80,90 → mean 75, median 75, std √(500/3) = 12.91; attendance 45/50 → 90 %; matrix averages 70, 80, 75 |
| Cleaning | 4 | Hand-built 5-row table with one known problem per step; checks exact outputs (median fill 70 and 60, capped attendance 100 %, grade B for average 70); original input unchanged; grade cut-offs 90/89.99/…/49.99; missing-file error |
| Imported dataset | 8 | 123 raw rows, 3 duplicate ids; cleaned 120 rows, no missing values, marks in 0-100, unique ids; averages equal NumPy recomputation; KPIs equal manual values; grade counts sum to 120; support rule matches boolean expression |
| Outputs | 2 | 12 charts + dashboard PNG/HTML + summary report exist and are non-trivial in size; five summary CSVs exist |

**Manual verification:** the NumPy notebook (section 9) recomputes the first student's average by hand and asserts equality. The dashboard image was inspected visually; two defects found and fixed during development: bar-value labels appeared on only one bar per chart (Seaborn `hue` side effect) and the Top-10 names were clipped. Both were replaced with direct Matplotlib bars and wider spacing.
