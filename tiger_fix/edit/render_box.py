"""Box scene (frames 660-701, 22.0-23.4 s, slow push-in): the AI heap is replaced by the approved real Tiger heap
(box_masters beethoven_04, placed on frame 660), carried to every frame by a homography tracked on the rigid box/lid
(heap + caption excluded), then the burned-in caption is put back on top. Free, local."""
import cv2, numpy as np, subprocess, sys
src, out = sys.argv[1:3]; A0, A1 = 660, 702
f0 = cv2.imread('/home/user/canva21/tiger_fix/src/box_f660.png'); F = cv2.imread('/home/user/canva21/tiger_fix/src/box_f660_filled_v6.png')
H, W = f0.shape[:2]
heap = (np.abs(F.astype(int) - f0.astype(int)).sum(2) > 6).astype(np.uint8); heap[:995] = 0
heap = cv2.morphologyEx(heap, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
sys.path.insert(0, '/home/user/canva21/tiger_fix/edit'); import box_relay as br; qm = np.zeros((H, W), np.uint8); cv2.fillPoly(qm, [br.P], 1)
heap = np.maximum(heap, qm)
excl = cv2.dilate(heap, np.ones((25, 25), np.uint8)); excl[1250:1420, :] = 1
g0 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY); sift = cv2.SIFT_create(3000); k0, d0 = sift.detectAndCompute(g0, (1 - excl) * 255)
def caption_mask(f):
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); m = ((hsv[..., 2] > 200) & (hsv[..., 1] < 45)).astype(np.uint8); band = np.zeros_like(m); band[1270:1400, 150:930] = 1
    m = cv2.dilate(m * band, np.ones((5, 5), np.uint8)); return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)
v = cv2.VideoCapture(src); fps = v.get(5)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
bf = cv2.BFMatcher(); i = 0; Hs = []
while True:
    r, f = v.read()
    if not r: break
    if A0 <= i < A1:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); k1, d1 = sift.detectAndCompute(g, None)
        mt = [a for a, b in bf.knnMatch(d0, d1, k=2) if a.distance < 0.7 * b.distance]
        Hk, inl = cv2.findHomography(np.float32([k0[a.queryIdx].pt for a in mt]), np.float32([k1[a.trainIdx].pt for a in mt]), cv2.RANSAC, 2.0)
        Hs.append(Hk)
        Fw = cv2.warpPerspective(F, Hk, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32)
        A = cv2.GaussianBlur(cv2.warpPerspective(heap.astype(np.float32), Hk, (W, H)), (0, 0), 1.2)[..., None]
        o = f.astype(np.float32) * (1 - A) + Fw * A
        C = caption_mask(f)[..., None]; o = o * (1 - C) + f.astype(np.float32) * C
        f = np.clip(o, 0, 255).astype(np.uint8)
        if (i - A0) % 10 == 0: print(i, len(mt), int(inl.sum()), np.round(Hk[0, 0], 4)); sys.stdout.flush()
    p.stdin.write(f.tobytes()); i += 1
p.stdin.close(); p.wait(); print('frames', i)
