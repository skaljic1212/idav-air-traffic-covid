"""Cleaning rules for OpenSky flight-list endpoints (used by 02_data_cleaning.ipynb)."""
from collections import Counter

import numpy as np
import pandas as pd

EARTH_RADIUS_KM = 6371.0088


def endpoints(raw, fields, audit: Counter, alt_min_m=-1000, alt_max_m=40000):
    """Split flight rows into first/last endpoint rows and drop invalid ones.

    Each removed endpoint is counted in `audit` under the first rule that removes it.
    """
    duplicate = raw.duplicated(fields)
    audit["exact_source_duplicate"] += int(duplicate.sum()) * 2
    raw = raw.loc[~duplicate].copy()
    raw["aircraft_id"] = raw.icao24.str.strip().str.lower()
    start = pd.to_datetime(raw.firstseen, utc=True, errors="coerce", format="ISO8601")
    end = pd.to_datetime(raw.lastseen, utc=True, errors="coerce", format="ISO8601")
    parts = []
    for k, role, t, port in [(1, "first", start, "origin"), (2, "last", end, "destination")]:
        alt_text = raw[f"altitude_{k}"].str.strip()
        alt = pd.to_numeric(alt_text, errors="coerce").astype(float)
        lat = pd.to_numeric(raw[f"latitude_{k}"], errors="coerce").astype(float)
        lon = pd.to_numeric(raw[f"longitude_{k}"], errors="coerce").astype(float)
        p = pd.DataFrame(dict(aircraft_id=raw.aircraft_id, time_utc=t, latitude=lat,
                              longitude=lon, source_flight_id=raw.source_flight_id,
                              endpoint=role, airport=raw[port].str.strip(),
                              altitude_m=alt, altitude_invalid=alt_text.ne("") &
                              ~alt.between(alt_min_m, alt_max_m)))
        valid = pd.Series(True, index=p.index)
        for rule, bad in [("invalid_aircraft", ~p.aircraft_id.str.fullmatch("[0-9a-f]{6}")),
                          ("invalid_time", t.isna()), ("reversed_time_pair", end.lt(start)),
                          ("invalid_coordinates", ~(lat.between(-90, 90) & lon.between(-180, 180)))]:
            audit[rule] += int((valid & bad).sum())
            valid &= ~bad
        p = p.loc[valid].copy()
        p.loc[p.altitude_invalid, "altitude_m"] = np.nan
        parts.append(p)
    return pd.concat(parts, ignore_index=True)


def resolve(p, audit: Counter):
    """Resolve endpoints that share aircraft and time: drop conflicting groups, merge the rest."""
    keys = ["aircraft_id", "time_utc"]
    shared = p.duplicated(keys, keep=False)
    same = p.loc[shared].copy()
    counts = same.groupby(keys)[["latitude", "longitude", "altitude_m"]].transform("nunique")
    ambiguous = counts.latitude.gt(1) | counts.longitude.gt(1)
    audit["repeated_valid_keys"] += same.groupby(keys).ngroups
    audit["conflicting_coordinate_keys"] += same.loc[ambiguous].groupby(keys).ngroups
    audit["ambiguous_coordinates"] += int(ambiguous.sum())
    same["altitude_conflict"] = counts.altitude_m.gt(1)
    same = same.loc[~ambiguous].sort_values(
        ["source_flight_id", "endpoint"], kind="stable").sort_values(
        "altitude_m", key=lambda s: s.isna(), kind="stable")
    extra = same.duplicated(keys)
    audit["coincident_records"] += int(extra.sum())
    same = same.loc[~extra].copy()
    same.loc[same.altitude_conflict, "altitude_m"] = np.nan
    same["merged_key"] = True
    other = p.loc[~shared].assign(altitude_conflict=False, merged_key=False)
    return pd.concat([other, same], ignore_index=True).sort_values(keys).reset_index(drop=True)


def segments(p, gap_minutes=15, max_link_kmh=1400):
    """Split each aircraft's endpoints into segments and flag implausible links.

    A segment ends when the aircraft or source flight changes or after a gap > gap_minutes.
    Returns the points, the segment summary and the gaps between endpoints of the same aircraft.
    """
    prev = p.shift()
    seconds = p.time_utc.diff().dt.total_seconds()
    same_aircraft = p.aircraft_id.eq(prev.aircraft_id).fillna(False)
    linked = (same_aircraft & p.source_flight_id.eq(prev.source_flight_id).fillna(False)
              & seconds.gt(0) & seconds.le(60 * gap_minutes))
    p["trajectory_id"] = p.aircraft_id + "-" + (~linked).groupby(p.aircraft_id).cumsum().astype(str)
    km = haversine_km(prev.loc[linked, "latitude"].to_numpy(dtype=float), prev.loc[linked, "longitude"].to_numpy(dtype=float),
                      p.loc[linked, "latitude"].to_numpy(), p.loc[linked, "longitude"].to_numpy())
    p["link_rate_kmh"] = np.nan
    p.loc[linked, "link_rate_kmh"] = km / (seconds.loc[linked] / 3600)
    p["jump_flag"] = p.link_rate_kmh.gt(max_link_kmh)
    group = p.groupby("trajectory_id", sort=False)
    s = group.agg(aircraft_id=("aircraft_id", "first"), source_flight_id=("source_flight_id", "first"),
                  start_utc=("time_utc", "first"), end_utc=("time_utc", "last"),
                  n_points=("time_utc", "size"), jump_flag=("jump_flag", "max")).reset_index()
    s["line_ok"] = s.n_points.gt(1) & ~s.jump_flag
    p["line_ok"] = p.trajectory_id.isin(s.loc[s.line_ok, "trajectory_id"])
    return p, s, seconds[same_aircraft].to_numpy()


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km between arrays of points in degrees."""
    lat1, lon1, lat2, lon2 = np.radians([lat1, lon1, lat2, lon2])
    h = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
