"""Clean the ChatGPT cutouts and compose the ep 1 key frames. Usage: python compose.py"""
import os, math, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

EP = "/home/claude/ep1"; RAW = f"{EP}/chatgpt-raw"; CA = f"{EP}/claude-assets"; REN = "/home/claude/sets/final"
CLEAN = f"{EP}/cutouts-clean"; KEY = f"{EP}/keyframes"; LAY = f"{EP}/layers"
for d in (CLEAN, KEY, LAY): os.makedirs(d, exist_ok=True)
INK, FROST, AUB, VIO, HAZ, LIME, BERRY = "#1C1622", "#F3EFE6", "#2A1238", "#751AF2", "#FFC400", "#CCFF00", "#FF0F7B"
SAND, WOOD, STRING = "#D9B98A", "#7A5634", "#B3242C"
FONT = "/root/.fonts/Gabarito-VF.ttf"

def font(size, wt=800):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f

def svg(body, w, h, name=None):
    s = f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'>{body}</svg>"
    p = f"{LAY}/{name}.svg" if name else tempfile.mktemp(suffix=".svg")
    open(p, "w").write(s); png = p[:-4] + ".png"
    subprocess.run(["rsvg-convert", p, "-o", png], check=True)
    return Image.open(png).convert("RGBA")

def clean(name):
    """Drop faint halo pixels and stray specks, soften the edge by 1 px."""
    im = Image.open(f"{RAW}/{name}.png").convert("RGBA"); a = np.array(im)
    alpha = a[..., 3].copy(); alpha[alpha < 60] = 0
    n, lab, stats, _ = cv2.connectedComponentsWithStats((alpha > 0).astype(np.uint8), 8)
    keep = np.zeros(n, bool); keep[1:] = stats[1:, cv2.CC_STAT_AREA] > 0.002 * alpha.size
    alpha[~keep[lab]] = 0
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8), 1)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
    a[..., 3] = alpha; out = Image.fromarray(a); out = out.crop(out.getbbox())
    out.save(f"{CLEAN}/{name}.png"); return out

def fit(im, w=None, h=None):
    r = (w / im.width) if w else (h / im.height)
    return im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)

def put(canvas, im, cx, cy, rot=0):
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    canvas.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))

def bg(col=AUB): return Image.new("RGBA", (1080, 1920), col)
def L(name): return Image.open(f"{CA}/{name}.png").convert("RGBA")
def save(c, name): c.convert("RGB").save(f"{KEY}/{name}.png")

cut = {n: clean(n) for n in ["R1-hiker", "R2-cow-skull", "R3-cracker-packets", "R4-carrot", "R5-locked-cookie-jar",
                             "R6-sound-meter", "R7-pendant-lamp", "R8-instant-film", "R10-magnifying-glass", "R11-broom-handle"]}
bag = L("bag-sour-shock-cutout")

# ---- new Claude layers that needed the ChatGPT assets ----
price_tag = svg(f"<g transform='rotate(-5 230 90)'><rect x='20' y='20' width='420' height='130' fill='{HAZ}' stroke='{INK}' stroke-width='6'/>"
                f"<text x='45' y='78' font-family='Gabarito' font-weight='900' font-size='46' fill='{INK}'>2 for 1</text>"
                f"<text x='45' y='124' font-family='Gabarito' font-weight='700' font-size='30' fill='{INK}'>offer ends when you do</text></g>", 470, 190, "shelf-price-tag")
mirage = svg("".join(f"<path d='M{20+i*14} {30+i*34} q40 -16 80 0 t80 0 t80 0 t80 0' stroke='{FROST}' stroke-width='6' fill='none' stroke-linecap='round' opacity='0.8'/>" for i in range(4)), 420, 170, "mirage-shimmer")
sand_mound = svg(f"<path d='M0 150 Q120 30 260 60 T520 150 Z' fill='{SAND}' stroke='{INK}' stroke-width='6'/>", 520, 156, "sand-mound")
table = svg(f"<rect x='-10' y='0' width='1100' height='70' fill='{WOOD}' stroke='{INK}' stroke-width='8'/><rect x='-10' y='70' width='1100' height='640' fill='#5E4128' stroke='{INK}' stroke-width='8'/>", 1080, 720, "table")
shelf = svg(f"<rect x='40' y='0' width='620' height='40' fill='{WOOD}' stroke='{INK}' stroke-width='7'/>"
            f"<path d='M120 40 v90 l70 -90 M580 40 v90 l-70 -90' stroke='{INK}' stroke-width='9' fill='none'/>", 700, 140, "high-shelf")
stool = svg(f"<g transform='translate(60,20) rotate(90 120 120)'><rect x='20' y='20' width='200' height='34' fill='{BERRY}' stroke='{INK}' stroke-width='6'/>"
            f"<path d='M50 54 l-16 150 M190 54 l16 150 M42 140 h156' stroke='{INK}' stroke-width='12'/></g>", 320, 280, "stool-knocked-over")
ceiling_crack = svg(f"<rect width='1080' height='140' fill='#3A1F4C' stroke='{INK}' stroke-width='8'/>"
                    f"<path d='M470 140 l20 -40 l-30 -30 l40 -40 M610 140 l-15 -50 l35 -25 l-10 -50 M540 140 l0 -30' stroke='{INK}' stroke-width='6' fill='none'/>", 1080, 150, "ceiling-crack")
for n, im in [("shelf-price-tag", price_tag), ("mirage-shimmer", mirage), ("sand-mound", sand_mound), ("table", table),
              ("high-shelf", shelf), ("stool-knocked-over", stool), ("ceiling-crack", ceiling_crack)]:
    im.save(f"{CA}/{n}.png")

# polaroid with the bag inside the picture area, SUSPECT written on the strip
def polaroid_with(img, caption):
    p = cut["R8-instant-film"].copy(); W, H = p.size
    win = (int(W * 0.06), int(H * 0.09), int(W * 0.94), int(H * 0.74))  # grey picture area
    ph = Image.new("RGBA", (win[2] - win[0], win[3] - win[1]), "#4A2A5E")
    put(ph, fit(img, h=int(ph.height * 0.92)), ph.width / 2, ph.height / 2)
    p.alpha_composite(ph, win[:2])
    d = ImageDraw.Draw(p); f = font(int(H * 0.075), 800)
    d.text((W / 2, H * 0.86), caption, font=f, fill=INK, anchor="mm")
    return p
suspect = polaroid_with(bag, "suspect"); suspect.save(f"{LAY}/polaroid-suspect.png")

# meter: paint out the baked needle, add the labels and a needle that can rotate
def meter_parts():
    m = cut["R6-sound-meter"]; a = np.array(m)
    # needle and pivot positions found on the raw cutout, mapped onto the cropped one
    raw = Image.open(f"{RAW}/R6-sound-meter.png"); ox, oy = raw.getbbox()[:2]
    piv = (680 - ox, 1272 - oy); tip = (190 - ox, 1140 - oy)
    mask = np.zeros(a.shape[:2], np.uint8)
    cv2.line(mask, (int(tip[0]), int(tip[1])), (int(piv[0] - 40), int(piv[1] - 10)), 255, 16)
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mask, 9, cv2.INPAINT_TELEA)
    a[..., :3] = rgb; body = Image.fromarray(a)
    d = ImageDraw.Draw(body)
    for i, (w, ang) in enumerate([("whisper", 133), ("chewing", 107), ("broccoli", 79), ("divorce", 50)]):
        r = 385; x = piv[0] + r * math.cos(math.radians(ang)); y = piv[1] - r * math.sin(math.radians(ang))
        t = Image.new("RGBA", (360, 80), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
        td.text((180, 40), w, font=font(44, 800), fill=STRING if w == "divorce" else INK, anchor="mm")
        put(body, t, x, y, ang - 90)
    cap = cv2.cvtColor(np.array(Image.open(f"{RAW}/R6-sound-meter.png").convert("RGB")), cv2.COLOR_RGB2BGR)  # pivot cap re-pasted later
    return body, piv
meter, piv = meter_parts()
cap = Image.open(f"{RAW}/R6-sound-meter.png").convert("RGBA").crop((630, 1222, 732, 1324))
def needle_layer(size, piv, ang, length=470):
    S = 3; im = Image.new("RGBA", (size[0] * S, size[1] * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    px, py = piv[0] * S, piv[1] * S; a = math.radians(ang)
    tx, ty = px + length * S * math.cos(a), py - length * S * math.sin(a)
    nx, ny = -math.sin(a) * 5 * S, -math.cos(a) * 5 * S
    d.polygon([(px + nx, py + ny), (px - nx, py - ny), (tx, ty)], fill=(28, 22, 34, 255))
    return im.resize(size, Image.LANCZOS)
def meter_at(ang):
    m = meter.copy(); m.alpha_composite(needle_layer(m.size, piv, ang)); m.alpha_composite(cap, (int(piv[0] - 51), int(piv[1] - 51)))
    return m
meter.save(f"{LAY}/meter-body-no-needle.png"); meter_at(165).save(f"{LAY}/meter-rest.png"); meter_at(42).save(f"{LAY}/meter-slammed.png")

# ---- key frames ----
# K01 aisle with the price tag
c = Image.open(f"{REN}/CAM_hand_reach.png").convert("RGBA"); put(c, price_tag, 300, 1500); save(c, "K01-aisle-price-tag")

# K02 evidence room
c = L("bg-evidence-room"); put(c, fit(cut["R7-pendant-lamp"], h=540), 540, 262)
put(c, fit(suspect, w=250), 560, 860, -3)
put(c, fit(L("title-card"), w=980), 540, 1700); save(c, "K02-evidence-room")

# K03 desert
c = L("bg-desert"); put(c, fit(mirage, w=330), 780, 1150); put(c, fit(bag, h=330), 780, 960)
skull = fit(cut["R2-cow-skull"], w=420); put(c, skull, 800, 1660); put(c, fit(sand_mound, w=620), 800, 1790)
put(c, fit(cut["R1-hiker"], w=640), 330, 1430); put(c, fit(L("trick-tab-01"), w=900), 540, 180); save(c, "K03-desert-shine")

# K04 crackers
c = bg(); put(c, table, 540, 1560); packs = fit(cut["R3-cracker-packets"], w=760); put(c, packs, 540, 1240 - packs.height / 2)
put(c, fit(L("cracker-sticker"), w=150), 540 + 190, 1240 - packs.height / 2, 8); put(c, fit(L("trick-tab-02"), w=900), 540, 180); save(c, "K04-crackers-face")

# K05 carrot, witness #3
c = bg(); put(c, table, 540, 1560); car = fit(cut["R4-carrot"], w=900).rotate(4, Image.BICUBIC, expand=True); put(c, car, 540, 1180)
put(c, fit(L("carrot-face"), w=190), 650, 1160, 4); put(c, fit(L("carrot-name-tag"), w=300), 700, 1330, -6); save(c, "K05-carrot-witness")

# K06 evidence macro under the magnifier (the lens shows a 1.6x zoom of what's under it)
c = Image.open(f"{REN}/CAM_evidence_macro.png").convert("RGBA"); mag = fit(cut["R10-magnifying-glass"], w=560)
lens_c = (540, 1240); lr = int(mag.width * 0.36)
z = c.crop((lens_c[0] - lr // 1.6, lens_c[1] - lr // 1.6, lens_c[0] + lr // 1.6, lens_c[1] + lr // 1.6)).resize((2 * lr, 2 * lr), Image.LANCZOS)
m = Image.new("L", z.size, 0); ImageDraw.Draw(m).ellipse((0, 0, z.width, z.height), fill=255); c.paste(z, (lens_c[0] - lr, lens_c[1] - lr), m)
put(c, mag, lens_c[0] + 2, lens_c[1] + mag.height / 2 - mag.width * 0.43)
put(c, fit(L("note-rejected-names"), w=300), 860, 1770, 6); put(c, fit(L("trick-tab-03"), w=900), 540, 150); save(c, "K06-macro-dessert-name")

# K07 lineup with the height chart note
c = Image.open(f"{REN}/CAM_lineup_wide.png").convert("RGBA"); put(c, fit(L("note-height-chart"), w=230), 900, 560, -4)
put(c, fit(L("trick-tab-04"), w=900), 540, 150); save(c, "K07-lineup-forbidden")

# K08 cookie jar on the high shelf, knocked-over stool below
c = bg(); put(c, shelf, 540, 760); put(c, fit(cut["R5-locked-cookie-jar"], h=520), 540, 432)
put(c, stool, 380, 1690); c.alpha_composite(Image.new("RGBA", (1080, 120), "#3A1F4C"), (0, 1800))
save(c, "K08-cookie-jar-forbidden")

# K09 meter slammed, broom poking through the ceiling
c = bg(); put(c, fit(cut["R11-broom-handle"], h=700), 540, 300, 0)
c.alpha_composite(ceiling_crack, (0, 0)); put(c, fit(meter_at(42), h=1100), 600, 1220)
put(c, fit(L("trick-tab-05"), w=820), 540, 1830); save(c, "K09-meter-crunch")

# K10 end card with lower third and sources tag
c = Image.open(f"{REN}/CAM_endcard.png").convert("RGBA"); put(c, L("lower-third-follow"), 540, 1640); put(c, L("tag-sources"), 540, 1780)
save(c, "K10-endcard")

# contact sheet
ks = sorted(os.listdir(KEY)); W, H = 270, 480; sheet = Image.new("RGB", (W * 5, (H + 30) * 2), "#8a8790"); d = ImageDraw.Draw(sheet)
for i, k in enumerate(ks):
    im = Image.open(f"{KEY}/{k}").resize((W, H)); x, y = (i % 5) * W, (i // 5) * (H + 30); sheet.paste(im, (x, y)); d.text((x + 8, y + H + 6), k[:-4], font=font(16, 700), fill=INK)
sheet.save(f"{EP}/ep1-keyframes-sheet.jpg", quality=85); print("done", len(ks))
