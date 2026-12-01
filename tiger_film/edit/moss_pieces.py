"""Tiger film S6: 3 REAL approved Tiger cut-outs (box_masters/pieces) lying on the moss under the moonlight shaft.
Uses tiger_fix/edit/coal_real.piece_rgba (real outline, real colour + gold veins) and moonlit cool key, contact shadow."""
import cv2, numpy as np, sys
sys.path.insert(0, '/home/user/canva21/tiger_fix/edit'); import coal_real as cr
im = cv2.imread(sys.argv[1]); out = im.astype(np.float32); H, W = im.shape[:2]
cr.LMEAN, cr.WARM = 66.0, 8.0
for name, L, ang, cx, cy, flip in [('A_01', 520, 18, 640, 1840, False), ('B_04', 430, -14, 960, 1930, True), ('A_03', 380, 32, 520, 2010, False)]:
    C = cr.piece_rgba(name, L, ang, 0.72, flip); h, w = C.shape[:2]; X, Y = int(cx - w / 2), int(cy - h / 2)
    a = C[..., 3]; rgb = C[..., :3]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); rgb = rgb * (1.08 - 0.22 * yy / h)[..., None]          # moonlight from above
    rgb = rgb * np.array([1.02, 1.0, 0.97])
    reg = out[Y:Y + h, X:X + w]
    sh = cv2.warpAffine(cv2.GaussianBlur(a, (0, 0), 10), np.float32([[1, 0, 6], [0, 1, 16]]), (w, h))
    side = np.clip(cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, 6]]), (w, h)) - a, 0, 1)
    reg *= (1 - 0.6 * np.clip(sh - a, 0, 1))[..., None]
    reg[:] = reg * (1 - side[..., None]) + cv2.GaussianBlur(rgb, (0, 0), 2) * 0.35 * side[..., None]
    reg[:] = reg * (1 - a[..., None]) + rgb * a[..., None]
n = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 3
cv2.imwrite(sys.argv[2], np.clip(out + n * 0.6, 0, 255).astype(np.uint8))
