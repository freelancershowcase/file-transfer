"""Cut the cleaned takes into phrases using word timings. Usage: python phrases.py"""
import json, subprocess, numpy as np, os
V = "/home/claude/ep1/vo"; os.makedirs(f"{V}/phr", exist_ok=True)
T = json.load(open(f"{V}/transcript.json"))
# phrase id, take, first word, last word, caption text
P = [
 ("s1a", "01_yas_lure", 0, 9, "Let me show you how junk food luuures you in."),
 ("s1b", "01_yas_lure", 10, 13, "The bait's a vegetable."),
 ("s3a", "03_yas_shine", 0, 0, "Shine."),
 ("s3b", "03_yas_shine", 1, 9, "People liked glossy things even more after salty crackers."),
 ("s3c", "03_yas_shine", 10, 18, "One theory is that shine reminds us of water."),
 ("s3z", "03_zing_fanbase", 0, 5, "I attract a very grounded fanbase."),
 ("s4a", "04_yas_faces_carrots", 0, 1, "Cartoon faces."),
 ("s4b", "04_yas_faces_carrots", 2, 18, "Kids aged four to six said identical crackers tasted better with a famous character on the pack."),
 ("s4p", "04_pip_face", 0, 4, "Who made you the face?"),
 ("s4z", "04_zing_anatomy", 0, 2, "Anatomy, baby."),
 ("s4c", "04_yas_faces_carrots", 19, 22, "Worked less on carrots."),
 ("s5a", "05_yas_dessert", 0, 1, "Dessert names."),
 ("s5b", "05_yas_dessert", 2, 10, "More diners chose vegetables when they had indulgent names."),
 ("s5z", "05_zing_family", 0, 5, "My family name is ‘finish that’."),
 ("s6a", "06_yas_forbidden", 0, 1, "Make it forbidden."),
 ("s6b", "06_yas_forbidden", 2, 13, "Preschoolers ate more of a snack later if it had been restricted."),
 ("s6c", "06_yas_forbidden", 14, 18, "My ‘bad influence’ label, though?"),
 ("s6d", "06_yas_forbidden", 19, 21, "That part’s my theory."),
 ("s6p", "06_pip_upstairs", 0, 5, "If anyone asks, we were upstairs."),
 ("s7a", "07_yas_crunch", 0, 0, "Crunch."),
 ("s7b", "07_yas_crunch", 1, 12, "Playing bites back louder made the same chips seem crisper and fresher."),
 ("s7c", "07_yas_crunch", 13, 20, "Anything I chew can be used against me."),
 ("s8a", "08_yas_designed", 0, 2, "I designed Buddies."),
 ("s8b", "08_yas_designed", 3, 5, "The snack’s fictional."),
 ("s9a", "09_yas_buy", 0, 7, "Would you buy it with the carrot watching?"),
 ("s9z", "09_zing_follow", 0, 2, "Follow Jaz Designs"),
 ("s9p", "09_pip_follow", 3, 6, "for more design conspiracies."),
]
SR = 48000
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
out = {}
for pid, take, w0, w1, text in P:
    a = load(f"{V}/clean/{take}.wav"); W = T[take]["words"]
    start = W[w0][1] - 0.10
    nxt = W[w1 + 1][1] - 0.06 if w1 + 1 < len(W) else len(a) / SR
    hop = 480; seg = a[int(W[w1][1] * SR):int(nxt * SR)]
    env = np.array([np.sqrt(np.mean(seg[i:i + hop] ** 2)) for i in range(0, max(1, len(seg) - hop), hop)]) + 1e-9
    edb = 20 * np.log10(env); ref = 20 * np.log10(np.sqrt(np.mean(a[int(W[w0][1]*SR):int(W[w1][1]*SR)+SR//4] ** 2)) + 1e-9)
    below = edb < ref - 24; run = 0; k = None
    for i in range(int(0.15 * SR / hop), len(below)):
        run = run + 1 if below[i] else 0
        if run >= 15: k = i - 14; break
    end = W[w1][1] + (k * hop / SR if k is not None else len(seg) / SR) + 0.07
    end = min(end, nxt)
    clip = a[int(max(0, start) * SR):int(end * SR)].copy()
    f = int(0.012 * SR); clip[:f] *= np.linspace(0, 1, f); clip[-f:] *= np.linspace(1, 0, f)
    # word times relative to clip start, for captions and mouth sync
    words = [[w, round(t - start, 3)] for w, t in W[w0:w1 + 1]]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", f"{V}/phr/{pid}.wav"], input=clip.tobytes())
    out[pid] = {"take": take, "text": text, "dur": round(len(clip) / SR, 3), "words": words}
    print(f"{pid:4s} {len(clip)/SR:5.2f}s  {text}")
json.dump(out, open(f"{V}/phrases.json", "w"), indent=1)
print("total speech", round(sum(v["dur"] for v in out.values()), 1))
