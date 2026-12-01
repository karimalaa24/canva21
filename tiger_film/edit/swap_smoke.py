# Keep the man from MAN (default c1_man_v3 reversed) and take the smoke area (left of him) from c1_man_v4 (reversed).
import cv2, numpy as np, subprocess, sys, os
MAN = os.environ.get('MAN', 'clips/c1_man_v3_rev.mp4'); OUT = os.environ.get('OUT', 'clips/c1_man_smoke.mp4')
def rd(p):
    c = cv2.VideoCapture(p); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f)
    return F
A = rd(MAN); B = rd('clips/c1_man_v4_rev.mp4')
H, W = A[0].shape[:2]
m = np.zeros((H, W), np.float32)
# region left of the man: stops 20 px before the ghutra/face, follows the shoulder down
poly = np.array([[0, 430], [455, 430], [455, 770], [395, 830], [350, 930], [320, 1050], [300, 1180], [0, 1180]], np.int32)
cv2.fillPoly(m, [poly], 1.0)
m = cv2.GaussianBlur(m, (0, 0), 12)[..., None]
# early frames: widen to just left of the beard to clear the start-image wisp near the chin (WIDE=1)
m2 = m[..., 0].copy(); m2b = np.zeros((H, W), np.float32)
cv2.fillPoly(m2b, [np.array([[440, 640], [508, 640], [508, 840], [440, 840]], np.int32)], 1.0)
m2 = np.maximum(m2, cv2.GaussianBlur(m2b, (0, 0), 7))[..., None]
WIDE = os.environ.get('WIDE') == '1'
def mask_at(i):
    if not WIDE: return m
    k = min(max((i - 22) / 10, 0), 1)
    return m2 * (1 - k) + m * k
if len(sys.argv) > 1:
    cv2.imwrite(sys.argv[1], (A[60] * (1 - m) + np.array([0, 0, 255]) * m * 0.5 + A[60] * m * 0.5).astype(np.uint8)); sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', '24',
                      '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for i, (a, b) in enumerate(zip(A, B)):
    mm = mask_at(i)
    p.stdin.write((a * (1 - mm) + b * mm).round().astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
print('done', len(A))
