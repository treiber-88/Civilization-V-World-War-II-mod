"""Builds WWII_Earth.Civ5Map (W x H Mercator, see geo.py) from NASA Blue Marble colour + SRTM elevation ramp.
Usage: python makemap.py <geo image dir> <out.Civ5Map>
Geo images (Wikimedia Commons, NASA public domain):
  Land_ocean_ice_2048.jpg, Srtm_ramp2.world.21600x10800.jpg (downloaded at 3840px width)"""
import sys, struct, random
from PIL import Image
import numpy as np
from geo import W, H, LON0, MT, MB, imerc, tile_center, latlon_to_tile
import resources as RES

GEO, OUT = sys.argv[1], sys.argv[2]
EARTH = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization V/Assets/Maps/Earth_Huge.Civ5Map"
random.seed(1939)
bm = np.asarray(Image.open(GEO + '/Land_ocean_ice_2048.jpg').convert('RGB')).astype(np.float32)
el = np.asarray(Image.open(GEO + '/Srtm_ramp2.world.21600x10800.jpg').convert('L').resize((2048, 1024), Image.BILINEAR)).astype(np.float32)
IH, IW = bm.shape[:2]


def pix(lat, lon):
    return min(IH - 1, max(0, int((90 - lat) / 180 * IH))), int((lon + 180) / 360 * IW) % IW


def samples(x, y, n=6):
    out = []
    for i in range(n):
        for j in range(n):
            fx = x + (i + 0.5) / n + (0.5 if y % 2 else 0.0)
            lon = (LON0 + fx * 360.0 / W + 180) % 360 - 180
            lat = imerc(MB + (y + (j + 0.5) / n) * (MT - MB) / H)
            out.append(pix(lat, lon))
    return out


def is_water(c):
    r, g, b = c
    return b > r + 12 and b > g - 5 and (r + g) < 300


def neighbors(x, y):
    d = [(-1, 0), (1, 0), (0, 1), (1, 1), (0, -1), (1, -1)] if y % 2 else [(-1, 0), (1, 0), (-1, 1), (0, 1), (-1, -1), (0, -1)]
    for dx, dy in d:
        yy = y + dy
        if 0 <= yy < H:
            yield (x + dx) % W, yy


# ---------------------------------------------------------------- sampling
land = np.zeros((H, W), bool)
col = np.zeros((H, W, 3))
emean = np.zeros((H, W)); emax = np.zeros((H, W)); estd = np.zeros((H, W))
for y in range(H):
    for x in range(W):
        ss = samples(x, y)
        cols = np.array([bm[p] for p in ss]); els = np.array([el[p] for p in ss])
        wmask = np.array([is_water(c) for c in cols])
        land[y, x] = wmask.mean() < 0.5
        keep = ~wmask if (~wmask).any() else np.ones(len(cols), bool)
        col[y, x] = cols[keep].mean(axis=0)
        emean[y, x] = els[keep].mean(); emax[y, x] = els[keep].max(); estd[y, x] = els[keep].std()

# land/sea fixes for straits and small but strategically important islands
FIX = [
    (41.0, 29.0, True), (40.2, 26.4, True), (30.0, 32.5, True),
    (1.3, 103.8, True), (9.0, -79.5, True), (35.9, 14.4, True), (21.3, -157.9, True), (13.4, 144.8, True),
    (-9.4, 160.0, True), (28.2, -177.4, True), (19.3, 166.6, True), (7.3, 134.5, True), (15.2, 145.7, True),
    (-22.3, 166.4, True), (24.8, 141.3, True), (26.3, 127.8, True), (51.9, 177.0, True), (-12.5, 130.8, True),
    (14.6, -61.0, True), (32.3, -64.8, True), (64.1, -21.9, True), (-4.3, 152.2, True), (-9.5, 147.2, True),
    (7.1, 171.4, True), (-17.7, 178.0, True), (34.6, 135.0, True), (33.9, 130.9, True), (55.7, 12.6, True),
    (54.5, 9.0, True), (37.6, 15.5, True), (38.2, 15.6, True), (50.9, 1.5, False), (21.6, 39.2, True),
    (12.8, 45.0, True), (26.2, 50.6, True), (22.3, 114.2, True), (25.0, 121.5, True), (18.0, -76.8, True),
    (23.1, -82.4, True), (36.8, 10.2, True), (37.0, 22.1, True), (35.3, 25.1, True), (35.2, 33.4, True),
    (39.2, 9.1, True), (42.0, 9.0, True), (39.6, 2.9, True), (60.4, 5.3, True), (69.6, 18.9, True),
    (-9.5, 158.8, True), (-9.5, 160.0, True), (-9.5, 161.2, True), (-9.5, 157.6, True), (-9.5, 162.6, True),   # Guadalcanal, widened so both armies fit
    (-12.05, -77.04, True), (-12.05, -76.2, True),   # Lima: Peru's coast reads as sea at this resolution
    (-6.2, 106.8, True), (14.6, 121.0, True), (10.3, 123.9, True), (5.4, 100.3, True), (16.8, 96.2, True),
]
for lat, lon, v in FIX:
    x, y = latlon_to_tile(lat, lon)
    land[y, x] = v
import os, json
if os.path.exists('islands.json'):            # tiles claimed by island cities (place_cities.py)
    for x, y in json.load(open('islands.json')):
        land[y, x] = True
        if col[y, x].sum() < 60 or col[y, x][2] > col[y, x][1]:
            col[y, x] = (80, 110, 40)          # treat as green land, not sea colour
import straits                                  # open channels (Channel, Irish Sea, Gibraltar) win over every land fix
for x, y in straits.sea_tiles(latlon_to_tile):
    land[y, x] = False
_bad = straits.check(land, latlon_to_tile, neighbors, tile_center)
if _bad:
    raise SystemExit('channel check failed: ' + '; '.join(_bad))

# ---------------------------------------------------------------- terrain
TER = ['TERRAIN_GRASS', 'TERRAIN_PLAINS', 'TERRAIN_DESERT', 'TERRAIN_TUNDRA', 'TERRAIN_SNOW', 'TERRAIN_COAST', 'TERRAIN_OCEAN']
FEA = ['FEATURE_ICE', 'FEATURE_JUNGLE', 'FEATURE_MARSH', 'FEATURE_OASIS', 'FEATURE_FLOOD_PLAINS', 'FEATURE_FOREST', 'FEATURE_FALLOUT']
WON = ['FEATURE_CRATER', 'FEATURE_FUJI', 'FEATURE_MESA', 'FEATURE_REEF', 'FEATURE_VOLCANO', 'FEATURE_GIBRALTAR', 'FEATURE_GEYSER']
RESN = ['RESOURCE_IRON', 'RESOURCE_HORSE', 'RESOURCE_COAL', 'RESOURCE_OIL', 'RESOURCE_ALUMINUM', 'RESOURCE_URANIUM',
        'RESOURCE_WHEAT', 'RESOURCE_COW', 'RESOURCE_SHEEP', 'RESOURCE_DEER', 'RESOURCE_BANANA', 'RESOURCE_FISH',
        'RESOURCE_STONE', 'RESOURCE_WHALE', 'RESOURCE_PEARLS', 'RESOURCE_GOLD', 'RESOURCE_SILVER', 'RESOURCE_GEMS',
        'RESOURCE_MARBLE', 'RESOURCE_IVORY', 'RESOURCE_FUR', 'RESOURCE_DYE', 'RESOURCE_SPICES', 'RESOURCE_SILK',
        'RESOURCE_SUGAR', 'RESOURCE_COTTON', 'RESOURCE_WINE', 'RESOURCE_INCENSE', 'RESOURCE_COPPER', 'RESOURCE_SALT',
        'RESOURCE_CITRUS', 'RESOURCE_TRUFFLES', 'RESOURCE_CRAB', 'RESOURCE_COCOA']

terrain = np.full((H, W), 6); feature = np.full((H, W), 255); elev = np.zeros((H, W), int); cont = np.zeros((H, W), int)
for y in range(H):
    for x in range(W):
        lat, lon = tile_center(x, y)
        if not land[y, x]:
            terrain[y, x] = 5 if any(land[yy, xx] for xx, yy in neighbors(x, y)) else 6
            if abs(lat) > 68:
                feature[y, x] = 0
            continue
        r, g, b = col[y, x]
        br = (r + g + b) / 3
        if br > 175 and abs(r - b) < 35: t = 4
        elif r > 140 and r > g + 5 and g > b + 15: t = 2
        elif r > g + 4 and br > 85: t = 1
        elif g > r - 4: t = 0
        else: t = 1
        if abs(lat) > 63 and t != 4: t = 3
        elif abs(lat) > 57 and t in (1, 2): t = 3
        terrain[y, x] = t
        if t in (0, 1, 3) and g >= r - 2 and br < 80:
            feature[y, x] = 1 if (abs(lat) < 18 and t != 3) else 5
        if (emax[y, x] > 95 and estd[y, x] > 14) or emean[y, x] > 175: elev[y, x] = 2
        elif emean[y, x] > 42 or (emax[y, x] - emean[y, x]) > 12: elev[y, x] = 1
        if elev[y, x] == 2: feature[y, x] = 255
        if t == 2 and elev[y, x] == 0 and feature[y, x] == 255 and random.random() < 0.02: feature[y, x] = 3
        if lon < -25: cont[y, x] = 1
        elif lat > 36 and lon < 45: cont[y, x] = 4
        elif lat < 36 and lon < 52 and not (lat > 12 and lon > 34): cont[y, x] = 3
        else: cont[y, x] = 2
for x in range(W):
    for y in (0, 1, H - 2, H - 1):
        if not land[y, x]:
            feature[y, x] = 0

# ---------------------------------------------------------------- resources
resource = np.full((H, W), 255); ramount = np.zeros((H, W), int)


def tset(x, y, rname, amt=0):
    resource[y, x] = RESN.index(rname); ramount[y, x] = amt


placed = RES.place(land, terrain, feature, elev, tile_center, latlon_to_tile, neighbors, tset, RESN, random)

# ---------------------------------------------------------------- write
def zlist(names):
    return b''.join(n.encode() + b'\0' for n in names)


ed = open(EARTH, 'rb').read()
elens = struct.unpack_from('<7I', ed, 14)
gstart = 42 + sum(elens) + 128 * 80 * 8
game_header = ed[gstart:len(ed) - 128 * 80 * 8]     # 120-byte description + improvement/unit/tech/... name lists
lt, lf, lw, lr = zlist(TER), zlist(FEA), zlist(WON), zlist(RESN)
name = b'TXT_KEY_MAP_WWII_EARTH\0'; desc = b'TXT_KEY_MAP_WWII_EARTH_HELP\0'
out = bytearray()
out += bytes([0x87]) + struct.pack('<II', W, H) + bytes([0]) + struct.pack('<I', 1)
out += struct.pack('<7I', len(lt), len(lf), len(lw), len(lr), 0, len(name), len(desc))
out += lt + lf + lw + lr + name + desc
for y in range(H):
    for x in range(W):
        f = 255 if feature[y, x] == 255 else int(feature[y, x])
        out += bytes([int(terrain[y, x]), int(resource[y, x]), f, 0, int(elev[y, x]) if land[y, x] else 0,
                      int(cont[y, x]), 255, int(ramount[y, x])])
out += game_header + b'\xff' * (W * H * 8)
open(OUT, 'wb').write(out)
np.savez(OUT + '.npz', land=land, terrain=terrain, feature=feature, elev=elev, resource=resource)
print('wrote', OUT, len(out), 'land tiles', int(land.sum()), 'resources', placed)
