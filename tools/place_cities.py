"""Assigns every city one tile (shared by both modes).
Priority: major capitals, minor capitals, strategic cities, then by size.
Island cities may claim a water tile; those tiles are turned into land by makemap.py (islands.json)."""
import json
from scenario_cities import C, CAPITALS
from placement import hexdist, ring, is_land, mapdata
from geo import latlon_to_tile
import straits
PRIORITY = {'Gibraltar'}   # placed with the capitals so it gets the Spanish tip (not Morocco)
NORTH_OF = {'Gibraltar': 36.5, 'Seville': 36.5}   # minimum tile-centre latitude: Gibraltar must stay on the European side of the strait
from geo import tile_center

MINOR_CAPITALS = {
    '1933': {'POL': 'Warsaw', 'CZE': 'Prague', 'AUT': 'Vienna', 'HUN': 'Budapest', 'ROM': 'Bucharest', 'BUL': 'Sofia',
             'YUG': 'Belgrade', 'GRE': 'Athens', 'ALB': 'Tirana', 'TUR': 'Ankara', 'SPA': 'Madrid', 'POR': 'Lisbon',
             'SWI': 'Bern', 'SWE': 'Stockholm', 'NOR': 'Oslo', 'DEN': 'Copenhagen', 'FIN': 'Helsinki', 'NED': 'Amsterdam',
             'BEL': 'Brussels', 'IRL': 'Dublin', 'ICE': 'Reykjavik', 'LIT': 'Kaunas', 'LAT': 'Riga', 'EST': 'Tallinn',
             'SAU': 'Riyadh', 'IRQ': 'Baghdad', 'IRN': 'Tehran', 'AFG': 'Kabul', 'ETH': 'Addis Ababa', 'LBR': 'Monrovia',
             'SIA': 'Bangkok', 'MON': 'Ulan Bator', 'TIB': 'Lhasa', 'MEX': 'Mexico City', 'CUB': 'Havana',
             'BRA': 'Rio de Janeiro', 'ARG': 'Buenos Aires', 'CHL': 'Santiago', 'PRU': 'Lima', 'COL': 'Bogota',
             'VEN': 'Caracas'},
}
MINOR_CAPITALS['1942'] = dict(MINOR_CAPITALS['1933'], CZE='Bratislava', YUG='Zagreb', BEL='Leopoldville', NED='Paramaribo')
KEY = ['Hong Kong', 'Valletta', 'Gibraltar', 'Brest', 'Strasbourg', 'Lille', 'Taranto', 'Port Said', 'Stettin', 'Krakow',
       'Fusan', 'Trieste', 'Genoa', 'Rotterdam', 'Haifa', 'Split', 'Takao', 'San Juan', 'Kiel', 'Singapore', 'Sevastopol',
       'Murmansk', 'Narvik', 'Petsamo', 'Tobruk', 'Benghazi', 'Rabaul', 'Port Moresby', 'Darwin', 'Midway', 'Wake', 'Guam',
       'Honolulu', 'Truk', 'Saipan', 'Kiska', 'Dutch Harbor', 'Leopoldville', 'Paramaribo', 'Ajaccio', 'Heraklion',
       'Rhodes', 'Nicosia', 'Batumi', 'Toyohara', 'Tarawa', 'Jaluit', 'Koror', 'Naha', 'Noumea', 'Suva', 'Ambon',
       'Stanley', 'Nassau', 'Hamilton', 'Papeete', 'Fort-de-France', 'Port of Spain', 'Abadan', 'Dhahran', 'Aden']
ISLANDS = {'Valletta', 'Papeete', 'Stanley', 'Saipan', 'Truk', 'Jaluit', 'Tarawa', 'Nassau', 'Dutch Harbor',
           'Midway', 'Wake', 'Guam', 'Koror', 'Hamilton', 'Kiska', 'Honolulu', 'Suva', 'Noumea', 'Rhodes', 'Ajaccio',
           'Heraklion', 'Ambon', 'Rabaul', 'Naha', 'Fort-de-France', 'Port of Spain', 'Nicosia', 'Colombo', 'Haikou',
           'Hong Kong', 'Singapore', 'San Juan', 'Takao', 'Toyohara', 'Reykjavik', 'Cagliari', 'Palermo', 'Hobart',
           'Taihoku', 'Kuching', 'Davao', 'Manila', 'Port Moresby', 'Hollandia', 'Makassar', 'Balikpapan', 'Tananarive',
           'Petropavlovsk', 'St. John\'s', 'Kingston', 'Havana', 'Santiago de Cuba', 'Belfast', 'Dublin', 'Cork'}


def place_all(verbose=False):
    caps0 = set(CAPITALS['1933'].values()) | set(CAPITALS['1942'].values())
    caps1 = set(MINOR_CAPITALS['1933'].values()) | set(MINOR_CAPITALS['1942'].values())

    def prio(c):
        n = c[0]
        if n in caps0: return (0, -c[5])
        if n in caps1 or n in PRIORITY: return (1, -c[5])
        return (2, -(c[5] + (3 if n in KEY else 0)))
    placed, dropped, islands = {}, [], []
    land = mapdata()['land']
    for c in sorted(C, key=prio):
        name, lat, lon, o1, o2, size = c
        x0, y0 = latlon_to_tile(lat, lon)
        tier = prio(c)[0]
        maxr = 3 if (tier <= 1 or size >= 9) else 2   # tile search radius
        best = None
        for r in range(0, maxr + 1):
            cands = [p for p in ring(x0, y0, r) if hexdist(p, (x0, y0)) == r]
            ok = [p for p in cands if all(hexdist(p, q) >= 2 for q in placed.values())
                  and tile_center(*p)[0] >= NORTH_OF.get(name, -90)]
            landok = [p for p in ok if is_land(*p)]
            if landok:
                best = landok[0]; break
            if name in ISLANDS:
                wat = [p for p in ok if not land[p[1], p[0]] and p not in straits.sea_tiles(latlon_to_tile)]
                if wat:
                    best = wat[0]; islands.append(best); break
        if best:
            placed[name] = best
        else:
            dropped.append(name)
    if verbose:
        print('placed', len(placed), 'dropped', len(dropped), dropped)
        print('new island tiles', len(islands))
    return placed, dropped, islands


if __name__ == '__main__':
    import os
    p, d, isl = place_all(True)
    old = [tuple(t) for t in json.load(open('islands.json'))] if os.path.exists('islands.json') else []
    merged = sorted(set(old) | set(isl))          # keep earlier island tiles: they are land now, so not re-claimed
    json.dump([list(t) for t in merged], open('islands.json', 'w'))
    print('island tiles total', len(merged), 'new', len(set(isl) - set(old)))
