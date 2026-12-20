def unpack(x):
    j = 0
    y = bytearray()

    def count(n):
        nonlocal j
        if n == 15:
            while True:
                a = x[j]
                j += 1
                n += a
                if a != 255:
                    break
        return n

    while j < len(x):
        t = x[j]
        j += 1
        n = count(t >> 4)
        y += x[j : j + n]
        j += n
        if j >= len(x):
            break
        dist = int.from_bytes(x[j : j + 2], "little")
        j += 2
        n = count(t & 15) + 4
        y += (y[-dist:][:n] * ((n + dist - 1) // dist))[:n]
    return y
