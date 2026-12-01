"""A minimal reader for Mapbox vector tiles (protobuf), written for GBIF's density tiles: layers, features with their tags, polygon geometry in tile units. No libraries."""
def varint(b, i):
    v = 0; s = 0
    while True:
        c = b[i]; i += 1; v |= (c & 0x7F) << s; s += 7
        if c < 0x80: return v, i
def fields(b):
    i = 0
    while i < len(b):
        k, i = varint(b, i); f, t = k >> 3, k & 7
        if t == 0: v, i = varint(b, i)
        elif t == 2: n, i = varint(b, i); v = b[i:i + n]; i += n
        elif t == 1: v = b[i:i + 8]; i += 8
        elif t == 5: v = b[i:i + 4]; i += 4
        else: raise ValueError(t)
        yield f, t, v
def packed(b):
    out = []; i = 0
    while i < len(b): v, i = varint(b, i); out.append(v)
    return out
zz = lambda n: (n >> 1) ^ -(n & 1)
def value(b):
    """A vector tile Value: string (1), float (2), double (3), int64 (4), uint64 (5), sint64 (6, zigzag: this is what GBIF uses for its counts), bool (7)."""
    import struct
    for f, t, v in fields(b):
        if f == 1: return v.decode()
        if f == 2: return struct.unpack('<f', v)[0]
        if f == 3: return struct.unpack('<d', v)[0]
        if f == 4: return v - (1 << 64) if v >= (1 << 63) else v
        if f == 5: return v
        if f == 6: return zz(v)
        if f == 7: return bool(v)
    return None
def decode(tile):
    layers = {}
    for f, t, v in fields(tile):
        if f != 3: continue
        name = None; keys = []; vals = []; feats = []; extent = 4096
        for f2, t2, v2 in fields(v):
            if f2 == 1: name = v2.decode()
            elif f2 == 2: feats.append(v2)
            elif f2 == 3: keys.append(v2.decode())
            elif f2 == 4: vals.append(value(v2))
            elif f2 == 5: extent = v2
        out = []
        for fb in feats:
            tags = []; typ = None; geom = []
            for f2, t2, v2 in fields(fb):
                if f2 == 2: tags = packed(v2)
                elif f2 == 3: typ = v2
                elif f2 == 4: geom = packed(v2)
            props = {keys[tags[j]]: vals[tags[j + 1]] for j in range(0, len(tags), 2)}
            rings = []; cur = []; x = y = 0; i = 0
            while i < len(geom):
                cmd = geom[i] & 7; cnt = geom[i] >> 3; i += 1
                for _ in range(cnt):
                    if cmd in (1, 2): x += zz(geom[i]); y += zz(geom[i + 1]); i += 2; cur.append((x, y))
                    if cmd == 1 and len(cur) > 1: pass
                if cmd == 7: rings.append(cur); cur = []
                if cmd == 1 and False: pass
            out.append((typ, props, rings))
        layers[name] = (extent, out)
    return layers
