"""Grid and counting functions shared by notebooks 03, 05 and the dashboard build."""
import numpy as np

CRS = "EPSG:6933"
X0, X1, Y0, Y1 = -1_400_000, 3_400_000, 4_200_000, 6_600_000  # study rectangle, metres
SIZES = (50, 100, 200)


def inside(x, y):
    """True for projected points inside the half-open study rectangle."""
    return (x >= X0) & (x < X1) & (y >= Y0) & (y < Y1)


def cell_number(x, y, km):
    """Row-major cell number for observations already inside the study area."""
    step = km * 1000
    nx = (X1 - X0) // step
    return (((y - Y0) // step) * nx + (x - X0) // step).astype("int16")


def displacement_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km between arrays of points in degrees."""
    lat1, lon1, lat2, lon2 = np.radians([lat1, lon1, lat2, lon2])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371.0088 * 2 * np.arcsin(np.sqrt(a.clip(0, 1)))


def grid_counts(points, km):
    """Distinct aircraft and endpoint events per cell and UTC hour.

    `points` needs projected `x`, `y`, a `utc_hour` and an `aircraft` column.
    """
    cells = cell_number(points.x, points.y, km)
    table = (points.assign(cell_id=cells).groupby(["utc_hour", "cell_id"])
             .aircraft.agg(distinct_aircraft="nunique", endpoint_events="size").reset_index())
    table[["distinct_aircraft", "endpoint_events"]] = table[["distinct_aircraft", "endpoint_events"]].astype("int64")
    return table.assign(grid_km=km)


def hourly_counts(points, calendar):
    """Regional distinct aircraft and endpoint events per UTC hour, including empty hours."""
    return (points.groupby("utc_hour").aircraft.agg(endpoint_events="size", distinct_aircraft="nunique")
            .reindex(calendar, fill_value=0).astype("int64"))
