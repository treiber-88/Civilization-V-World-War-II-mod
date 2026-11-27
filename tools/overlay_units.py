import sys, re
from PIL import Image, ImageDraw, ImageFont
mode, out, x0, x1, y0, y1, S, base = sys.argv[1], sys.argv[2], *[int(v) for v in sys.argv[3:8]], sys.argv[8]
lua = open('../WWII Scenario/WWII_Data.lua', encoding='utf-8').read()
blk = lua.split(f'WWII.Cities{mode} = {{')[1].split('\n}')[0]
cities = re.findall(r'\{ "([^"]+)", (\d+), (\d+), "([A-Z]+)", (\d+), (true|false) \}', blk)
ublk = lua.split(f'WWII.Units{mode} = {{')[1].split('\n}')[0]
units = re.findall(r'\{ "([A-Z]+)", "UNIT_([A-Z0-9_]+)", (\d+), (\d+),', ublk)
COL = {'GER': (40,40,40), 'SOV': (220,0,0), 'USA': (0,90,255), 'GBR': (255,140,140), 'ITA': (0,200,0), 'CHN': (100,200,255),
       'JPN': (255,255,255), 'FRA': (60,60,230)}
im = Image.open(base).convert('RGB'); dr = ImageDraw.Draw(im); f = ImageFont.load_default()
def px(x, y): return 30 + (x - x0) * S + (S // 2 if y % 2 else 0), 30 + (y1 - 1 - y) * S
for n, x, y, o, s, cap in cities:
    x, y = int(x), int(y)
    if x0 <= x < x1 and y0 <= y < y1:
        X, Y = px(x, y); dr.ellipse([X+3, Y+3, X+S-4, Y+S-4], fill=COL.get(o, (255,200,0)), outline=(0,0,0))
        dr.text((X+S-2, Y-2), n[:9], fill=(255,255,255), font=f)
for o, u, x, y in units:
    x, y = int(x), int(y)
    if x0 <= x < x1 and y0 <= y < y1:
        X, Y = px(x, y); c = COL.get(o, (255,200,0))
        dr.rectangle([X+1, Y+S-9, X+12, Y+S-1], fill=c, outline=(255,255,0))
        dr.text((X+1, Y+S-10), u[:2], fill=(0,0,0) if sum(c) > 300 else (255,255,255), font=f)
im.save(out)
