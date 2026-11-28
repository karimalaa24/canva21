"""Re-encode the client video with frames 357-419 (11.9-14.0 s, oud on the coal) replaced by the real Tiger piece; audio copied."""
import cv2, numpy as np, subprocess, sys
sys.path.insert(0, '/home/user/canva21/tiger_fix/edit'); import coal_piece as cp
src, out = sys.argv[1:3]; A0, A1 = 357, 420
v = cv2.VideoCapture(src); W, H = int(v.get(3)), int(v.get(4)); fps = v.get(5)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
clean = layer = alpha = None; i = 0
while True:
    r, f = v.read()
    if not r: break
    if A0 <= i < A1:
        if clean is None: clean = cp.clean_plate(f); layer, alpha = cp.piece_layer(H, W)
        f = cp.build(f, clean, layer, alpha)
    p.stdin.write(f.tobytes()); i += 1
p.stdin.close(); p.wait(); print('frames', i)
