"""Render Design conspiracies? ep 1. Usage: python render.py [preview|final] [t0 t1]
preview: 540x960 frames for checking. final: 1080x1920 mp4 (picture only, audio is mixed by mix.py)."""
import json, math, os, sys, glob, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EP = "/home/claude/ep1"; REN = "/home/claude/sets/final"; FPS = 24; W, H = 1080, 1920
MODE = sys.argv[1] if len(sys.argv) > 1 else "preview"
TL = json.load(open(f"{EP}/timeline.json")); VO = {}
for v in TL["vo"]: VO.setdefault(v["id"], v)
SC = {s["name"]: s for s in TL["scenes"]}; TOTAL = TL["total"]
INK, FROST, AUB, LIME, BERRY, HAZ = "#1C1622", "#F3EFE6", "#2A1238", "#CCFF00", "#FF0F7B", "#FFC400"
FONT = "/root/.fonts/Gabarito-VF.ttf"

def vs(i): return VO[i]["t"]
def ve(i): return VO[i]["t"] + VO[i]["dur"]
def wt(i, k): return VO[i]["t"] + VO[i]["words"][min(k, len(VO[i]["words"]) - 1)][1]
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def out_back(x, s=1.7): x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, x): return a + (b - a) * x
def font(size, wt=800):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f

@functools.lru_cache(maxsize=None)
def img(path):
    return Image.open(path).convert("RGBA")
def A(name): return img(f"{EP}/claude-assets/{name}.png")
def CUT(name): return img(f"{EP}/cutouts-clean/{name}.png")
def LAY(name): return img(f"{EP}/layers/{name}.png")
def RENDER(name): return img(f"{REN}/{name}.png")

@functools.lru_cache(maxsize=4096)
def scaled(path_key, w, rot=0.0):
    im = img(path_key)
    h = max(1, round(im.height * w / im.width)); im = im.resize((max(1, round(w)), h), Image.LANCZOS)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    return im
def keyof(kind, name):
    return {"A": f"{EP}/claude-assets/{name}.png", "CUT": f"{EP}/cutouts-clean/{name}.png",
            "LAY": f"{EP}/layers/{name}.png", "R": f"{REN}/{name}.png"}[kind]
def put(c, kind, name, cx, cy, w, rot=0.0, alpha=1.0):
    if w < 2: return
    im = scaled(keyof(kind, name), int(round(w / 2) * 2), round(rot, 1))
    if alpha < 1:
        im = im.copy(); a = im.getchannel("A").point(lambda v: int(v * alpha)); im.putalpha(a)
    c.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))
def put_im(c, im, cx, cy):
    c.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))
def put_pivot(c, im, piv, dest, ang):
    """Rotate im by ang degrees about its pixel piv, placing piv at dest."""
    pad = int(math.hypot(im.width, im.height)); big = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    big.alpha_composite(im, (pad - int(piv[0]), pad - int(piv[1])))
    big = big.rotate(ang, Image.BICUBIC, center=(pad, pad))
    bb = big.getbbox()
    if not bb: return
    crop = big.crop(bb); c.alpha_composite(crop, (int(dest[0] - pad + bb[0]), int(dest[1] - pad + bb[1])))
def bg(col=AUB): return Image.new("RGBA", (W, H), col)
def camera(c, s, cx=540, cy=960):
    """Zoom the finished frame by s around (cx, cy)."""
    if abs(s - 1) < 1e-3: return c
    cw, ch = W / s, H / s; x0 = clamp(cx - cw / 2, 0, W - cw); y0 = clamp(cy - ch / 2, 0, H - ch)
    return c.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
def pop(t, t0, d=0.22):
    if t < t0: return 0.0
    x = (t - t0) / d; return out_back(x, 2.2) if x < 1 else 1.0

# ---------- video sources ----------
@functools.lru_cache(maxsize=256)
def frame(clip, i):
    fs = FR[clip]; i = int(clamp(i, 0, len(fs) - 1)); return Image.open(fs[i]).convert("RGBA")
FR = {os.path.basename(d): sorted(glob.glob(d + "/*.*")) for d in glob.glob(f"{EP}/frames/*")}
def clip_at(clip, lt, mode="hold"):
    n = len(FR[clip]); i = int(lt * FPS)
    if mode == "pingpong":
        p = 2 * (n - 1); i = i % p; i = i if i < n else p - i
    return frame(clip, max(0, min(n - 1, i)))
def mascot(c, clip, t, t_show, t_play, cx, cy, w, t_hide=None, mode="pingpong"):
    s = pop(t, t_show)
    if t_hide is not None and t > t_hide: s = 1 - out_cubic((t - t_hide) / 0.15)
    if s <= 0.01: return
    fr = clip_at(clip, max(0.0, t - t_play), mode)
    ww = w * s; im = fr.resize((max(2, int(ww)), max(2, int(fr.height * ww / fr.width))), Image.BILINEAR)
    put_im(c, im, cx, cy + (1 - s) * 40)

# ---------- generated layers ----------
def svg_png(svg, w, h):
    p = f"/tmp/_l_{abs(hash(svg))}.svg"; open(p, "w").write(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'>{svg}</svg>")
    subprocess.run(["rsvg-convert", p, "-o", p[:-4] + ".png"], check=True); return Image.open(p[:-4] + ".png").convert("RGBA")
def make_layers():
    out = f"{EP}/layers"
    note = (f"<g transform='translate(10,20)'><rect width='290' height='190' fill='#F6E7A8' stroke='{INK}' stroke-width='4'/>"
            + "".join(f"<text x='22' y='{58 + i*40}' font-family='Gabarito' font-weight='700' font-size='32' fill='{INK}'>{l}</text>" for i, l in enumerate(["one count", "of", "stalking"]))
            + f"<circle cx='145' cy='8' r='11' fill='{BERRY}' stroke='{INK}' stroke-width='4'/></g>")
    svg_png(note, 320, 230).save(f"{out}/note-stalking.png")
    ceil = (f"<rect width='1080' height='150' fill='#3A1F4C' stroke='{INK}' stroke-width='8'/>"
            f"<path d='M800 150 l20 -40 l-30 -30 l40 -40 M930 150 l-15 -50 l35 -25 l-10 -50 M862 150 l0 -30' stroke='{INK}' stroke-width='6' fill='none'/>")
    svg_png(ceil, 1080, 156).save(f"{out}/ceiling-right.png")
    prompt = (f"<g transform='rotate(-2 480 110)'><rect x='20' y='20' width='920' height='170' fill='{HAZ}' stroke='{INK}' stroke-width='7'/>"
              f"<text x='480' y='95' text-anchor='middle' font-family='Gabarito' font-weight='900' font-size='54' fill='{INK}'>Conspiracy or real preference?</text>"
              f"<text x='480' y='160' text-anchor='middle' font-family='Gabarito' font-weight='700' font-size='40' fill='{INK}'>Vote in the comments</text></g>")
    svg_png(prompt, 960, 220).save(f"{out}/vote-prompt.png")
    stool = (f"<path d='M70 70 L300 30 M70 250 L300 290 M70 160 L300 160 M210 50 L210 270' stroke='{INK}' stroke-width='16' fill='none' stroke-linecap='round'/>"
             f"<rect x='20' y='20' width='60' height='280' rx='8' fill='{BERRY}' stroke='{INK}' stroke-width='7'/>")
    svg_png(stool, 320, 320).save(f"{out}/stool-side.png")
    line = f"<line x1='6' y1='0' x2='6' y2='900' stroke='{INK}' stroke-width='6'/>"
    svg_png(line, 12, 900).save(f"{out}/fishing-line.png")
make_layers()

# ---------- captions ----------
SPK = {"yas": (INK, FROST), "zing": (LIME, INK), "pip": (BERRY, FROST), "duo": (INK, FROST)}
def chunks_for(v):
    toks = v["text"].split(); words = v["words"]; n, m = len(toks), len(words)
    times = [v["t"] + words[min(m - 1, round(i * (m - 1) / max(1, n - 1)))][1] for i in range(n)]
    out, cur, t0 = [], [], None
    for i, tk in enumerate(toks):
        if not cur: t0 = times[i]
        cur.append(tk)
        if len(cur) >= 4 or len(" ".join(cur)) >= 20 or tk[-1] in ".?,:" or i == n - 1:
            out.append([" ".join(cur), t0]); cur = []
    res = []
    for j, (txt, t0) in enumerate(out):
        t1 = out[j + 1][1] if j + 1 < len(out) else v["t"] + v["dur"] + 0.15
        res.append((txt, t0, t1))
    return res
CAPS = []
for v in TL["vo"]:
    who = v["who"]
    CAPS += [(txt, a, b, who) for txt, a, b in chunks_for(v)]
@functools.lru_cache(maxsize=None)
def cap_img(txt, who):
    f = font(60, 800); boxc, txtc = SPK[who]
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10))); bb = d.textbbox((0, 0), txt, font=f)
    w, h = bb[2] - bb[0] + 56, 92; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=boxc, outline=INK, width=4)
    d.text((w / 2, h / 2 + 2), txt, font=f, fill=txtc, anchor="mm"); return im
def captions(c, t, cy):
    for txt, a, b, who in CAPS:
        if a <= t < b:
            im = cap_img(txt, who); s = 0.9 + 0.1 * out_cubic((t - a) / 0.08)
            if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
            put_im(c, im, 540, cy)

# ---------- scenes ----------
def S1(t):
    tb = vs("s1b") - 0.05
    if t < tb:
        c = frame("C1-shelf-grab", int(t * FPS)).copy(); put(c, "LAY", "shelf-price-tag", 300, 1500, 420)
        th = wt("s1a", 7) - 0.25
        if t >= th:
            x = (t - th) / 0.32; y = lerp(-560, -40, out_back(x, 1.4))
            ang = 5 * math.exp(-(t - th) * 1.5) * math.sin((t - th) * 6)
            put_pivot(c, A("sfx-luuure-hook"), (200, 0), (420, y), ang)
        return c, 1230
    lt = t - tb; c = bg()
    ang = 7 * math.exp(-lt * 0.6) * math.cos(lt * 3.2)
    holder = Image.new("RGBA", (700, 1500), (0, 0, 0, 0)); holder.alpha_composite(LAY("fishing-line"), (344, 0))
    b = scaled(keyof("A", "bag-sour-shock-cutout"), 520); holder.alpha_composite(b, (350 - b.width // 2, 560))
    put_pivot(c, holder, (350, 0), (540, -380), ang)
    return c, 1500

def S2(t):
    lt = t - SC["S2"]["t0"]; c = A("bg-evidence-room").copy()
    put(c, "LAY", "polaroid-suspect", 560, 860, 250, -3)
    lamp = scaled(keyof("CUT", "R7-pendant-lamp"), 324); ang = 8 * math.exp(-lt * 1.0) * math.sin(lt * 3.6 + 1.2)
    put_pivot(c, lamp, (lamp.width / 2, 0), (540, -10), ang)
    ts = 0.75
    if lt >= ts:
        x = (lt - ts) / 0.16; s = lerp(1.7, 1.0, out_cubic(x)) if x < 1 else 1.0
        put(c, "A", "title-card", 540, 1290, 980 * s, lerp(-8, 0, out_cubic(x)))
    return c, None

def tab(c, name, t, t_in, cx, cy, w, t_out=None):
    x = lerp(-700, cx, out_back((t - t_in) / 0.35, 1.3))
    if t_out is not None and t > t_out: x = lerp(cx, 1500, out_cubic((t - t_out) / 0.3))
    if t >= t_in: put(c, "A", name, x, cy, w)

def S3(t):
    t0 = SC["S3"]["t0"]; lt = t - t0; c = A("bg-desert").copy()
    put(c, "A", "mirage-shimmer", 780 + 12 * math.sin(lt * 7), 1150, 330, alpha=0.6 + 0.4 * abs(math.sin(lt * 3)))
    pulse = 1 + 0.12 * math.sin(math.pi * clamp((t - vs("s3a")) / 0.35)) if t >= vs("s3a") else 1
    put(c, "A", "bag-sour-shock-cutout", 780, 960 + 6 * math.sin(lt * 3), 207 * pulse)
    put(c, "CUT", "R2-cow-skull", 800, 1660, 420); put(c, "A", "sand-mound", 800, 1790, 620)
    put(c, "CUT", "R1-hiker", 300 + 14 * lt, 1430 + 4 * abs(math.sin(lt * 4)), 640)
    tab(c, "trick-tab-01", t, t0 + 0.05, 540, 200, 900)
    mascot(c, "M1-Zing-reflection", t, vs("s3z") - 0.2, vs("s3z"), 300, 760, 420)
    return c, 1230

def S4(t):
    t0 = SC["S4"]["t0"]; tc = ve("s4z") + 0.2
    if t < tc:
        c = bg(); put(c, "A", "table", 540, 1560, 1080)
        pk = scaled(keyof("CUT", "R3-cracker-packets"), 760); py = 1240 - pk.height / 2; put_im(c, pk, 540, py)
        ts = vs("s4a") + 0.15
        if t >= ts:
            x = (t - ts) / 0.14; put(c, "A", "cracker-sticker", 730, py, 150 * (lerp(2.2, 1, out_cubic(x)) if x < 1 else 1), 8)
        tab(c, "trick-tab-02", t, t0 + 0.05, 540, 200, 900, t_out=vs("s4p") - 0.45)
        mascot(c, "M2-Same-crackers", t, vs("s4p") - 0.25, vs("s4p"), 540, 420, 760, mode="hold")
        return camera(c, 1 + 0.03 * clamp((t - t0) / 8)), 1500
    lt = t - tc; c = bg(); put(c, "A", "table", 540, 1560, 1080)
    put(c, "CUT", "R4-carrot", 540, 1180, 900, 4)
    s = pop(t, tc + 0.35, 0.18)
    if s > 0: put(c, "A", "carrot-face", 650, 1158, 230 * s, 4)
    if t >= tc + 0.6: put(c, "A", "carrot-name-tag", 700, lerp(1500, 1330, out_back((t - tc - 0.6) / 0.3)), 300, -6)
    return c, 820

def magnifier(c, base, lens_c):
    mag = scaled(keyof("CUT", "R10-magnifying-glass"), 560); lr = int(mag.width * 0.36)
    z = base.crop((int(lens_c[0] - lr / 1.6), int(lens_c[1] - lr / 1.6), int(lens_c[0] + lr / 1.6), int(lens_c[1] + lr / 1.6))).resize((2 * lr, 2 * lr), Image.BILINEAR)
    m = Image.new("L", z.size, 0); ImageDraw.Draw(m).ellipse((0, 0, z.width, z.height), fill=255)
    c.paste(z, (int(lens_c[0] - lr), int(lens_c[1] - lr)), m)
    put_im(c, mag, lens_c[0] + 2, lens_c[1] + mag.height / 2 - mag.width * 0.43)

def S5(t):
    t0, t1 = SC["S5"]["t0"], SC["S5"]["t1"]; lt = t - t0
    base = camera(RENDER("CAM_evidence_macro").copy(), 1 + 0.05 * clamp(lt / (t1 - t0)), 540, 1200); c = base.copy()
    x = out_cubic((t - t0) / max(0.5, vs("s5b") - t0))
    lens = (lerp(300, 540, x) + 40 * clamp((t - vs("s5b")) / 4), lerp(1680, 1260, x))
    magnifier(c, base, lens)
    tab(c, "trick-tab-03", t, t0 + 0.05, 540, 170, 900)
    s = pop(t, vs("s5b") + 1.2)
    if s > 0: put(c, "A", "note-rejected-names", 250, 1000, 300 * s, 6)
    mascot(c, "M3-Zing-smug-crackle", t, vs("s5z") - 0.2, vs("s5z"), 820, 560, 400)
    return c, 1230

def S6(t):
    t0 = SC["S6"]["t0"]; tj = vs("s6c") - 0.1
    if t < tj:
        c = camera(RENDER("CAM_lineup_wide").copy(), 1 + 0.05 * clamp((t - t0) / (tj - t0)), 540, 1000)
        s = pop(t, vs("s6b") + 0.6)
        if s > 0: put(c, "LAY", "note-stalking", 870, 580, 300 * s, -4)
        tab(c, "trick-tab-04", t, t0 + 0.05, 540, 170, 900)
        return c, 1230
    c = bg(); c.alpha_composite(Image.new("RGBA", (W, 470), "#3A1F4C"), (0, 1450))
    put(c, "A", "high-shelf", 540, 760, 700); put(c, "CUT", "R5-locked-cookie-jar", 540, 432, 406)
    put(c, "LAY", "stool-side", 300, 1300, 300, -3)
    mascot(c, "M4-Nobody-has-to-know", t, vs("s6p") - 0.2, vs("s6p"), 770, 930, 440)
    return c, 1580

def S7(t):
    t0 = SC["S7"]["t0"]; tc2 = ve("s7a") + 0.05; tm = tc2 + 3.0
    if t < tc2:
        return camera(RENDER("CAM_couch_grab").copy(), 1 + 0.06 * clamp((t - t0) / (tc2 - t0 + 0.01)), 540, 1100), 1230
    if t < tm:
        return frame("C2-crunch-macro", int((t - tc2) * FPS)).copy(), 1230
    c = bg(); kb = ve("s7b") + 0.25; tip = 150
    if t >= kb - 0.4:
        tip = lerp(150, 330, out_cubic((t - kb + 0.4) / 0.2))
        for k in range(3):
            dt = t - (kb + 0.45 * k)
            if 0 <= dt < 0.06: tip += 90 * dt / 0.06
            elif 0.06 <= dt < 0.22: tip += 90 * (1 - (dt - 0.06) / 0.16)
    br = scaled(keyof("CUT", "R11-broom-handle"), 49)
    c.alpha_composite(br, (870 - br.width // 2, int(tip - br.height)))
    c.alpha_composite(LAY("ceiling-right"), (0, 0))
    ts = tm + 0.35; tau = t - ts
    ang = 165 if tau < 0 else 42 + 123 * math.exp(-7 * tau) * math.cos(16 * tau)
    meter = needle_meter(round(ang, 1))
    put_im(c, meter, 560, 1300)
    tab(c, "trick-tab-05", t, tm, 380, 270, 640)
    return c, 560

@functools.lru_cache(maxsize=256)
def needle_meter(ang):
    body = LAY("meter-body-no-needle"); raw = Image.open(f"{EP}/chatgpt-raw/R6-sound-meter.png"); ox, oy = raw.getbbox()[:2]
    piv = (680 - ox, 1272 - oy); m = body.copy(); S = 2; L = 470
    nl = Image.new("RGBA", (m.width * S, m.height * S), (0, 0, 0, 0)); d = ImageDraw.Draw(nl)
    a = math.radians(ang); px, py = piv[0] * S, piv[1] * S; tx, ty = px + L * S * math.cos(a), py - L * S * math.sin(a)
    nx, ny = -math.sin(a) * 5 * S, -math.cos(a) * 5 * S
    d.polygon([(px + nx, py + ny), (px - nx, py - ny), (tx, ty)], fill=(28, 22, 34, 255))
    m.alpha_composite(nl.resize(m.size, Image.LANCZOS))
    cap = raw.convert("RGBA").crop((630, 1222, 732, 1324)); m.alpha_composite(cap, (int(piv[0] - 51), int(piv[1] - 51)))
    h = 1000; return m.resize((int(m.width * h / m.height), h), Image.LANCZOS)

def S8(t):
    t0, t1 = SC["S8"]["t0"], SC["S8"]["t1"]
    return camera(RENDER("CAM_bts_wide").copy(), lerp(1.35, 1.0, out_cubic((t - t0) / (t1 - t0))), 540, 1000), 1230

def S9(t):
    t0 = SC["S9"]["t0"]; c = RENDER("CAM_endcard").copy()
    tc = wt("s9a", 6) - 0.25
    if t >= tc:
        x = out_back((t - tc) / 0.35, 1.2); cx = lerp(-320, 120, x)
        carrot = scaled(keyof("CUT", "R4-carrot"), 520, -78)
        put_im(c, carrot, cx, 1000)
        face = scaled(keyof("A", "carrot-face"), 120, -78); put_im(c, face, cx + 25, 900)
    s = pop(t, vs("s9a") + 0.3)
    if s > 0: put(c, "LAY", "vote-prompt", 540, 300, 900 * s)
    mascot(c, "M5-Psst-follow-her", t, vs("s9z") - 0.3, vs("s9z"), 560, 760, 700, mode="hold")
    if t >= vs("s9p"): put(c, "A", "lower-third-follow", lerp(-400, 540, out_cubic((t - vs("s9p")) / 0.3)), 1180, 720)
    if t >= ve("s9p") + 0.1: put(c, "A", "tag-sources", 540, 1290, 520 * pop(t, ve("s9p") + 0.1))
    return c, 1430

SCENES = [("S1", S1), ("S2", S2), ("S3", S3), ("S4", S4), ("S5", S5), ("S6", S6), ("S7", S7), ("S8", S8), ("S9", S9)]
def render_frame(t):
    for name, fn in SCENES:
        if SC[name]["t0"] <= t < SC[name]["t1"] or name == "S9":
            c, cy = fn(t); c = c.copy() if c.mode == "RGBA" else c.convert("RGBA")
            if cy is not None: captions(c, t, cy)
            return c.convert("RGB")

if __name__ == "__main__":
    if MODE == "frames":
        os.makedirs(f"{EP}/check", exist_ok=True)
        for ts in sys.argv[2:]:
            render_frame(float(ts)).resize((540, 960)).save(f"{EP}/check/f_{float(ts):06.2f}.jpg", quality=85)
    else:
        n = int(math.ceil(TOTAL * FPS)); out = f"{EP}/ep1_picture.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(render_frame(i / FPS).tobytes())
            if i % 240 == 0: print(f"{i}/{n}", flush=True)
        p.stdin.close(); p.wait(); print("done", out)
