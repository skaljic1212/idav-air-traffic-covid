# Dashboard

Open `index.html` in a browser. All data is embedded, so it needs no server and no internet connection.

If the tables in `outputs/analysis_outputs/` or `outputs/evaluation/` change, rebuild the page:

```
pip install -r dashboard/requirements.txt
python dashboard/build_dashboard.py
```

Layout and logic live in `template.html`; `index.html` is generated from it. Edit only `template.html`.

The build stops if any of these checks fails:
- cell 786 (100 km, 15 April 2019, 14:00 UTC) has 42 distinct aircraft and 45 endpoint events;
- for every hour and every grid, the endpoint events summed over cells equal `europe_hours.csv`;
- cell corners converted to lon/lat match the grid edges.

## Controls

- **Map shows:** distinct aircraft or endpoint events for one hour (log colour scale, same for both years), or **Change 2019→2020** for the whole month per cell (centred on the regional change: red fell more than Europe overall, blue fell less).
- Year, day (with weekday and Easter), UTC hour (slider, ←/→ keys or ▶ Play) and grid 50/100/200 km. The default grid is 100 km.
- Hovering shows both numbers for a cell. Clicking pins the cell and shows its bounds in metres and lon/lat, plus the exact query on `europe_cell_hours.parquet` the number comes from. A cell without a row shows "0 recorded detections".
- Cards: regional totals from `europe_hours.csv`, the same hour in the other year (same weekday or same date), and the check that the events summed over cells equal the regional total.
- Line chart: mean per UTC hour (sum of the hour over 30 days / 30) for 2019 and 2020, for the whole region or the pinned cell. Click the chart to pick an hour; "Table" shows the same numbers.
- "Reference check" jumps to cell 786 → 42 / 45.

The map is drawn in EPSG:6933, an equal-area projection, so the north looks flattened.

Map outlines: `outlines_50m.json` holds Natural Earth 1:50m coastlines and land borders (public domain), projected to EPSG:6933 by `python dashboard/make_outlines.py`. Without it, the build falls back to the coarser Basemap outlines in `outputs/analysis_outputs/map_context.json`.
