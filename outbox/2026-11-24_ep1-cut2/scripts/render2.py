"""Cut 2 renderer: one case board ties the five tricks together.
Usage: python render2.py frames t1 t2 ...   |   python render2.py final"""
import json, math, os, sys, glob, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/ep1"); import edit as E

EP = "/home/claude/ep1"; REN = "/home/claude/sets/final"; FPS = 24; W, H = 1080, 1920
INK, FROST, AUB, LIME, BERRY, HAZ = "#1C1622", "#F3EFE6", "#2A1238", "#CCFF00", "#FF0F7B", "#FFC400"
CORK, STRING, NOTE, FLOOR = "#B4895B", "#B3242C", "#F6E7A8", "#3A1F4C"
FONT = "/root/.fonts/Gabarito-VF.ttf"
T = E.T; vs, ve, wt = E.vs, E.ve, E.wt
SCN = {s[0]: (s[1], s[2]) for s in E.SEG if s[0] in ("hook", "dangle", "intro", "desert", "faces", "names", "forbidden", "crunch", "complete", "bts", "end")}

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def in_out(x): x = clamp(x); return x * x * (3 - 2 * x)
def in_out5(x): x = clamp(x); return x ** 3 * (x * (6 * x - 15) + 10)
def out_back(x, s=1.7): x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, x): return a + (b - a) * x
def font(size, wt=800):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f

@functools.lru_cache(maxsize=None)
def img(path): return Image.open(path).convert("RGBA")
def P(kind, name): return {"A": f"{EP}/claude-assets/{name}.png", "CUT": f"{EP}/cutouts-clean/{name}.png", "LAY": f"{EP}/layers/{name}.png", "R": f"{REN}/{name}.png"}[kind]
@functools.lru_cache(maxsize=4096)
def scaled(path, w, rot=0.0):
    im = img(path); h = max(1, round(im.height * w / im.width)); im = im.resize((max(1, round(w)), h), Image.LANCZOS)
    return im.rotate(rot, Image.BICUBIC, expand=True) if rot else im
def put(c, kind, name, cx, cy, w, rot=0.0):
    if w < 2: return
    im = scaled(P(kind, name), int(round(w / 2) * 2), round(rot, 1))
    c.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))
def put_im(c, im, cx, cy): c.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))
def put_pivot(c, im, piv, dest, ang):
    pad = int(math.hypot(im.width, im.height)); big = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    big.alpha_composite(im, (pad - int(piv[0]), pad - int(piv[1]))); big = big.rotate(ang, Image.BICUBIC, center=(pad, pad))
    bb = big.getbbox()
    if bb: c.alpha_composite(big.crop(bb), (int(dest[0] - pad + bb[0]), int(dest[1] - pad + bb[1])))
def bg(col=AUB): return Image.new("RGBA", (W, H), col)
def zoom(c, s, cx=540, cy=960):
    if abs(s - 1) < 1e-3: return c
    cw, ch = W / s, H / s; x0 = clamp(cx - cw / 2, 0, W - cw); y0 = clamp(cy - ch / 2, 0, H - ch)
    return c.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
def pop(t, t0, d=0.22):
    if t < t0: return 0.0
    x = (t - t0) / d; return out_back(x, 2.2) if x < 1 else 1.0
def tab(c, name, t, t_in, cx, cy, w, t_out=None):
    if t < t_in: return
    x = lerp(-700, cx, out_back((t - t_in) / 0.35, 1.3))
    if t_out is not None and t > t_out: x = lerp(cx, 1600, in_out((t - t_out) / 0.3))
    put(c, "A", name, x, cy, w)

# ---------- clips ----------
FR = {os.path.basename(d): sorted(glob.glob(d + "/*.*")) for d in glob.glob(f"{EP}/frames/*")}
@functools.lru_cache(maxsize=300)
def frame(clip, i): fs = FR[clip]; return Image.open(fs[int(clamp(i, 0, len(fs) - 1))]).convert("RGBA")
def clip_at(clip, lt, mode="pingpong"):
    n = len(FR[clip]); i = int(max(0, lt) * FPS)
    if mode == "pingpong": p = 2 * (n - 1); i = i % p; i = i if i < n else p - i
    return frame(clip, min(n - 1, i))
def mascot(c, clip, t, t_show, t_play, cx, cy, w, mode="pingpong"):
    s = pop(t, t_show)
    if s <= 0.01: return
    fr = clip_at(clip, t - t_play, mode); ww = w * s
    im = fr.resize((max(2, int(ww)), max(2, int(fr.height * ww / fr.width))), Image.BILINEAR)
    put_im(c, im, cx, cy + (1 - s) * 40)

# ---------- generated layers ----------
def svg_png(svg, w, h, name):
    p = f"{EP}/layers/{name}.svg"; open(p, "w").write(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'>{svg}</svg>")
    subprocess.run(["rsvg-convert", p, "-o", p[:-4] + ".png"], check=True)
def note_svg(lines, w=250, rot=0):
    h = 70 + 40 * len(lines)
    t = "".join(f"<text x='22' y='{58 + i*40}' font-family='Gabarito' font-weight='600' font-size='30' fill='{INK}'>{l}</text>" for i, l in enumerate(lines))
    return (f"<g transform='translate(14,24) rotate({rot} {w/2} {h/2})'><rect width='{w}' height='{h}' fill='{NOTE}' stroke='{INK}' stroke-width='4'/>{t}"
            f"<circle cx='{w/2}' cy='8' r='11' fill='{BERRY}' stroke='{INK}' stroke-width='4'/></g>"), w + 40, h + 50
def make_layers():
    for name, lines, w, rot in [("note-cereal", ["is cereal", "soup?"], 210, -4), ("note-carrots", ["carrots: still", "not talking"], 240, 5),
                                ("note-fibre", ["who approved", "fibre?"], 240, 3)]:
        s, ww, hh = note_svg(lines, w, rot); svg_png(s, ww, hh, name)
    svg_png(f"<g transform='rotate(-5 160 130)'><rect x='10' y='10' width='300' height='230' fill='{FROST}' stroke='{INK}' stroke-width='4'/>"
            f"<circle cx='160' cy='115' r='55' fill='{STRING}' stroke='{INK}' stroke-width='4'/><path d='M160 60 q10 -25 30 -28' stroke='{INK}' stroke-width='5' fill='none'/>"
            f"<circle cx='178' cy='105' r='14' fill='{HAZ}' stroke='{INK}' stroke-width='3'/>"
            f"<g transform='translate(160,200) rotate(-8)'><rect x='-135' y='-30' width='270' height='60' fill='none' stroke='{STRING}' stroke-width='6'/>"
            f"<text x='0' y='14' text-anchor='middle' font-family='Gabarito' font-weight='900' font-size='40' fill='{STRING}'>RETRACTED x2</text></g>"
            f"<circle cx='160' cy='18' r='11' fill='{BERRY}' stroke='{INK}' stroke-width='4'/></g>", 330, 290, "retracted-paper")
    svg_png(f"<path d='M150 0 V300 v90 a50 50 0 0 1 -100 0 v-20 l-22 26' stroke='{INK}' stroke-width='10' fill='none' stroke-linecap='round'/>", 200, 470, "hook-only")
    svg_png(f"<rect x='20' y='20' width='280' height='46' rx='6' fill='{BERRY}' stroke='{INK}' stroke-width='7'/>"
            f"<path d='M70 66 L45 300 M250 66 L275 300 M58 210 H262' stroke='{INK}' stroke-width='16' fill='none' stroke-linecap='round'/>", 320, 320, "stool-up")
    svg_png(f"<rect width='1080' height='150' fill='{FLOOR}' stroke='{INK}' stroke-width='8'/>"
            f"<path d='M800 150 l20 -40 l-30 -30 l40 -40 M930 150 l-15 -50 l35 -25 l-10 -50 M862 150 l0 -30' stroke='{INK}' stroke-width='6' fill='none'/>", 1080, 156, "ceiling-right")
    svg_png(f"<g transform='rotate(-2 480 110)'><rect x='20' y='20' width='920' height='170' fill='{HAZ}' stroke='{INK}' stroke-width='7'/>"
            f"<text x='480' y='95' text-anchor='middle' font-family='Gabarito' font-weight='900' font-size='54' fill='{INK}'>Conspiracy or real preference?</text>"
            f"<text x='480' y='160' text-anchor='middle' font-family='Gabarito' font-weight='700' font-size='40' fill='{INK}'>Vote in the comments</text></g>", 960, 220, "vote-prompt")
    s, ww, hh = note_svg(["one count", "of", "stalking"], 270, 0); svg_png(s, ww, hh, "note-stalking")
make_layers()

# ---------- captions ----------
SPK = {"yas": (INK, FROST), "zing": (LIME, INK), "pip": (BERRY, FROST)}
def chunks(pid):
    v = T[pid]; t0v = vs(pid); toks = v["text"].split(); words = v["words"]; n, m = len(toks), len(words)
    times = [t0v + words[min(m - 1, round(i * (m - 1) / max(1, n - 1)))][1] for i in range(n)]
    out, cur, ts = [], [], None
    for i, tk in enumerate(toks):
        if not cur: ts = times[i]
        cur.append(tk)
        if len(cur) >= 4 or len(" ".join(cur)) >= 20 or tk[-1] in ".?,:" or i == n - 1: out.append([" ".join(cur), ts]); cur = []
    return [(txt, a, out[j + 1][1] if j + 1 < len(out) else ve(pid) + 0.15, v["who"]) for j, (txt, a) in enumerate(out)]
CAPS = [c for pid in E.VO for c in chunks(pid)]
@functools.lru_cache(maxsize=None)
def cap_img(txt, who):
    f = font(60, 800); boxc, txtc = SPK[who]; d = ImageDraw.Draw(Image.new("RGBA", (10, 10))); bb = d.textbbox((0, 0), txt, font=f)
    w, h = bb[2] - bb[0] + 56, 92; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=boxc, outline=INK, width=4); d.text((w / 2, h / 2 + 2), txt, font=f, fill=txtc, anchor="mm"); return im
def captions(c, t, cy):
    for txt, a, b, who in CAPS:
        if a <= t < b:
            im = cap_img(txt, who); s = 0.9 + 0.1 * out_cubic((t - a) / 0.08)
            if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
            put_im(c, im, 540, cy)

# ---------- scenes (absolute time t, no captions) ----------
def sc(name): return SCN[name]
def hook(t):
    c = frame("C1-shelf-grab", int(t * FPS)).copy(); put(c, "LAY", "shelf-price-tag", 300, 1500, 420)
    if t >= E.HOOK_DROP:
        x = (t - E.HOOK_DROP) / 0.32; y = lerp(-560, -40, out_back(x, 1.4)); ang = 4 * math.exp(-(t - E.HOOK_DROP) * 1.5) * math.sin((t - E.HOOK_DROP) * 6)
        put_pivot(c, img(P("A", "sfx-luuure-hook")), (200, 0), (540, y), ang)
    return c, 1230
def dangle(t):
    t0 = sc("dangle")[0] - 0.4; lt = t - t0; c = bg()
    rig = Image.new("RGBA", (600, 1800), (0, 0, 0, 0)); b = scaled(P("A", "bag-sour-shock-cutout"), 520)
    rig.alpha_composite(b, (300 - b.width // 2, 560)); rig.alpha_composite(img(P("LAY", "hook-only")), (150, 230))
    ImageDraw.Draw(rig).line((300, 0, 300, 240), fill=INK, width=6)
    put_pivot(c, rig, (300, 0), (540, -300), 6 * math.exp(-lt * 0.7) * math.cos(lt * 3.0)); return c, 1530
def desert(t):
    t0, t1 = sc("desert"); lt = t - t0; c = img(P("A", "bg-desert")).copy()
    shimmer = 0.45 + (0.55 if t >= wt("s3c", 8) else 0.0) * clamp((t - wt("s3c", 8)) / 0.4)
    m = scaled(P("A", "mirage-shimmer"), 330).copy(); m.putalpha(m.getchannel("A").point(lambda v: int(v * shimmer))); put_im(c, m, 780 + 12 * math.sin(lt * 7), 1150)
    mascot(c, "M1-Zing-reflection", t, vs("s3z") - 0.2, vs("s3z"), 785, 560, 360)
    glint = max([0.0] + [math.sin(math.pi * clamp((t - g) / 0.35)) for g in (vs("s3a"), wt("s3b", 2)) if t >= g])
    put(c, "A", "bag-sour-shock-cutout", 780, 960 + 6 * math.sin(lt * 3), 207 * (1 + 0.1 * glint))
    put(c, "CUT", "R2-cow-skull", 800, 1660, 420); put(c, "A", "sand-mound", 800, 1790, 620)
    x = lerp(-380, 300, out_cubic(lt / 3.8)) + 8 * max(0, lt - 3.8); moving = 1 - clamp((lt - 3.8) / 1.0) * 0.7
    put(c, "CUT", "R1-hiker", x, 1430 + 6 * moving * abs(math.sin(lt * 5)), 640)
    c = zoom(c, 1 + 0.08 * in_out(lt / (t1 - t0)), 640, 1050); tab(c, "trick-tab-01", t, t0 + 0.1, 540, 200, 900)
    return c, 1230
def faces(t):
    t0, t1 = sc("faces"); lt = t - t0; c = bg(); put(c, "A", "table", 540, 1560, 1080)
    out1 = in_out((t - E.BAG_IN) / 0.35) * -1250 if t >= E.BAG_IN else 0
    if t < E.BAG_IN + 0.4:
        for k, (name, x0, d) in enumerate([("R3-pack-left", 345, 0.0), ("R3-pack-right", 735, 0.1)]):
            land = out_back((lt - 0.05 - d) / 0.4, 1.4); pk = scaled(P("CUT", name), 330); y = lerp(2300, 1240 - pk.height / 2, land)
            ch = in_out((t - E.CHOSEN) / 0.25) if t >= E.CHOSEN else 0
            s = 1 + (0.07 if k else -0.05) * ch; y -= (34 if k else -6) * ch; xx = x0 + out1 + (0 if k else -12 * ch)
            put(c, "CUT", name, xx, y, 330 * s)
            if k and t >= E.STICKER:
                q = (t - E.STICKER) / 0.14; put(c, "A", "cracker-sticker", xx, y - 20, 150 * s * (lerp(2.2, 1, out_cubic(q)) if q < 1 else 1), 8)
    if E.BAG_IN <= t:
        out2 = in_out((t - E.CARROT_IN) / 0.35) * -1250 if t >= E.CARROT_IN else 0
        bx = lerp(1450, 540, out_back((t - E.BAG_IN) / 0.45, 1.2)) + out2
        mascot(c, "M2-Same-crackers", t, E.BAG_IN + 0.4, vs("s4p"), bx, 340, 740, mode="hold")
        put(c, "A", "bag-sour-shock-cutout", bx, 1240 - 331, 300)
    if t >= E.CARROT_IN:
        lc = t - E.CARROT_IN; x = lerp(1550, 540, out_cubic(lc / 0.6)); rot = 4 + 10 * math.exp(-max(0, lc - 0.6) * 5) * math.sin(max(0, lc - 0.6) * 14) if lc > 0.6 else 4 - 25 * (1 - lc / 0.6)
        put(c, "CUT", "R4-carrot", x, 1180, 900, rot)
        s = pop(t, E.CARROT_IN + 0.7, 0.18)
        if s > 0: put(c, "A", "carrot-face", x + 110, 1158, 230 * s, rot)
        if t >= E.CARROT_IN + 0.85: put(c, "A", "carrot-name-tag", 700, lerp(1520, 1330, out_back((t - E.CARROT_IN - 0.85) / 0.3)), 300, -6)
    tab(c, "trick-tab-02", t, t0 + 0.1, 540, 200, 900, t_out=E.BAG_IN)
    return c, 1520
def magnifier(c, base, lens_c):
    mag = scaled(P("CUT", "R10-magnifying-glass"), 560); lr = int(mag.width * 0.36)
    z = base.crop((int(lens_c[0] - lr / 1.6), int(lens_c[1] - lr / 1.6), int(lens_c[0] + lr / 1.6), int(lens_c[1] + lr / 1.6))).resize((2 * lr, 2 * lr), Image.BILINEAR)
    m = Image.new("L", z.size, 0); ImageDraw.Draw(m).ellipse((0, 0, z.width, z.height), fill=255); c.paste(z, (int(lens_c[0] - lr), int(lens_c[1] - lr)), m)
    put_im(c, mag, lens_c[0] + 2, lens_c[1] + mag.height / 2 - mag.width * 0.43)
def names(t):
    t0, t1 = sc("names"); lt = t - t0
    base = zoom(img(P("R", "CAM_evidence_macro")).copy(), 1 + 0.05 * in_out(lt / (t1 - t0)), 540, 1300); c = base.copy()
    a = out_cubic((t - t0) / max(0.6, vs("s5b") - t0)); b = in_out((t - vs("s5b")) / max(0.5, ve("s5b") - vs("s5b")))
    lens = (lerp(950, 420, a) + 240 * b, lerp(2150, 1290, a))
    magnifier(c, base, lens)
    s = pop(t, vs("s5b") + 1.2)
    if s > 0: put(c, "A", "note-rejected-names", 250, 1000, 300 * s, 6)
    mascot(c, "M3-Zing-smug-crackle", t, vs("s5z") - 0.2, vs("s5z"), 820, 560, 400)
    tab(c, "trick-tab-03", t, t0 + 0.1, 540, 170, 900)
    return c, 1530
def jar_scene(t):
    t0 = sc("forbidden")[0]; lt = t - t0; c = bg(); c.alpha_composite(Image.new("RGBA", (W, 470), FLOOR), (0, 1450))
    put(c, "A", "high-shelf", 540, 900, 700)
    jy = lerp(2300, 572, out_cubic((lt - 0.05) / 0.55)); jr = 0
    if t >= E.STOOL_FALL + 0.25: q = t - E.STOOL_FALL - 0.25; jr = 3 * math.exp(-q * 2.5) * math.sin(q * 11)
    put(c, "CUT", "R5-locked-cookie-jar", 540, jy, 406, jr)
    if lt >= 0.7:
        sx = lerp(-300, 470, out_cubic((lt - 0.7) / 0.45)); st = img(P("LAY", "stool-up"))
        if t < E.STOOL_FALL: put_im(c, st, sx, 1450 - st.height / 2)
        else:
            q = clamp((t - E.STOOL_FALL) / 0.28); ang = 84 * q * q
            if q >= 1: ang = 84 - 6 * math.exp(-(t - E.STOOL_FALL - 0.28) * 9) * abs(math.sin((t - E.STOOL_FALL - 0.28) * 16))
            put_pivot(c, st, (20, st.height - 6), (sx - st.width / 2 + 20, 1450), ang)
    return c
def lineup_scene(t):
    zs = 1.0
    if t >= E.LINEUP:
        zin = in_out((t - E.LINEUP - 0.1) / max(0.4, vs("s6c") + 0.9 - E.LINEUP)); zout = in_out((t - vs("s6d")) / 0.6)
        zs = 1 + 0.75 * zin * (1 - zout)
    c = zoom(img(P("R", "CAM_lineup_wide")).copy(), zs, 310, 838)
    s = pop(t, vs("s6d") + 0.2)
    if s > 0: put(c, "LAY", "note-stalking", 870, 590, 290 * s, -4)
    mascot(c, "M4-Nobody-has-to-know", t, vs("s6p") - 0.2, vs("s6p"), 800, 1060, 420)
    return c
def forbidden(t):
    t0 = sc("forbidden")[0]
    if t < E.LINEUP: c, cy = jar_scene(t), 1600
    elif t < E.LINEUP + 0.32:
        e = in_out5((t - E.LINEUP) / 0.32); c = bg(); a = jar_scene(t); b = lineup_scene(t)
        c.alpha_composite(a, (int(-W * e), 0)); c.alpha_composite(b, (int(W * (1 - e)), 0)); cy = 1230
    else: c, cy = lineup_scene(t), 1230
    tab(c, "trick-tab-04", t, t0 + 0.1, 540, 170, 900); return c, cy
@functools.lru_cache(maxsize=512)
def needle_meter(ang):
    body = img(P("LAY", "meter-body-no-needle")); raw = Image.open(f"{EP}/chatgpt-raw/R6-sound-meter.png"); ox, oy = raw.getbbox()[:2]
    piv = (680 - ox, 1272 - oy); m = body.copy(); S = 2; L = 470
    nl = Image.new("RGBA", (m.width * S, m.height * S), (0, 0, 0, 0)); d = ImageDraw.Draw(nl)
    a = math.radians(ang); px, py = piv[0] * S, piv[1] * S; tx, ty = px + L * S * math.cos(a), py - L * S * math.sin(a); nx, ny = -math.sin(a) * 5 * S, -math.cos(a) * 5 * S
    d.polygon([(px + nx, py + ny), (px - nx, py - ny), (tx, ty)], fill=(28, 22, 34, 255)); m.alpha_composite(nl.resize(m.size, Image.LANCZOS))
    m.alpha_composite(raw.convert("RGBA").crop((630, 1222, 732, 1324)), (int(piv[0] - 51), int(piv[1] - 51)))
    h = 1000; return m.resize((int(m.width * h / m.height), h), Image.LANCZOS)
def crunch(t):
    t0 = sc("crunch")[0]
    if t < E.TC2:
        c = zoom(img(P("R", "CAM_couch_grab")).copy(), 1 + 0.07 * in_out((t - t0) / (E.TC2 - t0 + 0.01)), 540, 1100); cy = 1230
    elif t < E.TM: c, cy = frame("C2-crunch-macro", int((t - E.TC2) * FPS)).copy(), 1230
    elif t < E.TM + 0.28:
        e = in_out5((t - E.TM) / 0.28); a = frame("C2-crunch-macro", 999); b = meter_scene(t); c = bg()
        c.alpha_composite(a, (0, int(-H * e))); c.alpha_composite(b, (0, int(H * (1 - e)))); cy = 560
    else: c, cy = meter_scene(t), 560
    return c, cy
def meter_scene(t):
    if True:
        c = bg(); tip = 150; jump = 0; flick = 0
        if t >= E.KNOCK - 0.4:
            tip = lerp(150, 330, out_cubic((t - E.KNOCK + 0.4) / 0.2))
            for k in range(3):
                dt = t - (E.KNOCK + 0.45 * k)
                if 0 <= dt < 0.06: tip += 90 * dt / 0.06
                elif 0.06 <= dt < 0.22: tip += 90 * (1 - (dt - 0.06) / 0.16)
                if 0.05 <= dt < 0.3: jump += 14 * math.sin(math.pi * (dt - 0.05) / 0.25); flick += 7 * math.sin(math.pi * (dt - 0.05) / 0.25)
        br = scaled(P("CUT", "R11-broom-handle"), 49); c.alpha_composite(br, (870 - br.width // 2, int(tip - br.height)))
        c.alpha_composite(img(P("LAY", "ceiling-right")), (0, 0))
        tau = t - E.SLAM; ang = 165 if tau < 0 else 42 + 123 * math.exp(-7 * tau) * math.cos(16 * tau)
        my = lerp(2500, 1300, out_back((t - E.TM - 0.1) / 0.4, 1.2)) - jump
        put_im(c, needle_meter(round(ang - flick, 1)), 560, my)
        tab(c, "trick-tab-05", t, E.TM + 0.05, 380, 270, 640)
    return c
def bts(t):
    t0, t1 = sc("bts"); return zoom(img(P("R", "CAM_bts_wide")).copy(), lerp(1.35, 1.0, in_out5((t - t0) / (t1 - t0))), 540, 1000), 1230
def end(t):
    c = img(P("R", "CAM_endcard")).copy(); tc = wt("s9a", 6) - 0.25
    if t >= tc:
        cx = lerp(-320, 120, out_back((t - tc) / 0.35, 1.2)); put_im(c, scaled(P("CUT", "R4-carrot"), 520, -78), cx, 1000); put_im(c, scaled(P("A", "carrot-face"), 120, -78), cx + 25, 900)
    s = pop(t, vs("s9a") + 0.3)
    if s > 0: put(c, "LAY", "vote-prompt", 540, 300, 900 * s)
    mascot(c, "M5-Psst-follow-her", t, vs("s9z") - 0.3, vs("s9z"), 560, 760, 700, mode="hold")
    if t >= vs("s9p"): put(c, "A", "lower-third-follow", lerp(-400, 540, out_cubic((t - vs("s9p")) / 0.3)), 1180, 720)
    if t >= ve("s9p") + 0.1: put(c, "A", "tag-sources", 540, 1290, 520 * pop(t, ve("s9p") + 0.1))
    return c, 1430
SCENE_FN = {"hook": hook, "dangle": dangle, "desert": desert, "faces": faces, "names": names, "forbidden": forbidden, "crunch": crunch, "bts": bts, "end": end}
@functools.lru_cache(maxsize=16)
def snapshot(name, which):
    t0, t1 = SCN[name]; return SCENE_FN[name](t0 + 1e-3 if which == "first" else t1 - 1e-3)[0]

# ---------- the case board ----------
PADB = 700; PW = 230; SW = 300
LABEL = {1: "1  shine", 2: "2  face", 3: "3  name", 4: "4  forbidden", 5: "5  crunch", 0: "suspect"}
FILL_SCENE = {1: "desert", 2: "faces", 3: "names", 4: "forbidden", 5: "crunch", 0: "dangle"}
R8 = (0.0616, 0.0899, 0.9321, 0.7972)
def slot_geom(k):
    cx, cy = E.SUSPECT if k == 0 else E.SLOTS[k]; w = SW if k == 0 else PW; im = img(P("CUT", "R8-instant-film")); h = w * im.height / im.width
    x0, y0 = cx - w / 2, cy - h / 2
    return (x0, y0, w, h), (x0 + R8[0] * w, y0 + R8[1] * h, x0 + R8[2] * w, y0 + R8[3] * h)
def crop_to(im, w, h):
    ar = w / h; iw, ih = im.size
    if iw / ih > ar: nw = ih * ar; box = ((iw - nw) / 2, 0, (iw + nw) / 2, ih)
    else: nh = iw / ar; box = (0, (ih - nh) / 2, iw, (ih + nh) / 2)
    return im.resize((max(1, int(round(w))), max(1, int(round(h)))), Image.BILINEAR, box=box)
@functools.lru_cache(maxsize=16)
def polaroid(k, filled):
    (x0, y0, w, h), (px0, py0, px1, py1) = slot_geom(k); p = scaled(P("CUT", "R8-instant-film"), int(w)).copy()
    if filled: p.alpha_composite(crop_to(snapshot(FILL_SCENE[k], "first" if k == 0 else "last"), px1 - px0, py1 - py0).convert("RGBA"), (int(px0 - x0), int(py0 - y0)))
    d = ImageDraw.Draw(p); d.text((p.width / 2, p.height * 0.895), LABEL[k], font=font(int(p.width * 0.11), 800), fill=INK, anchor="mm")
    d.ellipse((p.width / 2 - 11, 2, p.width / 2 + 11, 24), fill=BERRY, outline=INK, width=4); return p
def pin(k):
    (x0, y0, w, h), _ = slot_geom(k); return (x0 + w / 2, y0 + 13)
def string_pts(k, prog):
    a, b = pin(k), pin(0); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 45
    return [((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * mx + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * my + u * u * b[1]) for u in np.linspace(0, prog, 24)]
def board_state(t):
    filled, strings = [], {}
    for name, t0, t1, p in E.SEG:
        if name == "zout" and t >= t0: filled.append(p["slot"])
        if name == "string" and t >= t0: strings[p["slot"]] = round(clamp((t - t0) / (t1 - t0)), 2)
    vis = sum(1 for k in range(5) if t >= E.INTRO + 0.6 + 0.09 * k); title = round(clamp((t - E.INTRO - 0.2) / 0.16), 2) if t >= E.INTRO + 0.2 else -1
    sus = t >= E.SEG[3][1] + 0.62
    return tuple(sorted(filled)), tuple(sorted(strings.items())), vis, title, sus
@functools.lru_cache(maxsize=64)
def board_big(state):
    filled, strings, vis, title, sus = state; B = Image.new("RGBA", (W + 2 * PADB, H + 2 * PADB), AUB); o = PADB
    d = ImageDraw.Draw(B); d.rectangle((o + 50, o + 380, o + 1030, o + 1720), fill=CORK, outline=INK, width=8); d.rectangle((o + 50, o + 1720, o + 1030, o + 1752), fill=INK)
    for name, cx, cy, w in [("note-cereal", 540, 690, 200), ("note-carrots", 880, 1045, 230), ("note-fibre", 195, 1045, 230), ("retracted-paper", 540, 1300, 210)]:
        put(B, "LAY", name, o + cx, o + cy, w)
    for k in range(1, 6):
        if k <= vis: (x0, y0, w, h), _ = slot_geom(k); B.alpha_composite(polaroid(k, k in filled), (int(o + x0), int(o + y0)))
    if sus: (x0, y0, w, h), _ = slot_geom(0); B.alpha_composite(polaroid(0, True), (int(o + x0), int(o + y0)))
    for k, prog in strings:
        pts = [(o + x, o + y) for x, y in string_pts(k, prog)]
        if len(pts) > 1: d.line(pts, fill=STRING, width=6, joint="curve")
    for k, prog in strings:
        if prog >= 1:
            x, y = pin(0); d.ellipse((o + x - 11, o + y - 11, o + x + 11, o + y + 11), fill=BERRY, outline=INK, width=4)
    if title >= 0:
        s = lerp(1.7, 1.0, out_cubic(title)); put(B, "A", "title-card", o + 540, o + 455, 800 * s, lerp(-8, 0, out_cubic(title)))
    return B
def lamp_angle(t):
    a = 1.6 * math.sin(t * 1.4)
    if t >= E.INTRO - 0.1: a += 8 * math.exp(-(t - E.INTRO + 0.1) * 1.1) * math.sin((t - E.INTRO + 0.1) * 3.6)
    return a
def board_view(t, z, cx, cy):
    B = board_big(board_state(t)).copy(); lamp = scaled(P("CUT", "R7-pendant-lamp"), 200)
    put_pivot(B, lamp, (lamp.width / 2, 0), (PADB + 540, PADB - 10), lamp_angle(t))
    cw, ch = W / z, H / z; bx, by = PADB + cx - cw / 2, PADB + cy - ch / 2
    return B.resize((W, H), Image.BILINEAR, box=(bx, by, bx + cw, by + ch))
def to_screen(r, z, cx, cy): return ((r[0] - cx) * z + 540, (r[1] - cy) * z + 960, (r[2] - cx) * z + 540, (r[3] - cy) * z + 960)
def zoom_frame(t, slot, p, content):
    """p=0: whole board, p=1: content fills the screen through the slot's photo."""
    e = in_out5(p); _, photo = slot_geom(slot); pc = ((photo[0] + photo[2]) / 2, (photo[1] + photo[3]) / 2)
    z = lerp(1.0, 3.4, e); cx, cy = lerp(540, pc[0], e), lerp(960, pc[1], e)
    c = board_view(t, z, cx, cy).convert("RGBA"); r = to_screen(photo, z, cx, cy); m = e ** 2.5
    r = (lerp(r[0], 0, m), lerp(r[1], 0, m), lerp(r[2], W, m), lerp(r[3], H, m))
    w, h = r[2] - r[0], r[3] - r[1]
    if w > 2 and h > 2: c.alpha_composite(crop_to(content, w, h).convert("RGBA"), (int(round(r[0])), int(round(r[1]))))
    return c

# ---------- frame assembly ----------
def segment_at(t):
    for s in E.SEG:
        if s[1] <= t < s[2]: return s
    return E.SEG[-1]
NEXT_SCENE = {}
for i, s in enumerate(E.SEG):
    if s[0] == "zin": NEXT_SCENE[i] = next(x[0] for x in E.SEG[i + 1:] if x[0] in SCENE_FN)
def render_frame(t):
    name, t0, t1, p = s = segment_at(t); idx = E.SEG.index(s); cy = 1230
    if name in SCENE_FN: c, cy = SCENE_FN[name](t)
    elif name == "reel":
        e = in_out5((t - t0) / (t1 - t0)); c = bg(); a, _ = hook(t0 - 1e-3); b, _ = dangle(t)
        c.alpha_composite(a, (0, int(H * e))); c.alpha_composite(b, (0, int(-H * (1 - e)))); cy = 1530
    elif name == "to_board":
        q = (t - t0) / (t1 - t0); c = zoom_frame(t, 0, 1 - q, snapshot("dangle", "last"))
        fl = clamp(1 - (t - t0) / 0.12) * 0.45
        if fl > 0: c = Image.blend(c.convert("RGB"), Image.new("RGB", (W, H), FROST), fl).convert("RGBA")
    elif name in ("intro", "string"): c = board_view(t, 1.0, 540, 960).convert("RGBA")
    elif name == "complete":
        c = board_view(t, 1 + 0.06 * in_out((t - t0) / (t1 - t0)), 540, 1000).convert("RGBA")
    elif name == "zin":
        nxt = NEXT_SCENE[idx]; c = zoom_frame(t, p["slot"], (t - t0) / (t1 - t0), snapshot(nxt, "first"))
        cy = {"desert": 1230, "faces": 1520, "names": 1530, "forbidden": 1600, "crunch": 1230, "bts": 1230}[nxt]
    elif name == "zout": c = zoom_frame(t, p["slot"], 1 - (t - t0) / (t1 - t0), snapshot(p["scene"], "last"))
    elif name == "flash":
        q = (t - t0) / (t1 - t0); a = snapshot("bts", "last") if q < 0.5 else snapshot("end", "first")
        c = Image.blend(a.convert("RGB"), Image.new("RGB", (W, H), FROST), 1 - abs(2 * q - 1)).convert("RGBA")
    else: c = bg()
    c = c.copy(); captions(c, t, cy); return c.convert("RGB")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "frames"
    if mode == "frames":
        os.makedirs(f"{EP}/check2", exist_ok=True)
        for ts in sys.argv[2:]: render_frame(float(ts)).resize((540, 960)).save(f"{EP}/check2/f_{float(ts):06.2f}.jpg", quality=85)
    else:
        n = int(math.ceil(E.TOTAL * FPS)); out = f"{EP}/ep1_picture2.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(render_frame(i / FPS).tobytes())
            if i % 240 == 0: print(f"{i}/{n}", flush=True)
        p.stdin.close(); p.wait(); print("done", out)
