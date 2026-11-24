"""Character voices for Zing and Pip, applied in place to vo/tight/*.wav (duration unchanged). Usage: python mascot_fx.py"""
import json, subprocess, os
V = "/home/claude/ep1/vo"; T = json.load(open(f"{V}/tight.json"))
FX = {
    # Zing: higher, smaller head, a little sour crackle
    "zing": "rubberband=pitch=1.19:formant=shifted:transients=crisp,equalizer=f=2800:t=q:w=1:g=2.5,"
            "acrusher=bits=12:mix=0.05:mode=log,alimiter=limit=0.89",
    # Pip: higher still, breathy and close, a sly little slapback
    "pip": "rubberband=pitch=1.27:formant=shifted,highshelf=f=6000:g=3,equalizer=f=500:t=q:w=1:g=-2.5,"
           "aecho=0.9:0.5:30:0.10,alimiter=limit=0.89",
}
for pid, d in T.items():
    if d["who"] not in FX: continue
    p = f"{V}/tight/{pid}.wav"; tmp = p[:-4] + "_fx.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-af", FX[d["who"]], "-ar", "48000", "-c:a", "pcm_s24le", tmp], check=True)
    os.replace(tmp, p); print(pid, d["who"])
