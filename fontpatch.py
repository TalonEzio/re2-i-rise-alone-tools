import base64
import io
import json
import struct
import zlib
from pathlib import Path as P

import trees as tr
from fontTools.ttLib import TTFont

build = P("work/v3")
backup = P("work/original")
cat = P("work/v3/catalog.json").read_bytes()
c = json.loads(cat)
en = bytearray(base64.b64decode(c["m_EntryDataString"]))
ex = bytearray(base64.b64decode(c["m_ExtraDataString"]))
for x, pid, style in [
    ("as1wj", 0xF8FFEB3DB65615CB, "Tab"),
    ("jdun0", 0x65804CB2483E5B4C, "UI"),
    ("7kghw", 0x8A7F02225716BCC2, "UI"),
]:
    tr.parse(x)
    r = tr.b
    oldcrc = zlib.crc32(r)
    o = next(o for o in tr.objects if o[-1] == pid)
    f = tr.visit(o)

    def u(p):
        return struct.unpack_from("<I", r, p)[0]

    def put(p, val):
        struct.pack_into("<I", r, p, val)

    source = struct.unpack_from("<Q", r, f["m_SourceFontFile"][0] + 4)[0]
    font = next(o for o in tr.objects if o[-1] == source)
    a, e = tr.visit(font)["m_FontData"]
    ttf = P("work/RC-" + style + ".ttf").read_bytes()
    cmap = TTFont(io.BytesIO(ttf)).getBestCmap()
    assert all(ord(ch) in cmap for ch in "Đđăâêôơưàáảãạắặừềấởứễỵ")
    # Keep the layout and the original CJK atlas. Move cached glyph IDs outside the new TTF range.
    assert len(ttf) < u(a)
    r[a + 4 : a + 4 + u(a)] = ttf.ljust(u(a), b"\0")
    sg = f["m_GlyphTable"][0]
    sc = f["m_CharacterTable"][0]
    spaces = {
        u(p + 8) for p in range(sc + 4, sc + 4 + 16 * u(sc), 16) if u(p + 4) == 32
    }
    for pp in range(sg + 4, sg + 4 + 52 * u(sg), 52):
        if u(pp) in spaces:
            struct.pack_into("<f", r, pp + 20, 17.0)
    g, h = f["m_GlyphTable"]
    assert h - g == 4 + 52 * u(g)
    for p in range(g + 4, h, 52):
        put(p, u(p) + 65536)
    g, h = f["m_CharacterTable"]
    assert h - g == 4 + 16 * u(g)
    for p in range(g + 4, h, 16):
        cp = u(p + 4)
        if cp in cmap and 33 <= cp < 0x2000:
            put(p + 4, 0xF0000 + cp)
        put(p + 8, u(p + 8) + 65536)
    put(f["m_IsMultiAtlasTexturesEnabled"][0], 1)
    tr.visit(o)
    file = next(backup.glob(x + "*.bundle"))
    b = file.read_bytes()
    _, cl, sz, flags = struct.unpack_from(">QIII", b, 32)
    assert flags == 579
    info = bytearray(P("work/" + x + ".inf").read_bytes())
    j = (64 + cl + 15) & ~15
    raw = P("work/" + x + ".raw").read_bytes()
    assert len(raw) == len(r)
    out = bytearray()
    cur = 0
    for i in range(int.from_bytes(info[16:20], "big")):
        off = 20 + i * 10
        n, l, mode = struct.unpack_from(">IIH", info, off)
        if raw[cur : cur + n] == r[cur : cur + n]:
            out += b[j : j + l]
        else:
            out += r[cur : cur + n]
            struct.pack_into(">IIH", info, off, n, n, 0)
        j += l
        cur += n
    assert cur == len(r) and j == len(b)
    data = bytearray(
        b[:32] + struct.pack(">QIII", 0, len(info), len(info), 0x240) + bytes(12) + info
    )
    data += bytes(-len(data) % 16) + out
    struct.pack_into(">Q", data, 32, len(data))
    (build / file.name).write_bytes(data)
    key = next(i for i, k in enumerate(c["m_InternalIds"]) if k.endswith(file.name))
    idx = next(
        i
        for i in range(int.from_bytes(en[:4], "little"))
        if struct.unpack_from("<I", en, 4 + i * 28)[0] == key
    )
    pos = struct.unpack_from("<I", en, 20 + 28 * idx)[0] + 157
    n = struct.unpack_from("<I", ex, pos - 4)[0]
    old = ex[pos : pos + n].decode("utf-16le")
    assert json.loads(old)["m_Crc"] == oldcrc and json.loads(old)[
        "m_BundleSize"
    ] == len(b)
    rep = (
        old.replace(str(oldcrc), str(zlib.crc32(r)))
        .replace(str(len(b)), str(len(data)))
        .encode("utf-16le")
    )
    ex[pos - 4 : pos + n] = struct.pack("<I", len(rep)) + rep
    for i in range(int.from_bytes(en[:4], "little")):
        p = 20 + i * 28
        off = struct.unpack_from("<i", en, p)[0]
        if off >= pos + n:
            struct.pack_into("<i", en, p, off + len(rep) - n)
    print(x, len(data), zlib.crc32(r), len(rep) - n)
for name, z in [("m_ExtraDataString", ex), ("m_EntryDataString", en)]:
    cat = cat.replace(c[name].encode(), base64.b64encode(z))
    assert base64.b64decode(json.loads(cat)[name]) == z
(build / "catalog.json").write_bytes(cat)
