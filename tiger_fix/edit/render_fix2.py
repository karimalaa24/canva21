"""v4 (material from one piece of the approved beethoven_04 Tiger heap = same pieces as the box scene): re-skin the plate's own wood piece with the real Tiger material on frames 357-419; audio copied. (box scene handled separately)"""
import cv2, numpy as np, subprocess, sys
sys.path.insert(0, '/home/user/canva21/tiger_fix/edit'); import reskin as rk, veins as vn
src, out = sys.argv[1:3]; A0, A1 = 357, 420
v = cv2.VideoCapture(src); W, H = int(v.get(3)), int(v.get(4)); fps = v.get(5)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
m = tex = None; i = 0
while True:
    r, f = v.read()
    if not r: break
    if A0 <= i < A1:
        if m is None: m = rk.wood_mask(f); ys, xs = np.where(m > 0); tex = rk.tiger_texture_heap(H, W, (xs.mean(), ys.mean()), (380, 185, 880, 320), 8.0); me = cv2.erode(m, np.ones((5, 5), np.uint8))
        f = vn.gold_veins(rk.reskin(f, m, tex, Lmean=58), me, gain=26, gold=18)
    p.stdin.write(f.tobytes()); i += 1
p.stdin.close(); p.wait(); print('frames', i)
