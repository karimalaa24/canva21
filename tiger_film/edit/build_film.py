"""Tiger film builder: 9 shots (5 Kling, 3 stills with local push), short dissolves, two-line white+gold captions,
inner-thought VO (A) at 0.4 s, narrator VO (B) at 17.4 s. usage: build_film.py out.mp4 --audio mix.wav [--clean]"""
import cv2, numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
K = '/home/user/canva21/tiger_film/'; FONT = '/home/user/canva21/oud-fix5/fonts/Almarai-ExtraBold.ttf'
W, H, FPS, END = 1080, 1920, 30, 27.6
args = sys.argv[1:]; OUT = args[0]; CLEAN = '--clean' in args; AUDIO = args[args.index('--audio') + 1] if '--audio' in args else None
def ss(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def cover(im):
    h, w = im.shape[:2]; s = max(W / w, H / h); im = cv2.resize(im, (int(round(w * s)), int(round(h * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2; return im[y0:y0 + H, x0:x0 + W]
def zoom(im, s, c):
    cx, cy = c; M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
def frames(p):
    c = cv2.VideoCapture(p); fr = []
    while True:
        ok, im = c.read()
        if not ok: break
        fr.append(cover(im))
    return fr
C = {n: frames(K + 'clips/%s.mp4' % n) for n in ('c1_man_smoke_v4', 'c2_close', 'c3_forest', 'c4_tiger', 'c5_trunk', 'c6_floor')}
ST = {n: cover(cv2.imread(K + 'images/%s.png' % n)) for n in ('t06_moss_final', 't07_box_final')}
# (start, end, kind, src, a, b, zoom0, zoom1, centre)   clip: a = source start s, b = speed ; still: push
SC = [(0.0, 3.6, 'clip', 'c1_man_smoke_v4', 0.0, 0.84, 1.0, 1.04, (540, 900)),
      (3.6, 6.0, 'clip', 'c2_close', 1.6, 0.6, 1.0, 1.03, (540, 900)),
      (6.0, 8.9, 'clip', 'c3_forest', 0.0, 1.0, 1.0, 1.0, (540, 960)),
      (8.9, 11.9, 'clip', 'c4_tiger', 0.0, 1.0, 1.0, 1.0, (540, 960)),
      (11.9, 14.6, 'clip', 'c5_trunk', 0.2, 1.0, 1.0, 1.0, (540, 960)),
      (14.6, 17.4, 'clip', 'c6_floor', 0.0, 1.0, 1.0, 1.0, (540, 960)),
      (17.4, 19.6, 'clip', 'c1_man_smoke_v4', 0.6, 0.85, 1.25, 1.32, (540, 700)),
      (19.6, 22.1, 'still', 't07_box_final', 0, 0, 1.0, 1.08, (545, 1010)),
      (22.1, 23.4, 'clip', 'c3_forest', 1.6, 1.0, 1.0, 1.04, (540, 960)),          # «من قلب الغابة»
      (23.4, END, 'still', 't07_box_final', 0, 0, 1.85, 2.05, (545, 1040))]          # «لين مجلسك… اطلبه الحين»
XF = 0.25
def shot(i, t):
    s0, s1, k, n, a, b, z0, z1, c = SC[i]; u = (t - s0) / (s1 - s0); z = z0 + (z1 - z0) * ss(u)
    if k == 'clip':
        fr = C[n]; f = fr[min(int((a + (t - s0) * b) * 24), len(fr) - 1)]
    else: f = ST[n]
    return zoom(f, z, c) if abs(z - 1) > 1e-3 or c != (540, 960) else f
def base(t):
    i = max(j for j in range(len(SC)) if SC[j][0] <= t + 1e-6); f = shot(i, t).astype(np.float32)
    if i + 1 < len(SC) and t > SC[i + 1][0] - XF and SC[i + 1][0] != 6.0:      # dissolve (hard whoosh cut into the forest)
        k = ss((t - (SC[i + 1][0] - XF)) / XF); f = f * (1 - k) + shot(i + 1, SC[i + 1][0]).astype(np.float32) * k
    if t < 0.5: f *= ss(t / 0.5)                                                   # fade in
    if t > END - 0.6: f *= 1 - ss((t - (END - 0.6)) / 0.6) * 0.0
    return f
# captions
def FA(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
WT, WB, GT, GB = (250, 247, 240), (232, 226, 214), (246, 222, 168), (206, 160, 92)
def grad(word, font, ct, cb):
    l, t_, r, b = font.getbbox(word, direction='rtl', anchor='ls'); pad = 24; w_, h_ = int(r - l) + 2 * pad, b - t_ + 2 * pad
    m = Image.new('L', (w_, h_), 0); ImageDraw.Draw(m).text((pad - l, pad - t_), word, font=font, fill=255, direction='rtl', anchor='ls')
    g = np.linspace(0, 1, h_)[:, None, None]; col = (np.array(ct) * (1 - g) + np.array(cb) * g) * np.ones((h_, w_, 1))
    img = Image.fromarray(np.dstack([col, np.array(m)]).astype(np.uint8), 'RGBA')
    sh = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.75)))
    out = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); out.alpha_composite(sh, (0, 3)); out.alpha_composite(img); return np.array(out)
def paste(fr, im, cx, cy, a):
    h, w = im.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2); s = im[..., :3].astype(np.float32); al = im[..., 3:] / 255. * a
    fr[y:y + h, x:x + w] = fr[y:y + h, x:x + w] * (1 - al) + s[..., ::-1] * al
CAP = [(0.8, 1.7, None, 'وش هالريحة…؟'), (2.0, 3.75, 'مو أول مرة', 'أشم عود…'), (4.0, 5.7, 'بس هذا…', 'غير'),
       (5.95, 8.5, 'كأنها جاية', 'من مكان بعيد'), (17.6, 19.6, 'فيه ريحة…', 'توقفك'), (19.75, 22.0, 'عود التايقر', 'من بيتهوفن'),
       (22.15, 24.85, 'من قلب الغابة', 'لين مجلسك'), (25.1, END, None, 'اطلبه الحين')]
CI = []
for s0, s1, l1, l2 in CAP:
    it = []
    if l1: it.append((s0, grad(l1, FA(70), WT, WB), 360)); it.append((s0 + (s1 - s0) * 0.45, grad(l2, FA(80), GT, GB), 470))
    else: it.append((s0, grad(l2, FA(82), GT, GB), 420))
    CI.append((s0, s1, it))
def caps(fr, t):
    for s0, s1, it in CI:
        if not (s0 - 0.05 <= t <= s1): continue
        g = ss((t - s0) / 0.25) * (1 - ss((t - (s1 - 0.18)) / 0.18)) if s1 < END - 0.01 else ss((t - s0) / 0.25)
        for ton, im, y in it:
            a = ss((t - ton) / 0.25)
            if a > 0: paste(fr, im, W / 2, y + (1 - a) * 12, a * g)
if os.environ.get('SAMPLE'):
    ts = [float(v) for v in os.environ['SAMPLE'].split(',')]; tl = []
    for t in ts:
        f = base(t); caps(f, t); im = cv2.resize(np.clip(f, 0, 255).astype(np.uint8), (270, 480)); cv2.putText(im, '%.1f' % t, (6, 472), 0, 0.6, (0, 255, 255), 2); tl.append(im)
    while len(tl) % 8: tl.append(np.zeros_like(tl[0]))
    cv2.imwrite(OUT, np.vstack([np.hstack(tl[i:i + 8]) for i in range(0, len(tl), 8)])); sys.exit()
N = int(round(END * FPS))
cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
cmd += (['-i', AUDIO, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k'] if AUDIO else [])
cmd += ['-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-t', str(END), '-movflags', '+faststart', OUT]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for n in range(N):
    t = n / FPS; f = base(t)
    if not CLEAN: caps(f, t)
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('frames', N)
