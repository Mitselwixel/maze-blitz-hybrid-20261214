import os

_WALL = bytes(49 if i in (35, 10) else 48 for i in range(256))
_MARK = bytes(3 if i in (35, 10) else 0 for i in range(256))


def _bitmask(free, stride, s, e):
    front_f = 1 << s
    front_b = 1 << e
    unvis_f = free ^ front_f
    unvis_b = free ^ front_b
    dist = 0
    while True:
        cand = ((front_f << 1) | (front_f >> 1) |
                (front_f << stride) | (front_f >> stride)) & unvis_f
        if cand & front_b:
            return dist + 1
        if not cand:
            return -1
        unvis_f ^= cand
        front_f = cand
        cand = ((front_b << 1) | (front_b >> 1) |
                (front_b << stride) | (front_b >> stride)) & unvis_b
        if cand & front_f:
            return dist + 2
        if not cand:
            return -1
        unvis_b ^= cand
        front_b = cand
        dist += 2


def _percell(grid, stride, s, e):
    pad = b"\x03" * stride
    vis = list(pad + grid.translate(_MARK) + pad)
    s += stride
    e += stride
    vis[s] = 1
    vis[e] = 2
    q = [s]
    head = 0
    dist = 0
    append = q.append
    while head < len(q):
        end = len(q)
        while head < end:
            p = q[head]
            head += 1
            nb = p - 1
            m = vis[nb]
            if not m:
                vis[nb] = 1
                append(nb)
            elif m == 2:
                return dist + 1
            nb = p + 1
            m = vis[nb]
            if not m:
                vis[nb] = 1
                append(nb)
            elif m == 2:
                return dist + 1
            nb = p - stride
            m = vis[nb]
            if not m:
                vis[nb] = 1
                append(nb)
            elif m == 2:
                return dist + 1
            nb = p + stride
            m = vis[nb]
            if not m:
                vis[nb] = 1
                append(nb)
            elif m == 2:
                return dist + 1
        dist += 1
    return -1


def solve(data):
    pos = data.find(b"\n")
    t = int(data[:pos])
    pos += 1
    out = []
    append = out.append
    for _ in range(t):
        nl = data.find(b"\n", pos)
        sp = data.find(b" ", pos, nl)
        r_count = int(data[pos:sp])
        c_count = int(data[sp + 1:nl])
        stride = c_count + 1
        start = nl + 1
        size = r_count * stride
        grid = data[start:start + size]
        pos = start + size
        s = grid.find(b"S")
        e = grid.find(b"E")
        isolated = False
        for p in (s, e):
            row, col = divmod(p, stride)
            if not ((col and grid[p - 1] != 35) or
                    (col < c_count - 1 and grid[p + 1] != 35) or
                    (row and grid[p - stride] != 35) or
                    (row < r_count - 1 and grid[p + stride] != 35)):
                isolated = True
                break
        if isolated:
            append(-1)
            continue
        wall = int(grid.translate(_WALL)[::-1], 2)
        free = ((1 << size) - 1) ^ wall
        open_cells = free.bit_count()
        edges = (free & (free >> 1)).bit_count() + \
            (free & (free >> stride)).bit_count()
        if (edges - open_cells + 1) * 40 <= open_cells:
            append(_percell(grid, stride, s, e))
        else:
            append(_bitmask(free, stride, s, e))
    return out


def main():
    name = None
    for entry in os.scandir("/input"):
        if entry.name.endswith(".in"):
            name = entry.name
            break
    if name is None:
        return
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    out = solve(data)
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(map(str, out)))
        if out:
            fh.write("\n")


if __name__ == "__main__":
    main()
