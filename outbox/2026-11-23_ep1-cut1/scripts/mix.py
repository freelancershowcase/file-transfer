"""Mix voice, SFX and music to the cut, then mux with the picture. Usage: python mix.py"""
import json, math, subprocess, numpy as np, os
EP = "/home/claude/ep1"; SR = 48000
TL = json.load(open(f"{EP}/timeline.json")); VO = {}
for v in TL["vo"]: VO.setdefault(v["id"], v)
SC = {s["name"]: s for s in TL["scenes"]}; TOTAL = TL["total"]; N = int((TOTAL + 0.5) * SR)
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
for v in TL["vo"]:
    a = load(f"{EP}/vo/tight/{v['id']}.wav")
    place(vo, a, v["t"])

# ---- sfx ----
fx = np.zeros((N, 2), np.float32)
def S(name, t, g=0.0):
    a = load(f"{EP}/sfx/{name}.wav"); pk = np.abs(a).max() + 1e-9; place(fx, a / pk * db(-6), t, db(g))
th = wt("s1a", 7) - 0.25
S("01-Fishing-reel-zip", wt("s1a", 7) - 0.05, -3)
S("02-Shelf-grab-foil", 1.7, -6)
S("03-Hook-boing", th + 0.3, -5)
S("04-Swinging-lamp-hinge", SC["S2"]["t0"] + 0.05, -6)
S("05-Case-file-title-sting", SC["S2"]["t0"] + 0.75, -2)
S("06-Foil-mirage-glint", vs("s3a"), -6)
S("09-Zing-crown-crackle", vs("s3z") - 0.2, -10)
S("07-Sun-sticker-press", vs("s4a") + 0.25, -5)
for t in (vs("s4p") - 0.25, ve("s4z") + 0.55, vs("s6p") - 0.2, vs("s9z") - 0.3, wt("s9a", 6) - 0.2):
    S("08-Rejected-names-note", t, -12)
S("08-Rejected-names-note", vs("s5b") + 1.2, -6)
S("08-Rejected-names-note", vs("s6b") + 0.6, -8)
S("09-Zing-crown-crackle", vs("s5z") - 0.2, -6)
tc2 = ve("s7a") + 0.05; tm = tc2 + 3.0; kb = ve("s7b") + 0.25
S("10-Sofa-grab-foil", SC["S7"]["t0"] + 0.15, -6)
S("11-Floret-snap", tc2 + 0.83, 0)
S("12-Sour-crystal-scatter", tc2 + 0.91, -6)
S("13-Meter-needle-stop", tm + 0.38, -3)
for k, n in enumerate(["14-Broom-knock-one", "15-Broom-knock-two", "16-Broom-knock-three"]):
    S(n, kb + 0.45 * k + 0.05, -1)

# ---- music: rebuild the 62 s cue to the new scene lengths ----
mus_src = load(f"{EP}/music/02-Buddies-Music.wav"); BEAT = 1.254
mu = np.zeros((N, 2), np.float32)
def seg(s0, s1, t, fi=0.05, fo=0.05):
    a = mus_src[int(s0 * SR):int(s1 * SR)].copy(); n = len(a)
    a[:int(fi * SR)] *= np.linspace(0, 1, int(fi * SR))[:, None]; a[n - int(fo * SR):] *= np.linspace(1, 0, int(fo * SR))[:, None]
    place(mu, a, t); return t + (s1 - s0)
seg(0.0, 4.0, 0.0, 0.01, 0.3)
t_jar = vs("s6c") - 0.1; tb = SC["S3"]["t0"] - 0.4
end = seg(6.0, 40.0, tb, 0.3, 0.08)
while end < t_jar:
    end = seg(16.03, 16.03 + 4 * BEAT, end - 0.08, 0.08, 0.08) - 0.0
fade_i = int(t_jar * SR); mu[fade_i:fade_i + int(0.5 * SR)] *= np.linspace(1, 0, int(0.5 * SR))[:, None]; mu[fade_i + int(0.5 * SR):] = 0
seg(40.0, 48.0, t_jar - 0.2, 0.4, 1.2)
need = TOTAL - SC["S8"]["t0"]; n = max(0, math.ceil((need - 8.0) / (3 * BEAT))); t = TOTAL + 0.3 - 8.0 - n * 3 * BEAT
for k in range(n): t = seg(54.0, 54.0 + 3 * BEAT, t, 0.3 if k == 0 else 0.06, 0.06) - 0.0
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
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", af, "-c:a", "pcm_s24le", f"{EP}/ep1_mix.wav"])
os.remove(tmp)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{EP}/ep1_mix.wav", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
js2 = json.loads(r[r.rindex("{"):r.rindex("}") + 1]); print("final LUFS", js2["input_i"], "TP", js2["input_tp"])
