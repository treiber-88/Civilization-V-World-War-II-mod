import sys
from PIL import Image, ImageDraw, ImageFont
from civ5map import read_map
m = read_map(sys.argv[1]); out = sys.argv[2]
x0,x1,y0,y1 = [int(v) for v in sys.argv[3:7]] if len(sys.argv) > 6 else (0, m['w'], 0, m['h'])
S = int(sys.argv[7]) if len(sys.argv) > 7 else 14
col = {'TERRAIN_GRASS':(70,140,60),'TERRAIN_PLAINS':(160,150,70),'TERRAIN_DESERT':(220,200,130),'TERRAIN_TUNDRA':(140,140,120),
       'TERRAIN_SNOW':(240,240,240),'TERRAIN_COAST':(90,150,210),'TERRAIN_OCEAN':(30,60,140)}
W=(x1-x0)*S+S//2+30; H=(y1-y0)*S+30
im = Image.new('RGB',(W,H),(0,0,0)); dr = ImageDraw.Draw(im)
f = ImageFont.load_default()
for y in range(y0,y1):
    for x in range(x0,x1):
        t = m['tiles'][y][x]
        c = col.get(t['terrain'],(255,0,255))
        if t['elev']==1: c = tuple(max(0,v-40) for v in c)
        if t['elev']==2: c = (90,70,50)
        px = 30+(x-x0)*S+(S//2 if y%2 else 0); py = 30+(y1-1-y)*S
        dr.rectangle([px,py,px+S-1,py+S-1], fill=c)
        if t['feature'] in ('FEATURE_FOREST','FEATURE_JUNGLE'): dr.point([(px+S//2,py+S//2)], fill=(0,60,0))
for x in range(x0,x1):
    if x%5==0: dr.text((30+(x-x0)*S, 2), str(x), fill=(255,255,0), font=f); dr.line([30+(x-x0)*S,15,30+(x-x0)*S,H],fill=(255,255,0))
for y in range(y0,y1):
    if y%5==0:
        py=30+(y1-1-y)*S; dr.text((2,py), str(y), fill=(255,255,0), font=f); dr.line([25,py+S,W,py+S],fill=(255,255,0))
im.save(out)
