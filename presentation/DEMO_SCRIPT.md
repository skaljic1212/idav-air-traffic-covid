# Presentation and live demo script

**Total time:** about 15 minutes (11 slides, then a 4-minute dashboard demo, then questions).
**Files:**
- slides: `IDAV_presentation.pptx`
- dashboard: `../dashboard/index.html` (open in Chrome, Firefox or Edge, offline)
- backup video if the live demo fails: `dashboard_demo.webm` (45 s, silent)

## Who presents what

| Slides | Presenter | Topic |
|---|---|---|
| 1–2 | Faris (Data Lead) | Question, dataset, what endpoints can and cannot show |
| 2 (pipeline line) | Omar (Cleaning Lead) | Cleaning rules, 0.02 % removed, gap-rule sensitivity (report Appendix C) |
| 3–4, 6–7 | Harun (Analysis Lead) | Size of the drop, daily cycle, where it fell |
| 5 | Tarik (Dashboard and Coverage-Bias Lead) | Seasonal baseline model: expected vs observed traffic, backtest, onset 11 March |
| 8–11 + demo | Tarik (Dashboard and Coverage-Bias Lead) | Coverage robustness, tests, MAUP, dashboard, conclusion |

## Demo (about 4 minutes)

1. **Open the page.** Default: 15 April 2019, 14:00 UTC, 100 km grid, distinct aircraft.
   *Say:* "Each cell is 100 × 100 km on an equal-area grid. Grey means 0 recorded detections, not 0 aircraft: we only see where flights start and end."
2. **Click "Reference check (cell 786)".** The details panel shows 42 aircraft / 45 events and the exact parquet query.
   *Say:* "Every number on the page comes from one row of a saved table, and the check card confirms that the cells add up to the regional total."
3. **Switch the year to 2020.** Same weekday comparison card: about −90 %.
4. **Switch the grid 50 → 200 → 100 km.** The check stays green; the map pattern stays, but the detail changes (MAUP).
5. **Choose "Endpoint events", press Play.** Watch the morning wave over western Europe; stop it.
6. **Altitude filter "≤ 1 km", then "> 3 km".**
   *Say:* "Low detections are take-offs and landings near receivers; high ones are where coverage is poor."
7. **Tick "Poor low-level coverage".** Hatched cells are the ones where even the lowest 5 % of detections are above 3 km: eastern Europe and the sea.
8. **Pick an example flight.**
   *Say:* "The dashed line just joins the two detections; it is not the route flown."
9. **Switch to "Change 2019→2020".** White is the European average, blue is a smaller drop (cargo hubs, Norway), red is a larger one (southern Europe). Click a cell, then choose "Selected cell" under the line chart to compare its daily profile.

## Likely questions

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
