# Defence script

**Time limit:** 10 minutes in total including questions, so the talk is **7½ minutes** with about 2½ minutes left for questions. Conference style: results and reasoning, no code.
**Files:**
- slides: `IDAV_presentation.pptx` (10 slides; the full spoken text for each slide is in its speaker notes)
- dashboard: `../dashboard/index.html` (Chrome, Firefox or Edge; works offline, but the dark Tabler style needs internet)
- demo video: `dashboard_demo.webm`. It is the safest option for slide 9. If the live demo is used, follow the five steps below.

## Who presents what

Each member presents the part they built.

| Slides | Presenter | Topic | Time |
|---|---|---|---|
| 1–2 | Faris (Data Lead) | Title, problem and motivation, why only Europe | 1:10 |
| 3 | Omar (Cleaning Lead) | Data: two points per flight, cleaning, pipeline | 0:50 |
| 4–5 | Harun (Analysis Lead) | Equal-area grids, hotspots, reference check; daily rhythm | 1:30 |
| 6 | Tarik | Size of the drop and the seasonal baseline model | 0:45 |
| 7 | Faris | Uneven drop, aircraft types, Norway (regional studies) | 0:45 |
| 8–10 | Tarik (Dashboard and Coverage-Bias Lead) | Coverage robustness, CoSky demo, conclusion | 2:30 |
| | | **Total** | **7:30** |

Handovers: Faris → Omar ("Now Omar explains the data.") → Harun → Tarik ("Now Tarik with the main result.") → Faris → Tarik.

Rehearse with a timer once. If a run goes over 8 minutes, cut the second half of the notes on slides 2 and 7 first; never cut the demo.

## Demo on slide 9 (about 85 s)

1. **Map.** The page opens at 15 April 2019, 14:00 UTC, 50 km squares. Hover London. Switch the year to 2020: the map almost empties, and the third card shows about −90 %.
2. **Play.** Press ▶ Play and let the morning wave run for a few seconds, then pause.
3. **Change map.** Switch "Map shows" to "Change 2019→2020": blue squares fell less than Europe (cargo hubs, Norway), orange more (southern Europe).
4. **COVID-19 effect.** Scroll to the card below the map: actual traffic follows the expected line until 11 March, then falls far below it, −87.6 %.
5. **Models & analysis.** Scroll once more: the two k-means groups, the receiver check and the aircraft mix. *Say:* "Everything runs offline from one file, and every number is checked live against its source table."

## Likely questions

- **Why only Europe, when the OpenSky data is worldwide?**
  - Coverage: volunteer receivers are densest in Europe; elsewhere a drop could just be missing receivers.
  - Benchmark: EUROCONTROL's −88.2 % lets us check our number; other regions have no equally consistent source.
  - Same phase: European lockdowns started within a week (Italy 9–10 March, Spain 14, France 17), while China was already recovering in April and others closed later.
  - Equal-area grid: one European rectangle keeps the dashboard small (4,608 cells at 50 km); a global 50 km grid would be ~200,000 cells, mostly empty ocean.
  - Practical problems: downloading the large worldwide files failed several times, and loading all worldwide rows at once was too heavy for our laptops, so the code reads the files in chunks and keeps only Europe.
  - A global version is possible with the same code; it is listed as future work.
- **Is the drop caused by fewer receivers?** (Tarik)
  - The coverage-robust subsets all give −84.5 % to −91.3 %.
  - The result matches EUROCONTROL within 1.5 points, and the baseline, which absorbs receiver growth, gives a slightly larger drop.
- **Isn't April 2019 a poor reference? Traffic grows every year.** (Tarik)
  - Yes, so the seasonal model predicts the April 2020 traffic expected without COVID-19: 5.9 % above April 2019. Observed is 87.6 % below expected (CI 86.6–88.5 %).
  - On the unseen February 2020 it had 3.7 % daily error, and 93 % of the days fell inside the 95 % interval.
- **How did you clean the data?** (Omar)
  - Seven rules, applied in order; each removed endpoint is counted under the first rule that removes it. In total 1,358 of 6,436,014 endpoints were removed (0.02 %).
  - Endpoints of the same aircraft at the same time with different positions are dropped; identical ones are merged.
- **What does the grid size change?** (Harun)
  - Rankings stay the same (Spearman ρ ≥ 0.9998).
  - Hotspot areas change (Jaccard 0.17–0.40), so hotspot claims always name the grid. 100 km is the main scale: it keeps three quarters of the squares occupied even in 2020.
- **Why did Norway fall least?** (Faris)
  - The busiest 2020 connections were Norwegian domestic flights and offshore helicopter flights to the North Sea (the S-92 helicopter is the sixth most common type in 2020). These were essential services.
- **What does k-means show?** (Tarik)
  - Two weak groups (silhouette 0.28): night-active squares (cargo hubs, UTC+2/+3 zones) fell 83.7 %, daytime squares 89.8 %. Per square the difference is not significant (Mann–Whitney p = 0.29), so the resilience belongs to a few big cargo hubs.
- **Why do distinct aircraft per day fall only 76 %?**
  - The aircraft that kept flying flew fewer times per day. Per hour, distinct aircraft fall like the flights (−88 %).
- **Why not Tableau or Power BI?** (Tarik)
  - A single offline HTML file needs no licence or install, shows the source of every number and checks the totals live.
