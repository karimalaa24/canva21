"""Box scene v6: start again from the ORIGINAL frame; the walls (green rims + their dark inner faces + the cream back wall)
are never touched. Only the AI pieces strictly inside the measured inner wall line P are removed; the back band continues
the cream back wall, the side bands continue the dark inner wall faces; the approved heap is laid with whole pieces inside P."""
import cv2, numpy as np
P = np.array([[45, 1035], [873, 1035], [1080, 1412], [1080, 1522], [123, 1586]], np.int32)   # measured: green inner edge right x=880+0.55(y-1040), left x=39+0.167(y-1080), front y=1585-0.0713(x-150)
def empty_box(f):
    H, W = f.shape[:2]; ff = f.astype(np.float32)
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [P], 1)
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cream_px = yy < 1060                                                  # back-wall lining above this straight line stays original                       # original back-wall lining stays as it is
    m = m * (~cream_px).astype(np.uint8)
    cream = np.median(ff[1040:1080, 150:750].reshape(-1, 3), 0)
    faceR = np.median(ff[1150:1200, 930:944].reshape(-1, 3), 0); faceL = np.median(ff[1460:1540, 104:113].reshape(-1, 3), 0)
    # back wall face continues down and darkens toward the floor
    t = np.clip((yy - 1035) / 140, 0, 1)
    colc = cv2.GaussianBlur(np.median(ff[1050:1060, :, :], axis=0)[None], (0, 0), 18)[0]   # lining colour of each column at the line, smoothed
    back = colc[None, :, :] * (1.0 - 0.5 * np.clip((yy - 1062) / 110, 0, 1))[..., None]
    # side faces: dark leather in shadow, blended in near the side lines
    xr = 873 + (yy - 1035) * 0.55; xl = 45 + (yy - 1035) * 0.167
    wr = np.clip(1.4 - (xr - xx) / 40, 0, 1)[..., None]; wl = np.clip(1.4 - (xx - xl) / 40, 0, 1)[..., None]
    floor = np.array([18, 20, 24.])[None, None, :] * np.ones((H, W, 1))
    fill = floor * (1 - t[..., None]) + back * t[..., None] * 0 + floor * 0
    fill = np.where((yy < 1175)[..., None], back, floor)
    sh = np.array([24, 32, 27.]); fill = fill * (1 - wr) + sh * wr; fill = fill * (1 - wl) + sh * wl
    fill += cv2.GaussianBlur(np.random.default_rng(1).normal(0, 2.0, (H, W)).astype(np.float32), (0, 0), 0.8)[..., None]
    A = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)[..., None]
    return np.clip(ff * (1 - A) + fill * A, 0, 255).astype(np.uint8), m
