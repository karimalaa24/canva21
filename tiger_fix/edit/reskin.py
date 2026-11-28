"""Tiger fix v2: keep the plate's own wood piece (natural shape, lighting, contact with the coal) and re-skin it with the REAL
Tiger material from the approved piece (oud-fix/stills/01_hook_hand.jpg): its colour, purple resin patches and grain are
warped along the plate piece's axis; the plate's own shading (coal glow, ridges, shadows) is kept. Free, local."""
import cv2, numpy as np, json
TARGET = json.load(open('/home/user/canva21/.claude/skills/product-ad-fidelity/assets/box_masters/target.json'))
from scipy.ndimage import binary_fill_holes
def wood_mask(f):
    H, W = f.shape[:2]; lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32); hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32)
    roi = np.zeros((H, W), np.uint8)
    cv2.fillPoly(roi, [np.array([[190, 1095], [250, 1030], [360, 958], [470, 902], [560, 855], [650, 806], [740, 792], [868, 784], [890, 815], [846, 868],
                                 [810, 906], [780, 950], [710, 1000], [630, 1050], [570, 1072], [455, 1114], [398, 1116], [326, 1104], [248, 1104]], np.int32)], 1)
    w = (roi > 0) & (lab[..., 2] > 134) & (hsv[..., 1] > 40) & ~((hsv[..., 0] < 12) & (hsv[..., 1] > 150))
    w = cv2.morphologyEx(w.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8)); w = cv2.morphologyEx(w, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, l, st, _ = cv2.connectedComponentsWithStats(w); w = (l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    return cv2.dilate(binary_fill_holes(w).astype(np.uint8), np.ones((3, 3), np.uint8))
def tiger_texture(H, W, center, ang_dst=23.0, sx=0.92, sy=0.58):
    a = cv2.imread('/home/user/canva21/oud-fix/stills/01_hook_hand.jpg'); hs = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32); f = a.astype(np.float32)
    skin = (f[..., 2] > f[..., 0] + 30) & (hs[..., 1] > 55) & (hs[..., 2] > 120); bg = (hs[..., 2] < 70) & (hs[..., 0] > 70) & (hs[..., 0] < 110)
    roi = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(roi, [np.array([[990, 780], [1250, 760], [1260, 1010], [1120, 1330], [1000, 1395], [880, 1420], [700, 1450], [640, 1400], [760, 1150], [870, 930]], np.int32)], 1)
    m = ((roi > 0) & ~skin & ~bg).astype(np.uint8)
    tex = cv2.inpaint(a, ((1 - m) * 255).astype(np.uint8), 15, cv2.INPAINT_TELEA)      # extend the real material past the fingers
    c0 = np.float32([1000, 1110])
    # source axis 53 deg up-right -> horizontal -> anisotropic scale -> destination axis ang_dst up-right
    R1 = cv2.getRotationMatrix2D(tuple(c0), -53, 1.0); R1 = np.vstack([R1, [0, 0, 1]])
    S = np.float32([[sx, 0, 0], [0, sy, 0], [0, 0, 1]]); T0 = np.float32([[1, 0, -c0[0]], [0, 1, -c0[1]], [0, 0, 1]])
    th = np.deg2rad(ang_dst); R2 = np.float32([[np.cos(th), np.sin(th), 0], [-np.sin(th), np.cos(th), 0], [0, 0, 1]])
    T1 = np.float32([[1, 0, center[0]], [0, 1, center[1]], [0, 0, 1]])
    M = (T1 @ R2 @ S @ T0 @ R1)[:2]
    return cv2.warpAffine(tex, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def reskin(f, mask, tex, Lmean=66.0):
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32); tl = cv2.cvtColor(tex, cv2.COLOR_BGR2LAB).astype(np.float32)
    m = mask > 0; L = lab[..., 0]
    lo = cv2.GaussianBlur(L, (0, 0), 22); shade = lo / (lo[m].mean() + 1e-3)                     # coal glow / light falloff of the plate
    ridge = np.clip(L / (cv2.GaussianBlur(L, (0, 0), 4) + 1e-3), 0.6, 1.5) ** 0.6                # 3D ridges / cracks of the plate piece
    tL = tl[..., 0]; tL = (tL - tL[m].mean()) / (tL[m].std() + 1e-3) * 27 + Lmean
    out = lab.copy(); out[..., 0] = np.clip(tL * shade * ridge, 0, 255)
    warm = np.clip((lab[..., 1] - 128) - (tl[..., 1] - 128), 0, 25) * 0.35                          # keep a little of the coal's warm bounce
    if TARGET:   # approved Tiger colour model (box_masters target.json, same mapping the approved heaps use)
        Lo = out[..., 0]; da = tl[..., 1] - tl[..., 1][m].mean(); db = tl[..., 2] - tl[..., 2][m].mean()
        out[..., 1] = TARGET['a_of_L'][0] * Lo + TARGET['a_of_L'][1] + da * 0.6 + warm
        out[..., 2] = TARGET['b_of_L'][0] * Lo + TARGET['b_of_L'][1] + db * 0.6 + warm * 0.5
    else:
        out[..., 1] = tl[..., 1] + warm; out[..., 2] = tl[..., 2] + 3 + warm * 0.5
    rgb = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    rgb = rgb + 0.35 * (rgb - cv2.GaussianBlur(rgb, (0, 0), 1.5))
    A = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)[..., None]
    return np.clip(f.astype(np.float32) * (1 - A) + rgb * A, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    import sys
    f = cv2.imread(sys.argv[1]); m = wood_mask(f); ys, xs = np.where(m > 0)
    tex = tiger_texture(*f.shape[:2], (xs.mean(), ys.mean())); cv2.imwrite(sys.argv[2], reskin(f, m, tex))

def tiger_texture_real(H, W, center, name='A_01', length=760, ang_src=None, ang_dst=23.0, sy=1.0):
    """material from one of the 10 APPROVED REAL Tiger cut-outs (box_masters/pieces): extended past its outline, aligned to the plate piece"""
    p = cv2.imread('/home/user/canva21/.claude/skills/product-ad-fidelity/assets/box_masters/pieces/%s.png' % name, -1)
    a = p[..., 3]; hs = cv2.cvtColor(p[..., :3], cv2.COLOR_BGR2HSV)
    good = ((a > 200) & ~((hs[..., 2] > 160) & (hs[..., 1] < 70))).astype(np.uint8); good = cv2.erode(good, np.ones((5, 5), np.uint8))
    big = cv2.copyMakeBorder(p[..., :3], 60, 60, 60, 60, cv2.BORDER_REPLICATE); gm = cv2.copyMakeBorder(good, 60, 60, 60, 60, cv2.BORDER_CONSTANT, value=0)
    tex = cv2.inpaint(big, ((1 - gm) * 255).astype(np.uint8), 9, cv2.INPAINT_TELEA)
    ys, xs = np.where(gm > 0); pts = np.float32(np.column_stack([xs, ys]))
    (cx, cy), (rw, rh), rang = cv2.minAreaRect(pts)
    if ang_src is None:
        ang_src = rang if rw >= rh else rang + 90                    # long axis angle (image coords, deg, clockwise positive)
    Lsrc = max(rw, rh); s = length / Lsrc
    th = np.deg2rad(-ang_src); R1 = np.float32([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]])
    S = np.float32([[s, 0, 0], [0, s * sy, 0], [0, 0, 1]]); T0 = np.float32([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]])
    th2 = np.deg2rad(-ang_dst); R2 = np.float32([[np.cos(th2), -np.sin(th2), 0], [np.sin(th2), np.cos(th2), 0], [0, 0, 1]])
    T1 = np.float32([[1, 0, center[0]], [0, 1, center[1]], [0, 0, 1]])
    M = (T1 @ R2 @ S @ R1 @ T0)[:2]
    return cv2.warpAffine(tex, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def tiger_texture_heap(H, W, center, box=(380, 185, 880, 320), ang_src=8.0, ang_dst=23.0, length=780, width=230):
    """material from ONE piece of the APPROVED Tiger heap (box_masters beethoven_04 = the heap used in the box scene)"""
    a = cv2.imread('/home/user/canva21/.claude/skills/product-ad-fidelity/assets/box_masters/beethoven_04.png', -1)[..., :3]
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sx = length / (x1 - x0); sy = width / (y1 - y0)
    th = np.deg2rad(-ang_src); R1 = np.float32([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]])
    S = np.float32([[sx, 0, 0], [0, sy, 0], [0, 0, 1]]); T0 = np.float32([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]])
    th2 = np.deg2rad(-ang_dst); R2 = np.float32([[np.cos(th2), -np.sin(th2), 0], [np.sin(th2), np.cos(th2), 0], [0, 0, 1]])
    T1 = np.float32([[1, 0, center[0]], [0, 1, center[1]], [0, 0, 1]])
    M = (T1 @ R2 @ S @ R1 @ T0)[:2]
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
