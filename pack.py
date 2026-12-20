import ctypes as c
from pathlib import Path as P


class Options(c.Structure):
    _fields_ = [("data", c.c_void_p), ("size", c.c_size_t), ("editable", c.c_int)]


dll = c.WinDLL("msdelta", use_last_error=True)


def delta(src, dst, tmp):
    if tmp.exists():
        tmp.unlink()
    if not dll.CreateDeltaW(
        c.c_longlong(1),
        c.c_longlong(0),
        c.c_longlong(0),
        str(src),
        str(dst),
        None,
        None,
        Options(),
        None,
        0,
        str(tmp),
    ):
        raise c.WinError(c.get_last_error())
    return tmp.read_bytes()


import json, hashlib, zipfile, struct, tempfile
from prepare_block import unpack


def sha(b):
    return hashlib.sha256(b).hexdigest()


def basis(src, dst):
    # Expand only the compressed UnityFS blocks which the new bundle stores raw.
    if src.suffix != ".bundle":
        return b"", None
    b = src.read_bytes()
    l = int.from_bytes(b[40:44], "big")
    info = unpack(b[64 : 64 + l])
    pos = (64 + l + 15) & ~15
    raw = bytearray()
    offset = 0
    plan = bytearray(struct.pack("<I", pos))
    x = src.name[:5]
    orig = P("work") / (x + ".raw")
    reference = orig.read_bytes() if orig.exists() else None
    for i in range(int.from_bytes(info[16:20], "big")):
        n, size, mode = struct.unpack_from(">IIH", info, 20 + i * 10)
        expand = mode and (
            x == "qncdf" or struct.unpack_from(">H", dst, 64 + 20 + i * 10 + 8)[0] == 0
        )
        plan += struct.pack("<ii", size, n if expand else 0)
        if expand and reference is not None:
            raw += reference[offset : offset + n]
        else:
            part = b[pos : pos + size]
            raw += unpack(part) if expand else part
        pos += size
        offset += n
    assert pos == len(b)
    return plan, raw


from money import BASES, FILES, LEGACY, build, hashes

# Optional previous V3 files enable in-place upgrades.
prev, old_money, new_money = map(P, ("work/prev3", "work/moneyV3", "work/updated5"))
if prev.is_dir():
    assert hashes([prev / n for n in FILES]) == BASES[2]
    for source, dest in [(prev, old_money), (P("work/v3"), new_money)]:
        dest.mkdir(exist_ok=True)
        build(source, dest)
        assert LEGACY[hashes([dest / n for n in FILES])] == 3

orig = P("work/original")
refs = json.loads(P("versions.json").read_text())
with (
    tempfile.TemporaryDirectory(dir="work") as tmp,
    zipfile.ZipFile("work/pack.bin", "w", zipfile.ZIP_DEFLATED) as z,
):
    rows = []
    for name in sorted(refs):
        keys = refs[name][:]
        f = orig / name
        assert keys[0] == sha(f.read_bytes())
        base = P("work/v3") / name

        keys.append(sha(base.read_bytes()))
        upgrade = name in FILES and prev.is_dir()
        keys.extend([sha((d / name).read_bytes()) for d in (prev, old_money, new_money)]
                    if upgrade else [keys[3]] * 3)
        rows.append("|".join([name] + keys))
        if name.endswith(".assets") or name[:5] in ("7kghw", "jdun0", "as1wj"):
            b = base.read_bytes()
            plan, raw = basis(f, b)
            if raw is None:
                a = f.read_bytes()
            else:
                a = bytes(len(b) - len(raw)) + raw
            assert len(a) == len(b)
            buf = bytearray(struct.pack("<II", len(plan), len(b)) + plan)
            for i in range(0, len(a), 4096):
                if b[i : i + 4096] == a[i : i + 4096]:
                    continue
                j = i
                while j < min(i + 4096, len(a)):
                    if b[j] == a[j]:
                        j += 1
                        continue
                    start = j
                    while j < min(i + 4096, len(a)) and b[j] != a[j]:
                        j += 1
                    buf += struct.pack("<ii", start, j - start) + b[start:j]
            z.writestr(keys[0] + keys[3], buf)
            continue
        sources = [f]
        if upgrade:
            sources.append(prev / name)
            patch = delta(old_money / name, new_money / name, P(tmp) / "legacy.delta")
            z.writestr(keys[5] + keys[6], struct.pack("<II", 0, 0) + patch)
        if (P("work/v2") / name).exists():
            sources.append(P("work/v2") / name)
        for src in sources:
            old = sha(src.read_bytes())
            assert old in keys
            plan, expanded = basis(f, base.read_bytes()) if src == f else (b"", None)
            source = src
            if expanded is not None:
                source = P(tmp) / "expanded"
                source.write_bytes(expanded)
            patch = delta(source, base, P(tmp) / "edit.delta")
            z.writestr(old + keys[3], struct.pack("<II", len(plan), 0) + plan + patch)
            print(name[:6], len(patch), flush=True)
    z.writestr("files", "\n".join(rows))
