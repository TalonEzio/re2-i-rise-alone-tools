import base64
import json
import struct
import zlib
from pathlib import Path as P


def build(src, out, amount=5000000, vanilla=False):
    if not 1 <= amount <= 50000000:
        raise ValueError(amount)
    bundle = next(src.glob("qnc*.bundle"))
    b = bundle.read_bytes()
    cat = (src / "catalog.json").read_bytes()
    c = json.loads(cat)
    en = base64.b64decode(c["m_EntryDataString"])

    def row(i):
        return struct.unpack_from("<7i", en, 4 + i * 28)

    info = b[64 : 64 + int.from_bytes(b[40:44], "big")]
    raw = bytearray(b[(64 + len(info) + 15) & ~15 :])
    if vanilla:
        from prepare_block import unpack

        info = unpack(info)
        raw = bytearray()
        j = 336
        for i in range(41):
            size, cl, mode = struct.unpack_from(">IIH", info, 20 + i * 10)
            z = unpack(b[j : j + cl]) if mode else b[j : j + cl]
            assert size == len(z)
            raw += z
            j += cl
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
    for p in [2708] if vanilla else [2828, 2708]:
        a, k, s = read(raw, p)
        size = struct.unpack_from("<I", raw, p + 8)[0]
        lines = s.splitlines(keepends=True)
        prefix = "LaTiao|" if p == 2708 else "A1414|"
        (j,) = [j for j, l in enumerate(lines) if l.startswith(prefix)]
        v = lines[j].split("|")
        if p == 2708:
            assert v[16:18] == ["Pressure", "-2"] and v[7] == "2"
            v[16:18] = ["Pressure,Money", f"-2,{amount}"]
        else:
            assert v[2] == v[13]
            v[2] = v[13] = r"Khi dùng:\nÁp lực -2, tiền +" + f"{amount:,}".replace(
                ",", "."
            )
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
            p == 2708 or (not vanilla and p == 2828)
        )
    crc = zlib.crc32(raw)
    directory = bytearray(info[430 if vanilla else 30 :])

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
    f = (out / bundle.name).read_bytes()
    assert f[(64 + len(bi) + 15) & ~15 :] == raw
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


FILES = [
    "qncdfgohi97_assets_all_6024740e98943194d701687620c5023e.bundle",
    "catalog.json",
]
BASES = [
    (
        "266a134633ae112b79ac6e70d89093b77c3d849fa522905b2fed7202c83bc2c0",
        "8319911940bcb6334caec4c56fdd4df327f7f944554349c8e7d433122a695ae5",
    ),
    (
        "b0b4ca3464f0b5cff8588ccc5537014d08e90c3b3fc6315b4f188badefc5a699",
        "b4aa4a37b898d2bbda180f6a798e77804e3a24a6034cba1b8e588266be5faedb",
    ),
    (
        "a2e7d81722ffcca64b9bddc06347473684962cb46fbe551329b64557f5e7cca9",
        "48292fcc83121232cdc1eb27ac6bb02844a493c3e080f3fa4dadbe6f29e6c025",
    ),
]
import hashlib, os, tempfile, shutil


def hashes(paths):
    return tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in paths)


def update(game, amount, check):
    """Set the consumable reward with the game closed. Zero restores both files."""
    check()
    aa = game / "重生2我独自逆袭_Data/StreamingAssets/aa"
    files = [aa / "StandaloneWindows64" / FILES[0], aa / FILES[1]]
    folder = game / "RE2-ItemBackup"
    state = folder / "active.json"
    now = hashes(files)
    previous = state.read_bytes() if state.exists() else None
    if previous:
        meta = json.loads(previous)
        base = tuple(meta["base"])
        if base not in BASES or any(
            h not in (base[i], meta["patch"][i], meta["prior"][i])
            for i, h in enumerate(now)
        ):
            raise ValueError("unsupported")
    else:
        if now not in BASES:
            raise ValueError("unsupported")
        if not amount:
            return
        base = now
    folder.mkdir(exist_ok=True)
    backup = folder / base[0]
    backup.mkdir(exist_ok=True)
    originals = [backup / n for n in FILES]
    for f, p in zip(files, originals):
        if not previous and not p.exists():
            shutil.copyfile(f, p)
    if hashes(originals) != base:
        raise ValueError("backup")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        root = P(tmp)
        if amount:
            build(backup, root, amount, base == BASES[0])
        else:
            for p in originals:
                shutil.copyfile(p, root / p.name)
        new = [root / n for n in FILES]
        expected = hashes(new)
        for i, f in enumerate(files):
            shutil.copyfile(f, root / str(i))
        check()
        if hashes(files) != now:
            raise ValueError("unsupported")
        staged = root / "active.json"
        staged.write_text(
            json.dumps(dict(base=base, prior=now, patch=expected, amount=amount))
        )
        os.replace(staged, state)
        done = []
        try:
            for i, f in enumerate(files):
                os.replace(new[i], f)
                done.append(i)
            if hashes(files) != expected:
                raise ValueError("backup")
            if not amount:
                state.unlink()
        except Exception:
            for i in reversed(done):
                os.replace(root / str(i), files[i])
            if previous:
                state.write_bytes(previous)
            else:
                state.unlink(missing_ok=True)
            raise
