# CoSky: Air Traffic over Europe in April 2019 and April 2020. How Large Was the COVID-19 Drop, Where, and How Sure Are We?

**Course:** Introduction to Data Analysis and Visualisation (IDAV)
**Team:** Faris Maglajlija (Data Lead) · Omar Junuzovic (Cleaning Lead) · Harun Avdic (Analysis Lead) · Tarik Skaljic (Dashboard and Coverage-Bias Lead)
**Repository:** https://github.com/skaljic1212/idav-air-traffic-covid
**Date:** January 2027

---

## Abstract

We compare recorded air traffic over Europe in April 2019 and April 2020 using the OpenSky Network COVID-19 flight lists, which give the first and last detected position of every flight. After cleaning 6.4 million flight endpoints, we count endpoints and distinct aircraft per hour on equal-area 50, 100 and 200 km grids over a European study rectangle. Recorded endpoints fell by **86.8 %** (95 % bootstrap CI 85.9–87.8 %), and the mean number of distinct aircraft in the air per hour fell by **87.8 %**. All 30 same-weekday day pairs were lower in 2020 (sign test p ≈ 2 × 10⁻⁹). These figures agree closely with EUROCONTROL's official −88.2 % for April 2020. A seasonal baseline model trained on pre-pandemic days (January–April 2019, January–February 2020) predicts that April 2020 would otherwise have been 5.9 % busier than April 2019; against this counterfactual the drop is **87.6 %** (95 % CI 86.6–88.5 %), and recorded traffic left the normal range on **11 March 2020**. The result does not depend on volunteer receiver coverage: four coverage-robust subsets give −84.5 % to −91.3 %. The drop was very uneven. Cargo hubs (Leipzig, Liège, Cologne), Norway and Czechia fell much less than Europe as a whole. Southern Europe, Turkey and secondary airports such as Paris-Orly and London-Gatwick almost stopped. Airliners fell from 69 % to 24 % of the connections, while helicopters, cargo wide-bodies and business jets gained share, and the busiest remaining connections were Norwegian domestic and offshore flights. The daily cycle changed shape: the early-morning and evening passenger waves almost disappeared, so the remaining traffic was concentrated around midday (peak 11 UTC instead of 08 UTC). All results can be explored in **CoSky**, an interactive dashboard that runs offline in any browser and traces every displayed number back to its source table.

---

## 1. Introduction

**Problem.** In spring 2020 most European countries closed borders and restricted travel because of COVID-19. Official statistics (EUROCONTROL, Eurostat) report the size of the resulting drop in flights, but only as national or network totals and usually without uncertainty. They do not show *where* inside Europe traffic held up, *at what time of day* it disappeared, or *which kinds of aircraft* kept flying.

**Motivation.** Open, crowdsourced ADS-B data from the OpenSky Network makes it possible to look at the same event in space and time, at no cost and in a fully reproducible way. Before such data can be used for transport planning or crisis monitoring, however, one has to know how far volunteer data can be trusted: receivers come and go, and a drop in recorded flights could partly be a drop in coverage. The COVID-19 collapse is an ideal test case, because its size is known from official sources. If crowdsourced data reproduces the official number, it can also be trusted for the questions that official totals cannot answer.

**Resources.** The project uses only open data and open-source software:

| Resource | Use |
|---|---|
| OpenSky COVID-19 flight lists (Zenodo 4601479), January–April 2019 and 2020 | 17.2 million flight records, 1.2 GB compressed |
| EUROCONTROL and Eurostat reports | external benchmark for the size of the drop |
| Python 3.12 with pandas 2.3, NumPy 2.3, pyproj 3.7, SciPy 1.18, scikit-learn 1.9, Matplotlib 3.10, pyarrow 26, Jupyter | cleaning, analysis, models and figures |
| HTML, JavaScript, Canvas and SVG, Tabler 1.8 CSS | the CoSky dashboard |
| Natural Earth 1:50m outlines | coastlines and borders on the dashboard map |
| GitHub and Google Drive | code and documentation (GitHub), raw and processed data (Drive) |

The team has four members; each owns one stage of the pipeline (Appendix B).

**Research questions.**

| | Research question |
|---|---|
| **RQ1** | How much did recorded air traffic over Europe fall from April 2019 to April 2020, how certain is that number, and does it agree with official statistics? How large is the drop compared with the traffic expected without the pandemic, and when did it start? |
| **RQ2** | Did the daily cycle only shrink, or did its shape change? |
| **RQ3** | Was the drop the same everywhere? Which countries, airports, connections and aircraft types lost the most and the least? |
| **RQ4** | Could the drop be an artefact of changes in OpenSky receiver coverage? |
| **RQ5** | Can areas be grouped by their daily rhythm, and did those groups react differently? |

**Structure.** Section 2 reviews related work. Section 3 describes and analyses the dataset. Section 4 explains the methods and models, Section 5 the implementation and the dashboard. Section 6 presents the results, Section 7 discusses validity and limitations, Section 8 lists future work, and Section 9 concludes.

## 2. Related work and state of the art

**The OpenSky Network.** OpenSky is a crowdsourced network of ADS-B and Mode S receivers run by volunteers, universities and companies (Schäfer et al., 2014). Its COVID-19 flight lists (Strohmeier et al., 2021; Olive et al., 2021) were released specifically so that researchers could study the pandemic's effect on aviation. Each row is one flight with its first and last detection, aircraft identity and, where possible, origin and destination airports. Strohmeier et al. describe the derivation of the lists and warn that coverage is uneven: dense in Europe and North America, sparse over oceans, Africa and parts of Asia. The `traffic` library (Olive, 2019) is the standard open toolbox for processing such data; we use plain pandas because we need only endpoints.

**Official statistics.** EUROCONTROL publishes daily traffic counts for the European network. Its Network Operations Report 2020 gives −88.2 % flights in April 2020, the comprehensive assessment of 7 May 2020 −89 % for intra-European flows, and the Performance Review Report 2020 analyses the whole year. Eurostat reports −91 % commercial flights in the EU. These are network or country totals, based on flight plans rather than observation, and come without spatial detail or uncertainty.

**Studies of COVID-19 and aviation.** Sun, Wandelt and Zhang (2020) analysed worldwide flight data as a complex network and showed how the global network shrank and fragmented as countries closed, region by region. Suzumura et al. (2020) used OpenSky-derived flight data to compare countries and found strong differences in the timing and depth of the collapse. Both work at the network level (airports and links) and at a global scale; neither checks the data against an independent benchmark or isolates coverage effects. Our study takes the complementary view: a single, well-covered region, a fine equal-area grid, hourly resolution, explicit uncertainty and a coverage-robustness analysis.

**Counterfactual baselines.** Measuring an intervention against "what would have happened anyway" is standard in causal time-series analysis, for example Bayesian structural time-series models (Brodersen et al., 2015). With only a few pre-pandemic months we use a simpler, transparent version: a log-linear regression with seasonal, weekday and holiday terms, Duan's (1983) smearing estimator to back-transform predictions, and a moving-block bootstrap (Künsch, 1989) for prediction intervals with correlated residuals.

**Spatial aggregation.** Counting points in areal units makes results depend on the size and placement of the units, the Modifiable Areal Unit Problem (Openshaw, 1984). We use nested equal-area grids in EPSG:6933 so that only the size changes, and report results for three sizes.

**Clustering and tests.** We group areas by their daily profile with k-means (Lloyd, 1982; scikit-learn, Pedregosa et al., 2011) and choose the number of groups with the silhouette score (Rousseeuw, 1987). Uncertainty comes from the bootstrap (Efron and Tibshirani, 1993), and group differences are tested with rank-based tests (Kruskal and Wallis, 1952; Mann and Whitney, 1947).

**Movement visualisation.** Andrienko et al. (2013) describe the visual analytics of movement data: aggregating trajectories into spatial units and time slices, and linking maps with temporal views. Shneiderman's (1996) mantra "overview first, zoom and filter, then details on demand" guides interactive visualisation design. Public dashboards such as EUROCONTROL's traffic dashboard show national time series but no hour-by-hour maps and no provenance. CoSky follows the Andrienko et al. scheme (grid cells × hours, linked map and time chart) and Shneiderman's mantra (Europe overview → cell → hour), and adds something those dashboards lack: every number on screen can be traced to a row of a source table and is checked live.

## 3. Data

### 3.1 Source and structure

OpenSky Network COVID-19 flight lists for April 2019 and April 2020 (Zenodo record 4601479). Each row describes one flight with 16 columns: callsign, aircraft ICAO 24-bit address (`icao24`), registration, type code, origin and destination airport (OpenSky estimates), first and last message time (`firstseen`, `lastseen`), and latitude, longitude and altitude of the first and last detection. Coordinates are WGS84 and altitudes are in metres. The two April files contain 3,218,007 flights (2,375,102 in 2019 and 842,905 in 2020). For the seasonal baseline we also use the January–March files of both years (13,970,364 further flights). Every file is checked against its MD5 checksum from Zenodo.

Missing values are common in the descriptive columns: the type code is blank for 22 % (2019) and 41 % (2020) of flights, origin for 32 % and 23 %, destination for 25 % and 15 %. Positions and times are almost complete: only 103 endpoints have invalid coordinates.

**What the data can and cannot show.** Each flight gives at most two positions, its first and its last detection, and these are mostly close to airports (median endpoint altitude 610 m in 2019). The data therefore measures *where and when flights start and end*, not air traffic along routes. There are no intermediate positions, no measured speed and no information about receiver uptime. A cell with no detections may still have been overflown.

**Study area.** A rectangle in the equal-area projection EPSG:6933 (x from −1,400 to 3,400 km, y from 4,200 to 6,600 km; about 14.5° W – 35.0° E and 35.2° – 64.1° N). It covers continental Europe, the British Isles, southern Scandinavia, western Turkey and the North African coast. Northern Scandinavia, Moscow and the Canary Islands lie outside. Of the 6.43 million cleaned endpoints, 4,743,838 (2019) and 1,682,990 (2020) fall in April, and 1,283,260 and 168,976 of those inside the rectangle (27 % and 10 % of the world total).

**Why only Europe.** The OpenSky flight lists cover the whole world, but we deliberately restrict the study to Europe, for five reasons:

1. *Receiver coverage.* OpenSky relies on volunteer receivers, and they are densest in Europe. Over large parts of Africa, Asia, South America and the oceans many flights are seen late, partly or not at all. A global comparison would mix real changes in traffic with gaps in coverage, which is exactly the artefact RQ4 sets out to rule out.
2. *An official benchmark.* EUROCONTROL publishes traffic figures for the European network (−88.2 % flights in April 2020). This lets us check our estimate against an independent source (RQ1); we have no equally consistent benchmark for the other regions.
3. *One pandemic phase.* European lockdowns started within about a week of each other (Italy 9–10 March, Spain 14 March, France 17 March 2020), so April 2020 is one clear lockdown month and one onset date (11 March) is meaningful. Globally the phases differ: Chinese traffic collapsed in February and was already recovering in April, while other regions closed later. One April-to-April number for the world would average different stages of the pandemic.
4. *Equal-area grids and data size.* A single rectangle in EPSG:6933 keeps the 50, 100 and 200 km cells equal in area and the grid small enough for an offline dashboard (4,608 cells at 50 km). A global 50 km grid would have about 200,000 cells, most of them over oceans with no detections.
5. *Practical problems with the worldwide data.* Each monthly file covers the whole world (about 17 million flights for the eight months we use, 1.2 GB compressed). Downloading the large worldwide files failed several times, and loading all worldwide rows at once was too heavy for our laptops. Our code therefore reads the files in chunks and keeps only the endpoints inside the European rectangle; a worldwide analysis would also need a worldwide grid, coverage checks per region and a much larger dashboard.

The global figures in Section 3.2 are shown only as context. A global comparison is possible with the same data and code, but it would need a separate coverage analysis for each region; we list it as future work (Section 8).

### 3.2 Exploratory analysis

The exploratory analysis (notebook 03) first looks at the whole cleaned April data, then at the European rectangle.

**Activity.** Worldwide, recorded endpoints fell by 64.5 % and flight records by 64.5 %, but the number of distinct aircraft only by 2.7 % (Figure 1). Almost every aircraft that flew in April 2019 also flew at least once in April 2020, but far less often. This already shows that "distinct aircraft over a month" is a poor measure of traffic; we therefore count distinct aircraft *per hour* and endpoint events.

![Figure 1](../outputs/analysis_outputs/01_activity.png)
*Figure 1. Worldwide endpoints, distinct aircraft and flight records in April 2019 and April 2020.*

Figure 2 shows the same effect per aircraft. The median aircraft had 16 endpoints (8 flights) in April 2019 but only 8 in April 2020, and the mean fell from 62 to 23. In 2020, 21 % of the aircraft were seen on only one flight, against 12 % in 2019. The cumulative curves do not cross: the whole fleet flew less, not only a few busy aircraft.

![Figure 2](../outputs/analysis_outputs/05_intensity.png)
*Figure 2. Cumulative distribution of endpoints per aircraft (log scale).*

**Altitude.** Most endpoints are detected near the ground: the median altitude is 610 m in 2019 and 419 m in 2020 (Figure 3). The 2019 histogram has a second, smaller peak at 10–12 km, the cruise level of airliners that enter or leave receiver coverage in flight. This peak almost disappears in 2020, and the interquartile range halves from 2,911 m to 1,379 m. Fewer through-flights at cruise level and a larger share of short, low flights explain the shift. A few values up to 38.6 km survive cleaning because they are inside the allowed range of −1,000 to 40,000 m; they are extremely rare and do not affect medians or counts.

![Figure 3](../outputs/analysis_outputs/02_altitude.png)
*Figure 3. Endpoint altitude: normalised distribution (left) and quartiles with full range (right).*

**Short-link displacement rate.** For the few endpoints that have a second endpoint of the same flight within 15 minutes (2.7 % in 2019, 4.1 % in 2020), distance divided by elapsed time gives a rough rate. It is not a measured speed. In 2019 the rates are bimodal, with peaks near 200 km/h (climb and approach) and 600 km/h (cruise). In 2020 the cruise mode is much weaker and the median falls from 389 to 221 km/h (Figure 4).

![Figure 4](../outputs/analysis_outputs/03_proxy.png)
*Figure 4. Endpoint displacement rate for short links: distribution (left) and quartiles (right).*

Figure 5 plots altitude against this rate for a random sample. Endpoints below 2 km move slowly (under 400 km/h), and endpoints above 5 km move at 500–900 km/h, as expected for climbing and cruising aircraft. Both years follow the same relation, so the 2020 shift in Figure 4 comes from a different mix of flights, not from different behaviour. The few points above 15 km are the implausible altitudes mentioned above.

![Figure 5](../outputs/analysis_outputs/04_proxy_relationship.png)
*Figure 5. Altitude versus displacement rate, short links only (random sample).*

**Time of day and day of month.** Worldwide, endpoints peak at 15 UTC and are lowest at 03 UTC in 2019 (Figure 6). In 2020 the curve is lower at every hour and its minimum moves to 06–07 UTC. A worldwide UTC profile mixes time zones (15 UTC is the afternoon in Europe and the morning in the Americas), which is one more reason to analyse Europe separately. The daily series shows a clear weekly rhythm in 2019 (between 142,000 and 171,000 endpoints a day, lower on Saturdays) and a much lower, flatter level in 2020 (39,000–69,000). The lowest 2020 day worldwide is Easter Sunday, 12 April. The fall in daily distinct aircraft on 12–13 April 2020 shows that the holiday further reduced traffic during the lockdown.

![Figure 6](../outputs/analysis_outputs/06_temporal.png)
*Figure 6. Worldwide mean hourly endpoints and distinct aircraft (top) and daily totals (bottom).*

The heat map in Figure 7 shows every hour of every April day on one colour scale. In 2019 the busy afternoon band (12–20 UTC) is interrupted only by slightly darker rows on Sundays and the Easter weekend. In 2020 the whole month is dark, and the night and morning of the Easter weekend (12–13 April) are the darkest part of the image.

![Figure 7](../outputs/analysis_outputs/07_heatmap.png)
*Figure 7. Worldwide endpoints per hour on every April day, same colour scale for both years.*

**Weekdays.** Averaged per weekday (Figure 8), 2019 traffic was highest on Thursday (167,000 endpoints) and lowest on Saturday (147,000). In 2020 the maximum moved to Wednesday (62,000) and the minimum to Sunday (47,000). Within Europe the weekend fell most: Saturday −89.2 % and Sunday −90.1 %, against −84.5 % on Wednesday. Leisure travel, which concentrates at weekends, stopped almost completely, while some business, cargo and essential flights continued on working days.

![Figure 8](../outputs/analysis_outputs/08_weekday.png)
*Figure 8. Average daily endpoints by weekday.*

**Hourly medians.** Figure 9 shows how the typical endpoint altitude and displacement rate vary with the hour. In 2019 the median altitude is almost constant at 610 m, a rounding level of the altitude reports (2,000 ft), with small deviations at night. In 2020 it is 360–570 m and highest in the early morning, when few flights depart and a larger share of endpoints are aircraft entering coverage in flight. The displacement rate is highest at night and in the morning (long-haul arrivals at cruise) and lowest in the evening, in both years.

![Figure 9](../outputs/analysis_outputs/09_hour_measurements.png)
*Figure 9. Hourly median altitude (left) and short-link displacement rate (right), worldwide.*

**Where flights start and end in Europe.** Figure 10 maps the monthly density of endpoints (top) and of aircraft presences (bottom) on the 100 km grid, on a shared logarithmic scale. In 2019 the hotspots are the large hubs: London (2,547 endpoints per 10,000 km² per day), Paris (1,954), Frankfurt (1,269), Madrid (1,027) and Munich (969). In 2020 the whole map darkens by about one order of magnitude, and many cells, especially in the south, the east and over the sea, record nothing at all (light grey). The 2020 ranking changes: Frankfurt (245) is ahead of London (219), and the cargo hubs Leipzig (156) and Cologne (141) are now in the top five. The two rows are almost identical, which anticipates the result that endpoints and aircraft presences rank cells the same way (Section 7).

![Figure 10](../outputs/analysis_outputs/10_density_maps.png)
*Figure 10. Endpoint density (top) and aircraft-presence density (bottom) per 100 km cell. Grey = no recorded endpoints.*

Splitting the day into four six-hour periods (Figure 11) shows the daily cycle in space. In 2019, 06–17 UTC is busy everywhere and the night (00–05 UTC) is much sparser. In 2020 the night map is almost empty, and even at midday the activity is concentrated in a core from the Benelux countries to Germany, Switzerland and Scandinavia.

![Figure 11](../outputs/analysis_outputs/11_spatial_time.png)
*Figure 11. Endpoint density by six-hour UTC period on the 100 km grid, same colour scale.*

**First–last connections.** Pairing the two endpoints of a flight gives a straight connection, not the route flown. Of 3.2 million complete pairs, 564,737 (2019) and 71,007 (2020) have both endpoints in the rectangle in the same April with a plausible duration and displacement. Figure 12 draws three examples per year at the 10th, 50th and 90th percentile of distance: 188, 756 and 1,816 km in 2019, but only 2.7, 265 and 1,258 km in 2020. The typical regional connection became much shorter, because short domestic and helicopter flights made up a larger share. All six examples match their two cleaned endpoints exactly. Only the endpoints, not the lines, enter the grid counts.

![Figure 12](../outputs/analysis_outputs/15_first_last_connections.png)
*Figure 12. Example first–last connections at the 10th, 50th and 90th distance percentile.*

**Data quality in the region.** Figure 13 compares three quality indicators. In the rectangle, missing altitude rose from 3.2 % to 4.3 %, while worldwide it fell from 1.2 % to 0.8 %. Repeated events of the same aircraft in the same cell-hour rose from 1.9 % to 6.2 %. With few flights, short circuits and helicopter shuttles that touch the same cell twice in an hour weigh more. This is why the map counts distinct aircraft per cell-hour rather than raw rows. Missing airport codes fell from 20.7 % to 12.6 %, because a larger share of the remaining flights start and end at known airports.

![Figure 13](../outputs/analysis_outputs/14_bias.png)
*Figure 13. Data-quality indicators for the European region.*

## 4. Methods and models

**Cleaning** (notebook 02, `src/cleaning.py`). Each flight is split into two endpoint observations. Exact duplicates, invalid aircraft IDs, unusable or reversed times and invalid coordinates are removed. Endpoints of the same aircraft at the same time with conflicting coordinates are dropped (834). Coincident duplicates are merged (421), and implausible or conflicting altitudes are cleared. In total 6,434,656 of 6,436,014 candidate endpoints (99.98 %) are kept. Every rule is counted in `cleaning_report.csv`. A new segment starts when the aircraft or flight changes or after a gap of more than 15 minutes, and links faster than 1,400 km/h are flagged (6 endpoints).

**Cleaning diagnostics** (notebook 05). A waterfall chart shows how many endpoints each rule removed (Figure C1). We also vary the segment gap threshold from 5 to 60 minutes to test how much the 15-minute rule matters (Figure C2). Removed endpoints have no usable coordinates, so instead of a before/after map we map the 85 European endpoints that cleaning kept but changed or flagged (Figure C3). They are scattered over the busiest airports, so cleaning does not bias any region.

**Grids and measures** (notebook 03, `src/analysis.py`). Endpoints inside April and inside the rectangle are assigned to cells of three aligned equal-area grids (50, 100 and 200 km; 4,608, 1,152 and 288 cells). For every cell and UTC hour we count *endpoint events* (rows) and *distinct aircraft* (unique ICAO addresses), which gives 783,901 occupied cell-hours. Regional hourly totals are deduplicated separately, because one aircraft can appear in several cells in the same hour. Monthly cell maps use *presences*: the sum of hourly distinct aircraft. The 100 km grid is the main reporting scale.

**Grid-size sensitivity** (notebook 03). The same data on the three grids (Figure 14) show the trade-off. The 50 km grid separates individual airports but leaves many cells sparse; the 200 km grid is smooth but merges neighbouring airports. Figure 15 quantifies this. Occupied cells rise from 73 % (50 km) to 93 % (200 km) in 2019, and from 53 % to 90 % in 2020. Sparse cells with fewer than ten events fall from 34 % to 3 % in 2019 and from 57 % to 14 % in 2020. The peak presence density falls from 8,313 to 662 per 10,000 km² per day, because big cells average a hub with its empty surroundings. The overlap of the top 10 % cells between grids is low (Jaccard 0.17–0.40), so hotspot statements must always name the grid. We use 100 km as the main scale: it keeps three quarters of the cells occupied even in 2020, and it still separates the large hubs.

![Figure 14](../outputs/analysis_outputs/12_sensitivity_maps.png)
*Figure 14. The same April data on 50, 100 and 200 km grids, same colour scale.*

![Figure 15](../outputs/analysis_outputs/13_sensitivity_metrics.png)
*Figure 15. Occupied cells, sparse cells (< 10 events) and peak presence density by grid size.*

**Calendar.** 1 April was a Monday in 2019 and a Wednesday in 2020, and Easter fell on 21 April 2019 and 12 April 2020. Besides comparing whole months, we therefore pair each 2020 day with the 2019 day on the same weekday.

**Uncertainty** (notebook 04). For each measure we resample the 30 days of each year with replacement 10,000 times and report the 2.5th–97.5th percentile of the percentage change (bootstrap 95 % CI). For the weekday pairs we report the geometric mean change with a bootstrap CI and a two-sided sign test.

**Statistical tests** (notebook 05). The distributions are skewed and the hours are not independent, so we use rank-based tests. The Kruskal–Wallis test checks whether endpoint counts differ between the 24 hours of the day (effect size ε²). The Mann–Whitney U test compares daytime and night hours, the daily night share in 2019 and 2020, and the per-cell change in the two k-means groups (effect size: rank-biserial correlation r). Spearman's ρ compares cell rankings across grid sizes and between the two measures.

**Local time.** UTC mixes time zones: 08:00 UTC is 09:00 in London and 11:00 in Istanbul. For endpoints with an assigned airport (about 80 % of the European endpoints), we convert the time to that airport's local summer time, using the ICAO country prefix (UTC+1, +2 or +3).

**External benchmark.** We compare our estimate with EUROCONTROL's Network Operations Report 2020 (−88.2 % flights in April 2020), its traffic assessment of 7 May 2020 (−89 % intra-ECAC) and Eurostat (−91 % commercial flights in the EU).

**Model 1: seasonal baseline** (notebook 06, `src/baseline.py`). A plain April-to-April comparison mixes the pandemic with everything that changes in a year anyway: traffic growth, growth of the OpenSky receiver network and the calendar. We therefore model what April 2020 *would have been*. The six extra months are cleaned with the same rules (`src/cleaning.py`) and cut to the same rectangle; on the April files this reproduces the daily counts of notebook 03 exactly. We fit a log-linear regression on daily counts,

log(count) = β₀ + β₂₀₂₀·[year 2020] + γ_month + δ_weekday + η·[holiday] + ε,

on all 180 pre-pandemic days (January–April 2019, January–February 2020). The month terms learn the seasonal rise towards spring from 2019, the weekday terms the weekly cycle, the holiday term 1 January and Easter Friday–Monday, and β₂₀₂₀ the year-on-year level change from January–February 2020. That level change includes both real traffic growth and the growth of receiver coverage, so the baseline also corrects for the second. March 2020 is excluded from training because the decline began during it. The coefficients are estimated by ordinary least squares. Predictions are back-transformed with Duan's smearing estimator, because exp(E[log y]) underestimates E[y]. The 95 % prediction intervals come from a moving-block bootstrap (7-day blocks, 5,000 replicates, the model refitted each time), because the residuals of neighbouring days are correlated. We validate the model by a backtest: refit without February 2020 and predict that unseen, normal month. The *onset* is the first day from which every later day lies below the lower 95 % bound.

**Model 2: coverage robustness.** We repeat the comparison on subsets that need less luck with receivers. These are cells that recorded endpoints on every day of both months, endpoints detected below 1,000 m (which require a nearby receiver), endpoints at the 50 busiest airports, and all cells except those flagged for a suspicious rise in low-altitude share.

**Model 3: clustering.** Each busy 100 km cell (≥ 2,000 endpoints in April 2019, 116 cells) is described by its 2019 daily profile, the share of its endpoints in each UTC hour. K-means (scikit-learn, 20 initialisations) groups the cells; the number of groups k = 2…6 is chosen by the silhouette score.

**Regional studies** (notebook 03b). Type codes are joined to the eligible connections and grouped into eight aircraft classes. Each connection links two 100 km cells; pairs within one cell or under 1 km are excluded, and both directions are pooled. For each clock hour we compute the share of events in the 50 busiest 2019 cells (hub share) and the Gini coefficient of events over cells. The Gini coefficient depends on the number of events, so we compare it on 30 random equal-size subsamples. Finally, we compare the altitude of first and last detections by year.

## 5. Implementation

### 5.1 Code structure

The repository separates reusable functions (`src/`), the analysis steps (`notebooks/`), the generated tables and figures (`outputs/`), the dashboard (`dashboard/`) and checks (`scripts/`). Each notebook reads only the outputs of earlier steps, so the pipeline runs top to bottom:

```
data/raw (Zenodo .csv.gz) → 02 cleaning → data/processed → 03 analysis → outputs/analysis_outputs
                                                         ├→ 03b regional studies → outputs/regional_studies
                                                         ├→ 04 evaluation        → outputs/evaluation
                                                         ├→ 05 statistics, bias  → outputs/statistics
            data/raw (Jan–Apr) → 06 seasonal baseline   → outputs/seasonal_baseline
                                   outputs/* → dashboard/build_dashboard.py → dashboard/index.html
```

| Module | Functions | Purpose |
|---|---|---|
| `src/cleaning.py` | `endpoints`, `resolve`, `segments`, `haversine_km` | Split flights into endpoints and apply the validity rules, counting each removal under the first rule that applies. Merge or drop endpoints that share aircraft and time. Build 15-minute segments and flag implausible links. |
| `src/analysis.py` | `inside`, `cell_number`, `grid_counts`, `hourly_counts`, `displacement_km` | Study rectangle and grid constants. Row-major cell number from projected coordinates. Distinct aircraft and endpoint events per cell-hour. Regional hourly totals including empty hours. |
| `src/baseline.py` | `europe_daily`, `design`, `fit`, `predict_with_interval` | Daily European counts for any monthly file (same rules as notebooks 02 and 03). Design matrix with year, month, weekday and holiday terms. OLS on log counts. Duan-smeared predictions with moving-block bootstrap intervals. |

| Notebook | Owner | Main steps |
|---|---|---|
| `02_data_cleaning` | Omar | Reads each raw file in chunks as text, checks MD5, groups rows by aircraft-ID prefix so that all records of one aircraft are processed together, applies `src/cleaning.py`, writes the cleaned positions, segments and cleaning report, and reads them back to verify. |
| `03_analysis_lead` | Harun | Projects endpoints to EPSG:6933, filters to April and the rectangle, builds the cell-hour tables for all three grids, the regional hourly and daily tables, all EDA figures, hotspots, grid-size sensitivity, coverage diagnostics and the cell-786 trace. |
| `03b_regional_studies` | Faris | Joins type codes, builds the connection network, hourly concentration, endpoint coverage by role, and the Easter comparison. |
| `04_evaluation` | Tarik | Bootstrap CIs, weekday pairing and sign test, benchmark, hourly shape, change map, countries and airports, coverage robustness, k-means clustering. |
| `05_statistics_and_bias` | Tarik | Rank-based tests, MAUP (Spearman), local time, cleaning waterfall and gap sensitivity, bias indicators. |
| `06_seasonal_baseline` | Tarik | Counts January–April of both years with `src/baseline.py`, fits the model, runs the backtest and the bootstrap, and finds the onset. |

**Performance.** The raw files do not fit comfortably in laptop memory as Python objects, so every reader works in chunks (100,000 rows in cleaning, 250,000 in the baseline). All columns are read as text to keep leading zeros in aircraft IDs and to control parsing. The European cell-hour tables are stored as Parquet, the rest as CSV. Notebooks 03, 03b, 04 and 05 each run in under a minute on a 16 GB laptop; cleaning and the baseline take several minutes because they read the raw files.

### 5.2 The CoSky dashboard (GUI)

**Build.** `dashboard/build_dashboard.py` reads the output tables and writes one self-contained file, `dashboard/index.html` (9.8 MB). The 783,901 cell-hours are sorted by hour and cell and packed as typed arrays: cell numbers as 16-bit integers, aircraft and event counts as 8-bit integers, plus one offset per hour. The arrays are base64-encoded into a JSON object that is inserted into `dashboard/template.html`. In the browser the arrays are decoded once, after which any hour of any grid can be drawn without a server. The build script stops with an error if any check fails. The checks are: every cell joins its geometry; the grid has the expected size and origin; the events summed over cells equal the regional total in every one of the 1,440 hours; and the reference cell 786 contains 42 aircraft and 45 events.

**Interface.** The page (Figures 32–34) has five parts:

1. *Controls.* What the map shows (planes per hour or change 2019→2020), year, day, hour with a Play button, and square size (50, 100, 200 km). *More options* opens the count measure (aircraft or first and last detections), an altitude filter, the weekday or date comparison, six example flights, a hatched layer for cells with poor low-level coverage, and a reference check that jumps to cell 786.
2. *Key numbers.* Aircraft and detections over Europe in the selected hour, and the same hour in the other year with the percentage change.
3. *Map and details.* A Canvas map of the selected grid with a logarithmic colour scale, coastlines and borders. Hovering shows a square's values; clicking pins it and switches the average-day chart to that square. A line under the map re-checks live that the cell values add up to the regional total.
4. *COVID-19 effect.* The seasonal-baseline result (−87.6 %) with the actual and expected daily traffic, the 95 % range and the onset.
5. *Models & analysis.* The k-means groups on a map with their average day and silhouette scores, the coverage-robustness bars with the EUROCONTROL line, the fleet mix, the hub share by hour and the table of statistical tests.

Below these is an altitude histogram for the selected hour and a short "About the data" panel with technical notes and sources.

**Design choices.** The interface follows "overview first, zoom and filter, details on demand": the default view shows all of Europe at one hour, controls filter it, and hovering or clicking gives the details. Colours are consistent across the page: blue is always 2019 and orange always 2020. The change map uses a diverging scale centred on the European change, so the colour shows whether a cell did better or worse than Europe. Both years share one colour scale so that maps can be compared. The dark theme keeps the bright traffic cells readable against the map. All charts are drawn directly in SVG or Canvas, with no plotting library.

*Why a hand-written HTML page and not Tableau, Power BI or a Python server (Dash, Streamlit)?* (1) It opens offline in any browser, with nothing to install, which matters for grading and for the live demo. (2) The data are small once aggregated: 784,000 cell-hours fit in about 9 MB as packed typed arrays, so every interaction is instant. (3) We control exactly which table and row each number comes from, so the page can show its source and re-check the totals on every change. (4) Proprietary tools would need licences and would hide the joins. The cost is more code and no built-in map tiles; we draw coastlines and borders ourselves.

### 5.3 Verification

`scripts/verify_exports.py` re-reads the delivered outputs and checks that they are consistent: the European daily, hourly-profile and weekday tables match the hourly totals; the altitude-band tables add up to the cell-hour and regional totals; all 783,901 cell-hours match one of the 6,048 cell geometries; every one of the 1,440 regional hours reconciles on each grid; and the reference cell holds 42 aircraft and 45 events. It runs without the large raw files. Regenerated outputs were compared with the delivered ones and matched to within 10⁻⁸. Column definitions are in `docs/DATA_DICTIONARY.md`, and the verification log in `docs/VERIFICATION.md`.

## 6. Results

### RQ1 – Size of the drop and agreement with official statistics

| Measure (European rectangle) | April 2019 | April 2020 | Change | 95 % CI |
|---|---:|---:|---:|---:|
| Endpoint events per day | 42,775 | 5,633 | **−86.8 %** | −87.8 to −85.9 % |
| Distinct aircraft per hour (mean) | 1,651 | 201 | **−87.8 %** | −88.7 to −87.0 % |
| Distinct aircraft per day | 6,902 | 1,651 | −76.1 % | −77.4 to −74.8 % |

On the same weekday, every one of the 30 days was lower in 2020 (geometric mean −87.1 %, CI −88.0 to −86.2 %, sign test p = 1.9 × 10⁻⁹). The daily distinct-aircraft count falls less because an aircraft that flies once a day counts the same as one that flies six times. This is the same effect as in Figure 1.

![Figure 16](../outputs/evaluation/01_benchmark.png)
*Figure 16. Our estimate (with 95 % CI) next to official figures. Volunteer ADS-B data reproduces the official drop within about 1.5 percentage points.*

![Figure 17](../outputs/evaluation/02_daily_aligned.png)
*Figure 17. Daily endpoints, with each 2020 day paired with the 2019 day on the same weekday. The lowest day of 2020 in our data, Easter Sunday 12 April, is also EUROCONTROL's lowest day of the year.*

In 2019 the Easter days were ordinary days (100–102 % of the median of the same weekday). In 2020 Good Friday, Easter Sunday and Easter Monday reached only 80 %, 79 % and 64 % of their weekday median. During the lockdown the holiday removed a further fifth to a third of the remaining traffic.

**Seasonal baseline: drop against the expected traffic.** The model explains 82 % of the day-to-day variance of the pre-pandemic days (residual SD 4.6 %). In the backtest it predicted the unseen February 2020 with a mean absolute daily error of 3.7 %, a monthly total within 0.1 %, and 93 % of the days inside the 95 % interval, so it is well calibrated. Before the pandemic, OpenSky recorded 5.6 % more European endpoints than a year earlier (year effect), and April is 29 % busier than January. The expected April 2020 is therefore **5.9 % above** April 2019, not equal to it.

| Measure | April 2019 | Expected April 2020 | Observed April 2020 | Naive change | **Change vs expected** | 95 % CI |
|---|---:|---:|---:|---:|---:|---:|
| Endpoint events (month) | 1,283,260 | 1,358,285 | 168,976 | −86.8 % | **−87.6 %** | −88.5 to −86.6 % |
| Mean hourly distinct aircraft | 1,651 | 1,744 | 201 | −87.8 % | **−88.5 %** | −89.4 to −87.6 % |

The model-based estimate is 0.8 points larger than the naive one and only 0.6 points from EUROCONTROL's −88.2 % (Figure 19). Recorded traffic stayed inside the expected range until 10 March and left it permanently on **11 March 2020**, the day the WHO declared COVID-19 a pandemic and the day after Italy's national lockdown. It then fell within two weeks from about 40,000 to under 10,000 endpoints a day. March 2020 as a whole was 38 % below expectation.

![Figure 18](../outputs/seasonal_baseline/08_seasonal_baseline.png)
*Figure 18. Left: the model fitted to January–April 2019. Right: 2020, with the expected traffic without COVID-19 (grey band, 95 % prediction interval) and the observed traffic (orange). The shaded part is the training period; the dotted line is the onset of the drop.*

![Figure 19](../outputs/seasonal_baseline/09_naive_vs_baseline.png)
*Figure 19. The naive April-to-April change, the change against the seasonal baseline (with 95 % CI) and the official EUROCONTROL figure.*

### RQ2 – Shape of the daily cycle

The 2020 curve is not a scaled-down copy of 2019 (Figure 20, right). In 2019 activity rose steeply at 04–05 UTC (06–07 CEST), stayed on a broad plateau from 08 to 16 UTC and fell after 20 UTC. In 2020 the early-morning rise (05–07 UTC) and the evening wave (16–21 UTC) lost a larger share than midday, so the remaining traffic was concentrated between 09 and 14 UTC, with a peak at 11 UTC. The night hours (00–03 UTC) gained share: endpoints between 00 and 06 UTC rose from 10.5 % to 11.4 % of the day (+1.0 percentage points, CI +0.3 to +1.6). The correlation between the two normalised profiles is 0.91. This pattern is consistent with the scheduled passenger banks at the start and end of the day being cancelled, while cargo and other non-scheduled flights continued at night.

The tests confirm this. Hour of day explains most of the variation in hourly endpoints in both years (Kruskal–Wallis H = 653 in 2019 and 610 in 2020, p < 10⁻¹⁰⁰, ε² = 0.91 and 0.85, a large effect). Day hours are busier than night hours in both years (Mann–Whitney, |r| = 0.83 and 0.75). The daily night share rose from a median of 10.7 % to 11.7 % (Mann–Whitney p = 0.02, |r| = 0.35, a medium effect), in line with the bootstrap result above.

![Figure 20](../outputs/evaluation/03_hourly_shape.png)
*Figure 20. Left: mean endpoints per UTC hour in Europe. Right: the same curves as a share of the daily total, which compares shape only.*

**In local time** (Figure 21) the change is even clearer. The 2019 local profile has the typical airport shape: a steep morning bank from 06:00, a plateau and an evening bank until about 22:00. In 2020 the local peak moved from 11:00 to 15:00. The share of endpoints between 06:00 and 09:00 local time fell from 14.1 % to 9.8 %, and the share between 17:00 and 21:00 from 22.6 % to 18.8 %.

![Figure 21](../outputs/statistics/04_local_time.png)
*Figure 21. Daily cycle as a share of endpoints, in UTC (left) and in the local time of the airport (right).*

### RQ3 – Where traffic fell most and least

Across the 358 cells with enough 2019 traffic to compare, the change ranged from −99.5 % to −59 % (10th–90th percentile). The median cell fell by 93 %, more than the region as a whole (−87 %). Busy cells therefore held up better than quiet ones.

![Figure 22](../outputs/evaluation/04_change_map.png)
*Figure 22. Change in monthly aircraft presences per 100 km cell. White = same as Europe overall; blue = smaller drop; red = larger drop. Cells with fewer than 300 presences in April 2019 are grey.*

The blue cells form a clear pattern: the cargo hubs Leipzig, Liège and Cologne, Frankfurt, southern Norway and parts of Germany and Czechia. Southern Europe, Turkey and many smaller regional airports are dark red.

| Least affected countries | Change | Most affected countries | Change |
|---|---:|---|---:|
| Norway | −56.2 % | Portugal | −94.4 % |
| Czechia | −68.7 % | Latvia | −93.8 % |
| Poland | −77.3 % | Ukraine | −93.5 % |
| Germany | −79.0 % | Spain | −92.7 % |

Among the 20 busiest airports, Frankfurt (−83 %), Dublin (−87 %) and London Heathrow (−87 %) kept the most traffic. Istanbul Sabiha Gökçen (−99.9 %), Paris-Orly (−99.8 %) and London Gatwick (−98.8 %) were almost empty. Orly was closed to commercial traffic from 1 April 2020, which our data reproduces without being told. Hub airports with long-haul and cargo operations stayed open; airports dominated by short-haul leisure and low-cost traffic effectively shut down.

![Figure 23](../outputs/evaluation/05_countries_airports.png)
*Figure 23. Change in endpoints for the 20 busiest countries and airports (by April 2019 endpoints). The dashed line is the European change.*

**Which aircraft kept flying.** The fleet mix of the regional connections changed completely (Figure 24). Narrow-body and regional jets, 69 % of all connections in 2019, fell by 96 % in number (from 390,677 to 17,026) and to 24 % in share. Wide-body jets fell by only 66 %, so their share rose from 3 % to 8 %. Many of them flew cargo: the Boeing 757 freighter type B752 was the third most common type in 2020, after the B738 and A320. Helicopters were the only class that *grew* in number (6,082 → 8,412, +38 %), and their share rose from 1 % to 12 %. Business jets, turboprops and piston aircraft also gained share. The share of connections without a type code rose from 18 % to 34 %, which reflects the larger share of light, state and other aircraft that OpenSky's database does not describe.

![Figure 24](../outputs/regional_studies/fleet_composition.png)
*Figure 24. Share of eligible regional connections by aircraft class.*

**Which connections remained.** Figure 25 draws all 100 km cell pairs with at least 30 connections in the month. In 2019 there are 3,311 such pairs and the network covers the whole continent. The busiest were Istanbul–Ankara (2,122 connections), Toulouse–Paris (2,073), Copenhagen–Stockholm (1,956) and Geneva–London (1,772). In 2020 only 415 pairs remain, mostly around Germany, the Benelux and Scandinavia. The five busiest 2020 connections are all Norwegian: southwestern Norway to the North Sea (647, median 86 km), Bergen–Oslo (488), Stavanger–Oslo (388), Oslo–Trondheim (337) and another North Sea link (336). Together with the rise of the offshore helicopter type S92 (sixth most common type in 2020) this explains why Norway fell least: domestic and offshore oil-and-gas flights were essential and continued.

![Figure 25](../outputs/regional_studies/regional_network.png)
*Figure 25. First–last connections between 100 km cell centres with at least 30 connections in the month.*

**Concentration over the day.** In 2019 the 50 busiest cells held 63–70 % of all daytime events (Figure 26, left). In 2020 their share fell to 48–55 % during the day. The big passenger hubs lost more than the rest of Europe, so the remaining traffic was spread more evenly. At night the picture reverses (right). With equal-size samples, the Gini coefficient of events over cells is about 0.90 during the day in both years. Between 21 and 03 UTC, however, it rose from 0.92–0.94 in 2019 to 0.96–0.98 in 2020: the little night traffic that remained was concentrated in a few cells, the cargo hubs.

![Figure 26](../outputs/regional_studies/hourly_concentration.png)
*Figure 26. Left: share of events in the 50 busiest 2019 cells per UTC hour. Right: Gini coefficient of events over cells in 30 equal-size subsamples (line = mean, band = 95 % range).*

### RQ4 – Robustness to receiver coverage

| Subset | Share of 2019 endpoints | Change |
|---|---:|---:|
| All endpoints | 100 % | −86.8 % |
| Cells covered on all 30 days in both years (113 cells) | 72 % | −85.7 % |
| Endpoints detected at ≤ 1,000 m | 69 % | −84.5 % |
| 50 busiest airports | 55 % | −91.3 % |
| Excluding 66 cells flagged for coverage changes | 89 % | −88.4 % |

All subsets lie between −84.5 % and −91.3 %, and all agree with EUROCONTROL's −88.2 % (Figure 27). If lost receivers explained a substantial part of the drop, the well-covered and low-altitude subsets would show a much smaller decline. They do not, so coverage changes cannot explain the result. The busiest airports fell more than average because they are dominated by scheduled passenger traffic.

![Figure 27](../outputs/evaluation/06_coverage_robustness.png)
*Figure 27. The drop in coverage-robust subsets, compared with EUROCONTROL.*

The 66 flagged cells come from Figure 28. In 2019, 17 % of first and last detections were above 3,000 m, mostly airliners entering or leaving coverage in flight. In 2020 only 5–6 % were, and the share below 1,000 m rose from 72 % to 86 % for first detections and from 66 % to 77 % for last detections. The 2020 flights are shorter and lower, and fewer of them pass through the region at cruise level. Cells where the low-altitude share rose by more than 20 percentage points are flagged, because there a change in coverage and a change in traffic mix cannot be told apart. Removing them makes the drop slightly larger (−88.4 %), not smaller.

![Figure 28](../outputs/regional_studies/coverage_by_role.png)
*Figure 28. Altitude band of the first and last detection by year (share of regional endpoints).*

### Grid size and the Modifiable Areal Unit Problem

The Modifiable Areal Unit Problem (MAUP) says that aggregated spatial results depend on the size and placement of the areal units. Our grids are nested and equal-area, so only the size changes. Summing 50 km cells into 100 km or 200 km cells reproduces the coarse ranking almost perfectly (Spearman ρ ≥ 0.9998 for aircraft presences; ρ = 1 for endpoint events, which add up exactly). Aircraft presences are slightly inflated by fine grids, because an aircraft seen in two fine cells in one hour counts twice: by 0.4–0.9 % in 2019 and by 1.6–3.7 % in 2020. The inflation is larger in 2020, so the change computed on a fine grid is about 1–3 points smaller than on a coarse grid. The ranking of *individual* cells is stable, but the set of *hotspot areas* changes considerably with grid size (Jaccard 0.17–0.40, Figure 15). Conclusions about hotspots should therefore always name the grid size; the regional totals do not depend on it.

### RQ5 – Groups of cells by daily rhythm

The silhouette score is highest for two groups (0.28, versus 0.27 for three and below 0.15 for four or more), so the cells separate into two broad, overlapping types rather than many distinct ones (Figure 29):

- **Group 1, night-active (19 cells, 22 % of endpoints at 00–06 UTC):** the cargo hubs Leipzig, Liège and Cologne, plus cells in the UTC+2/+3 time zones (Istanbul and western Turkey, Kyiv, Bucharest, St Petersburg), where the local morning starts at 03–04 UTC. These cells fell by **−83.7 %**.
- **Group 2, daytime (97 cells, 9 % at night):** typical passenger airports in Central and Western Europe, with a peak at 08 UTC. These fell by **−89.8 %**.

Night operations, mostly cargo, were more resilient than daytime passenger traffic, consistent with RQ2. This holds for the **group totals**, which are dominated by the three large cargo hubs. When every cell counts equally, the difference disappears: the median cell fell by 93.4 % in the night-active group and by 91.8 % in the daytime group (Mann–Whitney p = 0.29, |r| = 0.15). The resilience is therefore a property of a few large cargo airports, not of night-active cells in general.

![Figure 29](../outputs/evaluation/07_clusters.png)
*Figure 29. Left: average 2019 daily profile per group. Right: location of the busy cells by group.*

## 7. Discussion

**Validity.** The main concern with volunteer ADS-B data is coverage: fewer or different receivers could fake a drop. Four independent checks argue against this. The estimate matches official statistics within 1.5 percentage points, and it is stable across coverage-robust subsets. The seasonal baseline, which absorbs the year-on-year growth of the receiver network, gives a slightly *larger* drop. And known real events appear without being modelled: Orly's closure, Easter Sunday being the lowest day, the onset on 11 March, and the Norwegian offshore traffic that kept Norway's decline small. The data are reliable for relative comparisons at the European scale.

**What the numbers mean.** Endpoint events count take-offs and landings that OpenSky detected, not flights flown over a region. The maps therefore highlight airports, not airways. "Distinct aircraft" is sensitive to the time window: per hour it falls as much as the flight count, but over a day or a month it hides the drop.

**Biases in the data** (notebook 05, Figures 30–31).

| Bias | Indicator | Value |
|---|---|---|
| Receiver coverage | 100 km cells (≥ 30 endpoints) where even the lowest 5 % of detections are above 3,000 m | 41.7 % (2019) · 9.9 % (2020) |
| Equipment | Regional connections without an aircraft type code | 127,304 of 635,744 (20.0 %) |
| Edge effects | Flights touching the rectangle with only one endpoint inside | 179,602 of 815,919 (22.0 %) |
| Calendar | Weekdays that occur five times in the month | Mon, Tue (2019) · Wed, Thu (2020) |
| Raw counts vs unique aircraft | Spearman ρ between endpoints and presences per cell | 0.9997 (2019) · 0.9990 (2020) |

*Coverage.* Large parts of eastern and south-eastern Europe and the sea areas are seen only at high altitude (Figure 30). The share of such cells fell in 2020, but not because receivers improved: with few flights, a larger share of endpoints are take-offs and landings rather than detections at cruise level (Figure 28). The proxy mixes coverage and traffic mix, so we show it as context and as a dashboard layer, not as a correction; RQ4 handles coverage directly.

*Equipment.* OpenSky sees only transponder-equipped aircraft whose owners do not block the data, so military, state and many light aircraft are under-represented, and a fifth of the connections have no type code.

*Edge effects.* The rectangle cuts 22 % of the flights that touch it, which then contribute only one endpoint. This affects both years in the same way and only near the border.

*Raw counts vs unique aircraft.* The two maps rank cells almost identically. The median cell has 1.006 endpoints per aircraft presence; the maximum is 1.33 in an East Anglia cell with many short flights (Figure 31). Choosing either measure for the map does not change the conclusions.

![Figure 30](../outputs/statistics/05_coverage_altitude.png)
*Figure 30. Coverage proxy: 5th percentile of endpoint altitude per 100 km cell. Dark cells only see aircraft high up.*

![Figure 31](../outputs/statistics/06_raw_vs_unique.png)
*Figure 31. Endpoint events per aircraft presence, April 2019. Values near 1 mean that raw counts and unique aircraft agree.*

**Limitations.**

- Only first and last detections are available; routes, cruise traffic and overflights are invisible.
- Airport codes are OpenSky estimates and are missing for 21 % (2019) and 13 % (2020) of European endpoints, so the country and airport results cover only the assigned part.
- The study rectangle is not a political or ATC boundary, so it is not identical to EUROCONTROL's area.
- The study covers Europe only (see Section 3.1, *Why only Europe*), so the results describe the European lockdown, not world air traffic.
- The seasonal baseline learns the seasonal pattern from one year (2019) and the year-on-year change from two months (January–February 2020). It cannot rule out other shocks in spring 2020, but none of comparable size is known, and the onset coincides with the pandemic declaration.
- The clustering separates only two weak groups (silhouette 0.28), so the group labels are a simplification.
- Aircraft classes come from type codes, which are missing for a fifth (2019) to a third (2020) of the connections. The fleet shares describe only the coded part.
- The segment gap rule matters for drawing short flights but not for counting: no flight lasts 10 minutes or less, and moving the threshold from 15 to 60 minutes changes the number of segments by up to 22 % (Figure C2). All counts, maps and tests use endpoints and do not depend on it.
- Local time uses one offset per country (ICAO prefix); it ignores the few countries that span several time zones and endpoints without an assigned airport.
- The 15-minute short-link displacement rates cover only 3–4 % of endpoints and are not used for conclusions.

## 8. Future work

1. **Other regions and the whole world.** The pipeline already reads worldwide files in chunks. A global study would need one grid per region (or a hexagonal global grid such as H3), a coverage analysis per region and regional benchmarks, for example from the FAA for the United States.
2. **The recovery.** The Zenodo record continues until 2022. Running the same pipeline month by month would show how and where traffic returned, and whether cargo hubs and Norway also recovered first.
3. **A better counterfactual.** With more pre-pandemic years, the baseline could become a Bayesian structural time-series model with trend and seasonality learned from several years, and could be fitted per country or per cell instead of only for Europe.
4. **Full trajectories.** The OpenSky historical database contains every position report. With trajectories one could measure traffic along airways and over the sea, not only at airports, and replace the coverage proxy by real receiver coverage.
5. **Explaining the differences.** Joining the cell changes with national lockdown stringency (e.g. the Oxford COVID-19 Government Response Tracker), airline type and cargo share would allow a regression of *why* some regions fell less.
6. **Dashboard.** A time-lapse export, country filters, a comparison of two chosen cells, and the connection network as an interactive layer.

## 9. Conclusion

Recorded air traffic over Europe fell by about 87 % between April 2019 and April 2020 (95 % CI 86–88 %), in line with EUROCONTROL's official −88 %. Measured against a seasonal baseline model of the traffic expected without the pandemic, the drop is 87.6 % (95 % CI 86.6–88.5 %), and it began on 11 March 2020. The result is robust to changes in receiver coverage. The drop was uneven. Cargo hubs and night operations, Norway (with its domestic and offshore helicopter flights), Czechia and Germany kept the most traffic, while southern Europe, Turkey and secondary passenger airports almost stopped. Airliners nearly vanished from the fleet mix, while helicopters even grew in number. The daily cycle lost its early-morning and evening passenger waves, leaving a midday peak and a relatively larger night share. Crowdsourced first/last-detection data, once cleaned and checked, is reliable enough to measure such changes in space and time. CoSky lets anyone explore the data and trace every number back to its source table.

---

## Appendix A – Reproducibility

| Step | File | Output |
|---|---|---|
| Cleaning | `02_data_cleaning.ipynb` | `data/processed/` |
| Analysis and European grid | `03_analysis_lead.ipynb` | `outputs/analysis_outputs/` |
| Regional studies | `03b_regional_studies.ipynb` | `outputs/regional_studies/` |
| Evaluation | `04_evaluation.ipynb` | `outputs/evaluation/` |
| Statistical tests, cleaning diagnostics, biases | `05_statistics_and_bias.ipynb` | `outputs/statistics/`, altitude and coverage tables in `outputs/analysis_outputs/` |
| Seasonal baseline model | `06_seasonal_baseline.ipynb` (needs the January–March flight lists from Zenodo 4601479 in `data/raw/`) | `outputs/seasonal_baseline/` |
| Dashboard | `dashboard/build_dashboard.py` | `dashboard/index.html` |
| Checks | `scripts/verify_exports.py` | — |

Python 3.12 with the versions in `requirements.lock`. The raw and processed data are too large for GitHub; they are linked from the README (Google Drive) and the raw files are also on Zenodo. To run: create a virtual environment, `pip install -r requirements.lock`, put the raw files in `data/raw/`, run the notebooks in order, then `python dashboard/build_dashboard.py`. Without the data, `python scripts/verify_exports.py` checks the delivered outputs and `dashboard/index.html` opens directly. Reference check: 100 km cell 786 on 15 April 2019, 14:00–15:00 UTC, contains 42 distinct aircraft and 45 endpoint events, both in the saved table and when recounted from the cleaned CSV.

## Appendix B – Team contributions

| Role | Member | Contribution |
|---|---|---|
| Data Lead | Faris Maglajlija | Data acquisition and checksums of the OpenSky flight lists, dataset description, regional studies (notebook 03b), repository and README, report editing and presentation |
| Cleaning Lead | Omar Junuzovic | Cleaning rules, endpoint and segment construction, cleaning audit (notebook 02) |
| Analysis Lead | Harun Avdic | Global EDA, European equal-area grids, density maps, hotspots and grid-size sensitivity (notebook 03) |
| Dashboard and Coverage-Bias Lead | Tarik Skaljic | CoSky dashboard, evaluation and coverage-robustness analysis (notebook 04), statistical tests and bias analysis (notebook 05), seasonal baseline model (notebook 06), report |

## Appendix C – Cleaning diagnostics

![Figure C1](../outputs/statistics/01_cleaning_waterfall.png)
*Figure C1. Cleaning: candidate and kept endpoints (left) and endpoints removed by each rule (right). Together the rules remove 0.02 % of the endpoints.*

![Figure C2](../outputs/statistics/02_gap_sensitivity.png)
*Figure C2. Number of endpoint pairs that the gap rule joins into one segment, for thresholds from 5 to 60 minutes.*

![Figure C3](../outputs/statistics/03_cleaning_map.png)
*Figure C3. European endpoints after cleaning (blue, hexagon density) and the 85 endpoints that cleaning changed or flagged (red). The flagged endpoints sit at busy airports, spread across the region.*

## Appendix D – CoSky dashboard screenshots

![Figure 32](figures/dashboard_overview.png)
*Figure 32. CoSky: controls, key numbers, the 50 km map at 14:00 UTC on 15 April 2019 with a hovered square, and the average day for all of Europe. The line under the map confirms that the squares add up to the Europe total.*

![Figure 33](figures/dashboard_baseline.png)
*Figure 33. The COVID-19 effect card: the seasonal-baseline result and actual versus expected daily traffic in March–April 2020.*

![Figure 34](figures/dashboard_models.png)
*Figure 34. The Models & analysis section: k-means groups, coverage robustness, fleet mix, hub share by hour and statistical tests.*

## References

1. Strohmeier, M., Olive, X., Lübbe, J., Schäfer, M., Lenders, V. (2021). Crowdsourced air traffic data from the OpenSky Network 2019–2020. *Earth System Science Data* 13, 357–366. https://doi.org/10.5194/essd-13-357-2021
2. Olive, X., Strohmeier, M., Lübbe, J. (2021). Crowdsourced air traffic data from The OpenSky Network 2020 [dataset]. Zenodo record 4601479. https://zenodo.org/records/4601479
3. Schäfer, M., Strohmeier, M., Lenders, V., Martinovic, I., Wilhelm, M. (2014). Bringing up OpenSky: A large-scale ADS-B sensor network for research. *IPSN 2014*, 83–94.
4. EUROCONTROL (2021). *Network Operations Report 2020 – Main Report.* https://www.eurocontrol.int/sites/default/files/2021-04/eurocontrol-annual-nor-2020-main-report.pdf
5. EUROCONTROL (2021). *Performance Review Report 2020.* https://www.eurocontrol.int/sites/default/files/2021-06/eurocontrol-prr-2020.pdf
6. EUROCONTROL (2020). *COVID-19 impact on European air traffic – comprehensive assessment, 7 May 2020.* https://www.eurocontrol.int/sites/default/files/2020-05/covid19-eurocontrol-comprehensive-air-traffic-assessment-07052020.pdf
7. Eurostat (2020). *Commercial air transport: a long haul to recovery?* https://ec.europa.eu/eurostat/web/products-eurostat-news/-/edn-20201204-1
8. EPSG:6933 – WGS 84 / NSIDC EASE-Grid 2.0 Global. https://epsg.io/6933
9. Sun, X., Wandelt, S., Zhang, A. (2020). How did COVID-19 impact air transportation? A first peek through the lens of complex networks. *Journal of Air Transport Management* 89, 101928. https://doi.org/10.1016/j.jairtraman.2020.101928
10. Suzumura, T., Kanezashi, H., Dholakia, M., Ishii, E., Napagao, S. A., Pérez-Arnal, R., Garcia-Gasulla, D. (2020). The impact of COVID-19 on flight networks. *arXiv:2006.02950*.
11. Olive, X. (2019). traffic, a toolbox for processing and analysing air traffic data. *Journal of Open Source Software* 4(39), 1518. https://doi.org/10.21105/joss.01518
12. Brodersen, K. H., Gallusser, F., Koehler, J., Remy, N., Scott, S. L. (2015). Inferring causal impact using Bayesian structural time-series models. *Annals of Applied Statistics* 9(1), 247–274.
13. Duan, N. (1983). Smearing estimate: a nonparametric retransformation method. *Journal of the American Statistical Association* 78(383), 605–610.
14. Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *Annals of Statistics* 17(3), 1217–1241.
15. Efron, B., Tibshirani, R. J. (1993). *An Introduction to the Bootstrap.* Chapman & Hall.
16. Openshaw, S. (1984). *The Modifiable Areal Unit Problem.* Concepts and Techniques in Modern Geography 38. Geo Books, Norwich.
17. Lloyd, S. (1982). Least squares quantization in PCM. *IEEE Transactions on Information Theory* 28(2), 129–137.
18. Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics* 20, 53–65.
19. Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research* 12, 2825–2830.
20. Kruskal, W. H., Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. *Journal of the American Statistical Association* 47(260), 583–621.
21. Mann, H. B., Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. *Annals of Mathematical Statistics* 18(1), 50–60.
22. Andrienko, G., Andrienko, N., Bak, P., Keim, D., Wrobel, S. (2013). *Visual Analytics of Movement.* Springer.
23. Shneiderman, B. (1996). The eyes have it: a task by data type taxonomy for information visualizations. *Proceedings of the IEEE Symposium on Visual Languages*, 336–343.
