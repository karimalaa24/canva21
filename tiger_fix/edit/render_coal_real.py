"""Coal scene v5: one whole real approved cut-out (A_01) on the coal, frames 357-419; per-frame clean plate keeps the moving smoke."""
import cv2, numpy as np, subprocess, sys
sys.path.insert(0, '/home/user/canva21/tiger_fix/edit'); import coal_real as cr, coal_piece as cp
src, out = sys.argv[1:3]; A0, A1 = 357, 420
v = cv2.VideoCapture(src); W, H = int(v.get(3)), int(v.get(4)); fps = v.get(5)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
C = None; i = 0; M = None
while True:
    r, f = v.read()
    if not r: break
    if A0 <= i < A1:
        if M is None:
            _, M = cr.clean_plate3(f); cp.ai_mask = lambda h, w: (M * 255).astype(np.uint8); C = cr.piece_rgba('A_01', 680, 23, 0.82, False)
        cl, _ = cr.clean_plate3(f) if False else (None, None)
        import reskin as rk
        rk_wm = rk.wood_mask; rk.wood_mask = lambda ff: M; cl, _ = cr.clean_plate3(f); rk.wood_mask = rk_wm
        f, Ab = cr.compose2(f, cl, C, 545, 952, M); f = cr.burn(f, Ab, i - A0)
    p.stdin.write(f.tobytes()); i += 1
p.stdin.close(); p.wait(); print('frames', i)
