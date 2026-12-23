"""Planar and great-circle distances."""
import math

EARTH_RADIUS_KM = 6371.0


def euclidean(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def haversine(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def nearest(origin: tuple[float, float], points: list[tuple[float, float]]) -> tuple[float, float] | None:
    return min(points, key=lambda p: haversine(origin, p), default=None)
