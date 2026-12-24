from math import radians, sin, cos, asin, sqrt
# Demo coordinates: owner must confirm
STORE = (34.3300, 73.1970)
RADIUS_KM = 50.0
NEAR_KM = 2.0
ETA_FALLBACK = "Delivery time to be confirmed"

def haversine(a, b):
    la1, lo1, la2, lo2 = map(radians, (*a, *b))
    h = sin((la2-la1)/2)**2 + cos(la1)*cos(la2)*sin((lo2-lo1)/2)**2
    return 2*6371.0088*asin(sqrt(h))

def check(lat, lon, radius=RADIUS_KM):
    d = haversine(STORE, (lat, lon))
    status = "outside" if d > radius else "near_boundary" if d >= radius-NEAR_KM else "inside"
    return status, round(d, 2)

def active_zone(lat, lon, zones):
    """Operational zone, separate from the store geofence."""
    for z in zones:
        if z["active"] and haversine((z["lat"], z["lon"]), (lat, lon)) <= z["radius_km"]:
            return z["name"]
