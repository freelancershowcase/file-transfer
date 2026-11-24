"""Mix voice, SFX and music to the cut, then mux with the picture. Usage: python mix.py"""
import json, math, subprocess, numpy as np, os
EP = "/home/claude/ep1"; SR = 48000
import sys; sys.path.insert(0, EP); import edit as E
TOTAL = E.TOTAL; N = int((TOTAL + 0.5) * SR)
def vs(i): return VO[i]["t"]
def ve(i): return VO[i]["t"] + VO[i]["dur"]
def wt(i, k): return VO[i]["t"] + VO[i]["words"][k][1]
def load(p, ch=2, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, ch).copy()
def place(bus, a, t, g=1.0):
    i = int(round(t * SR))
    if i < 0: a = a[-i:]; i = 0
    n = min(len(a), len(bus) - i)
    if n > 0: bus[i:i + n] += a[:n] * g
db = lambda x: 10 ** (x / 20)

# ---- voice ----
vo = np.zeros((N, 2), np.float32)
for pid, t in E.VO.items(): place(vo, load(f"{EP}/vo/tight/{pid}.wav"), t)
# ---- sfx ----
fx = np.zeros((N, 2), np.float32)
for name, t, g in E.CUES:
    a = load(f"{EP}/sfx/{name}.wav"); pk = np.abs(a).max() + 1e-9; place(fx, a / pk * db(-6), t, db(g))
# ---- music ----
mus_src = load(f"{EP}/music/02-Buddies-Music.wav"); BEAT = 1.254
mu = np.zeros((N, 2), np.float32)
def seg(s0, s1, t, fi=0.05, fo=0.05):
    a = mus_src[int(s0 * SR):int(s1 * SR)].copy(); n = len(a)
    a[:int(fi * SR)] *= np.linspace(0, 1, int(fi * SR))[:, None]; a[n - int(fo * SR):] *= np.linspace(1, 0, int(fo * SR))[:, None]
    place(mu, a, t); return t + (s1 - s0)
M = E.MUSIC
seg(0.0, 4.0, 0.0, 0.01, 0.4)
end = seg(6.0, 40.0, M["groove_start"], 0.3, 0.08)
while end < M["quiet_start"]: end = seg(16.03, 16.03 + 4 * BEAT, end - 0.08, 0.08, 0.08)
q = int(M["quiet_start"] * SR); mu[q:q + int(0.6 * SR)] *= np.linspace(1, 0, int(0.6 * SR))[:, None]; mu[q + int(0.6 * SR):] = 0
seg(40.0, 48.0, M["quiet_start"] - 0.2, 0.5, 1.5)
need = TOTAL - M["end_start"]; n = max(0, math.ceil((need - 8.0) / (3 * BEAT))); t = TOTAL + 0.3 - 8.0 - n * 3 * BEAT
for k in range(n): t = seg(54.0, 54.0 + 3 * BEAT, t, 0.4 if k == 0 else 0.06, 0.06)
seg(54.0, 62.0, t, 0.06, 1.0)

# duck music under the voice
env = np.abs(vo).max(1); k = int(0.02 * SR)
env = np.convolve(env, np.ones(k) / k, "same"); rel = int(0.35 * SR)
# simple attack/release follower on a decimated envelope
dec = 240; e = env[::dec]; f = np.zeros_like(e); a_c, r_c = 0.5, math.exp(-dec / rel)
for i in range(len(e)):
    f[i] = max(e[i], f[i - 1] * r_c) if i else e[i]
g = 1 - 0.62 * np.clip(f / 0.05, 0, 1)
gain = np.repeat(g, dec)[:N, None]
mix = vo * db(0) + fx * db(-4) + mu * db(-7) * gain
tmp = f"{EP}/_mix.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", tmp], input=mix.astype(np.float32).tobytes())
# two-pass loudness normalisation to -14 LUFS, -1.5 dBTP
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", af, "-c:a", "pcm_s24le", f"{EP}/ep1_mix2.wav"])
os.remove(tmp)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{EP}/ep1_mix2.wav", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
js2 = json.loads(r[r.rindex("{"):r.rindex("}") + 1]); print("final LUFS", js2["input_i"], "TP", js2["input_tp"])
