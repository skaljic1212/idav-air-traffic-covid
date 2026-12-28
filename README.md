# CoSky

**CoSky** (COVID-19 + sky) is our IDAV project on air traffic over Europe in April 2019 vs April 2020, using the OpenSky COVID-19 flight lists.

## Start here

- **Report:** `report/REPORT.pdf` (source: `report/REPORT.md`): introduction, related work, dataset analysis, models, implementation, results, discussion, future work and conclusion, with every figure analysed.
- **Presentation:** `presentation/IDAV_presentation.pptx` (10 slides, 7½ minutes, four presenters; spoken text in the speaker notes), defence script `presentation/DEMO_SCRIPT.md`, dashboard demo video `presentation/dashboard_demo.webm`.
- **Dashboard (CoSky):** open `dashboard/index.html` in a browser. It needs no installation or server. See `dashboard/README.md` for how to rebuild it.
- **Main result:** recorded air traffic over Europe fell by 86.8 % (95 % CI 85.9–87.8 %) from April 2019 to April 2020; EUROCONTROL reports −88.2 %. Against a seasonal baseline model of the traffic expected without COVID-19, the drop is 87.6 % (95 % CI 86.6–88.5 %), starting on 11 March 2020 (notebook 06).

**Scope:** Europe only. OpenSky's volunteer receivers are densest in Europe, EUROCONTROL gives an official benchmark to check against, and European lockdowns started in the same week, so April 2020 is one clear lockdown month. See `report/REPORT.md`, Section 3.1, *Why only Europe*.

The CoSky plane icon is by Freepik from [flaticon.com](https://www.flaticon.com).

## Getting the data

The data (2.5 GB) is not in Git. Download it from the team Google Drive and place the files in the matching folders:

| Folder | Contents | Link |
|---|---|---|
| `data/raw/` | 8 files, 1.2 GB (OpenSky flight lists, metadata) | [Google Drive – raw](https://drive.google.com/drive/folders/1n-WiUFcbWY5O__xUL7_wa4SsldAlPBix?usp=sharing) |
| `data/processed/` | 3 files, 1.3 GB (cleaned data) | [Google Drive – processed](https://drive.google.com/drive/folders/1I5cKyI3OklRVfSEIclbCBTXpBI0EAVE4?usp=sharing) |

The raw files are also available from [Zenodo 4601479](https://zenodo.org/records/4601479). File names and sizes are listed in `data/README.md`. Everything except rerunning notebooks 02–05 works without the data (all results are already in `outputs/`).

## Folder layout

```
README.md                  this file
requirements.txt / .lock   Python packages (pinned versions in .lock)
notebooks/                 02–06: cleaning, analysis, regional studies, evaluation, statistics, seasonal baseline
src/                       shared code: cleaning rules, grid functions, baseline model
outputs/                   everything the notebooks write
  analysis_outputs/          notebook 03 (+ altitude/coverage tables from 05): main tables used by the dashboard
  regional_studies/          notebook 03b
  evaluation/                notebook 04
  statistics/                notebook 05
  seasonal_baseline/         notebook 06
dashboard/                 index.html (open in a browser) and its build scripts
report/                    REPORT.pdf, REPORT.md and figures/ (dashboard screenshots)
presentation/              slides, demo script, backup video
docs/                      DATA_DICTIONARY.md (every column), VERIFICATION.md (checks)
scripts/                   verify_exports.py, make_submission.py
data/                      raw/ flight lists and processed/ cleaned CSVs (not in the ZIP)
```

## Main tables

| File | One row | Columns |
|---|---|---|
| `outputs/analysis_outputs/europe_cell_hours.parquet` | one occupied grid cell in one UTC hour | `grid_km`, `cell_id`, `utc_hour`, `distinct_aircraft`, `endpoint_events` |
| `outputs/analysis_outputs/europe_cells.csv` | one cell of one grid, including empty cells | `grid_km`, `cell_id`, `ix`, `iy`, `x_min_m`, `x_max_m`, `y_min_m`, `y_max_m`, `lon`, `lat`, `crs` |
| `outputs/analysis_outputs/europe_hours.csv` | one UTC hour for the whole region | `utc_hour`, `endpoint_events`, `distinct_aircraft` |

Join the first two tables on `grid_km` **and** `cell_id`. For regional totals, use `europe_hours.csv`. Summing cell aircraft counts double-counts aircraft seen in more than one cell.

```python
import pandas as pd

hour = pd.Timestamp("2019-04-15 14:00", tz="UTC")
counts = pd.read_parquet("outputs/analysis_outputs/europe_cell_hours.parquet",
                         filters=[("grid_km", "=", 100), ("cell_id", "=", 786), ("utc_hour", "=", hour)])
cells = pd.read_csv("outputs/analysis_outputs/europe_cells.csv")
print(counts.merge(cells, on=["grid_km", "cell_id"], validate="many_to_one"))
# 42 distinct aircraft, 45 endpoint events
```

`python scripts/verify_exports.py` checks all exported tables. `--check-cleaned` also recounts them from the cleaned CSV.

## Time, empty cells and grid

- Each April has 30 days (720 UTC hours). In April, CEST = UTC+2.
- A missing cell-hour means zero recorded endpoints. It does not say whether a receiver was working there.
- Mean for one UTC hour = sum of that hour over all 30 days / 30, with missing days counted as 0.
- For distinct aircraft over a whole month, use `grid_50km.csv`, `grid_100km.csv` or `grid_200km.csv`.
- Europe-only daily totals, hourly means and a same-weekday 2019/2020 comparison: `europe_daily.csv`, `europe_hourly_profile.csv`, `europe_weekday_aligned.csv`.
- Projection: EPSG:6933 (equal area). Bounds: x ∈ [−1,400,000, 3,400,000), y ∈ [4,200,000, 6,600,000) metres, roughly 14.5° W – 35° E and 35.2° – 64.1° N.
- Grids are 50, 100 and 200 km with a shared origin. Cell IDs run west to east, row by row from the south-west corner. 100 km is the main grid.
- `lon` and `lat` are cell centres. To draw cells as lon/lat polygons, transform the corners to EPSG:4326.
- Coastlines and borders in EPSG:6933: `outputs/analysis_outputs/map_context.json`.

## Notebooks

The notebooks are in `notebooks/`. Run them in this order, each with a fresh kernel; they find the project root themselves. Python ≥ 3.11 (tested with 3.12). `requirements.lock` pins exact versions.

```
python -m pip install -r requirements.txt
python -m jupyterlab
```

Basemap is optional. Without it, notebook 03 draws coastlines from the existing `outputs/analysis_outputs/map_context.json`.

1. `02_data_cleaning.ipynb` reads `data/raw/` and writes `data/processed/`.
2. `03_analysis_lead.ipynb` reads `data/processed/` and writes `outputs/analysis_outputs/`.
3. `03b_regional_studies.ipynb` reads `outputs/analysis_outputs/` (plus the raw files for type codes) and writes `outputs/regional_studies/`.
4. `04_evaluation.ipynb` reads `outputs/analysis_outputs/`, `outputs/regional_studies/` and the cleaned CSV and writes `outputs/evaluation/`: confidence intervals, comparison with EUROCONTROL, change map, countries and airports, coverage robustness and k-means clustering.
5. `05_statistics_and_bias.ipynb` writes `outputs/statistics/` (Kruskal–Wallis, Mann–Whitney, Spearman/MAUP, local time, cleaning waterfall, gap-rule sensitivity, coverage, equipment, edge and calendar biases) and the altitude-band and coverage tables in `outputs/analysis_outputs/` used by the dashboard.
6. `06_seasonal_baseline.ipynb` writes `outputs/seasonal_baseline/`: a log-linear regression (year, month, weekday, holidays) trained on January–April 2019 and January–February 2020 predicts the April 2020 traffic expected without COVID-19, with block-bootstrap prediction intervals, a February 2020 backtest and the onset date. It needs six more flight lists in `data/raw/` (January–March 2019 and 2020, Zenodo 4601479, about 980 MB); the daily counts are cached in `outputs/seasonal_baseline/europe_daily_jan_apr.csv`, so it reruns in seconds without them.
7. `python dashboard/build_dashboard.py` rebuilds the dashboard.

The cleaning rules and grid functions are in `src/cleaning.py` and `src/analysis.py`; notebooks 02, 03 and 05 import them. `src/baseline.py` (notebook 06) counts any monthly flight list with the same rules and holds the baseline model.

A full run needs several GB of free disk space and RAM: notebook 03 holds all 6.4 million endpoints in memory (it runs on a 16 GB machine).

On Colab: mount Drive, `%cd` into the project folder and run `%pip install -q -r requirements.txt` before the notebook cells.

## Other files

| File | Content |
|---|---|
| `data/raw/` | the original monthly CSV.gz files: April 2019 and 2020 (all notebooks), January–March 2019 and 2020 (notebook 06 only) |
| `data/processed/cleaned_positions.csv` | one row per aircraft and UTC message time. `endpoint` = first/last, WGS84, altitude in metres. Read `aircraft_id` as text. |
| `data/processed/trajectory_summary.csv` | one row per segment. A new segment starts on a new source flight or after a gap of more than 15 minutes. |
| `data/processed/cleaning_report.csv` | rows removed, values cleared and flags, by rule |
| `outputs/analysis_outputs/filter_counts.csv` | endpoints removed by the date and area filters, per year |
| `outputs/analysis_outputs/selected_connections.csv`, `pair_counts.csv` | six example first–last connections and pair counts |
| `outputs/analysis_outputs/regional_connections.parquet` | eligible first–last pairs inside the region (5 min–20 h, ≤ 1,300 km/h) with their 100 km cells |
| `outputs/analysis_outputs/regional_coverage_counts.parquet`, `coverage_bias.csv` | endpoint counts by altitude band, airport and role |
| `outputs/analysis_outputs/sensitivity.csv`, `hotspot_agreement.csv`, `grid_*km.csv` | per-grid results and hotspot overlap. Densities are per 10,000 km² per day. |
| `outputs/analysis_outputs/hourly_profile.csv`, `daily_activity.csv`, `weekday.csv` | **global** activity, not Europe |
| `outputs/regional_studies/` | fleet mix, connection network, hourly concentration, coverage and Easter comparison |
| `outputs/analysis_outputs/europe_cell_hours_by_altitude.parquet`, `europe_hours_by_altitude.csv`, `europe_altitude_histogram.csv`, `europe_cell_coverage.csv` | altitude-band split of the cell-hour and regional tables, altitude histogram per hour, coverage proxy per cell (notebook 05) |
| `outputs/statistics/` | statistical tests, MAUP, local time and bias results of notebook 05 |
| `presentation/` | slides, demo script and dashboard screen recording |
| `src/` | shared cleaning and grid functions |
| `outputs/evaluation/` | results of notebook 04 used in the report (`key_results.json` holds every number quoted) |
| `outputs/seasonal_baseline/` | daily counts January–April 2019/2020, model coefficients, backtest, expected vs observed traffic and `key_results.json` of notebook 06 |
| `report/` | the written report |
| `docs/VERIFICATION.md` | reconciliation of inputs and outputs |
| `docs/DATA_DICTIONARY.md` | every column of every output table |

## Submission ZIP

`python scripts/make_submission.py` writes `../IDAV_submission.zip` without `data/` (about 60 MB instead of 1.5 GB). The raw files are on Zenodo and `data/processed/` is rebuilt by notebook 02. Add `--with-data` to include everything.

## Limitations

- Each flight has at most two positions: its first and last detection. These are mostly near airports. A line between them is not the route flown.
- There is no measured speed, no intermediate positions and no receiver uptime. Changes in OpenSky receiver coverage between 2019 and 2020 affect the comparison.
- The 1st of April is a Monday in 2019 and a Wednesday in 2020. Easter falls on 21 April 2019 and 12 April 2020.

## Sources

OpenSky COVID-19 flight lists, April 2019 and 2020: [Zenodo 4601479](https://zenodo.org/records/4601479). Strohmeier et al. (2021), *Crowdsourced air traffic data from the OpenSky Network 2019–2020*, [doi:10.5194/essd-13-357-2021](https://doi.org/10.5194/essd-13-357-2021). Outlines: Basemap coarse data (notebook figures) and Natural Earth 1:50m (dashboard).
