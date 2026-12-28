import base64
import json
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "outputs" / "analysis_outputs"
X0, X1, Y0, Y1 = -1_400_000, 3_400_000, 4_200_000, 6_600_000
SIZES = (50, 100, 200)
HOURS = pd.date_range("2019-04-01", periods=720, freq="h", tz="UTC").append(
    pd.date_range("2020-04-01", periods=720, freq="h", tz="UTC"))


def b64(arr):
    return base64.b64encode(np.ascontiguousarray(arr).tobytes()).decode("ascii")


def main():
    counts = pd.read_parquet(OUT / "europe_cell_hours.parquet")
    cells = pd.read_csv(OUT / "europe_cells.csv")
    region = pd.read_csv(OUT / "europe_hours.csv", parse_dates=["utc_hour"]).set_index("utc_hour")
    assert region.index.equals(HOURS), "europe_hours.csv must hold the 1,440 April hours in order"

    joined = counts.merge(cells, on=["grid_km", "cell_id"], how="left", validate="many_to_one", indicator=True)
    assert joined["_merge"].eq("both").all()

    hour_index = pd.Series(np.arange(len(HOURS)), index=HOURS)
    inverse = Transformer.from_crs("EPSG:6933", "EPSG:4326", always_xy=True)
    grids = {}
    for km in SIZES:
        step = km * 1000
        nx, ny = (X1 - X0) // step, (Y1 - Y0) // step
        geo = cells.loc[cells.grid_km.eq(km)].sort_values("cell_id")
        assert len(geo) == nx * ny and (geo.cell_id.to_numpy() == np.arange(nx * ny)).all()
        assert (geo.x_min_m == X0 + geo.ix * step).all() and (geo.y_min_m == Y0 + geo.iy * step).all()

        lon_edges, _ = inverse.transform(X0 + np.arange(nx + 1) * step, np.full(nx + 1, Y0))
        _, lat_edges = inverse.transform(np.full(ny + 1, X0), Y0 + np.arange(ny + 1) * step)
        corner_lon, corner_lat = inverse.transform(geo.x_max_m.to_numpy(), geo.y_max_m.to_numpy())
        assert np.allclose(corner_lon, lon_edges[geo.ix + 1]) and np.allclose(corner_lat, lat_edges[geo.iy + 1])

        g = joined.loc[joined.grid_km.eq(km)].copy()
        g["h"] = hour_index.loc[g.utc_hour].to_numpy()
        g = g.sort_values(["h", "cell_id"])
        ac = g.distinct_aircraft.to_numpy()
        ev = g.endpoint_events.astype("int64").to_numpy()
        assert ac.max() < 256 and ev.max() < 256 and (ac >= 1).all()
        offsets = np.searchsorted(g.h.to_numpy(), np.arange(len(HOURS) + 1)).astype("<u4")

        ev_by_hour = np.bincount(g.h.to_numpy(), weights=ev, minlength=len(HOURS))
        assert (ev_by_hour == region.endpoint_events.to_numpy()).all()

        year = g.utc_hour.dt.year.to_numpy()
        pres = {y: np.bincount(g.cell_id.to_numpy()[year == y], weights=ac[year == y], minlength=nx * ny).astype("<u4")
                for y in (2019, 2020)}

        grids[str(km)] = dict(
            km=km, nx=int(nx), ny=int(ny),
            offsets=b64(offsets), cell=b64(g.cell_id.to_numpy().astype("<u2")),
            ac=b64(ac.astype("u1")), ev=b64(ev.astype("u1")),
            max_ac=int(ac.max()), max_ev=int(ev.max()),
            pres2019=b64(pres[2019]), pres2020=b64(pres[2020]),
            lon_edges=[round(v, 4) for v in lon_edges], lat_edges=[round(v, 4) for v in lat_edges],
        )

    bands = ["up_to_1000_m", "1000_to_3000_m", "above_3000_m", "missing"]
    by_band = pd.read_parquet(OUT / "europe_cell_hours_by_altitude.parquet")
    by_band["h"] = hour_index.loc[by_band.utc_hour].to_numpy()
    by_band["key"] = by_band.cell_id * 4 + by_band.band.map({b: i for i, b in enumerate(bands)})
    coverage = pd.read_csv(OUT / "europe_cell_coverage.csv")
    for km in SIZES:
        g = by_band.loc[by_band.grid_km.eq(km)].sort_values(["h", "key"])
        assert g.distinct_aircraft.max() < 256 and g.endpoint_events.max() < 256
        grids[str(km)].update(
            boffsets=b64(np.searchsorted(g.h.to_numpy(), np.arange(len(HOURS) + 1)).astype("<u4")),
            bkey=b64(g.key.to_numpy().astype("<u2")), bac=b64(g.distinct_aircraft.to_numpy().astype("u1")),
            bev=b64(g.endpoint_events.to_numpy().astype("u1")))
        n = grids[str(km)]["nx"] * grids[str(km)]["ny"]
        for year in (2019, 2020):
            c = coverage.loc[coverage.grid_km.eq(km) & coverage.year.eq(year) & coverage.endpoints.ge(30)]
            arr = np.full(n, -1, dtype="<i2")
            arr[c.cell_id.to_numpy()] = c.p05_altitude_m.round().clip(-999, 30000).astype(int).to_numpy()
            grids[str(km)][f"p05_{year}"] = b64(arr)
    region_band = pd.read_csv(OUT / "europe_hours_by_altitude.csv", parse_dates=["utc_hour"]).set_index("utc_hour")
    assert region_band.index.equals(HOURS)
    region_bands = {b: dict(ac=region_band[f"distinct_aircraft_{b}"].astype(int).tolist(),
                            ev=region_band[f"endpoint_events_{b}"].astype(int).tolist()) for b in bands}
    hist = pd.read_csv(OUT / "europe_altitude_histogram.csv", parse_dates=["utc_hour"])
    hist_arr = np.zeros((len(HOURS), 26), dtype="<u2")
    hist_arr[hour_index.loc[hist.utc_hour].to_numpy(), hist.bin_m.to_numpy() // 500] = hist.endpoint_events.to_numpy()
    flights = []
    fwd = Transformer.from_crs("EPSG:4326", "EPSG:6933", always_xy=True)
    for f in pd.read_csv(OUT / "selected_connections.csv").itertuples():
        x1, y1 = fwd.transform(f.longitude_first, f.latitude_first)
        x2, y2 = fwd.transform(f.longitude_last, f.latitude_last)
        flights.append(dict(id=f.source_flight_id, aircraft=f.aircraft_id, year=int(f.year), pct=int(f.distance_percentile),
                            km=round(f.distance_km, 1), hours=round(f.elapsed_h, 2), t1=f.time_utc_first, t2=f.time_utc_last,
                            x1=round(x1), y1=round(y1), x2=round(x2), y2=round(y2)))

    ref = joined.loc[joined.grid_km.eq(100) & joined.cell_id.eq(786)
                     & joined.utc_hour.eq(pd.Timestamp("2019-04-15 14:00", tz="UTC"))]
    assert (int(ref.distinct_aircraft.iloc[0]), int(ref.endpoint_events.iloc[0])) == (42, 45)

    outlines = {}
    ctx = ROOT / "dashboard" / "outlines_50m.json"
    if not ctx.exists():
        ctx = OUT / "map_context.json"
    if ctx.exists():
        raw = json.loads(ctx.read_text())
        outlines = {k: [[[round(x / 1000), round(y / 1000)] for x, y in line] for line in v] for k, v in raw.items()}

    airports = []
    top = ROOT / "outputs" / "evaluation" / "top_airports.csv"
    if top.exists():
        forward = Transformer.from_crs("EPSG:4326", "EPSG:6933", always_xy=True)
        for row in pd.read_csv(top).head(20).itertuples():
            x, y = forward.transform(row.longitude, row.latitude)
            airports.append(dict(icao=row.icao, x=round(x), y=round(y), e2019=int(row.endpoints_2019),
                                 e2020=int(row.endpoints_2020)))

    baseline = None
    sb = ROOT / "outputs" / "seasonal_baseline"
    if (sb / "key_results.json").exists():
        eo = pd.read_csv(sb / "expected_vs_observed_endpoint_events.csv")
        key = json.loads((sb / "key_results.json").read_text())
        eff = key["covid_effect"]["Daily endpoint events"]
        baseline = dict(date=eo.date.tolist(), obs=eo.observed.astype(int).tolist(),
                        exp=eo.expected.round().astype(int).tolist(), lo=eo.lower_95.round().astype(int).tolist(),
                        hi=eo.upper_95.round().astype(int).tolist(), effect=eff["covid_effect_pct"],
                        ci=[eff["ci_low"], eff["ci_high"]], naive=eff["naive_change_pct"], onset=eff["onset_date"],
                        march=eff["march_effect_pct"], expected_vs_2019=eff["expected_vs_2019_pct"],
                        r2=key["fit"]["endpoint_events"]["r2"],
                        mape=key["backtest_feb2020"]["Daily endpoint events"]["mape_pct"],
                        coverage=key["backtest_feb2020"]["Daily endpoint events"]["interval_coverage_pct"])

    analysis = None
    ev_dir, rs_dir, st_dir = ROOT / "outputs" / "evaluation", ROOT / "outputs" / "regional_studies", ROOT / "outputs" / "statistics"
    if (ev_dir / "key_results.json").exists() and (rs_dir / "fleet_composition.csv").exists():
        ek = json.loads((ev_dir / "key_results.json").read_text())
        cc = pd.read_csv(ev_dir / "cell_clusters.csv")
        c100 = joined.loc[joined.grid_km.eq(100) & joined.utc_hour.dt.year.eq(2019) & joined.cell_id.isin(cc.cell_id)]
        prof = (c100.assign(hod=c100.utc_hour.dt.hour).pivot_table(index="cell_id", columns="hod", values="endpoint_events",
                                                                  aggfunc="sum", fill_value=0).reindex(columns=range(24), fill_value=0))
        prof = prof.div(prof.sum(axis=1), axis=0).join(cc.set_index("cell_id").cluster)
        profiles = {str(k): (100 * g.drop(columns="cluster").mean()).round(3).tolist() for k, g in prof.groupby("cluster")}
        groups = ek["clusters"]["groups"]
        for g in groups:
            g["label"] = "Night-active" if g["night_share_pct"] > 15 else "Daytime"
        rob = pd.read_csv(ev_dir / "coverage_robustness.csv")
        fleet = pd.read_csv(rs_dir / "fleet_composition.csv").pivot(index="class", columns="year", values="share_pct")
        fleet = fleet.loc[fleet[2019].sort_values(ascending=False).index]
        hub = pd.read_csv(rs_dir / "hourly_concentration.csv")
        hub = hub.loc[hub.grid_km.eq(100)].sort_values(["year", "hour_utc"])
        tests = pd.read_csv(st_dir / "statistical_tests.csv")
        tests = tests.loc[~tests.test.str.startswith("Spearman")]
        routes = pd.read_csv(rs_dir / "route_selection.csv").set_index("year")
        analysis = dict(
            k=ek["clusters"]["k"], silhouette=ek["clusters"]["silhouette"], groups=groups, profiles=profiles,
            cells=[[int(r.ix), int(r.iy), int(r.cluster)] for r in cc.itertuples()],
            robust=[dict(name=r.subset, change=round(r.change_pct, 1), share=round(r.share_of_2019_pct, 1)) for r in rob.itertuples()],
            official=ek["official"],
            fleet=[dict(name=c, s2019=round(float(fleet.loc[c, 2019]), 1), s2020=round(float(fleet.loc[c, 2020]), 1)) for c in fleet.index],
            hub={str(y): g.baseline_hub_share_pct.round(1).tolist() for y, g in hub.groupby("year")},
            connections={str(y): int(routes.loc[y, "intercell_connections"]) for y in routes.index},
            tests=[dict(test=r.test, question=r.question, stat=float(r.statistic),
                        p=None if pd.isna(r.p_value) else float(r.p_value), es=float(r.effect_size), effect=r.effect, n=int(r.n))
                   for r in tests.itertuples()],
        )

    data = dict(
        analysis=analysis,
        baseline=baseline,
        bounds=[X0, X1, Y0, Y1],
        region=dict(ac=region.distinct_aircraft.astype(int).tolist(), ev=region.endpoint_events.astype(int).tolist()),
        grids=grids, outlines=outlines, airports=airports,
        region_bands=region_bands, hist=b64(hist_arr), flights=flights,
    )
    template = (HERE / "template.html").read_text(encoding="utf-8")
    html = template.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
    (HERE / "index.html").write_text(html, encoding="utf-8")
    print(f"Wrote {HERE / 'index.html'} ({len(html) / 1e6:.1f} MB). "
          f"{len(counts):,} cell-hours, reference cell 786 = 42 aircraft / 45 events.")


if __name__ == "__main__":
    main()
