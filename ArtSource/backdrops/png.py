"""PNG read / write and simple picture maths with numpy only."""
import numpy as np, zlib, struct

def write(path, img):
    a = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8); h, w, c = a.shape
    raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes()
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if c == 4 else 2, 0, 0, 0))
                + ch(b"sRGB", b"\0") + ch(b"IDAT", zlib.compress(raw, 7)) + ch(b"IEND", b""))

def read(path):
    b = open(path, "rb").read(); p = 8; d = b""
    while p < len(b):
        n, t = struct.unpack(">I4s", b[p:p + 8]); q = b[p + 8:p + 8 + n]; p += 12 + n
        if t == b"IHDR": w, h, bits, ct = struct.unpack(">IIBB", q[:10])
        if t == b"IDAT": d += q
    assert bits == 8 and ct in (2, 6), (bits, ct)
    c = 4 if ct == 6 else 3; r = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, w * c + 1); o = np.zeros((h, w * c), np.uint8)
    prev = np.zeros(w * c, np.uint8)
    for y in range(h):
        f = r[y, 0]; s = r[y, 1:]
        if f == 0: cur = s.copy()
        elif f == 2: cur = s + prev
        elif f == 1: cur = np.cumsum(s.reshape(w, c), 0, dtype=np.uint8).reshape(-1)
        else:
            L = s.tolist(); P = prev.tolist(); C = [0] * (w * c)
            for i in range(w * c):
                a = C[i - c] if i >= c else 0; u = P[i]
                if f == 3: v = (a + u) >> 1
                else:
                    k = P[i - c] if i >= c else 0; pa, pb, pc = abs(u - k), abs(a - k), abs(a + u - 2 * k)
                    v = a if pa <= pb and pa <= pc else u if pb <= pc else k
                C[i] = (L[i] + v) & 255
            cur = np.array(C, np.uint8)
        o[y] = cur; prev = cur
    return o.reshape(h, w, c).astype(np.float32) / 255

def lin(x): return np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def luma(x): return x[..., 0] * .2126 + x[..., 1] * .7152 + x[..., 2] * .0722

def resize(img, n):
    """area resample of a square picture (premultiplied when it has alpha, linear light)"""
    a = np.array(img, np.float32); a[..., :3] = lin(a[..., :3])
    if a.shape[2] == 4: a[..., :3] *= a[..., 3:]
    for ax in (0, 1):
        m = a.shape[ax]; c = np.concatenate([np.zeros_like(np.take(a, [0], ax)), np.cumsum(a, ax, dtype=np.float64)], ax)
        e = np.linspace(0, m, n + 1); i = np.minimum(e.astype(int), m - 1); f = e - i
        sh = [1, 1, 1]; sh[ax] = -1; f = f.reshape(sh)
        v = np.take(c, i, ax) * (1 - f) + np.take(c, i + 1, ax) * f
        a = (np.diff(v, axis=ax) / (m / n)).astype(np.float32)
    if a.shape[2] == 4: a[..., :3] /= np.maximum(a[..., 3:], 1e-5)
    a[..., :3] = srgb(a[..., :3]); return a

def over(bg, fg):
    """fg (rgba) on bg (rgb), same size"""
    k = fg[..., 3:]; return srgb(lin(bg) * (1 - k) + lin(fg[..., :3]) * k)
