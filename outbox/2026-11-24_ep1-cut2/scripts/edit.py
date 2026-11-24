"""Cut 2 edit decision list: voice placement, segments and SFX cues, all from one place.
Imported by render2.py and mix2.py. Run directly to print the timeline."""
import json
EP = "/home/claude/ep1"
T = json.load(open(f"{EP}/vo/tight.json"))
VO = {}            # phrase id -> start time
SEG = []           # (name, t0, t1, params)
CUES = []          # (sfx file, time, gain dB)

def say(pid, t):
    VO[pid] = round(t, 3); return t + T[pid]["dur"]
def vs(pid): return VO[pid]
def ve(pid): return VO[pid] + T[pid]["dur"]
def wt(pid, k):
    w = T[pid]["words"]; return VO[pid] + w[min(k, len(w) - 1)][1]
def seg(name, t0, t1, **p):
    SEG.append((name, round(t0, 3), round(t1, 3), p)); return t1
def cue(name, t, g=0.0): CUES.append((name, round(t, 3), g))

ZIN, ZOUT, STR = 0.5, 0.45, 0.32
SLOTS = {1: (230, 760), 2: (850, 760), 3: (215, 1330), 4: (865, 1330), 5: (540, 1540)}
SUSPECT = (540, 1010)

# ---- hook ----
e = say("s1a", 0.15)
HOOK_DROP = wt("s1a", 7) - 0.25
cue("01-Fishing-reel-zip", wt("s1a", 7) - 0.05, -3); cue("02-Shelf-grab-foil", 1.7, -6); cue("03-Hook-boing", HOOK_DROP + 0.3, -5)
r0 = e + 0.05; seg("hook", 0, r0)
seg("reel", r0, r0 + 0.4); cue("01-Fishing-reel-zip", r0, -9)
e = say("s1b", r0 + 0.35)
snap = e + 0.25; seg("dangle", r0 + 0.4, snap)
# dangle shot becomes the suspect photo on the board
seg("to_board", snap, snap + 0.7, slot=0); cue("06-Foil-mirage-glint", snap, -8); cue("08-Rejected-names-note", snap + 0.62, -8)
INTRO = snap + 0.7
seg("intro", INTRO, INTRO + 1.4); cue("04-Swinging-lamp-hinge", INTRO - 0.1, -6); cue("05-Case-file-title-sting", INTRO + 0.2, -2)
for k in range(5): cue("08-Rejected-names-note", INTRO + 0.6 + 0.09 * k, -14)
t = seg("zin", INTRO + 1.4, INTRO + 1.4 + ZIN, slot=1, frm=None)

# ---- trick 1: shine ----
D0 = t; e = say("s3a", D0 - 0.15); cue("06-Foil-mirage-glint", vs("s3a"), -6)
e = say("s3b", e + 0.12); cue("06-Foil-mirage-glint", wt("s3b", 2), -12)
e = say("s3c", e + 0.18)
e = say("s3z", e + 0.35); cue("09-Zing-crown-crackle", vs("s3z") - 0.2, -10)
t = seg("desert", D0, e + 0.3)

def hop(k_from, k_to, t, last_scene):
    """Zoom out of slot k_from, tie its string, zoom into slot k_to."""
    a = seg("zout", t, t + ZOUT, slot=k_from, scene=last_scene)
    b = seg("string", a, a + STR, slot=k_from); cue("08-Rejected-names-note", b - 0.05, -9)
    if k_to: return seg("zin", b, b + ZIN, slot=k_to)
    return b
t = hop(1, 2, t, "desert")

# ---- trick 2: cartoon faces ----
F0 = t; e = say("s4a", F0 - 0.2)
e = say("s4b", e + 0.12)
STICKER = wt("s4b", 12) - 0.1; CHOSEN = wt("s4b", 16)
cue("07-Sun-sticker-press", STICKER + 0.12, -5)
BAG_IN = e + 0.05
e = say("s4p", BAG_IN + 0.6); cue("02-Shelf-grab-foil", BAG_IN + 0.1, -9); cue("08-Rejected-names-note", BAG_IN + 0.4, -12)
e = say("s4z", e + 0.2)
CARROT_IN = e + 0.15
e = say("s4c", CARROT_IN + 0.85); cue("08-Rejected-names-note", CARROT_IN + 0.85, -12)
t = seg("faces", F0, e + 0.4)
t = hop(2, 3, t, "faces")

# ---- trick 3: dessert names ----
N0 = t; e = say("s5a", N0 - 0.2)
e = say("s5b", e + 0.12); cue("08-Rejected-names-note", vs("s5b") + 1.2, -6)
e = say("s5z", e + 0.4); cue("09-Zing-crown-crackle", vs("s5z") - 0.2, -6)
t = seg("names", N0, e + 0.3)
t = hop(3, 4, t, "names")

# ---- trick 4: forbidden ----
B0 = t; e = say("s6a", B0 - 0.2)
e = say("s6b", e + 0.12)
STOOL_FALL = wt("s6b", 6)
cue("14-Broom-knock-one", STOOL_FALL + 0.12, -12)
LINEUP = e + 0.2
e = say("s6c", LINEUP + 0.2)
e = say("s6d", e + 0.15); cue("08-Rejected-names-note", vs("s6d") + 0.2, -8)
e = say("s6p", e + 0.35); cue("08-Rejected-names-note", vs("s6p") - 0.2, -12)
t = seg("forbidden", B0, e + 0.3)
t = hop(4, 5, t, "forbidden")

# ---- trick 5: crunch ----
C0 = t; e = say("s7a", C0 - 0.2); cue("10-Sofa-grab-foil", C0 + 0.1, -6)
TC2 = e + 0.05; TM = TC2 + 3.0
cue("11-Floret-snap", TC2 + 0.83, 0); cue("12-Sour-crystal-scatter", TC2 + 0.91, -6)
e = say("s7b", e + 0.15)
SLAM = max(TM + 0.45, wt("s7b", 11)); cue("13-Meter-needle-stop", SLAM + 0.05, -3)
KNOCK = e + 0.25
for k, n in enumerate(["14-Broom-knock-one", "15-Broom-knock-two", "16-Broom-knock-three"]): cue(n, KNOCK + 0.45 * k + 0.05, -1)
e = say("s7c", e + 2.1)
t = seg("crunch", C0, e + 0.35)

# ---- board complete, into the suspect photo, behind the scenes ----
t = hop(5, None, t, "crunch")
t = seg("complete", t, t + 0.6); cue("04-Swinging-lamp-hinge", t - 0.6, -10)
t = seg("zin", t, t + ZIN, slot=0)
S0 = t; e = say("s8a", S0 + 0.15)
e = say("s8b", e + 0.25)
t = seg("bts", S0, e + 0.3)
t = seg("flash", t, t + 0.25); cue("06-Foil-mirage-glint", t - 0.2, -8)
E0 = t; e = say("s9a", E0 + 0.3); cue("08-Rejected-names-note", wt("s9a", 6) - 0.2, -12)
e = say("s9z", e + 0.45); cue("08-Rejected-names-note", vs("s9z") - 0.3, -12)
e = say("s9p", e + 0.04)
TOTAL = seg("end", E0, e + 1.4)

MUSIC = {"groove_start": INTRO - 0.3, "quiet_start": B0 - 0.6, "end_start": S0 - 0.4}

if __name__ == "__main__":
    for s in SEG: print(f"{s[0]:10s} {s[1]:6.2f} {s[2]:6.2f}  {s[3]}")
    print("total", round(TOTAL, 2))
    json.dump({"vo": VO, "total": TOTAL, "segments": SEG, "cues": CUES}, open(f"{EP}/edit2.json", "w"), indent=1)
