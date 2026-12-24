import math
from typing import Tuple

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    return 2.0 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def check_geofence(
    store_lat: float | None,
    store_lon: float | None,
    cust_lat: float,
    cust_lon: float,
    radius_km: float = 50.0,
) -> Tuple[bool, float | None, str]:
    if store_lat is None or store_lon is None:
        return (
            False,
            None,
            "Store coordinates are not owner-confirmed yet. Delivery checkout is locked until confirmed in Admin.",
        )

    dist = haversine_km(store_lat, store_lon, cust_lat, cust_lon)
    if dist <= radius_km:
        near_edge = dist >= radius_km * 0.9
        msg = (
            f"Inside {radius_km:.1f} km boundary ({dist:.2f} km)."
            + (" Flagged for near-boundary review." if near_edge else " Route ETA to be confirmed.")
        )
        return True, round(dist, 2), msg

    return (
        False,
        round(dist, 2),
        f"Outside {radius_km:.1f} km service boundary ({dist:.2f} km). Browsing allowed; delivery checkout blocked.",
    )
