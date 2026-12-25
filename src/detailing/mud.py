"""Paints the mud. Everything here is plain numpy/OpenCV on a flat map of the truck's side:
1 pixel = 1 mm, x runs along the truck, z runs up. Returns how thick the mud is, its colour and the leftover film."""
import numpy as np, cv2, math

X0, X1, Z0, Z1 = -0.80, 2.20, 0.16, 1.86          # metres covered by the map
W, H = int(round((X1 - X0) * 1000)), int(round((Z1 - Z0) * 1000))

def px(x, z): return (np.asarray(x) - X0) * 1000, (Z1 - np.asarray(z)) * 1000

def noise(rng, scale, octaves=4, shape=(H, W), stretch=(1, 1)):
    out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = scale / 2 ** o
        gh, gw = max(2, int(shape[0] / (s * stretch[1])) + 3), max(2, int(shape[1] / (s * stretch[0])) + 3)
        g = rng.random((gh, gw)).astype(np.float32)
        out += amp * cv2.resize(g, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= .5
        if s < 2: break
    return out / tot

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- finger writing
def finger_lines(lines, x, z_top, cap, pitch, max_w, seed=4):
    """Single-stroke capitals with a wobble. Returns polylines in metres."""
    from HersheyFonts import HersheyFonts
    f = HersheyFonts(); f.load_default_font('futural'); rng = np.random.default_rng(seed)
    strokes = []
    for li, text in enumerate(lines):
        glyphs, cx = [], 0.0
        for ch in text.upper():
            if ch == ' ': cx += 11; continue
            st = [np.array(s, float) for s in f.strokes_for_text(ch)]
            if not st: continue
            lo = min(s[:, 0].min() for s in st); hi = max(s[:, 0].max() for s in st)
            for s in st: s[:, 0] += cx - lo
            glyphs.append((st, cx + (hi - lo) / 2)); cx += (hi - lo) + 8.6
        cx -= 8.6; k = cap / 21.0; kx = min(k * .98, (max_w[li] if isinstance(max_w, (list, tuple)) else max_w) / cx)
        for st, mid in glyphs:
            a = rng.normal(0, .035); s = 1 + rng.normal(0, .035); dz = rng.normal(0, .035) * cap
            for p in st:
                q = []
                for a0, b0 in zip(p[:-1], p[1:]):                    # resample, then soften the corners
                    n = max(1, int(np.hypot(*(b0 - a0)) / 1.2)); q += [a0 + (b0 - a0) * t / n for t in range(n)]
                q = np.array(q + [p[-1]])
                for _ in range(2):
                    if len(q) > 3: q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
                q += rng.normal(0, .12, q.shape); u = (q[:, 0] - mid) * s; v = (10 - q[:, 1]) * s
                u, v = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
                strokes.append(np.c_[x + (u + mid) * kx, z_top - cap / 2 - li * pitch + v * k + dz])
    return strokes

def dist_to(polys, extra=0):
    m = np.full((H, W), 255, np.uint8)
    for p in polys:
        a, b = px(p[:, 0], p[:, 1]); cv2.polylines(m, [np.c_[a, b].round(2).astype(np.float32).__mul__(16).astype(np.int32)], False, 0, 1, cv2.LINE_8, 4)
    return cv2.distanceTransform(m, cv2.DIST_L2, 5)

# ---------------------------------------------------------------- a cloth swipe
def spline(pts, n=500):
    P = np.array(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    m = len(P) - 3
    for i in range(m):
        p0, p1, p2, p3 = P[i:i + 4]
        for t in np.linspace(0, 1, n // m, endpoint=False):
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out)

def swipe(rng, pts, half):
    """returns signed distance to the swipe's edge in mm (negative = wiped), and streaky leftover film 0..1"""
    c = spline(pts); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; L = s[-1]
    q = 4; h, w = H // q, W // q
    zz, xx = np.mgrid[0:h, 0:w].astype(np.float32); X = X0 + (xx + .5) * q / 1000; Z = Z1 - (zz + .5) * q / 1000
    best = np.full((h, w), 9.0, np.float32); S = np.zeros_like(best); D = np.zeros_like(best)
    T = np.gradient(c, axis=0); T /= np.hypot(T[:, 0], T[:, 1])[:, None]
    for i in range(0, len(c), 3):
        dx, dz = X - c[i, 0], Z - c[i, 1]; d = np.hypot(dx, dz); k = d < best
        best[k] = d[k]; S[k] = s[i] + (dx * T[i, 0] + dz * T[i, 1])[k]; D[k] = (-dx * T[i, 1] + dz * T[i, 0])[k]
    S, D = [cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC) for a in (S, D)]
    lane = rng.random(400).astype(np.float32); lane = cv2.GaussianBlur(lane[None], (0, 0), 1.1)[0]; lane = (lane - lane.min()) / np.ptp(lane)
    li = np.clip((D / half * .5 + .5) * 399, 0, 399); l0 = np.floor(li).astype(int); l1 = np.minimum(l0 + 1, 399); lv = lane[l0] * (1 - li + l0) + lane[l1] * (li - l0)
    wob = noise(rng, 90, 3) - .5
    side = (np.abs(D) - half * (1 + .10 * wob * 2)) * 1000
    ragged = (lv - .5) * .16                                                 # the ends break up into streaks
    ends = np.maximum(-S + ragged, S - L + ragged * 1.8) * 1000
    film = smooth(.80, 1.0, lv) * .40 + smooth(L * .62, L, S) * .30 * lv
    return np.maximum(side, ends * .6), np.clip(film, 0, 1)

# ---------------------------------------------------------------- the mud itself
def splats(rng, h, tone, n, rmin, rmax, dens, hk, src=(-.55, .40)):
    x = rng.uniform(X0, X1, n * 3); z = rng.uniform(Z0, Z1, n * 3); keep = rng.random(n * 3) < dens(x, z); x, z = x[keep][:n], z[keep][:n]
    r = rmin * (rmax / rmin) ** (rng.random(len(x)) ** 3.2)
    for xi, zi, ri in zip(x, z, r):
        a = math.atan2(zi - src[1], xi - src[0]) + rng.normal(0, .25); el = 1 + rng.random() * .9
        cx, cy = px(xi, zi); R = int(ri * el * 1.4) + 2; X, Y = int(cx), int(cy)
        if X - R < 0 or Y - R < 0 or X + R >= W or Y + R >= H: continue
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        u = (xx * math.cos(a) - yy * math.sin(a)) / el; v = xx * math.sin(a) + yy * math.cos(a); th = np.arctan2(v, u)
        rr = ri * (1 + .16 * np.sin(3 * th + rng.random() * 6) + .10 * np.sin(5 * th + rng.random() * 6) + .06 * np.sin(9 * th + rng.random() * 6))
        d = np.hypot(u, v) / rr; hh = hk * ri ** .75 * np.sqrt(np.clip(1 - d * d, 0, 1)) * (.7 + .5 * rng.random())
        P = h[Y - R:Y + R + 1, X - R:X + R + 1]; Tn = tone[Y - R:Y + R + 1, X - R:X + R + 1]
        P += np.where(d < 1, np.maximum(hh, 0) * .85, 0); t = rng.normal(0, .10); Tn[d < 1] = Tn[d < 1] * .5 + t

def make(seed=7, writing=(), finger=.0105, swipes=(), amount=1.0, hold=False):
    """-> dict(h mm, col sRGB, film 0..1). h below zero means bare paint."""
    rng = np.random.default_rng(seed)
    zz, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = X0 + xx / 1000; Z = Z1 - zz / 1000
    big, mid, fine = noise(rng, 420, 3), noise(rng, 70, 4), noise(rng, 9, 3); grit = rng.random((H, W)).astype(np.float32); grit = cv2.GaussianBlur(grit, (0, 0), .8)
    low = smooth(1.02, .45, Z + .10 * (big - .5) * 2) * smooth(1.9, .2, X + .5 * (big - .5)) ** .5
    h = .30 + .55 * amount * (mid - .42) * 2 + .35 * (fine - .5) + (big - .5) * .7
    h += low * 1.5 * amount
    tone = (big - .5) * .35 + (mid - .5) * .28
    fan = lambda x, z: np.clip(1.25 - np.hypot(x + .3, (z - .45) * 1.25) * .62, .10, 1)
    splats(rng, h, tone, int(15000 * amount), 1.3, 7, fan, .42)
    splats(rng, h, tone, int(2300 * amount), 4, 17, lambda x, z: fan(x, z) ** 2, .40)
    splats(rng, h, tone, int(330 * amount), 9, 30, lambda x, z: fan(x, z) ** 4, .34)
    # caked mud cracks as it dries
    n = 5200; m = np.full((H, W), 255, np.uint8); m[rng.integers(0, H, n), rng.integers(0, W, n)] = 0
    _, lab = cv2.distanceTransformWithLabels(m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    jx, jy = ((noise(rng, 22, 3) - .5) * 26).astype(np.float32), ((noise(rng, 22, 3) - .5) * 26).astype(np.float32)
    lab = cv2.remap(lab.astype(np.float32), xx + jx, zz + jy, cv2.INTER_NEAREST)
    e = ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))).astype(np.uint8); cd = cv2.distanceTransform(1 - e, cv2.DIST_L2, 5)
    thick = smooth(2.2, 4.2, cv2.GaussianBlur(h, (0, 0), 9)); h -= thick * np.exp(-(cd / 1.5) ** 2) * 2.6; h += thick * smooth(2, 9, cd) * .5
    # water has run down it
    runs = np.zeros((H, W), np.float32)
    for _ in range(46):
        x0 = rng.uniform(X0, X1); z0 = rng.uniform(.75, 1.24); ln = rng.uniform(.08, .45); t = np.linspace(0, 1, 40)
        path = np.c_[x0 + np.cumsum(rng.normal(0, .0011, 40)), z0 - ln * t]; a, b = px(path[:, 0], path[:, 1])
        cv2.polylines(runs, [np.c_[a, b].astype(np.int32)], False, float(rng.uniform(.4, 1)), int(rng.integers(2, 6)), cv2.LINE_AA)
    runs = cv2.GaussianBlur(runs, (0, 0), 1.6); h -= runs * 1.1; tone -= runs * .22
    film = np.clip(.72 + (mid - .5) * .6, 0, 1) * np.ones_like(h); film -= runs * .25
    def clear(d, leftover, ridge, rw):
        nonlocal h, film
        inside = smooth(1.5, -2.5, d + (fine - .5) * 5); r = np.exp(-((d - rw) / rw) ** 2) * (d > -rw)
        h[:] = h * (1 - inside) - 1.6 * inside + r * ridge * (.25 + 1.5 * mid * (.4 + fine)); film[:] = film * (1 - inside) + leftover * inside
        tone[:] = tone + r * -.10
    for pts, half, ridge in swipes:
        d, f = swipe(rng, pts, half)
        if not hold: clear(d, f * .8, ridge, 3.2)
    if len(writing):
        d = dist_to(writing) - finger * 1000 * (1 + (mid - .5) * .5)
        clear(d, .02 + .22 * smooth(.60, .85, noise(rng, 3.2, 2)) * smooth(.45, .62, noise(rng, 26, 3)), 2.4, 3.6)
    tone = tone + (grit - .5) * .55 + (fine - .5) * .20 - smooth(1.5, 5, h) * .10
    base = np.array([168, 148, 122], np.float32) / 255; dark = np.array([98, 79, 61], np.float32) / 255; light = np.array([208, 193, 169], np.float32) / 255
    t = np.clip(.5 + tone * 1.5, 0, 1)[..., None]
    col = np.where(t < .5, dark + (base - dark) * t * 2, base + (light - base) * (t * 2 - 1))
    stones = (cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 1.3) > .655)[..., None]
    col = np.where(stones & (h[..., None] > .5), np.array([.36, .34, .32], np.float32), col)
    return dict(h=h.astype(np.float32), col=np.clip(col, 0, 1).astype(np.float32), film=np.clip(film, 0, 1).astype(np.float32))

if __name__ == '__main__':
    import sys
    t = finger_lines(["There's a", "truck under", "there"], .07, 1.075, .098, .128, .93)
    r = make(writing=t, swipes=[([(-.5, .53), (.1, .60), (.7, .595), (1.25, .64), (1.75, .86)], .078, 1.7)])
    c = r['col'] * 1.0; gx = cv2.Sobel(r['h'], cv2.CV_32F, 1, 0) * .06; c = np.clip(c * (1 + gx[..., None] * -1), 0, 1); teal = np.array([0, .42, .46]); c[r['h'] < 0] = teal
    cv2.imwrite(sys.argv[1], (c[..., ::-1] * 255).astype(np.uint8)[::2, ::2]); print(r['h'].min(), r['h'].max(), (r['h'] < 0).mean())
