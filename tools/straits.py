"""Sea channels that must stay open (at least one water tile between the coasts), and a check that enforces them.
Shared by makemap.py (forces the tiles to sea after every other land fix) and place_cities.py (cities may not
claim these tiles as island tiles)."""
from collections import deque

# tile centres (lat, lon) forced to sea
SEA_FORCE = [
    (49.6, 1.0),     # Normandy coast tile touching Kent: the Channel
    (52.9, -4.0),    # Cardigan Bay: Irish Sea between Dublin and Wales
    (54.9, -6.0),    # North Channel / Isle of Man: Irish Sea between Ulster and England
    (35.8, -6.0),    # Strait of Gibraltar
]

# (name, seeds of side A, seeds of side B, box): no land path may join A and B (inside box = lat0, lat1, lon0, lon1;
# None = anywhere: Britain and Ireland are islands)
SEPARATE = [
    ('Britain / France', [(51.5, -0.1), (55.9, -4.3)], [(48.9, 2.3), (48.4, -4.5)], None),
    ('Ireland / Britain', [(53.3, -6.3), (51.9, -8.5), (54.6, -5.9)], [(51.5, -0.1), (55.9, -4.3), (53.5, -2.2)], None),
    ('Spain / Africa', [(40.4, -3.7), (37.4, -6.0)], [(34.0, -6.8), (36.8, 3.0), (35.7, -0.6)], (28.0, 44.0, -14.0, 8.0)),   # Europe and Africa meet at Suez
]


def sea_tiles(latlon_to_tile):
    return {latlon_to_tile(la, lo) for la, lo in SEA_FORCE}


def check(land, latlon_to_tile, neighbors, tile_center):
    """returns a list of failures (empty = all channels open)"""
    bad = []
    for name, a, b, box in SEPARATE:
        def inside(p):
            if box is None: return True
            la, lo = tile_center(*p)
            return box[0] <= la <= box[1] and box[2] <= lo <= box[3]
        start = [latlon_to_tile(*p) for p in a]
        goal = {latlon_to_tile(*p) for p in b}
        seen = set(s for s in start if land[s[1], s[0]])
        q = deque(seen)
        while q:
            p = q.popleft()
            if p in goal:
                bad.append(f'{name}: land path reaches {p}')
                break
            for n in neighbors(*p):
                if n not in seen and land[n[1], n[0]] and inside(n):
                    seen.add(n); q.append(n)
    return bad
