import base64
import json
import struct
import zlib
from pathlib import Path as P


def build(src, out):
    bundle = next(src.glob("qnc*.bundle"))
    b = bundle.read_bytes()
    cat = (src / "catalog.json").read_bytes()
    c = json.loads(cat)
    en = base64.b64decode(c["m_EntryDataString"])

    def row(i):
        return struct.unpack_from("<7i", en, 4 + i * 28)

    info = b[64 : 64 + int.from_bytes(b[40:44], "big")]
    raw = bytearray(b[(64 + len(info) + 15) & ~15 :])
    oldcrc = zlib.crc32(raw)

    def read(r, p):
        start = 4096 + struct.unpack_from("<Q", r, p)[0]
        pos = start + 4 + ((struct.unpack_from("<I", r, start)[0] + 3) & ~3)
        return (
            start,
            pos,
            r[pos + 4 : pos + 4 + struct.unpack_from("<I", r, pos)[0]].decode(),
        )

    prev = bytes(raw)
    for p in [2828, 2708]:
        a, k, s = read(raw, p)
        size = struct.unpack_from("<I", raw, p + 8)[0]
        lines = s.splitlines(keepends=True)
        prefix = "LaTiao|" if p == 2708 else "A1414|"
        (j,) = [j for j, l in enumerate(lines) if l.startswith(prefix)]
        v = lines[j].split("|")
        if p == 2708:
            assert v[16:18] == ["Pressure", "-2"] and v[7] == "2"
            v[16:18] = ["Pressure,Money", "-2,5000000"]
        else:
            assert v[2] == v[13]
            v[2] = v[13] = r"Khi dùng:\nÁp lực -2, tiền +5.000.000"
        lines[j] = "|".join(v)
        new = "".join(lines).encode()
        obj = raw[a:k] + struct.pack("<I", len(new)) + new
        obj += bytes(-len(obj) % 4)
        padded = obj + bytes(-len(obj) % 8)
        step = (size + 7) & ~7
        raw[a : a + step] = padded
        struct.pack_into("<I", raw, p + 8, len(obj))
        for q in range(p + 24, 2901, 24):
            struct.pack_into(
                "<Q", raw, q, struct.unpack_from("<Q", raw, q)[0] + len(padded) - step
            )
    struct.pack_into(">Q", raw, 24, len(raw))
    for p in range(2708, 2901, 24):
        x = read(prev, p)[2].splitlines()
        y = read(raw, p)[2].splitlines()
        assert len(x) == len(y) and sum(i != j for i, j in zip(x, y)) == int(
            p in [2708, 2828]
        )
    crc = zlib.crc32(raw)
    directory = bytearray(info[30:])

    struct.pack_into(">Q", directory, 12, len(raw))
    bi = bytes(16) + struct.pack(">IIIH", 1, len(raw), len(raw), 0) + directory
    header = b[:32] + struct.pack(">QIII", 0, len(bi), len(bi), 0x240)
    data = bytearray(header + bytes(12) + bi)
    data += bytes(-len(data) % 16) + raw
    struct.pack_into(">Q", data, 32, len(data))
    (out / bundle.name).write_bytes(data)
    # Update the two numeric fields for this bundle only.
    extra = bytearray(base64.b64decode(c["m_ExtraDataString"]))
    entries = bytearray(en)
    pos = row(448)[4] + 157
    n = struct.unpack_from("<I", extra, pos - 4)[0]
    old = extra[pos : pos + n].decode("utf-16le")
    assert json.loads(old)["m_Crc"] == oldcrc and json.loads(old)[
        "m_BundleSize"
    ] == len(b)
    rep = (
        old.replace(str(oldcrc), str(crc))
        .replace(str(len(b)), str(len(data)))
        .encode("utf-16le")
    )
    extra[pos - 4 : pos + n] = struct.pack("<I", len(rep)) + rep
    for i in range(struct.unpack_from("<I", en)[0]):
        off = row(i)[4]
        if off >= pos + n:
            struct.pack_into("<i", entries, 4 + 28 * i + 16, off + len(rep) - n)
    for name, z in [("m_ExtraDataString", extra), ("m_EntryDataString", entries)]:
        cat = cat.replace(c[name].encode(), base64.b64encode(z))
        assert base64.b64decode(json.loads(cat)[name]) == z
    (out / "catalog.json").write_bytes(cat)
    print(
        "CRC",
        crc,
        "size",
        len(data),
        "extra shift",
        len(rep) - n,
        "object size",
        len(obj),
    )
    f = (out / bundle.name).read_bytes()
    assert f[(64 + len(info) + 15) & ~15 :] == raw
    cc = json.loads((out / "catalog.json").read_bytes())
    extra = base64.b64decode(cc["m_ExtraDataString"])
    ee = base64.b64decode(cc["m_EntryDataString"])

    def config(x, t):
        pos = struct.unpack_from("<7i", t, 4 + 448 * 28)[4] + 157
        return json.loads(
            x[pos : pos + struct.unpack_from("<I", x, pos - 4)[0]].decode("utf-16le")
        )

    assert config(extra, ee) == config(base64.b64decode(c["m_ExtraDataString"]), en) | {
        "m_Crc": crc,
        "m_BundleSize": len(f),
    }


build(P("work/v3"), P("work/moneyV3"))
