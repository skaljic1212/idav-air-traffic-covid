"""Check the delivered tables. Add --check-cleaned for an independent full CSV scan."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer

ROOT = Path(__file__).resolve().parent.parent  # project root (this file is in scripts/)
OUT = ROOT / "outputs" / "analysis_outputs"
HOUR = pd.Timestamp("2019-04-15 14:00", tz="UTC")
SIZES = (50, 100, 200)
CELL_KEY = ["grid_km", "cell_id"]
METRICS = ["distinct_aircraft", "endpoint_events"]


def verify_tables():
    cells = pd.read_csv(OUT / "europe_cells.csv")
    counts = pd.read_parquet(OUT / "europe_cell_hours.parquet")
    region = pd.read_csv(OUT / "europe_hours.csv", parse_dates=["utc_hour"]).set_index("utc_hour")
    filters = pd.read_csv(OUT / "filter_counts.csv").set_index("source_file_year")
    expected_hours = pd.date_range("2019-04-01", periods=720, freq="h", tz="UTC").append(
        pd.date_range("2020-04-01", periods=720, freq="h", tz="UTC")
    )
    assert region.index.equals(expected_hours)
    assert counts.utc_hour.isin(expected_hours).all()
    assert counts.utc_hour.dt.floor("h").equals(counts.utc_hour)
    assert not counts.duplicated(CELL_KEY + ["utc_hour"]).any()
    assert not cells.duplicated(CELL_KEY).any()
    assert set(cells.grid_km) == set(counts.grid_km) == set(SIZES)
    assert cells.crs.eq("EPSG:6933").all()
    assert (counts[METRICS].dtypes == "int64").all(), counts.dtypes
    assert counts.distinct_aircraft.between(1, counts.endpoint_events).all()
    assert (region.distinct_aircraft <= region.endpoint_events).all()
    joined = counts.merge(cells, on=CELL_KEY, how="left", validate="many_to_one", indicator=True)
    assert len(joined) == len(counts) and joined["_merge"].eq("both").all()
    for km in SIZES:
        layout = cells.loc[cells.grid_km.eq(km)]
        step = km * 1000
        nx, ny = 4_800_000 // step, 2_400_000 // step
        assert len(layout) == nx * ny
        assert layout.ix.between(0, nx - 1).all() and layout.iy.between(0, ny - 1).all()
        assert (layout.cell_id == layout.iy * nx + layout.ix).all()
        assert (layout.x_min_m == -1_400_000 + layout.ix * step).all()
        assert (layout.y_min_m == 4_200_000 + layout.iy * step).all()
        assert (layout.x_max_m == layout.x_min_m + step).all()
        assert (layout.y_max_m == layout.y_min_m + step).all()
        by_hour = counts.loc[counts.grid_km.eq(km)].groupby("utc_hour").endpoint_events.sum()
        pd.testing.assert_series_equal(by_hour.reindex(region.index, fill_value=0), region.endpoint_events,
                                       check_dtype=False)
    assert (filters.cleaned == filters.global_april + filters.excluded_by_date).all()
    assert (filters.global_april == filters.europe_april + filters.excluded_by_area_after_date).all()
    np.testing.assert_array_equal(region.groupby(region.index.year).endpoint_events.sum(), filters.europe_april)
    verify_europe_tables(region)
    selected = joined.loc[joined.grid_km.eq(100) & joined.cell_id.eq(786) & joined.utc_hour.eq(HOUR)]
    assert len(selected) == 1
    row = selected.iloc[0]
    print(f"{len(counts):,} cell-hours matched {len(cells):,} geometry rows. "
          f"All {len(region):,} regional hours reconcile at each resolution.")
    print(f"Saved table: cell 786, 100 km, {HOUR}: "
          f"{row.distinct_aircraft} aircraft, {row.endpoint_events} endpoint events.")
    return row, region, filters


def verify_europe_tables(region):
    daily = pd.read_csv(OUT / "europe_daily.csv", parse_dates=["date"])
    profile = pd.read_csv(OUT / "europe_hourly_profile.csv")
    aligned = pd.read_csv(OUT / "europe_weekday_aligned.csv")
    assert len(daily) == 60 and len(profile) == 48 and len(aligned) == 30
    by_year = region.groupby(region.index.year).endpoint_events.sum()
    np.testing.assert_array_equal(daily.groupby("year").endpoint_events.sum(), by_year)
    expected = region.groupby([region.index.year, region.index.hour])[METRICS].sum() / 30
    np.testing.assert_allclose(profile[["mean_" + m for m in METRICS]].to_numpy(), expected.to_numpy())
    weekday = daily.set_index(["year", "day"]).weekday
    assert (weekday.loc[2019].reindex(aligned.day_2019).to_numpy() == weekday.loc[2020].reindex(aligned.day_2020).to_numpy()).all()
    print("Europe daily, hourly-profile and weekday-aligned tables match the hourly totals.")
    bands = pd.read_csv(OUT / "europe_hours_by_altitude.csv", parse_dates=["utc_hour"]).set_index("utc_hour")
    np.testing.assert_array_equal(bands.filter(like="endpoint_events_").sum(axis=1), region.endpoint_events)
    cells = pd.read_parquet(OUT / "europe_cell_hours.parquet").groupby(["grid_km", "cell_id", "utc_hour"]).endpoint_events.sum()
    split = pd.read_parquet(OUT / "europe_cell_hours_by_altitude.parquet").groupby(["grid_km", "cell_id", "utc_hour"]).endpoint_events.sum()
    pd.testing.assert_series_equal(split.sort_index(), cells.sort_index(), check_dtype=False)
    hist = pd.read_csv(OUT / "europe_altitude_histogram.csv")
    assert hist.endpoint_events.sum() <= region.endpoint_events.sum()
    print("Altitude-band tables add up to the cell-hour and regional totals.")


def verify_cleaned(row, region, filters):
    project = Transformer.from_crs(4326, 6933, always_xy=True)
    blocks, picked = [], []
    by_file, by_date = [], []
    for block in pd.read_csv(ROOT / "data/processed/cleaned_positions.csv",
                             usecols=["aircraft_id", "source_flight_id", "time_utc", "longitude", "latitude"],
                             dtype={"aircraft_id": "string[pyarrow]", "source_flight_id": "string[pyarrow]"},
                             chunksize=250_000):
        year = block.source_flight_id.str[:4].astype(int)
        t = pd.to_datetime(block.time_utc, utc=True, errors="raise")
        x, y = project.transform(block.longitude, block.latitude)
        by_file.append(year.value_counts())
        april = t.dt.month.eq(4) & t.dt.year.eq(year)
        by_date.append(year[april].value_counts())
        inside = april & (x >= -1_400_000) & (x < 3_400_000) & (y >= 4_200_000) & (y < 6_600_000)
        within = block.loc[inside, ["aircraft_id"]].assign(utc_hour=t[inside].dt.floor("h"))
        blocks.append(within)
        sample = ((t >= HOUR) & (t < HOUR + pd.Timedelta(hours=1)) &
                  (x >= row.x_min_m) & (x < row.x_max_m) & (y >= row.y_min_m) & (y < row.y_max_m))
        picked.extend(block.loc[sample, "aircraft_id"])
    observed = pd.concat(blocks).groupby("utc_hour").aircraft_id.agg(distinct_aircraft="nunique",endpoint_events="size")
    pd.testing.assert_frame_equal(observed.reindex(region.index,fill_value=0)[METRICS], region[METRICS], check_dtype=False)
    for stages, field in [(by_file,"cleaned"), (by_date,"global_april")]:
        actual=pd.concat(stages).groupby(level=0).sum().sort_index()
        pd.testing.assert_series_equal(actual,filters[field],check_names=False,check_dtype=False)
    result = len(set(picked)), len(picked)
    assert result == (row.distinct_aircraft, row.endpoint_events) == (42, 45)
    print(f"Independent CSV count: {result[0]} aircraft and {result[1]} endpoint events. "
          "Regional distinct aircraft, events and filter totals also match.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-cleaned",action="store_true")
    args = parser.parse_args()
    data = verify_tables()
    if args.check_cleaned:
        verify_cleaned(*data)
