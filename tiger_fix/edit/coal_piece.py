"""Tiger fix: replace the AI chip lying on the coal (client video 11.9-14.0 s, static camera) with REAL Vietnamese Tiger
cut-outs (box_masters/pieces), lit by the coal glow, then re-lay the clip's own smoke on top. Free, local.
usage: coal_piece.py frame.png out.png   (or as module: build(frame, clean) per frame)"""
import cv2, numpy as np, json, sys
P = '/home/user/canva21/.claude/skills/product-ad-fidelity/assets/box_masters/pieces/'
T = json.load(open('/home/user/canva21/.claude/skills/product-ad-fidelity/assets/box_masters/target.json'))
AI = np.array([[205, 1085], [250, 1040], [360, 968], [470, 915], [560, 866], [650, 818], [740, 804], [858, 796], [876, 815],
               [835, 862], [800, 900], [770, 942], [700, 992], [620, 1040], [560, 1062], [450, 1104], [400, 1106], [330, 1094], [255, 1094]], np.int32)
def ai_mask(H, W):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [AI], 255); return cv2.dilate(m, np.ones((15, 15), np.uint8))
def clean_plate(f0):
    m = ai_mask(*f0.shape[:2]); sm = cv2.inpaint(cv2.resize(f0, None, fx=0.5, fy=0.5), cv2.resize(m, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST), 12, cv2.INPAINT_NS)
    sm = cv2.GaussianBlur(cv2.resize(sm, (f0.shape[1], f0.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), 2.5)
    return np.where(m[..., None] > 0, sm, f0)
# (piece, length px, angle, cx, cy, flip)  -- two real shards lying across the coal, same footprint as the AI chip
LAYOUT = [('B_04', 470, 20, 400, 1005, False), ('A_01', 640, 22, 590, 915, False)]
def piece_layer(H, W, ANG=-27, SC=0.98, SQ=0.66, CX=512, CY=962):
    p = cv2.imread('/home/user/canva21/tiger_fix/src/tiger_piece_rgba.png', -1); h, w = p.shape[:2]
    al = p[..., 3].astype(np.float32) / 255
    # natural pointed lower-left end (the source is cut by the fingers there): irregular taper
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); rng = np.random.default_rng(3)
    jag = np.interp(yy[:, 0], np.linspace(0, h, 40), rng.uniform(-14, 14, 40))[:, None]
    cut = (xx - (0.02 * w) - (yy - 0.70 * h) * 0.9 + jag) > 0           # diagonal shard end from the left
    tail = yy < h * 0.93 - np.clip(xx - 0.55 * w, 0, None) * 0.25
    al = al * cv2.GaussianBlur((cut & tail).astype(np.float32), (0, 0), 1.2)
    rgb = p[..., :3].astype(np.float32)
    D = int(np.hypot(h, w)) + 40; c = np.zeros((D, D, 4), np.float32); oy, ox = (D - h) // 2, (D - w) // 2
    c[oy:oy + h, ox:ox + w, :3] = rgb; c[oy:oy + h, ox:ox + w, 3] = al
    M = cv2.getRotationMatrix2D((D / 2, D / 2), ANG, SC); c = cv2.warpAffine(c, M, (D, D), flags=cv2.INTER_CUBIC)
    c = cv2.resize(c, (D, int(D * SQ)), interpolation=cv2.INTER_AREA)
    rgb, a = c[..., :3], np.clip(c[..., 3], 0, 1); h2, w2 = a.shape
    lab = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); sel = a > 0.9
    lab[..., 0] *= 72.0 / lab[..., 0][sel].mean(); lab[..., 2] += 4
    rgb = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    yy, xx = np.mgrid[0:h2, 0:w2]; rgb *= (0.92 + 0.16 * (1 - xx / w2))[..., None]           # key light from the left like the plate
    under = np.clip(a - np.roll(a, -10, 0), 0, 1); rgb += cv2.GaussianBlur(under, (0, 0), 4)[..., None] * np.array([0, 25, 70.])   # coal glow on the lower edge
    rgb = cv2.GaussianBlur(rgb, (0, 0), 0.6)                                                     # macro lens softness of the plate
    acc = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32); X, Y = int(CX - w2 / 2), int(CY - h2 / 2)
    acc[Y:Y + h2, X:X + w2] = rgb; A[Y:Y + h2, X:X + w2] = a
    return acc, A
def build(f, clean, layer, alpha, smoke_ref=None):
    H, W = f.shape[:2]; m = cv2.GaussianBlur(ai_mask(H, W).astype(np.float32) / 255, (0, 0), 3)[..., None]
    base = f.astype(np.float32) * (1 - m) + clean.astype(np.float32) * m
    sh = cv2.warpAffine(cv2.GaussianBlur(alpha, (0, 0), 6), np.float32([[1, 0, 4], [0, 1, 10]]), (W, H))     # contact shadow on the coal
    base *= (1 - 0.45 * np.clip(sh - alpha, 0, 1))[..., None]
    out = base * (1 - alpha[..., None]) + layer * alpha[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    f = cv2.imread(sys.argv[1]); c = clean_plate(f); L, A = piece_layer(*f.shape[:2]); cv2.imwrite(sys.argv[2], build(f, c, L, A))
