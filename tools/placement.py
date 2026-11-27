"""Snaps lat/lon to map tiles and checks spacing."""
import numpy as np
from geo import W, H, latlon_to_tile

_m = None


def mapdata(path='../WWII Scenario/WWII_Earth.Civ5Map.npz'):
    global _m
    if _m is None:
        _m = np.load(path)
    return _m


def neighbors(x, y):
    d = [(-1, 0), (1, 0), (0, 1), (1, 1), (0, -1), (1, -1)] if y % 2 else [(-1, 0), (1, 0), (-1, 1), (0, 1), (-1, -1), (0, -1)]
    for dx, dy in d:
        yy = y + dy
        if 0 <= yy < H:
            yield (x + dx) % W, yy


def hexdist(a, b):
    best = 999
    for off in (-W, 0, W):
        x1, y1 = a
        x2, y2 = b[0] + off, b[1]
        q1 = x1 - (y1 - (y1 & 1)) // 2
        q2 = x2 - (y2 - (y2 & 1)) // 2
        dq, dr = q2 - q1, y2 - y1
        best = min(best, max(abs(dq), abs(dr), abs(dq + dr)))
    return best


def ring(x, y, r):
    """all tiles within distance r"""
    out = {(x, y)}
    frontier = {(x, y)}
    for _ in range(r):
        nxt = set()
        for p in frontier:
            for n in neighbors(*p):
                if n not in out:
                    out.add(n)
                    nxt.add(n)
        frontier = nxt
    return out


def is_land(x, y):
    m = mapdata()
    return bool(m['land'][y, x]) and int(m['elev'][y, x]) != 2


def is_water(x, y):
    return not bool(mapdata()['land'][y, x])


def snap_land(lat, lon, taken=(), mind=0):
    """nearest non-mountain land tile, at least `mind` from taken tiles"""
    x0, y0 = latlon_to_tile(lat, lon)
    for r in range(0, 5):
        cands = sorted(ring(x0, y0, r), key=lambda p: hexdist(p, (x0, y0)))
        for p in cands:
            if is_land(*p) and all(hexdist(p, t) >= mind for t in taken):
                return p
    return None


def snap_water(lat, lon, taken=()):
    x0, y0 = latlon_to_tile(lat, lon)
    for r in range(0, 6):
        for p in sorted(ring(x0, y0, r), key=lambda p: hexdist(p, (x0, y0))):
            if is_water(*p) and p not in taken:
                return p
    return None
