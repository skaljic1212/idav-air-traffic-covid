"""Daily European counts for any monthly flight list, and the seasonal baseline model (notebook 06).

The counting applies exactly the cleaning rules of notebook 02 (src/cleaning.py) and the study
rectangle of notebook 03 (src/analysis.py), so the April results reproduce europe_daily.csv.
"""
from collections import Counter

import numpy as np
import pandas as pd
from pyproj import Transformer

from src.analysis import CRS, inside
from src.cleaning import endpoints, resolve

_forward = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)


def europe_daily(path, chunk=250_000):
    """Endpoint events, distinct aircraft and mean hourly distinct aircraft per UTC day.

    Only endpoints inside the study rectangle and inside the file's own month are counted
    (the same rule notebook 03 uses for April). Returns the daily table and the cleaning audit.
    """
    stem = path.name.split(".")[0]                     # flightlist_YYYYMMDD_YYYYMMDD
    year, month = int(stem[11:15]), int(stem[15:17])
    audit = Counter()
    staged, fields, n = {}, None, 0
    for frame in pd.read_csv(path, dtype="string", keep_default_na=False, chunksize=chunk):
        fields = frame.columns.tolist()
        frame["source_flight_id"] = f"{stem[11:17]}-" + pd.Series(
            np.arange(n + 1, n + 1 + len(frame)), index=frame.index).astype(str)
        n += len(frame)
        ids = frame.icao24.str.strip().str.lower()
        prefix = ids.str[:2].where(ids.str.fullmatch("[0-9a-f]{6}"), "invalid")
        for key, group in frame.groupby(prefix):
            staged.setdefault(key, []).append(group)
    audit["source_flights"] = n
    kept = []
    for key in sorted(staged):
        raw = pd.concat(staged.pop(key), ignore_index=True)
        p = resolve(endpoints(raw, fields, audit), audit)
        audit["clean_positions"] += len(p)
        x, y = _forward.transform(p.longitude.to_numpy(), p.latitude.to_numpy())
        t = p.time_utc.dt.tz_convert(None)
        keep = inside(x, y) & t.dt.year.eq(year).to_numpy() & t.dt.month.eq(month).to_numpy()
        kept.append(pd.DataFrame({"aircraft": p.aircraft_id.to_numpy()[keep],
                                  "utc_hour": t.dt.floor("h").to_numpy()[keep]}))
    pts = pd.concat(kept, ignore_index=True)
    audit["europe_endpoints"] = len(pts)
    pts["date"] = pts.utc_hour.dt.normalize()
    days = pd.date_range(f"{year}-{month:02}-01", periods=pd.Period(f"{year}-{month:02}").days_in_month, freq="D")
    hours = pd.date_range(days[0], periods=24 * len(days), freq="h")
    hourly = pts.groupby("utc_hour").aircraft.nunique().reindex(hours, fill_value=0)
    daily = pts.groupby("date").aircraft.agg(endpoint_events="size", distinct_aircraft="nunique").reindex(days, fill_value=0)
    daily["mean_hourly_aircraft"] = hourly.groupby(hourly.index.normalize()).mean().reindex(days).to_numpy()
    daily.index.name = "date"
    return daily.reset_index(), audit


# ---------------------------------------------------------------- seasonal baseline model

def design(days, holidays, months):
    """Design matrix: one level per (year), month of year, weekday, plus a holiday dummy.

    Reference levels: year 2019, the first month in `months`, Monday.
    """
    d = pd.DatetimeIndex(days)
    cols = {"intercept": np.ones(len(d))}
    cols["year_2020"] = (d.year == 2020).astype(float)
    for m in months[1:]:
        cols[f"month_{m:02}"] = (d.month == m).astype(float)
    for k, name in enumerate(["Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], start=1):
        cols[f"wd_{name}"] = (d.weekday == k).astype(float)
    cols["holiday"] = d.normalize().isin(pd.DatetimeIndex(holidays)).astype(float)
    return pd.DataFrame(cols, index=d)


def fit(X, y):
    """Ordinary least squares on log counts. Returns coefficients and residuals."""
    beta, *_ = np.linalg.lstsq(X.to_numpy(), np.log(y), rcond=None)
    return beta, np.log(y) - X.to_numpy() @ beta


def predict_with_interval(X_train, y_train, X_new, rng, n_boot=5_000, block=7):
    """Point prediction, 95 % prediction intervals and bootstrap replicates of the expected level.

    Moving-block residual bootstrap.

    Residuals of neighbouring days are correlated, so whole weeks of residuals are resampled.
    Each replicate refits the model on bootstrapped training data, then adds a resampled
    residual to the forecast: the interval covers parameter and day-to-day uncertainty.
    """
    Xt, Xn = X_train.to_numpy(), X_new.to_numpy()
    beta, resid = fit(X_train, y_train)
    fitted = Xt @ beta
    n = len(resid)
    starts = np.arange(n - block + 1)
    preds = np.empty((n_boot, len(Xn)))
    means = np.empty((n_boot, len(Xn)))
    for b in range(n_boot):
        idx = np.concatenate([np.arange(s, s + block) for s in rng.choice(starts, n // block + 1)])[:n]
        y_star = fitted + resid[idx]
        beta_b, *_ = np.linalg.lstsq(Xt, y_star, rcond=None)
        noise = resid[rng.integers(0, n, len(Xn))]
        preds[b] = np.exp(Xn @ beta_b + noise)
        means[b] = np.exp(Xn @ beta_b)
    smear = np.mean(np.exp(resid))                     # Duan smearing: log-scale bias correction
    point = np.exp(Xn @ beta) * smear
    lo, hi = np.percentile(preds, [2.5, 97.5], axis=0)
    return point, lo, hi, means * smear, beta
