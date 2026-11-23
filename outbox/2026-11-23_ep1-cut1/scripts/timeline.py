"""Lay the phrases out in time. Usage: python timeline.py -> timeline.json"""
import json
T = json.load(open("/home/claude/ep1/vo/tight.json"))
# per scene: (lead-in seconds, [(phrase, gap_before)], tail seconds)
SC = [
 ("S1", 0.15, [("s1a", 0), ("s1b", 0.35)], 0.35),
 ("S2", 2.2, [], 0.0),
 ("S3", 0.4, [("s3a", 0), ("s3b", 0.12), ("s3c", 0.18), ("s3z", 0.35)], 0.3),
 ("S4", 0.35, [("s4a", 0), ("s4b", 0.12), ("s4p", 0.35), ("s4z", 0.2), ("s4c", 0.45)], 0.3),
 ("S5", 0.3, [("s5a", 0), ("s5b", 0.12), ("s5z", 0.4)], 0.35),
 ("S6", 0.3, [("s6a", 0), ("s6b", 0.12), ("s6c", 0.35), ("s6d", 0.15), ("s6p", 0.35)], 0.3),
 ("S7", 0.3, [("s7a", 0), ("s7b", 0.15), ("s7c", 2.1)], 0.3),
 ("S8", 0.3, [("s8a", 0), ("s8b", 0.25)], 0.25),
 ("S9", 0.3, [("s9a", 0), ("s9z", 0.45), ("s9p", 0.04)], 1.4),
]
t = 0; out = {"scenes": [], "vo": []}
for name, lead, items, tail in SC:
    s0 = t; t += lead
    for i, (pid, gap) in enumerate(items):
        t += gap; out["vo"].append({"id": pid, "t": round(t, 3), **T[pid]})
        t += T[pid]["dur"]
    t += tail; out["scenes"].append({"name": name, "t0": round(s0, 3), "t1": round(t, 3)})
    print(f"{name} {s0:6.2f} -> {t:6.2f}  ({t-s0:.2f}s)")
out["total"] = round(t, 3); json.dump(out, open("/home/claude/ep1/timeline.json", "w"), indent=1); print("total", round(t, 2))
