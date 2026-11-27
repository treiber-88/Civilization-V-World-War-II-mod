"""Historical resource placement for the WWII Earth map.
Strategic deposits are put on (or next to) their real coordinates; luxuries are dropped at
real producing regions; bonus food resources are scattered by terrain."""

# (lat, lon, amount)
STRATEGIC = {
    'RESOURCE_OIL': [
        (40.4, 49.9, 6), (43.3, 45.7, 4), (44.6, 40.1, 2), (44.9, 26.0, 4), (35.5, 44.4, 4), (31.3, 49.0, 5),
        (26.0, 50.5, 2), (26.3, 50.1, 3), (29.3, 47.9, 3), (31.0, -97.5, 6), (32.5, -102.0, 4), (35.5, -97.5, 4),
        (35.4, -119.0, 4), (30.2, -92.0, 3), (10.5, -71.5, 5), (22.2, -97.9, 3), (10.4, -61.3, 2), (-1.3, 116.8, 4),
        (-3.0, 104.7, 4), (4.4, 114.0, 2), (20.5, 94.9, 2), (53.0, 143.0, 2), (46.6, 16.8, 1), (48.5, 16.7, 1),
        (54.5, 53.5, 3), (47.0, 53.0, 2), (49.3, 23.5, 1), (53.5, -113.5, 2), (-45.9, -67.5, 1), (-4.6, -81.3, 1),
        (28.4, 33.1, 1), (52.6, 10.1, 1), (37.9, 139.0, 1), (40.7, 19.6, 1), (41.9, 123.9, 1), (40.6, -79.0, 2),
    ],
    'RESOURCE_COAL': [
        (51.5, 7.2, 6), (49.3, 7.0, 2), (50.3, 18.9, 4), (48.0, 38.0, 6), (54.0, 87.0, 4), (49.8, 73.1, 2),
        (54.0, 37.5, 2), (51.7, -3.4, 4), (53.5, -1.4, 4), (55.9, -3.9, 2), (50.4, 2.8, 3), (50.6, 5.6, 2),
        (38.5, -81.5, 6), (40.8, -76.5, 4), (38.5, -89.0, 3), (41.9, 123.9, 3), (37.9, 112.5, 4), (39.6, 118.2, 2),
        (33.6, 130.6, 3), (43.0, 141.9, 2), (50.6, 13.6, 2), (49.8, 18.3, 1), (43.3, -5.8, 1), (23.8, 86.4, 3),
        (-25.9, 29.2, 3), (-32.9, 151.7, 3), (46.1, -60.2, 1), (67.5, 64.0, 2), (51.0, 4.5, 1),
    ],
    'RESOURCE_IRON': [
        (67.8, 20.2, 5), (49.3, 6.0, 5), (47.9, 33.4, 5), (53.4, 59.0, 4), (47.5, -92.5, 6), (33.5, -86.8, 2),
        (43.3, -2.9, 2), (47.5, 14.9, 1), (51.7, 36.2, 2), (41.1, 122.9, 3), (19.0, 109.0, 1), (4.5, 103.4, 1),
        (22.5, 85.5, 2), (-20.0, -43.9, 3), (47.6, -53.0, 1), (35.9, 8.1, 1), (54.5, -3.4, 1), (42.8, 10.4, 1),
        (-32.7, 137.1, 2), (60.1, 15.0, 2),
    ],
    'RESOURCE_ALUMINUM': [
        (43.4, 6.0, 3), (47.1, 17.9, 3), (43.5, 16.4, 2), (38.5, 22.6, 1), (45.2, 13.9, 1), (5.3, -55.0, 3),
        (34.6, -92.6, 3), (60.0, 60.0, 2), (59.6, 33.5, 1), (6.0, -1.5, 2), (1.0, 104.5, 1), (22.3, 84.0, 1),
        (10.0, -13.0, 1),
    ],
    'RESOURCE_URANIUM': [
        (-11.0, 26.6, 4), (66.1, -118.0, 3), (50.4, 12.9, 2), (38.0, -108.5, 2), (40.6, 69.6, 1), (-26.5, 27.5, 1),
        (-32.4, 140.6, 1),
    ],
    'RESOURCE_HORSE': [
        (48.5, 35.0, 2), (50.5, 45.0, 2), (51.0, 66.0, 2), (47.5, 105.0, 2), (44.0, 125.0, 2), (40.0, -100.0, 2),
        (45.0, -104.0, 2), (-35.0, -61.0, 2), (52.5, 19.0, 2), (47.0, 20.0, 2), (-30.0, 147.0, 2), (25.0, 45.0, 2),
        (52.0, 10.0, 2), (53.0, -1.0, 2), (36.5, 140.0, 1), (38.5, 30.0, 2), (35.0, 2.5, 2), (34.0, 107.0, 2),
        (41.0, -6.0, 1), (46.5, 2.0, 2), (44.0, 11.5, 1), (22.0, 77.0, 2), (-30.0, -54.0, 2), (36.0, -84.0, 1),
    ],
}

LUXURY = {
    'RESOURCE_WINE': [(44.8, -0.6), (47.0, 4.8), (49.9, 7.9), (43.5, 11.2), (41.5, -4.0), (41.2, -8.0), (38.3, -122.3),
                      (-33.5, -70.7), (-33.9, 18.9), (36.0, 1.0), (44.6, 26.0)],
    'RESOURCE_COTTON': [(33.0, -90.0), (32.0, -96.5), (31.0, 31.0), (21.0, 76.0), (40.5, 71.5), (-8.0, -37.0),
                        (15.0, 33.0), (39.0, 63.0)],
    'RESOURCE_SILK': [(30.5, 120.0), (31.5, 105.0), (36.5, 139.0), (22.8, 113.0), (40.0, 66.0)],
    'RESOURCE_SPICES': [(10.0, 76.5), (-6.5, 107.0), (7.5, 80.7), (-6.1, 39.3), (-3.6, 128.2), (1.0, 101.0)],
    'RESOURCE_SUGAR': [(22.0, -79.5), (-7.3, 112.0), (20.8, -156.3), (-12.9, -38.5), (29.9, -91.0), (10.5, 122.9),
                       (-20.0, 148.0), (18.2, -66.5), (-20.3, 57.5)],
    'RESOURCE_GOLD': [(-26.2, 28.0), (64.0, -139.4), (62.5, 150.0), (6.2, -2.0), (-30.7, 121.5), (38.6, -120.8),
                      (58.5, 125.0), (-17.5, 31.0)],
    'RESOURCE_SILVER': [(22.7, -102.6), (-11.5, -76.0), (-19.6, -65.8), (39.3, -119.6), (55.0, 80.0)],
    'RESOURCE_GEMS': [(17.0, 79.5), (6.7, 80.4), (22.9, 96.4), (-28.7, 24.8), (-18.0, -44.0), (56.5, 60.0)],
    'RESOURCE_FUR': [(60.0, 100.0), (62.0, 130.0), (55.0, -100.0), (63.0, -150.0), (64.0, 45.0), (58.0, -75.0),
                     (61.0, 75.0), (56.0, 160.0)],
    'RESOURCE_IVORY': [(-3.0, 36.0), (8.0, 25.0), (-15.0, 30.0), (12.0, 14.0), (-20.0, 20.0)],
    'RESOURCE_DYE': [(25.5, 82.0), (18.0, -97.0), (14.0, -88.0), (12.0, 105.0)],
    'RESOURCE_INCENSE': [(17.0, 54.0), (9.5, 47.0), (24.5, 39.5), (15.4, 44.2)],
    'RESOURCE_MARBLE': [(44.0, 10.1), (37.9, 24.0), (40.5, 27.6), (26.9, 75.8)],
    'RESOURCE_CITRUS': [(39.5, -0.4), (28.0, -81.7), (34.0, -117.5), (32.3, 34.9), (37.5, 15.0), (-33.0, 19.0)],
    'RESOURCE_COCOA': [(6.7, -1.6), (-14.8, -39.0), (3.8, 11.5), (10.6, -61.2)],
    'RESOURCE_COPPER': [(-22.5, -68.9), (-12.8, 28.2), (46.0, -112.5), (33.4, -110.8), (57.0, 60.0), (47.5, -88.0),
                        (50.6, 18.0)],
    'RESOURCE_SALT': [(50.0, 20.0), (47.7, 13.6), (41.0, -112.5), (22.0, 0.0), (48.6, 45.5), (13.6, 40.0)],
    'RESOURCE_TRUFFLES': [(45.2, 1.0), (44.7, 8.0), (49.0, 2.0)],
    'RESOURCE_PEARLS': [(26.5, 51.0), (8.8, 79.5), (-12.0, 132.0), (6.0, 121.0)],
    'RESOURCE_WHALE': [(69.0, 14.0), (62.0, -6.0), (55.0, -165.0), (42.0, 145.0), (-48.0, -60.0), (-40.0, 175.0),
                       (45.0, -60.0), (64.0, -24.0)],
    'RESOURCE_CRAB': [(57.0, -155.0), (38.0, -76.0), (35.0, 129.0), (50.0, 143.0)],
}
WATER_RES = {'RESOURCE_PEARLS', 'RESOURCE_WHALE', 'RESOURCE_CRAB'}

RIVERS = []   # rivers are not baked into the map (edge flags), see README


def place(land, terrain, feature, elev, tile_center, latlon_to_tile, neighbors, tset, res_l, rnd):
    H, W = land.shape
    used = set()
    count = 0

    def free(x, y):
        return (x, y) not in used and all(p not in used for p in neighbors(x, y))

    def ok_land(x, y, strategic=False):
        if not land[y, x] or elev[y, x] == 2:
            return False
        if terrain[y, x] == 4:     # snow: only strategic minerals
            return strategic
        return True

    def find(lat, lon, want_water=False, strategic=False):
        x0, y0 = latlon_to_tile(lat, lon)
        frontier = [(x0, y0)]
        seen = {(x0, y0)}
        for _ in range(4):
            nxt = []
            for (x, y) in frontier:
                good = (not land[y, x] and terrain[y, x] == 5) if want_water else ok_land(x, y, strategic)
                if good and free(x, y):
                    return x, y
                for n in neighbors(x, y):
                    if n not in seen:
                        seen.add(n)
                        nxt.append(n)
            frontier = nxt
        return None

    for rname, pts in STRATEGIC.items():
        if rname not in res_l:
            continue
        for lat, lon, amt in pts:
            p = find(lat, lon, strategic=True)
            if p:
                tset(p[0], p[1], rname, amt)
                used.add(p)
                count += 1
    for rname, pts in LUXURY.items():
        if rname not in res_l:
            continue
        for lat, lon in pts:
            for k in range(2):           # two copies near every producing region
                p = find(lat + rnd.uniform(-1.5, 1.5) * k, lon + rnd.uniform(-1.5, 1.5) * k, want_water=rname in WATER_RES)
                if p:
                    tset(p[0], p[1], rname, 0)
                    used.add(p)
                    count += 1

    # bonus resources by terrain
    for y in range(H):
        for x in range(W):
            if not free(x, y):
                continue
            lat, lon = tile_center(x, y)
            r = rnd.random()
            if not land[y, x]:
                if terrain[y, x] == 5 and r < 0.07 and abs(lat) < 65:
                    tset(x, y, 'RESOURCE_FISH'); used.add((x, y)); count += 1
                continue
            if elev[y, x] == 2:
                continue
            t, f, e = terrain[y, x], feature[y, x], elev[y, x]
            pick = None
            if t == 1 and e == 0 and f == 255 and r < 0.09:
                pick = 'RESOURCE_WHEAT'
            elif t == 0 and e == 0 and f == 255 and r < 0.07:
                pick = 'RESOURCE_COW'
            elif e == 1 and t in (0, 1, 3) and f == 255 and r < 0.06:
                pick = 'RESOURCE_SHEEP'
            elif f == 5 and r < 0.06:
                pick = 'RESOURCE_DEER'
            elif t == 3 and r < 0.05:
                pick = 'RESOURCE_DEER'
            elif f == 1 and r < 0.08:
                pick = 'RESOURCE_BANANA'
            elif e == 1 and t in (1, 2) and r < 0.03 and 'RESOURCE_STONE' in res_l:
                pick = 'RESOURCE_STONE'
            if pick:
                tset(x, y, pick); used.add((x, y)); count += 1
    return count
