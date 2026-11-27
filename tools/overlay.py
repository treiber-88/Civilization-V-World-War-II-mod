import sys, json
from PIL import Image, ImageDraw, ImageFont
from scenario_cities import C
from place_cities import place_all
mode = sys.argv[1]; out = sys.argv[2]
x0, x1, y0, y1, S = [int(v) for v in sys.argv[3:8]]
idx = 3 if mode == '1933' else 4
base = Image.open(sys.argv[8]).convert('RGB')   # rendered with render.py at same window/scale
dr = ImageDraw.Draw(base); f = ImageFont.load_default()
COL = {'GER': (60,60,60), 'SOV': (220,0,0), 'USA': (0,90,255), 'GBR': (255,120,120), 'ITA': (0,200,0), 'CHN': (100,200,255),
       'JPN': (255,255,255), 'FRA': (40,40,200)}
placed, dropped, _ = place_all()
for c in C:
    o = c[idx]
    if o == '-' or c[0] not in placed: continue
    x, y = placed[c[0]]
    if not (x0 <= x < x1 and y0 <= y < y1): continue
    px = 30 + (x - x0) * S + (S // 2 if y % 2 else 0); py = 30 + (y1 - 1 - y) * S
    col = COL.get(o, (255, 200, 0))
    dr.ellipse([px+2, py+2, px+S-3, py+S-3], fill=col, outline=(0,0,0))
    dr.text((px + S, py), c[0][:10], fill=(255,255,255), font=f)
base.save(out)
