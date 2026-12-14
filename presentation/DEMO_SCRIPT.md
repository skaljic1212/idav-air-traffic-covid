# Presentation and live demo script

**Total time:** about 15 minutes (11 slides, then a 4-minute dashboard demo, then questions).
**Files:**
- slides: `IDAV_presentation.pptx`
- dashboard: `../dashboard/index.html` (open in Chrome, Firefox or Edge; works offline, but the dark Tabler style needs internet)
- backup video if the live demo fails: `dashboard_demo.webm` (72 s, silent; follows steps 1–10 below)

## Who presents what

| Slides | Presenter | Topic |
|---|---|---|
| 1–2 | Faris (Data Lead) | Question, dataset, what endpoints can and cannot show |
| 2 (pipeline line) | Omar (Cleaning Lead) | Cleaning rules, 0.02 % removed, gap-rule sensitivity (report Appendix C) |
| 3–4, 6–7 | Harun (Analysis Lead) | Size of the drop, daily cycle, where it fell |
| 5 | Tarik (Dashboard and Coverage-Bias Lead) | Seasonal baseline model: expected vs observed traffic, backtest, onset 11 March |
| 8–11 + demo | Tarik (Dashboard and Coverage-Bias Lead) | Coverage robustness, tests, MAUP, dashboard, conclusion |

## Demo (about 4 minutes)

1. **Open the page.** Default: 15 April 2019, 14:00 UTC, 50 km squares, aircraft per hour. Hover a few squares.
   *Say:* "Each square is 50 × 50 km on an equal-area grid. An empty square means 0 recorded detections, not 0 aircraft: we only see where flights start and end."
2. **Open "More options" and click "Reference check (cell 786)".** The map switches to 100 km and the details card shows 42 aircraft / 45 detections; "Source and exact bounds" shows the exact parquet query.
   *Say:* "Every number on the page comes from one row of a saved table, and the line under the map confirms that the squares add up to the Europe total."
3. **Switch the year to 2020.** The "Same hour in 2019" card shows the same weekday a year earlier: about −90 %. Switch back to 2019.
4. **Switch the square size 50 → 200 → 100 km.** The check under the map stays green; the pattern stays, but the detail changes (MAUP).
5. **Press ▶ Play.** Watch the morning wave over western Europe; press Pause.
6. **More options → Altitude "≤ 1 km", then "> 3 km", then "All".**
   *Say:* "Low detections are take-offs and landings near receivers; high ones are where coverage is poor."
   Tick **"Hatch areas with poor low-level coverage"**: hatched squares are where even the lowest 5 % of detections are above 3 km (eastern Europe and the sea).
7. **Pick an example flight** (More options).
   *Say:* "The dashed line just joins the two detections; it is not the route flown."
8. **Switch "Map shows" to "Change 2019→2020".** Grey is the European average, blue a smaller drop (cargo hubs, Norway), orange a larger one (southern Europe).
9. **Click a square.** The average-day chart on the right switches to that square, 2019 vs 2020. Click it again to go back to all of Europe.
10. **Scroll to the "COVID-19 effect" card below the map.** Hover the chart: actual traffic (orange) follows the expected line until 11 March, then falls far below the 95 % range.
   *Say:* "Compared with the traffic our seasonal model expected without COVID-19, April 2020 was 87.6 % lower, and the drop began on 11 March."

## Likely questions

- **Why only Europe, when the OpenSky data is worldwide?**
  - Coverage: volunteer receivers are densest in Europe; elsewhere a drop could just be missing receivers.
  - Benchmark: EUROCONTROL's −88.2 % lets us check our number; other regions have no equally consistent source.
  - Same phase: European lockdowns started within a week (Italy 9–10 March, Spain 14, France 17), while China was already recovering in April and others closed later.
  - Equal-area grid: one European rectangle keeps the dashboard small (4,608 cells at 50 km); a global 50 km grid would be ~200,000 cells, mostly empty ocean.
  - Practical problems: downloading the large worldwide files failed several times, and loading all worldwide rows at once was too heavy for our laptops, so the code reads the files in chunks and keeps only Europe.
  - A global version is possible with the same code; it is listed as future work.
- **Is the drop caused by fewer receivers?**
  - The coverage-robust subsets all give −84.5 % to −91.3 %.
  - The result matches EUROCONTROL within 1.5 points.
- **Why do distinct aircraft per day fall only 76 %?**
  - The aircraft that kept flying flew fewer times per day.
  - Per hour, distinct aircraft fall like the flights (−88 %).
- **Why not Tableau or Power BI?**
  - A single offline HTML file needs no licence or install.
  - It shows the source row of every number and checks the totals live.
- **What does the grid size change?**
  - Rankings stay the same (Spearman ρ ≥ 0.9998).
  - Hotspot areas change (Jaccard 0.17–0.40), so hotspot claims always name the grid.

- **Isn't April 2019 a poor reference? Traffic grows every year.**
  - Yes, so notebook 06 models the April 2020 traffic expected without COVID-19 (year, month, weekday and holiday effects, trained on Jan–Apr 2019 and Jan–Feb 2020). Expected April 2020 is 5.9 % above April 2019; observed is 87.6 % below expected (CI 86.6–88.5 %).
  - The model predicted the unseen February 2020 with 3.7 % daily error, and 27 of 29 days fell inside the 95 % interval.
  - The year effect also absorbs growth of the receiver network, so it is a second coverage check.
