"""Tiger film mix: inner-thought VO A @0.4 s, narrator VO B @17.4 s, cinematic score (ducked under VO), SFX; -14 LUFS two-pass."""
import numpy as np, subprocess, json, os
K = '/home/user/canva21/tiger_film/'; sr = 48000; END = 27.6; N = int(END * sr)
def rd(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def put(buf, x, t, g=1.0, fade_in=0.01, fade_out=0.05):
    i = int(t * sr); x = x.copy() * g; fi, fo = int(fade_in * sr), int(fade_out * sr)
    if fi: x[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo: x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    n = min(len(x), N - i); buf[i:i + n] += x[:n]
db = lambda d: 10 ** (d / 20)
vo = np.zeros((N, 2), np.float32); put(vo, rd(K + 'vo/vo_a.wav'), 0.55); put(vo, rd(K + 'vo/vo_b.wav'), 17.4)
fx = np.zeros((N, 2), np.float32); A = K + 'audio/'
put(fx, rd(A + 'sfx_room.mp3'), 0.0, db(4), 0.4, 1.0)
put(fx, rd(A + 'sfx_inhale.mp3')[:int(0.95 * sr)], 0.0, db(6), 0.08, 0.25)     # the man breathes in the scent, then the first thought
put(fx, rd(A + 'sfx_whoosh.mp3'), 5.55, db(-4), 0.05, 0.4)
put(fx, rd(A + 'sfx_jungle.mp3'), 6.0, db(10), 0.6, 1.2)
put(fx, rd(A + 'sfx_growl.mp3'), 10.1, db(2), 0.05, 0.5)
put(fx, rd(A + 'sfx_box.mp3'), 19.75, db(18), 0.0, 0.2)
m = rd(A + 'music.mp3')[:N]; m = np.concatenate([m, np.zeros((N - len(m), 2), np.float32)])
hop = int(0.02 * sr); n = N // hop
e = np.array([np.sqrt((vo[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(n)])
act = np.convolve((20 * np.log10(e + 1e-9) > -40).astype(float), np.ones(15), 'same') > 0
g = np.zeros(n); cur = 0
for i in range(n): tg = 1.0 if act[i] else 0.0; cur += (0.3 if tg > cur else 0.04) * (tg - cur); g[i] = cur
duck = np.repeat(10 ** ((-9 - 9 * g) / 20), hop); duck = np.concatenate([duck, np.full(N - len(duck), duck[-1])])
tt = np.arange(N) / sr; env = duck * np.clip(tt / 0.6, 0, 1) * np.clip((END - tt) / 1.5, 0, 1)
for name, mix in [('mix_music', vo + fx + m * env[:, None]), ('mix_no_music', vo + fx)]:
    raw = A + name + '_raw.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', raw], input=mix.astype(np.float32).tobytes(), check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    f = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f, '-ar', str(sr), A + name + '.wav'], check=True); os.remove(raw); print(name, 'ok')
