import os

TAB = [[bytes([c]) + str(n).encode() for n in range(65)] for c in range(97, 123)]
T01 = bytes(0 if i == 0 else 1 for i in range(256))


def piece(tab, c, n):
    return tab[c - 97][n] if n < 65 else bytes([c]) + str(n).encode()


def encode_loop(d):
    parts = []
    ap = parts.append
    tab = TAB
    it = iter(d)
    prev = next(it)
    cnt = 1
    for b in it:
        if b == prev:
            cnt += 1
        else:
            ap(piece(tab, prev, cnt))
            prev = b
            cnt = 1
    ap(piece(tab, prev, cnt))
    return b"".join(parts)


def encode_sparse(d):
    # Interleave every letter with "1" at C speed, then splice in the
    # few runs of length >= 2. Equal neighbours are found with a
    # big-int XOR: byte i of xb is 0 exactly when d[i] == d[i+1].
    n = len(d)
    x = int.from_bytes(d, "little")
    xb = (x ^ (x >> 8)).to_bytes(n, "little")
    t = xb.translate(T01)
    full = bytearray(n * 2)
    full[0::2] = d
    full[1::2] = b"1" * n
    full = bytes(full)
    parts = []
    ap = parts.append
    tab = TAB
    pos = 0
    i = xb.find(0)
    while i != -1:
        j = t.find(1, i)
        if j == -1:
            j = n - 1
        if i > pos:
            ap(full[2 * pos:2 * i])
        ap(piece(tab, d[i], j - i + 1))
        pos = j + 1
        i = xb.find(0, j + 1)
    if pos < n:
        ap(full[2 * pos:])
    return b"".join(parts)


def probe_sparse(d):
    # Estimate the number of runs of length >= 2 from three windows;
    # the sparse path wins when they are under a tenth of the line.
    n = len(d)
    segs = 0
    tot = 0
    for start in (0, max(0, n // 2 - 2048), max(0, n - 4096)):
        prev = -1
        cnt = 0
        for b in d[start:start + 4096]:
            tot += 1
            if b == prev:
                cnt += 1
            else:
                if cnt >= 2:
                    segs += 1
                prev = b
                cnt = 1
        if cnt >= 2:
            segs += 1
    return segs * n // tot * 10 < n


def encode(d):
    if not d:
        return b""
    if len(d) >= 8192 and probe_sparse(d):
        return encode_sparse(d)
    return encode_loop(d)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [f for f in os.listdir(in_dir) if f.endswith(".in")][0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().rstrip(b"\r\n")
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
        fh.write(encode(data) + b"\n")


main()
