"""Shorten long pauses inside phrases and speed delivery slightly, keeping word times in sync.
Usage: python tighten.py  -> vo/tight/*.wav and vo/tight.json"""
import json, subprocess, numpy as np, os
V = "/home/claude/ep1/vo"; os.makedirs(f"{V}/tight", exist_ok=True)
P = json.load(open(f"{V}/phrases.json")); SR = 48000
TEMPO = {"yas": 1.15, "zing": 1.06, "pip": 1.06}
MAXGAP, KEEP = 0.28, 0.16
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).copy()
out = {}
for pid, d in P.items():
    a = load(f"{V}/phr/{pid}.wav"); hop = 240
    env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)]) + 1e-9
    edb = 20 * np.log10(env); thr = np.percentile(edb, 95) - 30; sil = edb < thr
    # silent runs longer than MAXGAP, away from the clip edges
    cuts, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]: j += 1
            s, e = i * hop / SR, j * hop / SR
            if e - s > MAXGAP and s > 0.15 and e < len(a) / SR - 0.15:
                mid = (s + e) / 2; cuts.append((mid - KEEP / 2 + (e - s - KEEP) * 0, s + KEEP / 2, e - KEEP / 2))
            i = j
        else: i += 1
    pieces, last, removed = [], 0, []
    for _, cs, ce in cuts:
        pieces.append(a[int(last * SR):int(cs * SR)]); removed.append((cs, ce)); last = ce
    pieces.append(a[int(last * SR):])
    # 10 ms crossfades at each join
    f = int(0.01 * SR); b = pieces[0]
    for p in pieces[1:]:
        if len(b) > f and len(p) > f:
            x = b[-f:] * np.linspace(1, 0, f) + p[:f] * np.linspace(0, 1, f); b = np.concatenate([b[:-f], x, p[f:]])
        else: b = np.concatenate([b, p])
    def remap(t):
        sh = sum(ce - cs for cs, ce in removed if ce <= t) + sum(t - cs for cs, ce in removed if cs < t < ce)
        return t - sh
    who = "zing" if "zing" in d["take"] else "pip" if "pip" in d["take"] else "yas"; k = TEMPO[who]
    tmp = f"{V}/tight/_{pid}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", tmp], input=b.astype(np.float32).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"atempo={k}", "-c:a", "pcm_s24le", f"{V}/tight/{pid}.wav"]); os.remove(tmp)
    dur = len(b) / SR / k
    out[pid] = {**d, "who": who, "dur": round(dur, 3), "words": [[w, round(remap(t) / k, 3)] for w, t in d["words"]]}
    print(f"{pid:4s} {d['dur']:5.2f} -> {dur:5.2f}s  cuts {len(removed)}")
json.dump(out, open(f"{V}/tight.json", "w"), indent=1)
print("total", round(sum(v["dur"] for k, v in out.items() if k != "s9p"), 1))
