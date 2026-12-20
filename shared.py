import os
import struct
from pathlib import Path as P

import trees as tr

for i, a, off, x, pid in [
    (0, 68579592, 67149360, "as1wj", 0xF8FFEB3DB65615CB),
    (1, 236256752, 201515552, "jdun0", 0x65804CB2483E5B4C),
]:
    tr.parse(x)
    o = next(o for o in tr.objects if o[-1] == pid)
    file = P("work/v3") / ("sharedassets%d.assets" % i)
    r = bytearray((P("work/original") / file.name).read_bytes())

    shift = a - o[0] - 32
    fields = tr.visit(o)
    for k, (s, e) in fields.items():
        if k not in ["490", "material", "m_SourceFontFile", "m_AtlasTextures"]:
            assert r[s + shift : e + shift] == tr.b[s:e]
    ttf = P("work/RC-" + ("Menu" if i == 0 else "UI") + ".ttf").read_bytes()

    def u(p):
        return struct.unpack_from("<I", r, p)[0]

    def put(p, v):
        struct.pack_into("<I", r, p, v)

    size = u(off)
    assert size > len(ttf) and size < 3000000
    r[off + 4 : off + 4 + size] = ttf.ljust(size, b"\0")
    sg = fields["m_GlyphTable"][0] + shift
    sc = fields["m_CharacterTable"][0] + shift
    spaces = {
        u(p + 8) for p in range(sc + 4, sc + 4 + 16 * u(sc), 16) if u(p + 4) == 32
    }
    for pp in range(sg + 4, sg + 4 + 52 * u(sg), 52):
        if u(pp) in spaces:
            struct.pack_into("<f", r, pp + 20, 17.0)
    g, h = fields["m_GlyphTable"]
    for p in range(g + shift + 4, h + shift, 52):
        put(p, u(p) + 65536)
    g, h = fields["m_CharacterTable"]
    for p in range(g + shift + 4, h + shift, 16):
        cp = u(p + 4)
        if 33 <= cp < 0x250 or 0x1E00 <= cp < 0x1F00:
            put(p + 4, 0xF0000 + cp)
        put(p + 8, u(p + 8) + 65536)
    put(fields["m_IsMultiAtlasTexturesEnabled"][0] + shift, 1)
    t = file.with_suffix(".vi-new")
    assert not t.exists() and len(r) == (P("work/original") / file.name).stat().st_size
    t.write_bytes(r)
    os.replace(t, file)

    print(file.name, len(r))
