import json
import pathlib
import re

aa = pathlib.Path("work/original")
c = json.loads((aa / "catalog.json").read_bytes().decode("utf-8-sig"))
ids = c["m_InternalIds"]
import base64
import struct

en = base64.b64decode(c["m_EntryDataString"])
bu = base64.b64decode(c["m_BucketDataString"])


def row(i):
    return struct.unpack_from("<7i", en, 4 + i * 28)


def deps(j):
    p = 4
    for i in range(j + 1):
        _, n = struct.unpack_from("<2i", bu, p)
        p += 8
        if i == j:
            return struct.unpack_from("<%di" % n, bu, p)
        p += 4 * n


for i in range(struct.unpack_from("<i", en)[0]):
    r = row(i)
    if ids[r[0]].endswith("Xlsx_Language.txt"):
        bid = ids[row(deps(r[2])[0])[0]]
        break
bundle = next(aa.rglob(pathlib.Path(bid).name))
b = bundle.read_bytes()
from prepare_block import unpack

info = unpack(b[64 : 64 + 263])
j = 336
raw = bytearray()
for i in range(int.from_bytes(info[16:20], "big")):
    size, cl, mode = struct.unpack_from(">IIH", info, 20 + i * 10)
    z = unpack(b[j : j + cl]) if mode else b[j : j + cl]
    assert size == len(z)
    raw += z
    j += cl
s = raw[36864 : 36864 + 0x50F817].decode()

import zlib

P = pathlib.Path
out = P("work/v3")
out.mkdir(exist_ok=True)
original = P("work/original")
assert (original / bundle.name).read_bytes() == b
cat = (original / "catalog.json").read_bytes()
assert (aa / "catalog.json").read_bytes() == cat
fix = json.loads(P("vi.json").read_text(encoding="utf8"))


def lines_of(s):
    return re.split(r"\n(?=A\d+\|)", s.removesuffix("\n"))


head, *lines = lines_of(s)
edited = [head]
miss = 0
total = 0
for line in lines:
    v = line.split("|")
    assert len(v) == 17
    if not v[13].strip() and any(x.strip() for x in v[1:]):
        miss += 1
        assert v[0] in fix
    vi = fix.pop(v[0], v[13]).rstrip("\n")
    if vi:
        total += 1
    assert vi or not any(x.strip() for x in v[1:])
    v[13] = v[2] = vi
    edited.append("|".join(x.rstrip("\n").replace("\n", r"\n") for x in v))
assert not fix and len(lines) == 8534
new = ("\n".join(edited) + "\n").encode()
assert new.count(b"\n") == 8537
print("added", miss, "nonempty", total, len(new))
oldcrc = zlib.crc32(raw)
obj = raw[36840:36860] + struct.pack("<I", len(new)) + new
obj += bytes(-len(obj) % 4)
size0 = struct.unpack_from("<I", raw, 2836)[0]
assert size0 == 0x50F830
objpad = obj + bytes(-len(obj) % 8)
delta = len(objpad) - size0
raw[36840:5343256] = objpad
struct.pack_into("<Q", raw, 0, b"\0"[0])
struct.pack_into(">Q", raw, 24, len(raw))
struct.pack_into("<I", raw, 2836, len(obj))
for p in (2852, 2876, 2900):
    old = struct.unpack_from("<Q", raw, p)[0]
    struct.pack_into("<Q", raw, p, old + delta)
    assert raw[4096 + old + delta + 4 : 4096 + old + delta + 9] == b"Xlsx_"
assert len(raw) == 5363180 + delta
crc = zlib.crc32(raw)
# One uncompressed UnityFS block with the same CAB identity.
directory = info[20 + 41 * 10 :]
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
assert json.loads(old)["m_Crc"] == oldcrc and json.loads(old)["m_BundleSize"] == len(b)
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
    "CRC", crc, "size", len(data), "extra shift", len(rep) - n, "object size", len(obj)
)
