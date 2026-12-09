# Verification

**Reference cell.** 100 km grid, cell 786, 15 April 2019, 14:00–15:00 UTC:

| Source | Distinct aircraft | Endpoint events |
|---|---:|---:|
| `europe_cell_hours.parquet` | 42 | 45 |
| Recount from `cleaned_positions.csv` | 42 | 45 |

**Cleaning.** The two input files have 3,218,007 flight rows, which give 6,436,014 candidate endpoints. Removed:

| Reason | Endpoints |
|---|---:|
| Invalid coordinates | 103 |
| Ambiguous coordinates | 834 |
| Coincident records | 421 |

Kept: 6,434,656 endpoints in 6,237,193 segments. The largest gap inside a segment is 900 s.

| Year | Cleaned | Outside April | Global April | Outside region | Europe April |
|---|---:|---:|---:|---:|---:|
| 2019 | 4,749,277 | 5,439 | 4,743,838 | 3,460,578 | 1,283,260 |
| 2020 | 1,685,379 | 2,389 | 1,682,990 | 1,514,014 | 168,976 |

**Tables.**
- All 783,901 cell-hour rows match exactly one of the 6,048 cell rows.
- On every grid and in every one of the 1,440 hours, cell event totals equal the regional total.
- Regional distinct-aircraft counts were reproduced from the cleaned CSV.
- The fleet join keeps all 635,744 eligible pairs. 127,304 of them have no type code.

**How to rerun.** Run `python scripts/verify_exports.py` for the table checks. Add `--check-cleaned` to also recount from the cleaned CSV.

**Tested on.** Linux, Python 3.12, pandas 2.2.3. Not tested on Colab.

## Refactor check (src/)

After the cleaning and grid functions moved to `src/cleaning.py` and `src/analysis.py`, notebooks 02 and 03 were re-run from scratch in a separate folder:
- `trajectory_summary.csv` and `cleaning_report.csv` are byte-identical.
- `cleaned_positions.csv` has the same rows and values; only the last digits of some floats differ (relative difference < 4 × 10⁻⁹, from the pandas CSV writer).
- All files in `outputs/analysis_outputs/` written by notebook 03 are byte-identical.

The altitude-band tables of notebook 05 add up to `europe_cell_hours.parquet` and `europe_hours.csv` on every grid and hour (checked in the notebook and by `scripts/verify_exports.py`).

## Seasonal baseline (notebook 06)

- All eight monthly flight lists match their Zenodo MD5 checksums (checked in the notebook).
- `src/baseline.py` recounts the April files with the cleaning rules of notebook 02 and the rectangle of notebook 03. Its daily endpoint events and distinct aircraft are identical to `outputs/analysis_outputs/europe_daily.csv` for all 60 April days, and its mean hourly distinct aircraft equals the mean of `europe_hours.csv` (1,651.49 and 200.77). The notebook asserts this on every run.
- Backtest: refitted without February 2020, the model predicts that month with a mean absolute daily error of 3.7 % and 27 of 29 days inside the 95 % interval.
