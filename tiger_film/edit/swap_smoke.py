# Keep the man from c1_man_v3 (reversed) and take the smoke area (left of him) from c1_man_v4 (reversed).
import cv2, numpy as np, subprocess, sys
def rd(p):
    c = cv2.VideoCapture(p); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f)
    return F
A = rd('clips/c1_man_v3_rev.mp4'); B = rd('clips/c1_man_v4_rev.mp4')
H, W = A[0].shape[:2]
m = np.zeros((H, W), np.float32)
# region left of the man: stops 20 px before the ghutra/face, follows the shoulder down
poly = np.array([[0, 430], [455, 430], [455, 770], [395, 830], [350, 930], [320, 1050], [300, 1180], [0, 1180]], np.int32)
cv2.fillPoly(m, [poly], 1.0)
m = cv2.GaussianBlur(m, (0, 0), 12)[..., None]
if len(sys.argv) > 1:
    cv2.imwrite(sys.argv[1], (A[60] * (1 - m) + np.array([0, 0, 255]) * m * 0.5 + A[60] * m * 0.5).astype(np.uint8)); sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', '24',
                      '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', 'clips/c1_man_smoke.mp4'], stdin=subprocess.PIPE)
for a, b in zip(A, B):
    p.stdin.write((a * (1 - m) + b * m).round().astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
print('done', len(A))
