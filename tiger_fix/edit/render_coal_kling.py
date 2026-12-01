"""Coal scene v9: frames 357-419 replaced by the Kling clip made from the Magnific still (real A_01 piece as reference),
only its first second (subtle melting, before Kling exaggerates the resin), slowed smoothly to the scene length."""
import cv2, numpy as np, subprocess, sys
src, kl, out = sys.argv[1:4]; A0, A1 = 357, 420
v = cv2.VideoCapture(src); W, H = int(v.get(3)), int(v.get(4)); fps = v.get(5)
k = cv2.VideoCapture(kl); KF = []
while True:
    r, f = k.read()
    if not r: break
    KF.append(f)
print('kling frames', len(KF))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
i = 0
while True:
    r, f = v.read()
    if not r: break
    if A0 <= i < A1:
        f = KF[min(int((i - A0) * (len(KF) - 1) / (A1 - A0 - 1)), len(KF) - 1)]
    p.stdin.write(f.tobytes()); i += 1
p.stdin.close(); p.wait(); print('frames', i)
