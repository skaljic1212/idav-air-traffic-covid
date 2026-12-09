# Data dictionary

All times are UTC. "Endpoint" = one first or last detection of a flight. "Region" = the European EPSG:6933 rectangle (see README). Global tables cover all detections worldwide.

## data/processed (from 02_data_cleaning.ipynb)

**cleaned_positions.csv**: one detection per aircraft and message time

| Column | Meaning |
|---|---|
| `aircraft_id` | ICAO 24-bit address, lowercase hex. Read as text. |
| `time_utc` | message time, ISO 8601 with `Z` |
| `latitude`, `longitude` | WGS84 degrees |
| `source_flight_id` | `<file year>-<row number>` in the raw flight list |
| `endpoint` | `first` or `last` |
| `airport` | origin (first) or destination (last) code; often empty |
| `altitude_m` | metres; empty if missing, out of range or conflicting |
| `altitude_invalid`, `altitude_conflict` | why the altitude was cleared |
| `merged_key` | several raw rows had this aircraft and time; one was kept |
| `trajectory_id` | `<aircraft>-<segment number>` |
| `link_rate_kmh` | distance / time to the previous endpoint of the same segment |
| `jump_flag` | `link_rate_kmh` > 1,400 |
| `line_ok` | segment has two points and no jump |

**trajectory_summary.csv**: one row per segment. Columns: `trajectory_id`, `aircraft_id`, `source_flight_id`, `start_utc`, `end_utc`, `n_points`, `jump_flag`, `line_ok`.

**cleaning_report.csv**: `action` (input / removed / diagnostic / cleared_value / retained_flag / output), `rule`, `unit`, `count`.

## analysis_outputs: European grid (dashboard inputs)

| File | Columns |
|---|---|
| `europe_cell_hours.parquet` | `utc_hour` (start of hour), `grid_km` (50/100/200), `cell_id`, `distinct_aircraft`, `endpoint_events`. Only occupied cells. |
| `europe_cells.csv` | `grid_km`, `cell_id`, `ix` (column, from west), `iy` (row, from south), `x_min_m`, `x_max_m`, `y_min_m`, `y_max_m` (EPSG:6933 metres), `lon`, `lat` (centre, degrees), `crs` |
| `europe_hours.csv` | `utc_hour`, `endpoint_events`, `distinct_aircraft` for the whole region. All 1,440 hours. |
| `europe_daily.csv` | `date`, `year`, `day`, `weekday`, `easter_sunday`, `endpoint_events`, `distinct_aircraft` (deduplicated over the day) |
| `europe_hourly_profile.csv` | `year`, `utc_hour`, `cest_hour`, `mean_distinct_aircraft`, `mean_endpoint_events` (sum over 30 days / 30) |
| `europe_weekday_aligned.csv` | `day_2020`, `day_2019` (same weekday), `endpoint_events_2019/2020`, `distinct_aircraft_2019/2020`, `weekday`, `change_events_pct`, `change_aircraft_pct` |
| `grid_50km.csv`, `grid_100km.csv`, `grid_200km.csv` | cell geometry columns plus `year`, `endpoints`, `unique_aircraft` (whole month), `presences` (sum of hourly distinct aircraft), `density`, `presence_density` (per 10,000 km² per day) |
| `period_grid.csv` | 100 km grid by six-hour `period` (0 = 00–05 UTC): `year`, `period`, `iy`, `ix`, `endpoints`, `density` (per cell per hour) |
| `map_context.json` | `coasts`, `borders`: lists of polylines in EPSG:6933 metres |

## analysis_outputs: summaries

| File | Scope | Columns |
|---|---|---|
| `overview.csv` | global | per year: `endpoints`, `unique_aircraft`, `represented_records` (source flights), `valid_altitude`, `available_links`, `known_airport`, `endpoints_per_day`, `*_missing_pct`, `link_available_pct` |
| `year_change.csv` | global | `metric`, `change_pct` (2020 vs 2019) |
| `filter_counts.csv` | global → region | per source year: `cleaned`, `excluded_by_date`, `global_april`, `excluded_by_area_after_date`, `europe_april` |
| `regional_scope.csv` | region | `endpoints`, `unique_aircraft`, `share_global_pct` |
| `hourly_profile.csv` | global | `year`, `hour`, mean `endpoints` and `aircraft` per UTC hour |
| `daily_activity.csv` | global | `year`, `day`, `endpoints`, `aircraft` |
| `weekday.csv` | global | `weekday`, mean daily endpoints for 2019 and 2020 |
| `temporal_coverage.csv` | global | hours with and without any endpoint |
| `altitude_stats.csv`, `hour_altitude.csv` | global | altitude distribution in metres, overall and by UTC hour |
| `proxy_stats.csv`, `hour_proxy.csv` | global | displacement rate (km/h) of short links only; `eligible_pct` = share of endpoints with such a link |
| `aircraft_intensity.csv`, `endpoint_types.csv` | global | endpoints per aircraft; first/last counts |
| `hotspots.csv` | region, 100 km | top five cells per year by `presence_density` |
| `sensitivity.csv` | region | per year and grid: occupied cells, cells with < 10 events (`sparse_pct`), share of events in the top 10 % of cells, density statistics |
| `hotspot_agreement.csv` | region | Jaccard overlap of the top 10 % areas between grid sizes |
| `coverage_bias.csv` | region | missing altitude and airport shares, repeated events within cell-hours |
| `pair_counts.csv` | region | first–last pairs inside the region and how many are eligible |
| `selected_connections.csv` | region | six example pairs (10th/50th/90th distance percentile per year) |
| `regional_connections.parquet` | region | every eligible pair: `year`, `source_flight_id`, `aircraft_id`, `time_utc_first/last`, `cell_first/last` (100 km), `distance_km`, `elapsed_h`, `displacement_kmh` |
| `regional_coverage_counts.parquet` | region | endpoint counts by `year`, `endpoint`, `cell_id` (100 km), `airport`, `altitude_band`, `eligible_pair` |
| `trace_example.csv` | region | cell 786 recounted from the cleaned CSV vs the saved table |
| `results_summary.md` | both | short written findings |

## regional_studies (from 03b_regional_studies.ipynb)

| File | Content |
|---|---|
| `metadata_join_check.csv` | rows before and after the type-code join, missing type codes |
| `fleet_composition.csv`, `haul_by_class.csv`, `top_type_codes.csv` | eligible connections by aircraft class, distance band and type code |
| `connection_network.csv`, `top_routes.csv`, `route_selection.csv` | connections between 100 km cells (`cell_a`, `cell_b`, both directions pooled) |
| `hourly_concentration.csv` | per year, UTC hour and grid: hub share of the 50 busiest 2019 cells and Gini coefficient |
| `coverage_by_role.csv`, `coverage_by_cell.csv`, `coverage_robustness.csv`, `reported_airports.csv` | altitude bands and airport codes by role and cell; cells with a large rise in low-altitude share are `flagged` |
| `regional_weekdays.csv`, `easter_comparison.csv` | daily events by weekday; Easter Sunday vs median of the same weekday |

## evaluation (from 04_evaluation.ipynb)

| File | Content |
|---|---|
| `change_with_ci.csv` | 2019 and 2020 means, percent change and 95 % bootstrap CI for daily endpoints, hourly and daily distinct aircraft |
| `hourly_shape.csv` | share of daily endpoints per UTC hour, per year |
| `cell_change_100km.csv` | per 100 km cell: monthly presences 2019/2020, `change_pct`, `reliable` (≥ 300 presences in 2019) |
| `countries.csv` | endpoints with an assigned airport by country (ICAO prefix), 2019/2020 and change |
| `top_airports.csv` | 25 busiest airports in 2019: ICAO code, country, estimated position, endpoints 2019/2020, change |
| `coverage_robustness.csv` | change in endpoints for coverage-robust subsets |
| `cell_clusters.csv`, `cluster_summary.csv` | k-means group of each busy 100 km cell; per group: cells, peak hour, night share, change |
| `unusual_days.csv` | exploratory list of days far from the same-weekday median |
| `key_results.json` | all numbers quoted in the report |

## analysis_outputs: altitude and coverage (from 05_statistics_and_bias.ipynb)

| File | One row | Columns |
|---|---|---|
| `europe_cell_hours_by_altitude.parquet` | one occupied cell, UTC hour and altitude band | `utc_hour`, `cell_id`, `band` (`up_to_1000_m`, `1000_to_3000_m`, `above_3000_m`, `missing`), `distinct_aircraft`, `endpoint_events`, `grid_km`. Endpoint events over the bands add up to `europe_cell_hours.parquet`. |
| `europe_hours_by_altitude.csv` | one UTC hour for the whole region | `utc_hour`, then `distinct_aircraft_<band>` and `endpoint_events_<band>` for each band |
| `europe_altitude_histogram.csv` | one UTC hour and 500 m altitude bin | `utc_hour`, `bin_m` (lower edge, 0–12,500; higher altitudes in the last bin, negative in the first), `endpoint_events` |
| `europe_cell_coverage.csv` | one cell, grid and year | `grid_km`, `year`, `cell_id`, `endpoints`, `p05_altitude_m` (5th percentile of endpoint altitude), `low_share_pct` (% of endpoints at ≤ 1,000 m) |

## statistics (from 05_statistics_and_bias.ipynb)

| File | Content |
|---|---|
| `statistical_tests.csv` | `test`, `question`, `statistic`, `p_value` (empty for Spearman), `effect_size`, `effect` (ε², rank-biserial r or ρ), `n` |
| `maup_spearman.csv` | per year and grid pair: occupied coarse cells, Spearman ρ for endpoints and presences (fine summed vs native coarse), `presence_inflation_pct` |
| `gap_sensitivity.csv` | gap threshold in minutes, linked endpoint pairs, segments, change vs 15 min (%) |
| `local_time_profile.csv` | share of endpoints (%) per local hour of the airport, per year |
| `bias_indicators.csv` | `bias`, `indicator`, `value` for equipment, edge, calendar and coverage bias |
| `raw_vs_unique_cells.csv` | 100 km cells with ≥ 100 endpoints in 2019: endpoints, presences, repeat factor, both ranks and rank gap |
| `key_results.json` | every number from notebook 05 quoted in the report |
| `01`–`06_*.png` | cleaning waterfall, gap sensitivity, cleaning map, local time, coverage altitude map, raw vs unique map |

## seasonal_baseline (from 06_seasonal_baseline.ipynb)

| File | Content |
|---|---|
| `europe_daily_jan_apr.csv` | one UTC day, 1 January–30 April of 2019 and 2020 (240 rows): `date`, `endpoint_events`, `distinct_aircraft`, `mean_hourly_aircraft` (mean of the 24 hourly regional distinct-aircraft counts). Same rules as `outputs/analysis_outputs/europe_daily.csv`; the April rows are identical to it. Also the cache of the notebook. |
| `cleaning_audit_jan_apr.csv` | one input file: `source_flights`, endpoints removed per cleaning rule, `clean_positions`, `europe_endpoints` |
| `model_coefficients.csv` | `measure`, `term` (intercept, `year_2020`, `month_02`–`month_04`, `wd_Tue`–`wd_Sun`, `holiday`), `coef` (log scale), `effect_pct` = 100·(exp(coef) − 1). Reference: January 2019, Monday, no holiday. |
| `backtest_feb2020.csv` | model refitted without February 2020: `mape_pct` (mean absolute daily error), `month_error_pct`, `interval_coverage_pct` (share of days inside the 95 % prediction interval) |
| `expected_vs_observed_<measure>.csv` | one day of March–April 2020: `observed`, `expected` (model, smearing-corrected), `lower_95`, `upper_95` (block-bootstrap prediction interval) |
| `covid_effect.csv` | per measure: April 2019, expected and observed April 2020 totals, `naive_change_pct`, `covid_effect_pct` (observed / expected − 1) with `ci_low`, `ci_high`, `expected_vs_2019_pct`, `march_effect_pct`, `onset_date` |
| `key_results.json` | every number from notebook 06 quoted in the report |
| `08_seasonal_baseline.png`, `09_naive_vs_baseline.png` | model fit and counterfactual (report Figure 2b); naive vs model-based drop (Figure 2c) |
