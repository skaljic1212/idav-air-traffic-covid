# Data (not in Git)

The data files are too large for GitHub (up to 870 MB each). Get them from the team Google Drive:

**Google Drive:**
- `raw/` (8 files, 1.2 GB): https://drive.google.com/drive/folders/1n-WiUFcbWY5O__xUL7_wa4SsldAlPBix?usp=sharing
- `processed/` (3 files, 1.3 GB): https://drive.google.com/drive/folders/1I5cKyI3OklRVfSEIclbCBTXpBI0EAVE4?usp=sharing

Download both folders and put them into this `data/` folder so the paths are:

```
data/raw/flightlist_20190401_20190430.csv.gz    (166 MB)  needed by notebooks 02, 03b
data/raw/flightlist_20200401_20200430.csv.gz    ( 59 MB)  needed by notebooks 02, 03b
data/raw/flightlist_2019{01,02,03}*.csv.gz      (449 MB)  only to recount notebook 06
data/raw/flightlist_2020{01,02,03}*.csv.gz      (532 MB)  only to recount notebook 06
data/processed/cleaned_positions.csv            (870 MB)  written by notebook 02
data/processed/trajectory_summary.csv           (534 MB)  written by notebook 02
data/processed/cleaning_report.csv              (1 KB)    written by notebook 02
```

The raw files are also on Zenodo: https://zenodo.org/records/4601479 (notebooks 02 and 06 check their MD5 checksums).
`data/processed/` does not have to be downloaded: notebook 02 rebuilds it from `data/raw/` in a few minutes.
