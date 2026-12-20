import struct
from pathlib import Path


def parse(prefix):
    global b, objects, trees, base
    b = bytearray(Path("work/" + prefix + ".raw").read_bytes())
    base = struct.unpack_from(">Q", b, 32)[0]

    def u(p):
        return struct.unpack_from("<I", b, p)[0]

    p = b.index(0, 48) + 6
    nt = u(p)
    p += 4
    trees = []
    for t in range(nt):
        typ = u(p)
        p += 23 + 16 * (typ == 114)
        n, sz = struct.unpack_from("<II", b, p)
        p += 8
        strings = b[p + n * 32 : p + n * 32 + sz]

        def st(x):
            return (
                str(x & 0x7FFFFFFF)
                if x >= 2**31
                else strings[x : strings.index(0, x)].decode()
            )

        nodes = []
        for i in range(n):
            level, flag, ty, key, size, idx, meta = struct.unpack_from(
                "<BBIIiII", b, p + 2
            )
            nodes.append((level, flag, st(ty), st(key), size, meta))
            p += 32
        p += sz
        p += 4 + 4 * u(p)
        trees.append((typ, nodes))
    no = u(p)
    p += 4
    objects = []
    for i in range(no):
        p = (p + 3) & ~3
        pid, off, size, t = struct.unpack_from("<QQII", b, p)
        objects.append((base + off, size, t, p, pid))
        p += 24


def visit(obj, show=False):
    start, length, t, _, _ = obj
    nodes = trees[t][1]
    last = {}
    for i, (l, *_) in enumerate(nodes):
        j = i + 1
        while j < len(nodes) and nodes[j][0] > l:
            j += 1
        last[i] = j
    fields = {}

    def run(i, a):
        l, flag, ty, key, size, meta = nodes[i]
        p = a
        if flag & 1:
            n = struct.unpack_from("<I", b, p)[0]
            p += 4
            assert n < 200000000
            if n:
                q = run(i + 2, p)
                if nodes[i + 2][4] > 0:
                    p += (q - p) * n
                else:
                    p = q
                    for _ in range(1, n):
                        p = run(i + 2, p)
        elif last[i] == i + 1:
            assert size >= 0
            p += size
        else:
            j = i + 1
            while j < last[i]:
                p = run(j, p)
                j = last[j]
        if meta & 0x4000:
            p = (p + 3) & ~3
        if l == 1:
            fields[key] = (a, p)
            if show:
                print(key, a, p - a, b[a : min(p, a + 16)].hex())
        return p

    end = run(0, start)
    assert end == start + length, (end, start + length)
    return fields
