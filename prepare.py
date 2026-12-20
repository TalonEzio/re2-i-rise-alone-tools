"""Stage the seven original inputs and extract the three font bundles."""

import hashlib
import json
import shutil
import struct
import sys
from pathlib import Path as P

if not __debug__:
    raise SystemExit("Run without -O")
from prepare_block import unpack

game = P(sys.argv[1]).resolve()
original = P("work/original")
for d in [original, P("work/v3"), P("work/moneyV3"), P("dist")]:
    d.mkdir(exist_ok=True, parents=True)
data = game / "重生2我独自逆袭_Data"
aa = data / "StreamingAssets" / "aa"
for n, ref in json.loads(P("versions.json").read_text()).items():
    folder = (
        data
        if n.endswith(".assets")
        else aa
        if n == "catalog.json"
        else aa / "StandaloneWindows64"
    )
    src = folder / n if data.is_dir() else game / n
    if not src.is_file() or hashlib.sha256(src.read_bytes()).hexdigest() != ref[0]:
        raise SystemExit("Missing or unsupported original: " + str(src))
    shutil.copyfile(src, original / n)
    if n[:5] not in ("as1wj", "jdun0", "7kghw"):
        continue
    b = src.read_bytes()
    _, cl, sz, flags = struct.unpack_from(">QIII", b, 32)
    assert flags == 579
    info = unpack(b[64 : 64 + cl])
    j = (64 + cl + 15) & ~15
    raw = bytearray()
    for i in range(int.from_bytes(info[16:20], "big")):
        size, cl, mode = struct.unpack_from(">IIH", info, 20 + i * 10)
        z = unpack(b[j : j + cl]) if mode else b[j : j + cl]
        assert size == len(z)
        raw += z
        j += cl
    P("work/" + n[:5] + ".raw").write_bytes(raw)
    P("work/" + n[:5] + ".inf").write_bytes(info)
import hashlib
import shutil
import struct
import sys
from pathlib import Path as P

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


def read(name):
    return P("work/" + name).read_text(encoding="utf-8-sig")


for style, wt, scale in [("Menu", 600, 0.85), ("Tab", 500, 0.74), ("UI", 430, 0.90)]:
    f = instantiateVariableFont(
        TTFont("RobotoCondensed.ttf"), dict(wght=wt), inplace=True
    )
    f["head"].unitsPerEm = round(f["head"].unitsPerEm / scale)
    # Match V2 font timestamps so existing V3 installs are recognized.
    f["head"].modified = 3880542988 if style == "UI" else 3880542987
    f.recalcTimestamp = False
    f.save("work/RC-" + style + ".ttf")
    assert set(map(ord, "đĐƠơƯưĂăÊêÔôÂâ")) | set(range(0x1EA0, 0x1EFA)) <= set(
        f.getBestCmap()
    )
