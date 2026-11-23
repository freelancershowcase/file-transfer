"""Simple 2D cartoon assets for Design conspiracies? ep 1. Usage: python make_assets.py <outdir>"""
import os, subprocess, sys, math
OUT = sys.argv[1] if len(sys.argv) > 1 else "claude-assets"
os.makedirs(OUT, exist_ok=True)
INK, FROST, AUB, VIO, HAZ, LIME, BERRY = "#1C1622", "#F3EFE6", "#2A1238", "#751AF2", "#FFC400", "#CCFF00", "#FF0F7B"
CORK, STRING, NOTE, SAND, DUNE = "#B4895B", "#B3242C", "#F6E7A8", "#D9B98A", "#C9A473"
F = "font-family='Gabarito'"

def save(name, w, h, body):
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>{body}</svg>"
    p = os.path.join(OUT, name)
    open(p + ".svg", "w").write(svg)
    subprocess.run(["rsvg-convert", p + ".svg", "-o", p + ".png"], check=True)

def note(x, y, lines, rot=0, w=250, size=30, col=NOTE):
    h = 70 + 40 * len(lines)
    t = "".join(f"<text x='22' y='{58 + i*40}' {F} font-weight='600' font-size='{size}' fill='{INK}'>{l}</text>" for i, l in enumerate(lines))
    return (f"<g transform='translate({x},{y}) rotate({rot})'><rect width='{w}' height='{h}' fill='{col}' stroke='{INK}' stroke-width='4'/>"
            f"{t}<circle cx='{w/2}' cy='8' r='11' fill='{BERRY}' stroke='{INK}' stroke-width='4'/></g>")

def pin(x, y, c=BERRY):
    return f"<circle cx='{x}' cy='{y}' r='12' fill='{c}' stroke='{INK}' stroke-width='4'/>"

# 1 evidence room background
s = f"<rect width='1080' height='1920' fill='{AUB}'/>"
s += f"<line x1='540' y1='0' x2='540' y2='170' stroke='{INK}' stroke-width='6'/>"  # lamp cord, realistic lamp goes here
s += f"<rect x='90' y='420' width='900' height='1080' fill='{CORK}' stroke='{INK}' stroke-width='8'/>"
pts = [(260, 508), (790, 548), (345, 1008), (750, 1074), (560, 798)]
for a, b in [(0, 4), (1, 4), (2, 4), (3, 4), (0, 2), (1, 3)]:
    s += f"<line x1='{pts[a][0]}' y1='{pts[a][1]}' x2='{pts[b][0]}' y2='{pts[b][1]}' stroke='{STRING}' stroke-width='5'/>"
s += f"<rect x='90' y='1500' width='900' height='34' fill='{INK}'/>"
s += note(150, 500, ["is cereal", "soup?"], -4, 220)
s += note(660, 540, ["carrots: still", "not talking"], 5, 260)
s += note(220, 1000, ["who approved", "fibre?"], 3, 250)
# retracted paper with an apple and a sticker (hidden Wansink joke)
s += (f"<g transform='translate(600,1080) rotate(-6)'><rect width='300' height='230' fill='{FROST}' stroke='{INK}' stroke-width='4'/>"
      f"<circle cx='150' cy='105' r='55' fill='{STRING}' stroke='{INK}' stroke-width='4'/><path d='M150 50 q10 -25 30 -28' stroke='{INK}' stroke-width='5' fill='none'/>"
      f"<circle cx='168' cy='95' r='14' fill='{HAZ}' stroke='{INK}' stroke-width='3'/>"
      f"<g transform='translate(150,192) rotate(-8)'><rect x='-135' y='-30' width='270' height='60' fill='none' stroke='{STRING}' stroke-width='6'/>"
      f"<text x='0' y='14' text-anchor='middle' {F} font-weight='900' font-size='40' fill='{STRING}' letter-spacing='3'>RETRACTED x2</text></g></g>")
s += f"<rect x='470' y='790' width='180' height='140' fill='{FROST}' stroke='{INK}' stroke-width='4'/>"  # empty polaroid slot for the bag
s += f"<text x='560' y='915' text-anchor='middle' {F} font-weight='700' font-size='22' fill='{INK}'>SUSPECT</text>"
s += pin(750, 1074) + pin(560, 798)
save("bg-evidence-room", 1080, 1920, s)

# 2 title card
s = (f"<g transform='rotate(-3 540 300)'><rect x='80' y='180' width='920' height='170' fill='{INK}'/>"
     f"<text x='540' y='300' text-anchor='middle' {F} font-weight='900' font-size='84' fill='{FROST}'>Design conspiracies?</text>"
     f"<rect x='300' y='370' width='480' height='70' fill='{FROST}' stroke='{INK}' stroke-width='5'/>"
     f"<text x='540' y='418' text-anchor='middle' {F} font-weight='700' font-size='34' fill='{INK}'>#1  junk food tricks</text></g>"
     f"<circle cx='1010' cy='120' r='56' fill='{HAZ}' stroke='{INK}' stroke-width='6'/>"
     f"<text x='1010' y='138' text-anchor='middle' {F} font-weight='900' font-size='52' fill='{INK}'>?</text>")
save("title-card", 1080, 520, s)

# 3 trick tabs
for i, (word, col) in enumerate([("SHINE", VIO), ("CARTOON FACE", BERRY), ("DESSERT NAME", LIME), ("FORBIDDEN", HAZ), ("CRUNCH", FROST)], 1):
    tc = FROST if col in (VIO, BERRY) else INK
    s = (f"<path d='M20 70 h220 l30 -50 h300 l30 50 h420 v170 h-1000 z' fill='{col}' stroke='{INK}' stroke-width='6'/>"
         f"<text x='60' y='190' {F} font-weight='900' font-size='88' fill='{tc}'>{word}</text>"
         f"<text x='290' y='60' {F} font-weight='700' font-size='30' fill='{tc}'>TRICK 0{i}</text>")
    save(f"trick-tab-0{i}", 1040, 260, s)

# 4 desert
s = f"<rect width='1080' height='1920' fill='#5B3A6E'/><circle cx='800' cy='420' r='110' fill='{HAZ}' stroke='{INK}' stroke-width='6'/>"
s += f"<path d='M0 1100 Q300 980 560 1080 T1080 1040 V1920 H0Z' fill='{DUNE}' stroke='{INK}' stroke-width='6'/>"
s += f"<path d='M0 1300 Q380 1200 700 1290 T1080 1260 V1920 H0Z' fill='{SAND}' stroke='{INK}' stroke-width='6'/>"
s += (f"<rect x='150' y='1060' width='16' height='300' fill='#8A6440' stroke='{INK}' stroke-width='4'/>"
      f"<g transform='rotate(-4 160 1080)'><rect x='40' y='1040' width='330' height='70' fill='{FROST}' stroke='{INK}' stroke-width='5'/>"
      f"<text x='60' y='1088' {F} font-weight='800' font-size='30' fill='{INK}'>NEXT WATER 400 KM</text>"
      f"<rect x='40' y='1120' width='330' height='70' fill='{FROST}' stroke='{INK}' stroke-width='5'/>"
      f"<text x='60' y='1168' {F} font-weight='800' font-size='30' fill='{INK}'>NEXT SNACK 2 M</text></g>")
save("bg-desert", 1080, 1920, s)

# 5 carrot face and name tag (place on the realistic carrot)
s = (f"<ellipse cx='70' cy='60' rx='22' ry='14' fill='{FROST}' stroke='{INK}' stroke-width='5'/><circle cx='70' cy='66' r='7' fill='{INK}'/>"
     f"<ellipse cx='150' cy='60' rx='22' ry='14' fill='{FROST}' stroke='{INK}' stroke-width='5'/><circle cx='150' cy='66' r='7' fill='{INK}'/>"
     f"<line x1='44' y1='38' x2='96' y2='44' stroke='{INK}' stroke-width='6'/><line x1='124' y1='44' x2='176' y2='38' stroke='{INK}' stroke-width='6'/>"
     f"<line x1='90' y1='118' x2='130' y2='118' stroke='{INK}' stroke-width='6' stroke-linecap='round'/>")
save("carrot-face", 220, 160, s)
s = (f"<rect x='10' y='10' width='300' height='110' fill='{FROST}' stroke='{INK}' stroke-width='5'/><rect x='10' y='10' width='300' height='36' fill='{BERRY}' stroke='{INK}' stroke-width='5'/>"
     f"<text x='160' y='38' text-anchor='middle' {F} font-weight='800' font-size='24' fill='{FROST}'>HELLO MY NAME IS</text>"
     f"<text x='160' y='98' text-anchor='middle' {F} font-weight='800' font-size='38' fill='{INK}'>witness #3</text>")
save("carrot-name-tag", 320, 130, s)

# 6 invented cracker mascot sticker (for the identical cracker pack)
rays = "".join(f"<line x1='{100+60*math.cos(a)}' y1='{100+60*math.sin(a)}' x2='{100+88*math.cos(a)}' y2='{100+88*math.sin(a)}' stroke='{INK}' stroke-width='7' stroke-linecap='round'/>" for a in [k*math.pi/6 for k in range(12)])
s = (f"{rays}<circle cx='100' cy='100' r='56' fill='{HAZ}' stroke='{INK}' stroke-width='6'/>"
     f"<rect x='58' y='82' width='38' height='22' rx='4' fill='{INK}'/><rect x='104' y='82' width='38' height='22' rx='4' fill='{INK}'/><line x1='96' y1='90' x2='104' y2='90' stroke='{INK}' stroke-width='5'/>"
     f"<path d='M74 124 q26 22 52 0' stroke='{INK}' stroke-width='6' fill='none' stroke-linecap='round'/>")
save("cracker-sticker", 200, 200, s)

# 7 rejected names note, 8 height chart note, 9 meter labels
s = note(10, 20, ["rejected names:", "Steamed Regret", "Fibre Friends", "Tree (small)", "Green Obligation"], 0, 360)
for i in range(4): s += f"<line x1='30' y1='{120 + i*40}' x2='{330 - i*25}' y2='{112 + i*40}' stroke='{STRING}' stroke-width='5'/>"
save("note-rejected-names", 400, 300, s)
save("note-height-chart", 320, 200, note(10, 20, ["you must be", "this tall", "to resist"], 0, 290))
for i, w in enumerate(["whisper", "chewing", "broccoli", "divorce"]):
    col = STRING if w == "divorce" else INK
    save(f"meter-label-{i+1}-{w}", 260, 70, f"<text x='130' y='50' text-anchor='middle' {F} font-weight='800' font-size='42' fill='{col}'>{w}</text>")

# 10 lower third and sources tag
s = (f"<rect x='10' y='10' width='700' height='120' fill='{INK}'/><rect x='10' y='10' width='22' height='120' fill='{LIME}'/>"
     f"<text x='60' y='62' {F} font-weight='600' font-size='30' fill='{FROST}'>follow for more design conspiracies</text>"
     f"<text x='60' y='112' {F} font-weight='900' font-size='44' fill='{LIME}'>Jaz Designs</text>")
save("lower-third-follow", 720, 140, s)
save("tag-sources", 520, 90, f"<rect x='5' y='5' width='510' height='80' fill='{FROST}' stroke='{INK}' stroke-width='5'/><text x='260' y='58' text-anchor='middle' {F} font-weight='700' font-size='34' fill='{INK}'>Sources in the description</text>")

# 11 speech bubbles, empty (frost fill, flavour ring)
for name, ring in [("zing", LIME), ("pip", BERRY)]:
    s = (f"<path d='M40 30 h520 a30 30 0 0 1 30 30 v170 a30 30 0 0 1 -30 30 h-380 l-80 70 l10 -70 h-70 a30 30 0 0 1 -30 -30 v-170 a30 30 0 0 1 30 -30z' fill='{FROST}' stroke='{ring}' stroke-width='16'/>"
         f"<path d='M40 30 h520 a30 30 0 0 1 30 30 v170 a30 30 0 0 1 -30 30 h-380 l-80 70 l10 -70 h-70 a30 30 0 0 1 -30 -30 v-170 a30 30 0 0 1 30 -30z' fill='none' stroke='{INK}' stroke-width='5'/>")
    save(f"bubble-{name}", 620, 360, s)

# 12 lure hook with the word
s = (f"<line x1='200' y1='0' x2='200' y2='330' stroke='{INK}' stroke-width='5'/>"
     f"<path d='M200 330 v90 a50 50 0 0 1 -100 0 v-20 l-22 26' stroke='{INK}' stroke-width='12' fill='none' stroke-linecap='round'/>"
     f"<text x='250' y='300' {F} font-weight='900' font-size='110' fill='{HAZ}' stroke='{INK}' stroke-width='5' paint-order='stroke'>luuure</text>")
save("sfx-luuure-hook", 640, 500, s)
print("assets:", len([f for f in os.listdir(OUT) if f.endswith('.png')]))
