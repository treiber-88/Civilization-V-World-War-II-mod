"""Builds leader art from the downloaded Wikimedia portraits:
  - <KEY>_Scene.dds   1024x768 diplomacy/fallback screen (blurred backdrop + portrait)
  - <KEY>_DOM.dds     1024x768 Dawn of Man image
  - WWII_LeaderAtlas_<size>.dds  circular icons, 4x4 grid, sizes 256/128/80/64/45/32
Usage: python build_art.py <portrait dir> <mod art dir>"""
import sys, os, struct
from PIL import Image, ImageFilter, ImageDraw, ImageOps, ImageEnhance
from scenario_civs import LEADER_ORDER

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)


def write_dds(img, path):
    """uncompressed 32-bit A8R8G8B8 DDS"""
    img = img.convert('RGBA')
    w, h = img.size
    r, g, b, a = img.split()
    data = Image.merge('RGBA', (b, g, r, a)).tobytes()
    DDSD_CAPS, DDSD_HEIGHT, DDSD_WIDTH, DDSD_PITCH, DDSD_PIXELFORMAT = 0x1, 0x2, 0x4, 0x8, 0x1000
    hdr = struct.pack('<4sIIIIIII44x', b'DDS ', 124, DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PITCH | DDSD_PIXELFORMAT,
                      h, w, w * 4, 0, 1)
    pf = struct.pack('<II4sIIIII', 32, 0x41, b'\0\0\0\0', 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    caps = struct.pack('<IIII4x', 0x1000, 0, 0, 0)
    with open(path, 'wb') as f:
        f.write(hdr + pf + caps + data)


CROPS = {'CHURCHILL': (0.30, 0.04, 0.46)}   # (left, top, size) as fractions of the width, for full-length photos


def face_crop(im, key=None):
    """head-and-shoulders square crop: the photos are already portrait crops; take the top-centre square"""
    w, h = im.size
    if key in CROPS:
        l, t, sz = CROPS[key]
        return im.crop((int(l * w), int(t * h), int(l * w + sz * w), int(t * h + sz * w)))
    s = min(w, int(h * 0.78))
    left = (w - s) // 2
    top = int(min(h - s, h * 0.04))
    return im.crop((left, top, left + s, top + s))


def scene(im):
    W, H = 1024, 768
    bg = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.3))
    bg = bg.filter(ImageFilter.GaussianBlur(24))
    bg = ImageEnhance.Brightness(bg).enhance(0.35)
    ph = int(H * 0.94)
    pw = int(im.width * ph / im.height)
    if pw > int(W * 0.62):
        pw = int(W * 0.62); ph = int(im.height * pw / im.width)
    por = im.resize((pw, ph), Image.LANCZOS)
    # soft edge mask so the photo blends into the backdrop
    mask = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(mask).rectangle([18, 18, pw - 18, ph], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(14))
    x = int(W * 0.60 - pw / 2)
    bg.paste(por, (x, H - ph), mask)
    # vignette
    vig = Image.new('L', (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-W * 0.25, -H * 0.3, W * 1.25, H * 1.3], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(90))
    dark = Image.new('RGB', (W, H), (8, 8, 10))
    return Image.composite(bg, dark, vig)


def icon(im, size, key=None):
    sq = face_crop(im, key).resize((size * 4, size * 4), Image.LANCZOS)
    big = size * 4
    out = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    m = Image.new('L', (big, big), 0)
    ImageDraw.Draw(m).ellipse([big * 0.04, big * 0.04, big * 0.96, big * 0.96], fill=255)
    out.paste(sq, (0, 0), m)
    d = ImageDraw.Draw(out)
    d.ellipse([big * 0.04, big * 0.04, big * 0.96, big * 0.96], outline=(196, 160, 82, 255), width=max(2, big // 40))
    return out.resize((size, size), Image.LANCZOS)


ims = {}
for k in LEADER_ORDER:
    im = Image.open(os.path.join(SRC, k + '.img')).convert('RGB')
    ims[k] = im
    sc = scene(im)
    write_dds(sc, os.path.join(OUT, f'WWII_{k}_Scene.dds'))
    write_dds(sc, os.path.join(OUT, f'WWII_{k}_DOM.dds'))
    sc.save(os.path.join(OUT, '..', 'preview', f'{k}_scene.jpg')) if os.path.isdir(os.path.join(OUT, '..', 'preview')) else None

for size in (256, 128, 80, 64, 45, 32):
    atlas = Image.new('RGBA', (size * 4, size * 4), (0, 0, 0, 0))
    for i, k in enumerate(LEADER_ORDER):
        atlas.paste(icon(ims[k], size, k), ((i % 4) * size, (i // 4) * size))
    write_dds(atlas, os.path.join(OUT, f'WWII_LeaderAtlas_{size}.dds'))
    if size == 256:
        atlas.save(os.path.join(OUT, '..', 'preview', 'leader_atlas_256.png')) if os.path.isdir(os.path.join(OUT, '..', 'preview')) else None
print('art built for', len(ims), 'leaders')
