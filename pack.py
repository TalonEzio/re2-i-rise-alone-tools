import hashlib
import json
import struct
import zipfile
from pathlib import Path as P


def sha(b):
    return hashlib.sha256(b).hexdigest()


orig = P("work/original")
with zipfile.ZipFile("work/pack.bin", "w", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
    rows = []
    refs = json.loads(P("versions.json").read_text())
    for name in sorted(refs):
        f = orig / name
        n = f.name
        a = (orig / n).read_bytes()
        keys = refs[n]
        assert keys[0] == sha(a)
        paths = [P("work/v3") / n, P("work/moneyV3") / n]
        for j, p in enumerate(paths):
            b = (p if p.exists() else paths[0]).read_bytes()
            h = sha(b)
            if h not in keys[3:]:
                if n.endswith(".assets"):
                    assert len(a) == len(b)
                    buf = bytearray()
                    for i in range(0, len(a), 4096):
                        t = b[i : i + 4096]
                        if t != a[i : i + 4096]:
                            buf += struct.pack("<ii", i, len(t)) + t
                    z.writestr(h, buf)
                else:
                    z.writestr(h, b)
            keys.append(h)
        rows.append("|".join([n] + keys))
    z.writestr("files", "\n".join(rows))
print(P("work/pack.bin").stat().st_size)
