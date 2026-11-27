"""Minimal Civ5Map reader (terrain grid) used to calibrate city/unit placement."""
import struct, sys

def read_map(path):
    d = open(path, 'rb').read()
    ver = d[0]
    w, h = struct.unpack_from('<II', d, 1)
    off = 9
    nplayers = d[off]; off += 1
    flags, = struct.unpack_from('<I', d, off); off += 4
    lens = struct.unpack_from('<7I', d, off); off += 28
    def strlist(n):
        nonlocal off
        s = d[off:off+n].split(b'\0'); off += n
        return [x.decode() for x in s if x]
    terrains = strlist(lens[0]); feats = strlist(lens[1]); wonders = strlist(lens[2]); res = strlist(lens[3])
    off += lens[4]
    name = d[off:off+lens[5]].decode(errors='replace'); off += lens[5]
    desc = d[off:off+lens[6]].decode(errors='replace'); off += lens[6]
    if (ver & 0x0F) >= 8:
        n, = struct.unpack_from('<I', d, off); off += 4 + n
    tiles = []
    for y in range(h):
        row = []
        for x in range(w):
            t = d[off:off+8]; off += 8
            row.append(dict(terrain=terrains[t[0]] if t[0] < len(terrains) else None,
                            resource=res[t[1]] if t[1] < len(res) else None,
                            feature=feats[t[2]] if t[2] < len(feats) else None,
                            river=t[3], elev=t[4], cont=t[5],
                            wonder=wonders[t[6]] if t[6] < len(wonders) else None))
        tiles.append(row)
    return dict(w=w, h=h, ver=ver, flags=flags, name=name, desc=desc, tiles=tiles, end=off, size=len(d))

if __name__ == '__main__':
    m = read_map(sys.argv[1])
    print(m['w'], m['h'], hex(m['ver']), m['flags'], m['name'], m['desc'], m['end'], m['size'])
