"""Generates WWII_Data.lua: cities, territory, railways, units, techs for both start dates.
Usage: python gen_lua.py <mod dir>"""
import sys, os, sqlite3
from collections import deque
from geo import W, H, SCALE, latlon_to_tile
from placement import mapdata, neighbors, hexdist, ring
from scenario_cities import C, CAPITALS
from place_cities import place_all, MINOR_CAPITALS, KEY
from scenario_units import U1933, U1942, UNIT_TYPES, AIR, SEA
from techs import TECHS, MINOR_TECHS, free_techs
from scenario_civs import (MAJORS, MAJOR_ORDER, MINORS, MINOR_ORDER, MODE_LEADER, AXIS, ALLIES, PEACE_1942,
                           MINOR_1942, MINOR_1933)

OUT = sys.argv[1]
m = mapdata()
land = m['land']; elev = m['elev']
placed, dropped, _ = place_all()
_wet = [n for n, (x, y) in placed.items() if not land[y, x]]
if _wet:
    raise SystemExit('cities on water tiles (re-run build_all.sh so island tiles settle): ' + ', '.join(_wet))
db = sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validated.db'))
B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
EUROPEAN_MINORS = {'POL', 'CZE', 'AUT', 'HUN', 'ROM', 'BUL', 'YUG', 'GRE', 'ALB', 'TUR', 'SPA', 'POR', 'SWI', 'SWE', 'NOR',
                   'DEN', 'FIN', 'NED', 'BEL', 'IRL', 'ICE', 'LIT', 'LAT', 'EST'}
INDUSTRIAL_HOME = {   # rough centres of each major's industrial heartland (railways there, roads elsewhere)
    'GER': [(51.0, 11.0, 9)], 'FRA': [(47.0, 3.0, 7)], 'GBR': [(53.0, -2.0, 5), (40.0, -79.0, 0)],
    'ITA': [(43.0, 12.0, 6)], 'USA': [(39.0, -90.0, 30)], 'SOV': [(54.0, 40.0, 14), (55.0, 60.0, 8)],
    'JPN': [(36.0, 137.0, 6), (43.0, 125.0, 5), (37.0, 127.0, 3)], 'CHN': [(31.0, 117.0, 4)],
}


def lua_str(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def mode_cities(mode):
    idx = 3 if mode == '1933' else 4
    caps = dict(CAPITALS[mode]); caps.update(MINOR_CAPITALS[mode])
    out = []
    for c in C:
        if c[idx] == '-' or c[0] not in placed:
            continue
        out.append(dict(name=c[0], x=placed[c[0]][0], y=placed[c[0]][1], owner=c[idx], size=c[5],
                        capital=(caps.get(c[idx]) == c[0])))
    owners = {c['owner'] for c in out}
    for o in owners:   # make sure every owner has a capital (fallback: largest city)
        if not any(c['capital'] for c in out if c['owner'] == o):
            max((c for c in out if c['owner'] == o), key=lambda c: c['size'])['capital'] = True
    out = thin_cities(out)
    out.sort(key=lambda c: (not c['capital'], -c['size']))
    return out


# cities that must survive the thinning (fronts and objectives the orders of battle are built around)
PROTECT = {'Stalingrad', 'Leningrad', 'Moscow', 'Tunis', 'Tripoli', 'Alexandria', 'Cairo', 'Rangoon', 'Kharkov',
                      'Rostov', 'Voronezh', 'Manila', 'Kiev', 'Minsk', 'Grozny', 'Baku', 'Palermo', 'Balikpapan',
                      'Palembang'}
for _caps in (CAPITALS['1933'], CAPITALS['1942'], MINOR_CAPITALS['1933'], MINOR_CAPITALS['1942']):
    PROTECT |= set(_caps.values())   # national capitals of either date (e.g. Oslo under German rule, Brazzaville in 1933)
THIN_FRACTION = 0.25   # the map can't grow past 180x100 (engine stack limit, see geo.py), so thin instead
KEY_SET = set(KEY)   # strategic ports/islands: kept in preference to similar-sized cities, but not untouchable


def thin_cities(cities):
    """Removes THIN_FRACTION of every major's cities: greedily drops the city with the lowest
    size + spacing score (small cities crowded next to others go first). Capitals and PROTECT are kept."""
    cities = list(cities)
    removed = []
    for owner in MAJOR_ORDER:
        n_cut = round(len([c for c in cities if c['owner'] == owner]) * THIN_FRACTION)
        for _ in range(n_cut):
            pool = [c for c in cities if c['owner'] == owner and not c['capital'] and c['name'] not in PROTECT]
            if not pool:
                break

            def score(c):
                near = min((hexdist((c['x'], c['y']), (o['x'], o['y'])) for o in cities if o is not c), default=9)
                return c['size'] + 0.75 * min(near, 6) + (4 if c['name'] in KEY_SET else 0)
            victim = min(pool, key=lambda c: (score(c), c['name']))
            cities.remove(victim)
            removed.append(victim['name'])
    thin_cities.removed = removed
    return cities


def territory(cities):
    """multi-source BFS over land (and 2 tiles into the sea); returns per-plot city index (1-based, 0 = none)"""
    owner = [[0] * W for _ in range(H)]
    dist = [[99] * W for _ in range(H)]
    q = deque()
    for i, c in enumerate(cities, 1):
        owner[c['y']][c['x']] = i; dist[c['y']][c['x']] = 0
        q.append((c['x'], c['y'], 0, 0))
    while q:
        x, y, d, wd = q.popleft()
        i = owner[y][x]
        lim = round(SCALE * (3 if cities[i - 1]['size'] <= 2 else 4 if cities[i - 1]['size'] <= 6 else 5))
        for nx, ny in neighbors(x, y):
            nwd = wd + (0 if land[ny, nx] else 1)
            if nwd > 2 or (not land[ny, nx] and d + 1 > 3):
                continue
            if d + 1 > lim or dist[ny][nx] <= d + 1:
                continue
            dist[ny][nx] = d + 1; owner[ny][nx] = i
            q.append((nx, ny, d + 1, nwd))
    return owner


def bfs_path(a, b, allowed):
    prev = {a: None}; q = deque([a])
    while q:
        p = q.popleft()
        if p == b:
            break
        for n in neighbors(*p):
            if n not in prev and n in allowed:
                prev[n] = p; q.append(n)
    if b not in prev:
        return None
    path = []; p = b
    while p:
        path.append(p); p = prev[p]
    return path


def routes(cities, owner_map, mode):
    """minimum spanning tree of each owner's cities over its own land; railroad in industrial cores, road elsewhere"""
    route = [[0] * W for _ in range(H)]
    by_owner = {}
    for i, c in enumerate(cities, 1):
        by_owner.setdefault(c['owner'], []).append((i, c))
    for o, lst in by_owner.items():
        idxs = {i for i, _ in lst}
        allowed = {(x, y) for y in range(H) for x in range(W) if land[y, x] and owner_map[y][x] in idxs and elev[y, x] != 2}
        cores = [(la, lo, round(r * SCALE)) for la, lo, r in INDUSTRIAL_HOME.get(o, [])]
        if o in EUROPEAN_MINORS:
            cores = [(cc['y'], cc['x'], round(3 * SCALE)) for _, cc in lst if cc['capital']]
        # Prim over cities, edges only if land path <= 9
        done = {lst[0][0]}; pos = {i: (c['x'], c['y']) for i, c in lst}
        edges = []
        remaining = set(idxs) - done
        while remaining:
            best = None
            for a in done:
                for b in remaining:
                    d = hexdist(pos[a], pos[b])
                    if d <= round(9 * SCALE) and (best is None or d < best[0]):
                        best = (d, a, b)
            if not best:
                done.add(remaining.pop()); continue
            _, a, b = best
            path = bfs_path(pos[a], pos[b], allowed | {pos[a], pos[b]})
            done.add(b); remaining.discard(b)
            if not path or len(path) > round(12 * SCALE):
                continue
            for (x, y) in path:
                rail = False
                for cy, cx, r in cores:
                    if o in EUROPEAN_MINORS:
                        rail = hexdist((x, y), (cx, cy)) <= r
                    else:
                        tx, ty = latlon_to_tile(cy, cx)
                        rail = rail or hexdist((x, y), (tx, ty)) <= r
                if mode == '1933' and o == 'CHN':
                    rail = rail and hexdist((x, y), latlon_to_tile(32, 118)) <= round(3 * SCALE)
                route[y][x] = max(route[y][x], 2 if rail else 1)
    return route


def place_units(units, cities, mode):
    city_at = {(c['x'], c['y']): c['owner'] for c in cities}
    occ_land, occ_sea = set(), set()
    out = []
    air_count = {}
    for owner, code, lat, lon, n, note in units:
        utype = UNIT_TYPES[code]
        x0, y0 = latlon_to_tile(lat, lon)
        for k in range(n):
            pos = None
            if code in AIR:
                # air units base in their own cities, or (1942) in a bloc ally's city when that is nearer to their
                # historical base - e.g. the US 8th Air Force in English cities
                bloc = (ALLIES if owner in ALLIES else AXIS if owner in AXIS else [owner]) if mode == '1942' else [owner]
                own = [c for c in cities if c['owner'] == owner or (c['owner'] in bloc and c['owner'] in MAJORS)]
                own.sort(key=lambda c: (hexdist((c['x'], c['y']), (x0, y0)), c['owner'] != owner))
                for c in own:
                    if air_count.get((c['x'], c['y']), 0) < 4:
                        pos = (c['x'], c['y']); break
                if pos:
                    air_count[pos] = air_count.get(pos, 0) + 1
            else:
                for r in range(0, 8):
                    cands = sorted((p for p in ring(x0, y0, r) if hexdist(p, (x0, y0)) == r), key=lambda p: (p[1], p[0]))
                    for p in cands:
                        x, y = p
                        if code in SEA:
                            ok = not land[y, x] and p not in occ_sea
                        else:
                            ok = land[y, x] and elev[y, x] != 2 and p not in occ_land and city_at.get(p, owner) == owner
                        if ok:
                            pos = p; break
                    if pos:
                        break
                (occ_sea if code in SEA else occ_land).add(pos) if pos else None
            if pos:
                out.append((owner, utype, pos[0], pos[1], note))
            else:
                print('WARN no tile for', mode, owner, code, note)
    # garrison for every minor capital that has no unit listed
    for c in cities:
        if c['capital'] and c['owner'] in MINORS and (c['x'], c['y']) not in occ_land:
            eu = c['owner'] in EUROPEAN_MINORS
            ut = ('UNIT_GREAT_WAR_INFANTRY' if eu else 'UNIT_RIFLEMAN') if mode == '1933' else ('UNIT_INFANTRY' if eu else 'UNIT_GREAT_WAR_INFANTRY')
            out.append((c['owner'], ut, c['x'], c['y'], 'national army'))
            occ_land.add((c['x'], c['y']))
    return out


def enc_map(grid, two=True):
    s = []
    for y in range(H):
        for x in range(W):
            v = grid[y][x]
            s.append(B64[v // 64] + B64[v % 64] if two else str(v))
    return ''.join(s)


L = ['-- generated by tools/gen_lua.py - do not edit by hand', f'WWII_W = {W}', f'WWII_H = {H}', 'WWII = {}']
L.append('WWII.Majors = {')
for c in MAJOR_ORDER:
    L.append(f'  {c} = {{ civ = "CIVILIZATION_WW2_{MAJORS[c][0]}", leader1933 = "LEADER_WW2_{MODE_LEADER["1933"][c]}", '
             f'leader1942 = "LEADER_WW2_{MODE_LEADER["1942"][c]}" }},')
L.append('}')
L.append('WWII.MajorOrder = {' + ', '.join(lua_str(c) for c in MAJOR_ORDER) + '}')
L.append('WWII.Minors = {')
for c in MINOR_ORDER:
    alt = MINORS[c][6]
    L.append(f'  {c} = {{ type = "MINOR_CIV_WW2_{MINORS[c][0]}", name = {lua_str(MINORS[c][1])}, name1942 = {lua_str(alt) if alt else "nil"}, european = {"true" if c in EUROPEAN_MINORS else "false"} }},')
L.append('}')
L.append('WWII.Axis = {' + ', '.join(lua_str(c) for c in AXIS) + '}')
L.append('WWII.Allies = {' + ', '.join(lua_str(c) for c in ALLIES) + '}')
L.append('WWII.Peace1942 = {' + ', '.join('{%s, %s}' % (lua_str(a), lua_str(b)) for a, b in PEACE_1942) + '}')
for mode, rel in (('1942', MINOR_1942), ('1933', MINOR_1933)):
    L.append(f'WWII.MinorRelations{mode} = {{')
    for c, (ally, wars) in rel.items():
        L.append(f'  {c} = {{ ally = {lua_str(ally)}, wars = {{' + ', '.join(lua_str(w) for w in wars) + '} },')
    L.append('}')
for mode in ('1933', '1942'):
    cities = mode_cities(mode)
    own = territory(cities)
    rt = routes(cities, own, mode)
    units = place_units(U1933 if mode == '1933' else U1942, cities, mode)
    L.append(f'WWII.Cities{mode} = {{')
    for c in cities:
        L.append(f'  {{ {lua_str(c["name"])}, {c["x"]}, {c["y"]}, {lua_str(c["owner"])}, {c["size"]}, {"true" if c["capital"] else "false"} }},')
    L.append('}')
    L.append(f'WWII.Territory{mode} = "{enc_map(own)}"')
    L.append(f'WWII.Routes{mode} = "{enc_map(rt, False)}"')
    L.append(f'WWII.Units{mode} = {{')
    for o, ut, x, y, note in units:
        L.append(f'  {{ {lua_str(o)}, "{ut}", {x}, {y}, {lua_str(note)} }},')
    L.append('}')
    L.append(f'WWII.Techs{mode} = {{')
    for c in MAJOR_ORDER:
        L.append(f'  {c} = {{' + ', '.join(f'"{t}"' for t in TECHS[mode][c]) + '},')
    for k, v in MINOR_TECHS[mode].items():
        L.append(f'  MINOR_{k} = {{' + ', '.join(f'"{t}"' for t in v) + '},')
    L.append('}')
    print(mode, 'cities', len(cities), 'units', len(units), 'owned plots', sum(1 for r in own for v in r if v),
          'route plots', sum(1 for r in rt for v in r if v))
    from collections import Counter
    print('  per major:', dict(Counter(c['owner'] for c in cities if c['owner'] in MAJOR_ORDER)))
    print('  thinned (%d):' % len(thin_cities.removed), ', '.join(thin_cities.removed))
open(os.path.join(OUT, 'WWII_Data.lua'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('dropped cities:', ', '.join(dropped))
