"""Cut the approved REAL Tiger piece out of oud-fix/stills/01_hook_hand.jpg (above the thumb), tapered natural lower end.
writes src/tiger_piece_rgba.png"""
import cv2, numpy as np
a = cv2.imread('/home/user/canva21/oud-fix/stills/01_hook_hand.jpg'); H, W = a.shape[:2]
hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32); f = a.astype(np.float32)
skin = (f[..., 2] > f[..., 0] + 30) & (hsv[..., 1] > 55) & (hsv[..., 2] > 120)
bg = (hsv[..., 2] < 70) & (hsv[..., 0] > 70) & (hsv[..., 0] < 110)
roi = np.zeros((H, W), np.uint8); cv2.fillPoly(roi, [np.array([[990, 780], [1250, 760], [1260, 1010], [1120, 1330], [1000, 1395], [880, 1420], [700, 1450], [640, 1400], [760, 1150], [870, 930]], np.int32)], 1)
m = (roi > 0) & ~skin & ~bg
m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
from scipy.ndimage import binary_fill_holes; m = binary_fill_holes(m).astype(np.uint8)
al = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)
x, y, w, h = cv2.boundingRect(m); rgba = np.dstack([a, (al * 255).astype(np.uint8)])[y:y + h, x:x + w]
cv2.imwrite('/home/user/canva21/tiger_fix/src/tiger_piece_rgba.png', rgba); print('piece', w, h, int(m.sum()))
