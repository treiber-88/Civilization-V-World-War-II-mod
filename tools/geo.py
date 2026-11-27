"""Projection shared by the map generator and the placement tables.
Mercator, 180 x 100 hex tiles, x wraps. Civ5 rows: y=0 is south; odd rows shifted half a tile east."""
import math
W, H = 180, 100
SCALE = W / 180.0          # tile-distance constants were tuned for 180 x 100; multiply them by this
# HARD ENGINE LIMIT: CivilizationV.exe allocates width*(height+4)*48 bytes on its 1 MB main stack when a game
# starts (_alloca at exe+0x157907). 234x130 overflowed it (crash 0xC00000FD). Keep this product well under 1 MB.
STACK_BYTES = W * (H + 4) * 48
assert STACK_BYTES <= 900_000, f'map {W}x{H} needs {STACK_BYTES} bytes of game stack; Civ V crashes above ~1 MB'
LON0 = -169.0               # western map edge (Bering Strait)
LAT_TOP, LAT_BOT = 72.3, -55.0
def merc(lat): return math.log(math.tan(math.pi/4 + math.radians(lat)/2))
def imerc(m): return math.degrees(2*math.atan(math.exp(m)) - math.pi/2)
MT, MB = merc(LAT_TOP), merc(LAT_BOT)
def tile_center(x, y):
    """(lat, lon) of tile centre"""
    fx = x + 0.5 + (0.5 if y % 2 else 0.0)
    lon = LON0 + fx * 360.0 / W
    if lon >= 180: lon -= 360
    lat = imerc(MB + (y + 0.5) * (MT - MB) / H)
    return lat, lon
def latlon_to_tile(lat, lon):
    y = int(round((merc(lat) - MB) / (MT - MB) * H - 0.5))
    y = max(0, min(H-1, y))
    l = (lon - LON0) % 360.0
    fx = l * W / 360.0 - 0.5 - (0.5 if y % 2 else 0.0)
    return int(round(fx)) % W, y
