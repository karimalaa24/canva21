"""Colour-match the freshly placed approved heap to the client-approved look, remove the master's light lining fringe/strip
(walls here are dark leather, not cream), gold veins, soft contact shadow. usage: finish_heap.py placed.png empty.png out.png"""
import cv2, numpy as np, sys
sys.path.insert(0, '/home/user/canva21/tiger_fix/edit'); import veins as vn
new, emp, outp = cv2.imread(sys.argv[1]), cv2.imread(sys.argv[2]), sys.argv[3]
old = cv2.imread('/home/user/canva21/tiger_fix/src/box_f660_filled.png'); f0 = cv2.imread('/home/user/canva21/tiger_fix/src/box_f660.png')
mo = (np.abs(old.astype(int) - f0.astype(int)).sum(2) > 6); lo = cv2.cvtColor(old, cv2.COLOR_BGR2LAB).astype(np.float32)
mn = (np.abs(new.astype(int) - emp.astype(int)).sum(2) > 6)
labn = cv2.cvtColor(new, cv2.COLOR_BGR2LAB).astype(np.float32); hs = cv2.cvtColor(new, cv2.COLOR_BGR2HSV).astype(np.float32)
fr = mn & (labn[..., 0] > 80) & (hs[..., 1] < 85)
fr = cv2.morphologyEx(fr.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); fr = cv2.dilate(fr, np.ones((3, 3), np.uint8)) > 0
fr &= cv2.dilate((~mn).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0          # only along the heap outline (no holes inside the heap)
wood = mn & ~fr; ln = labn.copy()
for c in range(3):
    a = ln[..., c][wood]; b = lo[..., c][mo]; ln[..., c][wood] = (a - a.mean()) / (a.std() + 1e-3) * b.std() + b.mean()
o = cv2.cvtColor(np.clip(ln, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
o = vn.gold_veins(o, cv2.erode(wood.astype(np.uint8), np.ones((3, 3), np.uint8)), gain=26, gold=18, rad=8).astype(np.float32)
e = emp.astype(np.float32); o[fr] = e[fr]
sh = cv2.GaussianBlur(wood.astype(np.float32), (0, 0), 7); bg = ~wood
o[bg] *= (1 - 0.5 * np.clip(sh[bg] * 1.6, 0, 1))[:, None]
cv2.imwrite(outp, np.clip(o, 0, 255).astype(np.uint8)); print('fringe px', int(fr.sum()))
