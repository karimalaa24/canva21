"""Coal scene v5: ONE whole REAL approved Tiger cut-out (box_masters/pieces) lying on the coal instead of the AI chip.
Real outline + real colours; only scene light is added: warm key from the left like the plate, orange coal bounce on the
underside, a thin darker side face (thickness), contact shadow on the coal, plate grain. Free, local.
usage: coal_real.py frame.png out.png PIECE LEN ANG CX CY [SQ]"""
import cv2, numpy as np, sys
sys.path.insert(0, '/home/user/canva21/tiger_fix/edit'); import coal_piece as cp
LMEAN, WARM = 70.0, 17.0
VEIN_A, VEIN_B = 137.6, 155.2
P = '/home/user/canva21/.claude/skills/product-ad-fidelity/assets/box_masters/pieces/'
def piece_rgba(name, L, ang, sq, flip=False):
    p = cv2.imread(P + name + '.png', -1)
    if flip: p = p[:, ::-1].copy()
    a = p[..., 3].astype(np.float32) / 255; hs = cv2.cvtColor(p[..., :3], cv2.COLOR_BGR2HSV)
    pale = ((hs[..., 2] > 150) & (hs[..., 1] < 70)).astype(np.uint8)                       # white photo fringe / pale cut face
    a[cv2.dilate(pale, np.ones((3, 3), np.uint8)) > 0] = 0
    a = cv2.erode((a > 0.5).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    n, l, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8)); a = (l == 1 + int(np.argmax(st[1:, 4]))).astype(np.float32)
    rgb = cv2.inpaint(p[..., :3], ((1 - a) * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA)  # no fringe colour bleeding at the edge
    ys, xs = np.where(a > 0.5); pts = np.column_stack([xs, ys]).astype(np.float32) - [xs.mean(), ys.mean()]
    ev, evec = np.linalg.eigh(np.cov(pts.T)); ax = evec[:, 1]; native = np.degrees(np.arctan2(-ax[1], ax[0]))   # visual angle, CCW positive
    native = (native + 90) % 180 - 90
    target_pre = np.degrees(np.arctan(np.tan(np.radians(ang)) / sq))                         # so that after the squash the axis is at ang
    ang = target_pre - native
    h, w = a.shape; s = L / max(h, w)
    rgb = cv2.resize(rgb, (int(w * s), int(h * s)), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    a = cv2.resize(a, (int(w * s), int(h * s)), interpolation=cv2.INTER_LINEAR)
    rgb = rgb + 0.45 * (rgb - cv2.GaussianBlur(rgb, (0, 0), 2.2))                               # restore crispness after upscaling
    lab = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); sel = a > 0.5
    lab[..., 0] = (lab[..., 0] - lab[..., 0][sel].mean()) * 1.15 + LMEAN; lab[..., 1] = 128 + (lab[..., 1] - 128) * 0.55 + 4; lab[..., 2] += WARM   # warm coal-room light on the real piece
    L8 = np.clip(lab[..., 0], 0, 255).astype(np.uint8); lab[..., 0] = cv2.createCLAHE(2.2, (6, 6)).apply(L8).astype(np.float32) * 0.45 + lab[..., 0] * 0.55
    rgb = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    import veins as vn; rgb = vn.gold_veins(np.clip(rgb, 0, 255).astype(np.uint8), (a > 0.5).astype(np.uint8), gain=24, gold=20, rad=5).astype(np.float32)
    # vein colour = the approved box heap's warm gold (measured LAB a 137.6, b 155.2)
    lab = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); sel = a > 0.5
    Lm, L9 = np.percentile(lab[..., 0][sel], 55), np.percentile(lab[..., 0][sel], 92)
    v = np.clip((lab[..., 0] - Lm) / (L9 - Lm + 1e-3), 0, 1) * sel; vs = v > 0.6
    lab[..., 1] += v * (VEIN_A - lab[..., 1][vs].mean()); lab[..., 2] += v * (VEIN_B - lab[..., 2][vs].mean()); lab[..., 0] -= v * 10
    rgb = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    h, w = a.shape; D = int(np.hypot(h, w)) + 60; C = np.zeros((D, D, 4), np.float32); oy, ox = (D - h) // 2, (D - w) // 2
    C[oy:oy + h, ox:ox + w, :3] = rgb; C[oy:oy + h, ox:ox + w, 3] = a
    C = cv2.warpAffine(C, cv2.getRotationMatrix2D((D / 2, D / 2), ang, 1), (D, D), flags=cv2.INTER_CUBIC)
    C = cv2.resize(C, (D, int(D * sq)), interpolation=cv2.INTER_AREA)
    C[..., 3] = cv2.GaussianBlur(np.clip(C[..., 3], 0, 1), (0, 0), 0.9)
    return C
def compose(f, clean, C, cx, cy, Lgain=1.0):
    H, W = f.shape[:2]; m = cv2.GaussianBlur(cp.ai_mask(H, W).astype(np.float32) / 255, (0, 0), 3)[..., None]
    g = cv2.GaussianBlur(np.random.default_rng(4).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)[..., None] * 3.5
    clean = clean.astype(np.float32) + g
    out = f.astype(np.float32) * (1 - m) + clean.astype(np.float32) * m
    h, w = C.shape[:2]; X, Y = int(cx - w / 2), int(cy - h / 2)
    A = np.zeros((H, W), np.float32); A[Y:Y + h, X:X + w] = C[..., 3]
    RGB = np.zeros((H, W, 3), np.float32); RGB[Y:Y + h, X:X + w] = C[..., :3]
    # thickness: a darker side face just below the top face
    side = np.clip(cv2.warpAffine(A, np.float32([[1, 0, 0], [0, 1, 7]]), (W, H)) - A, 0, 1)
    sideC = cv2.GaussianBlur(RGB, (0, 0), 3) * 0.38 + np.array([2, 6, 16.])                   # underside lit by the coal
    shadow = cv2.GaussianBlur(cv2.warpAffine(A, np.float32([[1, 0, 6], [0, 1, 22]]), (W, H)), (0, 0), 10)
    out *= (1 - 0.55 * np.clip(shadow - A, 0, 1))[..., None]
    out = out * (1 - side[..., None]) + sideC * side[..., None]
    # light on the top face: key from the upper left, coal bounce on the lower edge
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    key = 1.12 - 0.22 * np.clip((xx - X) / max(w, 1), 0, 1)
    lower = np.clip(A - cv2.warpAffine(A, np.float32([[1, 0, 0], [0, 1, -14]]), (W, H)), 0, 1)
    top = RGB * key[..., None] * Lgain + cv2.GaussianBlur(lower, (0, 0), 3)[..., None] * np.array([0, 8, 24.])
    top += cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 3.0
    out = out * (1 - A[..., None]) + top * A[..., None]
    return np.clip(out, 0, 255).astype(np.uint8), A
def compose_many(f, clean, items):
    o = f; Aall = np.zeros(f.shape[:2], np.float32); first = True
    for name, L, ang, cx, cy, sq, flip in items:
        C = piece_rgba(name, L, ang, sq, flip)
        if first: o, A = compose(o, clean, C, cx, cy); first = False
        else:
            H, W = f.shape[:2]; o, A = compose(o, o, C, cx, cy)
        Aall = np.maximum(Aall, A)
    return o, Aall
if __name__ == '__main__':
    f = cv2.imread(sys.argv[1]); a = sys.argv[3:]; sq = float(a[5]) if len(a) > 5 else 0.78
    C = piece_rgba(a[0], float(a[1]), float(a[2]), sq); o, A = compose(f, cp.clean_plate(f), C, float(a[3]), float(a[4]))
    cv2.imwrite(sys.argv[2], o)
    m = cp.ai_mask(*f.shape[:2]) > 0; print('AI mask covered', round(float(((A > 0.5) & m).sum() / m.sum()), 3))

def clean_plate2(f):
    """tight mask (the AI wood only) -> smooth fill at half res + real ash/bokeh grain copied from an unmasked offset patch"""
    import reskin as rk
    H, W = f.shape[:2]; m = cv2.dilate(rk.wood_mask(f), np.ones((9, 9), np.uint8))
    sm = cv2.inpaint(cv2.resize(f, None, fx=0.5, fy=0.5), cv2.resize(m * 255, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST), 14, cv2.INPAINT_NS)
    sm = cv2.GaussianBlur(cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32), (0, 0), 3)
    ff = f.astype(np.float32); hp = ff - cv2.GaussianBlur(ff, (0, 0), 3)
    src = np.roll(hp, 230, axis=0)                                       # grain from 230 px lower (bowl floor, same focus band)
    out = np.where(m[..., None] > 0, sm + src * 0.9, ff)
    return np.clip(out, 0, 255).astype(np.uint8), m

def clean_plate3(f, cx=515):
    """tight AI-wood mask -> smooth NS fill (low freq) + real speckle/ash detail mirrored across the bowl's vertical axis (high freq)"""
    import reskin as rk
    H, W = f.shape[:2]; m = cv2.dilate(rk.wood_mask(f), np.ones((9, 9), np.uint8))
    sm = cv2.inpaint(cv2.resize(f, None, fx=0.5, fy=0.5), cv2.resize(m * 255, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST), 14, cv2.INPAINT_NS)
    sm = cv2.GaussianBlur(cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32), (0, 0), 4)
    ff = f.astype(np.float32); hp = ff - cv2.GaussianBlur(ff, (0, 0), 4)
    xs = np.clip(2 * cx - np.arange(W), 0, W - 1).astype(np.float32); mx = np.tile(xs, (H, 1)); my = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
    hpm = cv2.remap(hp, mx, my, cv2.INTER_LINEAR); mm = cv2.remap(m.astype(np.float32), mx, my, cv2.INTER_NEAREST)
    hpm *= (1 - mm)[..., None]
    out = np.where(m[..., None] > 0, sm + hpm, ff)
    A = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None]; out = ff * (1 - A) + out * A
    return np.clip(out, 0, 255).astype(np.uint8), m

def compose2(f, clean, C, cx, cy, wood_m):
    """better integration: scene shading of the original chip (3D light/falloff) on the real piece, fine real-wood micro
    detail from the approved heap (upscaling softness), matched grain, softer DOF edge, ambient occlusion at the coal."""
    import reskin as rk
    H, W = f.shape[:2]
    out, A = compose(f, clean, C, cx, cy)
    L = cv2.cvtColor(f, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    # shading map from the original chip (low freq), extended outside its outline
    m8 = (wood_m > 0).astype(np.uint8); lo = cv2.GaussianBlur(L, (0, 0), 14)
    sm = cv2.inpaint(np.clip(lo, 0, 255).astype(np.uint8), ((1 - m8) * 255).astype(np.uint8), 25, cv2.INPAINT_TELEA).astype(np.float32)
    sm = cv2.GaussianBlur(sm, (0, 0), 10); shade = np.clip(sm / (sm[m8 > 0].mean() + 1e-3), 0.72, 1.3)
    # fine real-wood detail (approved heap material) aligned to the piece axis
    ys, xs = np.where(A > 0.5); tex = rk.tiger_texture_heap(H, W, (xs.mean(), ys.mean()), (380, 185, 880, 320), 8.0, 23.0, 700, 260).astype(np.float32)
    tl = cv2.cvtColor(np.clip(tex, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    det = tl - cv2.GaussianBlur(tl, (0, 0), 2.5)
    lab = cv2.cvtColor(out, cv2.COLOR_BGR2LAB).astype(np.float32)
    Ain = cv2.erode((A > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    Ain = cv2.GaussianBlur(Ain, (0, 0), 2)
    lab[..., 0] = lab[..., 0] * (1 + (shade - 1) * Ain) + det * 0.55 * Ain
    # ambient occlusion where the piece meets the coal (lower outline)
    low = np.clip(A - cv2.warpAffine(A, np.float32([[1, 0, 0], [0, 1, -22]]), (W, H)), 0, 1)
    lab[..., 0] -= cv2.GaussianBlur(low, (0, 0), 6) * 14
    o = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    # grain matched to the plate (noise std of a flat bokeh patch)
    ref = f[300:500, 820:1000].astype(np.float32); sd = (ref - cv2.GaussianBlur(ref, (0, 0), 1.5)).std()
    n = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.6)[..., None] * sd * 1.1
    o = o + n * A[..., None]
    # depth of field: soften only the outline ring a touch
    ring = np.clip(cv2.dilate(A, np.ones((5, 5), np.uint8)) - cv2.erode(A, np.ones((5, 5), np.uint8)), 0, 1)[..., None]
    o = o * (1 - ring * 0.6) + cv2.GaussianBlur(o, (0, 0), 1.4) * ring * 0.6
    return np.clip(o, 0, 255).astype(np.uint8), A

def burn(o, A, k=0, coal_x=(270, 760), coal_y=1000):
    """oud starting to melt on the coal: charred underside where it touches the ember, wet glistening resin beads
    (oil sweating out), a thin glowing ember line at the contact edge. k = frame index (beads glisten / ember flickers)."""
    H, W = A.shape; o = o.astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    over = ((xx > coal_x[0]) & (xx < coal_x[1])).astype(np.float32); over = cv2.GaussianBlur(over, (0, 0), 25)
    # distance up from the piece's lower outline
    low = np.clip(A - cv2.warpAffine(A, np.float32([[1, 0, 0], [0, 1, -1]]), (W, H)), 0, 1)
    edge = np.clip(cv2.GaussianBlur(low, (0, 0), 2.5) * 4, 0, 1); zone = np.clip(cv2.GaussianBlur(low, (0, 0), 22) * 45, 0, 1) * A * over
    # 1) charring: darker, slightly desaturated, toward the coal
    lab = cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    lab[..., 0] *= (1 - 0.55 * zone); lab[..., 1] = 128 + (lab[..., 1] - 128) * (1 - 0.4 * zone); lab[..., 2] = 128 + (lab[..., 2] - 128) * (1 - 0.3 * zone)
    o = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    # 2) melting resin: dark wet beads with a warm specular point that glistens over time
    rng = np.random.default_rng(11); beads = np.zeros((H, W), np.float32); spec = np.zeros((H, W), np.float32)
    ys, xs = np.where(zone > 0.35)
    if len(ys):
        idx = rng.choice(len(ys), min(110, len(ys)), replace=False)
        for j, i in enumerate(idx):
            r = rng.uniform(2.5, 6.5); cx, cy = xs[i], ys[i]
            cv2.circle(beads, (int(cx), int(cy)), int(r + 1), 1.0, -1)
            ph = rng.uniform(0, 6.28); g = 0.55 + 0.45 * np.sin(k * 0.35 + ph)
            cv2.circle(spec, (int(cx - r * 0.35), int(cy - r * 0.35)), max(1, int(r * 0.35)), g, -1)
    beads = cv2.GaussianBlur(beads, (0, 0), 1.2) * A; spec = cv2.GaussianBlur(spec, (0, 0), 1.0) * A
    o = o * (1 - 0.35 * beads[..., None]) + np.array([10, 18, 30.]) * 0.0
    o = o + spec[..., None] * np.array([150, 200, 235.])                     # warm highlight of the oily resin
    # 3) wet sheen band just above the contact
    sheen = cv2.GaussianBlur(np.clip(cv2.GaussianBlur(low, (0, 0), 9) * 25, 0, 1) * A * over, (0, 0), 3)
    o = o + sheen[..., None] * np.array([18, 34, 52.]) * (0.8 + 0.2 * np.sin(k * 0.21))
    # 4) thin ember glow on the very edge touching the coal (flicker)
    fl = 0.75 + 0.25 * np.sin(k * 0.9) * np.sin(k * 0.37 + 1)
    o = o + (edge * over)[..., None] * np.array([10, 70, 230.]) * 0.75 * fl
    return np.clip(o, 0, 255).astype(np.uint8)
