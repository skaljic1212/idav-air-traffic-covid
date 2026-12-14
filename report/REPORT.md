# Air Traffic over Europe in April 2019 and April 2020: How Large Was the COVID-19 Drop, Where, and How Sure Are We?

**Course:** Introduction to Data Analysis and Visualisation (IDAV)
**Team:** Faris Maglajlija (Data Lead) · Omar Junuzovic (Cleaning Lead) · Harun Avdic (Analysis Lead) · Tarik Skaljic (Dashboard and Coverage-Bias Lead)
**Date:** December 2026

---

## Abstract

We compare recorded air traffic over Europe in April 2019 and April 2020 using the OpenSky Network COVID-19 flight lists, which give the first and last detected position of every flight. After cleaning 6.4 million flight endpoints, we count endpoints and distinct aircraft per hour on equal-area 50, 100 and 200 km grids over a European study rectangle. Recorded endpoints fell by **86.8 %** (95 % bootstrap CI 85.9–87.8 %), and the mean number of distinct aircraft in the air per hour fell by **87.8 %**. All 30 same-weekday day pairs were lower in 2020 (sign test p ≈ 2 × 10⁻⁹). These figures agree closely with EUROCONTROL's official −88.2 % for April 2020. A seasonal baseline model trained on pre-pandemic days (January–April 2019, January–February 2020) predicts that April 2020 would otherwise have been 5.9 % busier than April 2019; against this counterfactual the drop is **87.6 %** (95 % CI 86.6–88.5 %), and recorded traffic left the normal range on **11 March 2020**. The result does not depend on volunteer receiver coverage: four coverage-robust subsets give −84.5 % to −91.3 %. The drop was very uneven. Cargo hubs (Leipzig, Liège, Cologne), Norway and Czechia fell much less than Europe as a whole. Southern Europe, Turkey and secondary airports such as Paris-Orly and London-Gatwick almost stopped. The daily cycle changed shape: the early-morning and evening passenger waves almost disappeared, so the remaining traffic was concentrated around midday (peak 11 UTC instead of 08 UTC). All results can be explored in an interactive dashboard that traces every displayed number back to its source table.

---

## 1. Introduction

In spring 2020 most European countries closed borders and restricted travel because of COVID-19. Official statistics (EUROCONTROL, Eurostat) report the size of the resulting drop in flights, but only as national or network totals. Open, crowdsourced ADS-B data from the OpenSky Network makes it possible to look at the same event in space and time and to check how far such volunteer data can be trusted.

We answer five research questions:

| | Research question |
|---|---|
| **RQ1** | How much did recorded air traffic over Europe fall from April 2019 to April 2020, how certain is that number, and does it agree with official statistics? How large is the drop compared with the traffic expected without the pandemic, and when did it start? |
| **RQ2** | Did the daily cycle only shrink, or did its shape change? |
| **RQ3** | Was the drop the same everywhere? Which countries and airports lost the most and the least? |
| **RQ4** | Could the drop be an artefact of changes in OpenSky receiver coverage? |
| **RQ5** | Can areas be grouped by their daily rhythm, and did those groups react differently? |

## 2. Data

**Source.** OpenSky Network COVID-19 flight lists for April 2019 and April 2020 (Zenodo record 4601479; Strohmeier et al., 2021). Each row describes one flight: aircraft ICAO address, first and last message time, first and last position and altitude, and, where OpenSky could estimate them, origin and destination airport. The two April files contain 3,218,007 flights. For the seasonal baseline (notebook 06) we also use the January–March files of both years (13,970,364 further flights).

**What the data can and cannot show.** Each flight gives at most two positions, its first and its last detection, and these are mostly close to airports (median endpoint altitude 610 m in 2019). The data therefore measures *where and when flights start and end*, not air traffic along routes. There are no intermediate positions, no measured speed and no information about receiver uptime. A cell with no detections may still have been overflown.

**Study area.** A rectangle in the equal-area projection EPSG:6933 (x from −1,400 to 3,400 km, y from 4,200 to 6,600 km; about 14.5° W – 35.0° E and 35.2° – 64.1° N). It covers continental Europe, the British Isles, southern Scandinavia, western Turkey and the North African coast. Northern Scandinavia, Moscow and the Canary Islands lie outside.

**Why only Europe.** The OpenSky flight lists cover the whole world, but we deliberately restrict the study to Europe, for four reasons:

1. *Receiver coverage.* OpenSky relies on volunteer receivers, and they are densest in Europe. Over large parts of Africa, Asia, South America and the oceans many flights are seen late, partly or not at all. A global comparison would mix real changes in traffic with gaps in coverage, which is exactly the artefact RQ4 sets out to rule out.
2. *An official benchmark.* EUROCONTROL publishes traffic figures for the European network (−88.2 % flights in April 2020). This lets us check our estimate against an independent source (RQ1); we have no equally consistent benchmark for the other regions.
3. *One pandemic phase.* European lockdowns started within about a week of each other (Italy 9–10 March, Spain 14 March, France 17 March 2020), so April 2020 is one clear lockdown month and one onset date (11 March) is meaningful. Globally the phases differ: Chinese traffic collapsed in February and was already recovering in April, while other regions closed later. One April-to-April number for the world would average different stages of the pandemic.
4. *Equal-area grids and data size.* A single rectangle in EPSG:6933 keeps the 50, 100 and 200 km cells equal in area and the grid small enough for an offline dashboard (4,608 cells at 50 km). A global 50 km grid would have about 200,000 cells, most of them over oceans with no detections.

5. *Practical problems with the worldwide data.* Each monthly file covers the whole world (about 17 million flights for the eight months we use, 1.2 GB compressed). Downloading the large worldwide files failed several times, and loading all worldwide rows at once was too heavy for our laptops. Our code therefore reads the files in chunks and keeps only the endpoints inside the European rectangle; a worldwide analysis would also need a worldwide grid, coverage checks per region and a much larger dashboard.

A global comparison is possible with the same data and code, but it would need a separate coverage analysis for each region; we list it as future work.

## 3. Methods

**Cleaning** (notebook 02). Each flight is split into two endpoint observations. Exact duplicates, invalid aircraft IDs, unusable or reversed times and invalid coordinates are removed. Endpoints of the same aircraft at the same time with conflicting coordinates are dropped (834). Coincident duplicates are merged (421), and implausible or conflicting altitudes are cleared. In total 6,434,656 of 6,436,014 candidate endpoints (99.98 %) are kept. Every rule is counted in `cleaning_report.csv`.

**Cleaning diagnostics** (notebook 05). A waterfall chart shows how many endpoints each rule removed (Figure C1). We also vary the segment gap threshold from 5 to 60 minutes to test how much the 15-minute rule matters. Removed endpoints have no usable coordinates, so instead of a before/after map we map the endpoints that cleaning kept but changed or flagged.

**Grids and measures** (notebook 03). Endpoints inside April and inside the rectangle (1,283,260 in 2019, 168,976 in 2020) are assigned to cells of three aligned equal-area grids (50, 100 and 200 km). For every cell and UTC hour we count *endpoint events* (rows) and *distinct aircraft* (unique ICAO addresses). Regional hourly totals are deduplicated separately, because one aircraft can appear in several cells in the same hour. Monthly cell maps use *presences*: the sum of hourly distinct aircraft. The 100 km grid is the main reporting scale. Notebook 03 shows that hotspot rankings change noticeably between grid sizes (Jaccard overlap of the top 10 % areas 0.17–0.40).

**Calendar.** 1 April was a Monday in 2019 and a Wednesday in 2020, and Easter fell on 21 April 2019 and 12 April 2020. Besides comparing whole months, we therefore pair each 2020 day with the 2019 day on the same weekday.

**Uncertainty** (notebook 04). For each measure we resample the 30 days of each year with replacement 10,000 times and report the 2.5th–97.5th percentile of the percentage change (bootstrap 95 % CI). For the weekday pairs we report the geometric mean change with a bootstrap CI and a two-sided sign test.

**Statistical tests** (notebook 05). The distributions are skewed and the hours are not independent, so we use rank-based tests. The Kruskal–Wallis test checks whether endpoint counts differ between the 24 hours of the day (effect size ε²). The Mann–Whitney U test compares daytime and night hours, the daily night share in 2019 and 2020, and the per-cell change in the two k-means groups (effect size: rank-biserial correlation r). Spearman's ρ compares cell rankings across grid sizes and between the two measures.

**Local time.** UTC mixes time zones: 08:00 UTC is 09:00 in London and 11:00 in Istanbul. For endpoints with an assigned airport (about 80 % of the European endpoints), we convert the time to that airport's local summer time, using the ICAO country prefix (UTC+1, +2 or +3).

**External benchmark.** We compare our estimate with EUROCONTROL's Network Operations Report 2020 (−88.2 % flights in April 2020), its traffic assessment of 7 May 2020 (−89 % intra-ECAC) and Eurostat (−91 % commercial flights in the EU).

**Seasonal baseline model** (notebook 06). A plain April-to-April comparison mixes the pandemic with everything that changes in a year anyway: traffic growth, growth of the OpenSky receiver network and the calendar. We therefore model what April 2020 *would have been*. The six extra months are cleaned with the same rules (`src/cleaning.py`) and cut to the same rectangle; on the April files this reproduces the daily counts of notebook 03 exactly. We fit a log-linear regression on daily counts,

log(count) = β₀ + β₂₀₂₀·[year 2020] + γ_month + δ_weekday + η·[holiday] + ε,

on all 180 pre-pandemic days (January–April 2019, January–February 2020). The month terms learn the seasonal rise towards spring from 2019, the weekday terms the weekly cycle, the holiday term 1 January and Easter Friday–Monday, and β₂₀₂₀ the year-on-year level change from January–February 2020. That level change includes both real traffic growth and the growth of receiver coverage, so the baseline also corrects for the second. March 2020 is excluded from training because the decline began during it. Predictions are back-transformed with Duan's smearing estimator. The 95 % prediction intervals come from a moving-block bootstrap (7-day blocks, 5,000 replicates, the model refitted each time), because the residuals of neighbouring days are correlated. We validate the model by a backtest: refit without February 2020 and predict that unseen, normal month. The *onset* is the first day from which every later day lies below the lower 95 % bound.

**Coverage robustness.** We repeat the comparison on subsets that need less luck with receivers. These are cells that recorded endpoints on every day of both months, endpoints detected below 1,000 m (which require a nearby receiver), endpoints at the 50 busiest airports, and all cells except those flagged for a suspicious rise in low-altitude share.

**Clustering.** Each busy 100 km cell (≥ 2,000 endpoints in April 2019) is described by its 2019 daily profile, the share of its endpoints in each UTC hour. K-means (scikit-learn, 20 initialisations) groups the cells; the number of groups k = 2…6 is chosen by the silhouette score.

**Dashboard.** A single self-contained HTML page (`dashboard/index.html`) shows the cell map for any year, day, UTC hour and grid size, the regional totals and the 2019/2020 hourly profiles, and a monthly change map. Every number can be traced to the exact row of `europe_cell_hours.parquet`. The page also checks live that the events summed over cells equal the regional total. It adds an altitude filter (≤ 1 km, 1–3 km, > 3 km, unknown), an altitude histogram for the selected hour, a hatched layer for cells with poor low-level coverage, and six example flights drawn as dashed straight lines between their two detections.

*Why a hand-written HTML page and not Tableau, Power BI or a Python server (Dash, Streamlit)?* (1) It opens offline in any browser, with nothing to install, which matters for grading and for the live demo. (2) The data are small once aggregated: 784,000 cell-hours fit in about 9 MB as packed typed arrays, so every interaction is instant. (3) We control exactly which table and row each number comes from, so the page can show its source query and re-check the totals on every change. (4) Proprietary tools would need licences and would hide the joins. The cost is more code (about 360 lines of JavaScript) and no built-in map tiles; we draw coastlines and borders ourselves.

## 4. Results

### RQ1 – Size of the drop and agreement with official statistics

| Measure (European rectangle) | April 2019 | April 2020 | Change | 95 % CI |
|---|---:|---:|---:|---:|
| Endpoint events per day | 42,775 | 5,633 | **−86.8 %** | −87.8 to −85.9 % |
| Distinct aircraft per hour (mean) | 1,651 | 201 | **−87.8 %** | −88.7 to −87.0 % |
| Distinct aircraft per day | 6,902 | 1,651 | −76.1 % | −77.4 to −74.8 % |

On the same weekday, every one of the 30 days was lower in 2020 (geometric mean −87.1 %, CI −88.0 to −86.2 %, sign test p = 1.9 × 10⁻⁹). The daily distinct-aircraft count falls less because an aircraft that flies once a day counts the same as one that flies six times. The same effect explains why worldwide distinct aircraft over the whole month changed by only −2.7 % while endpoints fell by 64.5 %: almost every aircraft flew at least once, but far less often.

![Figure 1](../outputs/evaluation/01_benchmark.png)
*Figure 1. Our estimate (with 95 % CI) next to official figures. Volunteer ADS-B data reproduces the official drop within about 1.5 percentage points.*

![Figure 2](../outputs/evaluation/02_daily_aligned.png)
*Figure 2. Daily endpoints, with each 2020 day paired with the 2019 day on the same weekday. The lowest day of 2020 in our data, Easter Sunday 12 April, is also EUROCONTROL's lowest day of the year.*

**Seasonal baseline: drop against the expected traffic.** The model explains 82 % of the day-to-day variance of the pre-pandemic days (residual SD 4.6 %). In the backtest it predicted the unseen February 2020 with a mean absolute daily error of 3.7 %, a monthly total within 0.1 %, and 93 % of the days inside the 95 % interval, so it is well calibrated. Before the pandemic, OpenSky recorded 5.6 % more European endpoints than a year earlier (year effect), and April is 29 % busier than January. The expected April 2020 is therefore **5.9 % above** April 2019, not equal to it.

| Measure | April 2019 | Expected April 2020 | Observed April 2020 | Naive change | **Change vs expected** | 95 % CI |
|---|---:|---:|---:|---:|---:|---:|
| Endpoint events (month) | 1,283,260 | 1,358,285 | 168,976 | −86.8 % | **−87.6 %** | −88.5 to −86.6 % |
| Mean hourly distinct aircraft | 1,651 | 1,744 | 201 | −87.8 % | **−88.5 %** | −89.4 to −87.6 % |

The model-based estimate is 0.8 points larger than the naive one and only 0.6 points from EUROCONTROL's −88.2 % (Figure 2c). Recorded traffic stayed inside the expected range until 10 March and left it permanently on **11 March 2020**, the day the WHO declared COVID-19 a pandemic and the day after Italy's national lockdown. It then fell within two weeks from about 40,000 to under 10,000 endpoints a day. March 2020 as a whole was 38 % below expectation.

![Figure 2b](../outputs/seasonal_baseline/08_seasonal_baseline.png)
*Figure 2b. Left: the model fitted to January–April 2019. Right: 2020, with the expected traffic without COVID-19 (grey band, 95 % prediction interval) and the observed traffic (orange). The shaded part is the training period; the dotted line is the onset of the drop.*

![Figure 2c](../outputs/seasonal_baseline/09_naive_vs_baseline.png)
*Figure 2c. The naive April-to-April change, the change against the seasonal baseline (with 95 % CI) and the official EUROCONTROL figure.*

### RQ2 – Shape of the daily cycle

The 2020 curve is not a scaled-down copy of 2019 (Figure 3, right). In 2019 activity rose steeply at 04–05 UTC (06–07 CEST), stayed on a broad plateau from 08 to 16 UTC and fell after 20 UTC. In 2020 the early-morning rise (05–07 UTC) and the evening wave (16–21 UTC) lost a larger share than midday, so the remaining traffic was concentrated between 09 and 14 UTC, with a peak at 11 UTC. The night hours (00–03 UTC) gained share: endpoints between 00 and 06 UTC rose from 10.5 % to 11.4 % of the day (+1.0 percentage points, CI +0.3 to +1.6). The correlation between the two normalised profiles is 0.91. This pattern is consistent with the scheduled passenger banks at the start and end of the day being cancelled, while cargo and other non-scheduled flights continued at night.

The tests confirm this. Hour of day explains most of the variation in hourly endpoints in both years (Kruskal–Wallis H = 653 in 2019 and 610 in 2020, p < 10⁻¹⁰⁰, ε² = 0.91 and 0.85, a large effect). Day hours are busier than night hours in both years (Mann–Whitney, |r| = 0.83 and 0.75). The daily night share rose from a median of 10.7 % to 11.7 % (Mann–Whitney p = 0.02, |r| = 0.35, a medium effect), in line with the bootstrap result above.

![Figure 3](../outputs/evaluation/03_hourly_shape.png)
*Figure 3. Left: mean endpoints per UTC hour. Right: the same curves as a share of the daily total, which compares shape only.*

**In local time** (Figure 4) the change is even clearer. The 2019 local profile has the typical airport shape: a steep morning bank from 06:00, a plateau and an evening bank until about 22:00. In 2020 the local peak moved from 11:00 to 15:00. The share of endpoints between 06:00 and 09:00 local time fell from 14.1 % to 9.8 %, and the share between 17:00 and 21:00 from 22.6 % to 18.8 %.

![Figure 4](../outputs/statistics/04_local_time.png)
*Figure 4. Daily cycle as a share of endpoints, in UTC (left) and in the local time of the airport (right).*

### RQ3 – Where traffic fell most and least

Across the 358 cells with enough 2019 traffic to compare, the change ranged from −99.5 % to −59 % (10th–90th percentile). The median cell fell by 93 %, more than the region as a whole (−87 %). Busy cells therefore held up better than quiet ones.

![Figure 5](../outputs/evaluation/04_change_map.png)
*Figure 5. Change in monthly aircraft presences per 100 km cell. White = same as Europe overall; blue = smaller drop; red = larger drop. Cells with fewer than 300 presences in April 2019 are grey.*

The blue cells form a clear pattern: the cargo hubs Leipzig, Liège and Cologne, Frankfurt, southern Norway and parts of Germany and Czechia. Southern Europe, Turkey and many smaller regional airports are dark red.

| Least affected countries | Change | Most affected countries | Change |
|---|---:|---|---:|
| Norway | −56.2 % | Portugal | −94.4 % |
| Czechia | −68.7 % | Latvia | −93.8 % |
| Poland | −77.3 % | Ukraine | −93.5 % |
| Germany | −79.0 % | Spain | −92.7 % |

Among the 20 busiest airports, Frankfurt (−83 %), Dublin (−87 %) and London Heathrow (−87 %) kept the most traffic. Istanbul Sabiha Gökçen (−99.9 %), Paris-Orly (−99.8 %) and London Gatwick (−98.8 %) were almost empty. Orly was closed to commercial traffic from 1 April 2020, which our data reproduces without being told. Hub airports with long-haul and cargo operations stayed open; airports dominated by short-haul leisure and low-cost traffic effectively shut down.

![Figure 6](../outputs/evaluation/05_countries_airports.png)
*Figure 6. Change in endpoints for the 20 busiest countries and airports (by April 2019 endpoints). The dashed line is the European change.*

### RQ4 – Robustness to receiver coverage

| Subset | Share of 2019 endpoints | Change |
|---|---:|---:|
| All endpoints | 100 % | −86.8 % |
| Cells covered on all 30 days in both years (113 cells) | 72 % | −85.7 % |
| Endpoints detected at ≤ 1,000 m | 69 % | −84.5 % |
| 50 busiest airports | 55 % | −91.3 % |
| Excluding 66 cells flagged for coverage changes | 89 % | −88.4 % |

All subsets lie between −84.5 % and −91.3 %, and all agree with EUROCONTROL's −88.2 % (Figure 7). If lost receivers explained a substantial part of the drop, the well-covered and low-altitude subsets would show a much smaller decline. They do not, so coverage changes cannot explain the result. The busiest airports fell more than average because they are dominated by scheduled passenger traffic.

![Figure 7](../outputs/evaluation/06_coverage_robustness.png)
*Figure 7. The drop in coverage-robust subsets, compared with EUROCONTROL.*

### Grid size and the Modifiable Areal Unit Problem

The Modifiable Areal Unit Problem (MAUP) says that aggregated spatial results depend on the size and placement of the areal units. Our grids are nested and equal-area, so only the size changes. Summing 50 km cells into 100 km or 200 km cells reproduces the coarse ranking almost perfectly (Spearman ρ ≥ 0.9998 for aircraft presences; ρ = 1 for endpoint events, which add up exactly). Aircraft presences are slightly inflated by fine grids, because an aircraft seen in two fine cells in one hour counts twice: by 0.4–0.9 % in 2019 and by 1.6–3.7 % in 2020. The inflation is larger in 2020, so the change computed on a fine grid is about 1–3 points smaller than on a coarse grid. The ranking of *individual* cells is stable, but notebook 03 shows that the set of *hotspot areas* changes considerably with grid size (Jaccard 0.17–0.40). Conclusions about hotspots should therefore always name the grid size; the regional totals do not depend on it.

### RQ5 – Groups of cells by daily rhythm

The silhouette score is highest for two groups (0.28, versus 0.27 for three and below 0.15 for four or more), so the cells separate into two broad, overlapping types rather than many distinct ones (Figure 8):

- **Group 1, night-active (19 cells, 22 % of endpoints at 00–06 UTC):** the cargo hubs Leipzig, Liège and Cologne, plus cells in the UTC+2/+3 time zones (Istanbul and western Turkey, Kyiv, Bucharest, St Petersburg), where the local morning starts at 03–04 UTC. These cells fell by **−83.7 %**.
- **Group 2, daytime (97 cells, 9 % at night):** typical passenger airports in Central and Western Europe, with a peak at 08 UTC. These fell by **−89.8 %**.

Night operations, mostly cargo, were more resilient than daytime passenger traffic, consistent with RQ2. This holds for the **group totals**, which are dominated by the three large cargo hubs. When every cell counts equally, the difference disappears: the median cell fell by 93.4 % in the night-active group and by 91.8 % in the daytime group (Mann–Whitney p = 0.29, |r| = 0.15). The resilience is therefore a property of a few large cargo airports, not of night-active cells in general.

![Figure 8](../outputs/evaluation/07_clusters.png)
*Figure 8. Left: average 2019 daily profile per group. Right: location of the busy cells by group.*

## 5. Discussion

**Validity.** The main concern with volunteer ADS-B data is coverage: fewer or different receivers could fake a drop. Four independent checks argue against this. The estimate matches official statistics within 1.5 percentage points, it is stable across coverage-robust subsets, the seasonal baseline (which absorbs the year-on-year growth of the receiver network) gives a slightly *larger* drop, and known real events appear without being modelled: Orly's closure, Easter Sunday being the lowest day, and the onset on 11 March. The data are reliable for relative comparisons at the European scale.

**What the numbers mean.** Endpoint events count take-offs and landings that OpenSky detected, not flights flown over a region. The maps therefore highlight airports, not airways. "Distinct aircraft" is sensitive to the time window: per hour it falls as much as the flight count, but over a day or a month it hides the drop.

**Biases in the data** (notebook 05, Figures 9–10).

| Bias | Indicator | Value |
|---|---|---|
| Receiver coverage | 100 km cells (≥ 30 endpoints) where even the lowest 5 % of detections are above 3,000 m | 41.7 % (2019) · 9.9 % (2020) |
| Equipment | Regional connections without an aircraft type code | 127,304 of 635,744 (20.0 %) |
| Edge effects | Flights touching the rectangle with only one endpoint inside | 179,602 of 815,919 (22.0 %) |
| Calendar | Weekdays that occur five times in the month | Mon, Tue (2019) · Wed, Thu (2020) |
| Raw counts vs unique aircraft | Spearman ρ between endpoints and presences per cell | 0.9997 (2019) · 0.9990 (2020) |

*Coverage.* Large parts of eastern and south-eastern Europe and the sea areas are seen only at high altitude (Figure 9). The share of such cells fell in 2020, but not because receivers improved: with few flights, a larger share of endpoints are take-offs and landings rather than detections at cruise level. The proxy mixes coverage and traffic mix, so we show it as context and as a dashboard layer, not as a correction; RQ4 handles coverage directly.

*Equipment.* OpenSky sees only transponder-equipped aircraft whose owners do not block the data, so military, state and many light aircraft are under-represented, and a fifth of the connections have no type code.

*Edge effects.* The rectangle cuts 22 % of the flights that touch it, which then contribute only one endpoint. This affects both years in the same way and only near the border.

*Raw counts vs unique aircraft.* The two maps rank cells almost identically. The median cell has 1.006 endpoints per aircraft presence; the maximum is 1.33 in an East Anglia cell with many short flights (Figure 10). Choosing either measure for the map does not change the conclusions.

![Figure 9](../outputs/statistics/05_coverage_altitude.png)
*Figure 9. Coverage proxy: 5th percentile of endpoint altitude per 100 km cell. Dark cells only see aircraft high up.*

![Figure 10](../outputs/statistics/06_raw_vs_unique.png)
*Figure 10. Endpoint events per aircraft presence, April 2019. Values near 1 mean that raw counts and unique aircraft agree.*

**Limitations.**

- Only first and last detections are available; routes, cruise traffic and overflights are invisible.

- Airport codes are OpenSky estimates and are missing for 21 % (2019) and 13 % (2020) of European endpoints, so the country and airport results cover only the assigned part.

- The study rectangle is not a political or ATC boundary, so it is not identical to EUROCONTROL's area.

- The study covers Europe only (see Section 2, *Why only Europe*), so the results describe the European lockdown, not world air traffic.

- The seasonal baseline learns the seasonal pattern from one year (2019) and the year-on-year change from two months (January–February 2020). It cannot rule out other shocks in spring 2020, but none of comparable size is known, and the onset coincides with the pandemic declaration.

- The clustering separates only two weak groups (silhouette 0.28), so the group labels are a simplification.

- The segment gap rule matters for drawing short flights but not for counting: no flight lasts 10 minutes or less, and moving the threshold from 15 to 60 minutes changes the number of segments by up to 22 % (Figure C2). All counts, maps and tests use endpoints and do not depend on it.

- Local time uses one offset per country (ICAO prefix); it ignores the few countries that span several time zones and endpoints without an assigned airport.

- The 15-minute short-link displacement rates in notebook 03 cover only 3–4 % of endpoints and are not used for conclusions.

## 6. Conclusion

Recorded air traffic over Europe fell by about 87 % between April 2019 and April 2020 (95 % CI 86–88 %), in line with EUROCONTROL's official −88 %. Measured against a seasonal baseline model of the traffic expected without the pandemic, the drop is 87.6 % (95 % CI 86.6–88.5 %), and it began on 11 March 2020. The result is robust to changes in receiver coverage. The drop was uneven: cargo hubs and night operations, Norway, Czechia and Germany kept the most traffic, while southern Europe, Turkey and secondary passenger airports almost stopped. The daily cycle lost its early-morning and evening passenger waves, leaving a midday peak and a relatively larger night share. Crowdsourced first/last-detection data, once cleaned and checked, is reliable enough to measure such changes in space and time. Our interactive dashboard lets anyone explore the data and trace every number back to its source table.

---

## Appendix A – Reproducibility

| Step | File | Output |
|---|---|---|
| Cleaning | `02_data_cleaning.ipynb` | `data/processed/` |
| Analysis and European grid | `03_analysis_lead.ipynb` | `outputs/analysis_outputs/` |
| Regional studies | `03b_regional_studies.ipynb` | `outputs/regional_studies/` |
| Evaluation (this report) | `04_evaluation.ipynb` | `outputs/evaluation/` |
| Statistical tests, cleaning diagnostics, biases | `05_statistics_and_bias.ipynb` | `outputs/statistics/`, altitude and coverage tables in `outputs/analysis_outputs/` |
| Seasonal baseline model | `06_seasonal_baseline.ipynb` (needs the January–March flight lists from Zenodo 4601479 in `data/raw/`) | `outputs/seasonal_baseline/` |
| Dashboard | `dashboard/build_dashboard.py` | `dashboard/index.html` |
| Checks | `scripts/verify_exports.py` | — |

Python 3.12 with the versions in `requirements.lock`. The cleaning and grid functions live in `src/cleaning.py` and `src/analysis.py` and are imported by the notebooks. Notebooks 03, 03b, 04 and 05 each run in under one minute on a 16 GB laptop; regenerated outputs were compared with the delivered ones and matched to within 10⁻⁸. Reference check: 100 km cell 786 on 15 April 2019, 14:00–15:00 UTC, contains 42 distinct aircraft and 45 endpoint events, both in the saved table and when recounted from the cleaned CSV. Column definitions are in `docs/DATA_DICTIONARY.md`.

## Appendix B – Team contributions

| Role | Member | Contribution |
|---|---|---|
| Data Lead | Faris Maglajlija | Data acquisition and checksums of the OpenSky flight lists, dataset description, regional studies (notebook 03b), repository and README, report editing and presentation |
| Cleaning Lead | Omar Junuzovic | Cleaning rules, endpoint and segment construction, cleaning audit (notebook 02) |
| Analysis Lead | Harun Avdic | Global EDA, European equal-area grids, density maps, hotspots and grid-size sensitivity (notebook 03) |
| Dashboard and Coverage-Bias Lead | Tarik Skaljic | Interactive dashboard, evaluation and coverage-robustness analysis (notebook 04), statistical tests and bias analysis (notebook 05), seasonal baseline model (notebook 06), report |

## Appendix C – Cleaning diagnostics

![Figure C1](../outputs/statistics/01_cleaning_waterfall.png)
*Figure C1. Cleaning: candidate and kept endpoints (left) and endpoints removed by each rule (right). Together the rules remove 0.02 % of the endpoints.*

![Figure C2](../outputs/statistics/02_gap_sensitivity.png)
*Figure C2. Number of endpoint pairs that the gap rule joins into one segment, for thresholds from 5 to 60 minutes.*

The map of endpoints that cleaning changed or flagged is `outputs/statistics/03_cleaning_map.png`.

## References

1. Strohmeier, M., Olive, X., Lübbe, J., Schäfer, M., Lenders, V. (2021). Crowdsourced air traffic data from the OpenSky Network 2019–2020. *Earth System Science Data* 13, 357–366. https://doi.org/10.5194/essd-13-357-2021
2. Olive, X., Strohmeier, M., Lübbe, J. (2021). Crowdsourced air traffic data from The OpenSky Network 2020 [dataset]. Zenodo record 4601479. https://zenodo.org/records/4601479
3. Schäfer, M., Strohmeier, M., Lenders, V., Martinovic, I., Wilhelm, M. (2014). Bringing up OpenSky: A large-scale ADS-B sensor network for research. *IPSN 2014*, 83–94.
4. EUROCONTROL (2021). *Network Operations Report 2020 – Main Report.* https://www.eurocontrol.int/sites/default/files/2021-04/eurocontrol-annual-nor-2020-main-report.pdf
5. EUROCONTROL (2021). *Performance Review Report 2020.* https://www.eurocontrol.int/sites/default/files/2021-06/eurocontrol-prr-2020.pdf
6. EUROCONTROL (2020). *COVID-19 impact on European air traffic – comprehensive assessment, 7 May 2020.* https://www.eurocontrol.int/sites/default/files/2020-05/covid19-eurocontrol-comprehensive-air-traffic-assessment-07052020.pdf
7. Eurostat (2020). *Commercial air transport: a long haul to recovery?* https://ec.europa.eu/eurostat/web/products-eurostat-news/-/edn-20201204-1
8. EPSG:6933 – WGS 84 / NSIDC EASE-Grid 2.0 Global. https://epsg.io/6933
