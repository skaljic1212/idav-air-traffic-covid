# CoSky dashboard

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

Main row:
- **Map shows:** *Planes per hour* (aircraft per square for one hour, log colour scale, same for both years) or *Change 2019→2020* for the whole month per square (centred on the Europe average: red fell more, blue fell less).
- **Year**, **Day** (with weekday and Easter), **Hour** (slider, ←/→ keys or ▶ Play) and **Square size** 50/100/200 km. The default is 50 km.

**More options** (collapsed): count aircraft or first & last detections (`endpoint_events`), altitude band, compare with the other year on the same weekday or the same date, example flight, poor low-level coverage hatching, and the reference check (cell 786 → 42 / 45).

- Hovering shows a square's numbers. Clicking pins it: the details card shows its numbers and lat/lon (bounds in metres and the exact parquet query under "Source and exact bounds"), and the average-day chart switches to that square. Click again to unpin.
- Cards: totals for Europe from `europe_hours.csv` and the same hour in the other year. Under the map, a check confirms that the detections summed over all squares equal the Europe total.
- COVID-19 effect card (below the map): the seasonal baseline from notebook 06 (`outputs/seasonal_baseline/`). April 2020 was 87.6 % below the expected traffic (95 % CI 86.6–88.5 %), the drop began on 11 March 2020, and the chart shows actual vs expected daily first & last detections for March–April 2020 with the 95 % range. If those files are missing, the card is hidden.
- Models & analysis (below the COVID-19 effect card): the k-means groups of busy 100 km squares on a map with their average April 2019 day and silhouette scores (`outputs/evaluation/`), the coverage-robustness subsets against EUROCONTROL, the aircraft-class mix of first–last connections and the hub share by hour (`outputs/regional_studies/`), and the table of statistical tests (`outputs/statistics/statistical_tests.csv`). Hover any bar, line or square for its value. If those files are missing, the section is hidden.
- Average-day chart: mean per UTC hour (sum of the hour over 30 days / 30) for 2019 and 2020. Click it to pick an hour; "Table" shows the numbers.
- Styling uses Tabler (loaded from a CDN); without internet the page still works, only plainer.

The map is drawn in EPSG:6933, an equal-area projection, so the north looks flattened.

Map outlines: `outlines_50m.json` holds Natural Earth 1:50m coastlines and land borders (public domain), projected to EPSG:6933 by `python dashboard/make_outlines.py`. Without it, the build falls back to the coarser Basemap outlines in `outputs/analysis_outputs/map_context.json`.
