"""Pixel-art animated banner: a virtual drug perturbs a cell.
Draws at 200x112 and upscales 4x (nearest) for a crisp pixel look."""
import math, sys
from PIL import Image, ImageDraw

W, H, SCALE = 200, 112, 4
OUT = sys.argv[1] if len(sys.argv) > 1 else 'virtual_cell.gif'

C = dict(bg=(18, 22, 38), grid=(26, 31, 52), mem=(110, 200, 255), memd=(60, 120, 190),
         cyto=(30, 48, 78), cyto2=(38, 62, 98), nuc=(150, 110, 230), nucd=(95, 70, 170),
         dna=(205, 180, 255), rec=(255, 210, 90), recd=(180, 140, 40), drug=(255, 95, 120),
         drugd=(170, 50, 80), sig=(120, 255, 170), up=(255, 110, 100), down=(90, 170, 255),
         txt=(235, 240, 255), dim=(120, 130, 160), ok=(120, 255, 170), panel=(24, 30, 50),
         panel2=(44, 54, 84), mito=(255, 160, 80))

# 3x5 pixel font
F = {
 'A':'010101111101101','B':'110101110101110','C':'011100100100011','D':'110101101101110',
 'E':'111100110100111','F':'111100110100100','G':'011100101101011','H':'101101111101101',
 'I':'111010010010111','K':'101101110101101','L':'100100100100111','M':'101111111101101',
 'N':'110101101101101','O':'010101101101010','P':'110101110100100','R':'110101110101101',
 'S':'011100010001110','T':'111010010010010','U':'101101101101111','V':'101101101101010',
 'W':'101101111111101','X':'101101010101101','Y':'101101010010010','Z':'111001010100111',
 '0':'111101101101111','1':'010110010010111','2':'110001010100111','3':'110001010001110',
 '4':'101101111001001','5':'111100110001110','6':'011100111101111','7':'111001010010010',
 '8':'111101111101111','9':'111101111001110',' ':'000000000000000','.':'000000000000010',
 '-':'000000111000000','>':'100010001010100',':':'000010000010000','/':'001001010100100',
 '+':'000010111010000','Q':'010101101111011',
}

def text(d, x, y, s, col):
    for ch in s.upper():
        g = F.get(ch, F[' '])
        for i, b in enumerate(g):
            if b == '1':
                d.point((x + i % 3, y + i // 3), fill=col)
        x += 4
    return x

def tw(s):
    return len(s) * 4 - 1

CX, CY, R = 70, 60, 34          # cell
NX, NY, NR = 74, 62, 13         # nucleus
REC_ANG = [200, 245, 290, 335, 20, 65, 110, 155]
TARGET = 0                      # receptor at 200 deg (left side) is the drug target
GENES = [9, 6, 11, 7, 10, 5, 8, 9]
DELTA = [+7, -3, +4, 0, -5, +6, -2, +3]

def ang(a, r, cx=CX, cy=CY):
    t = math.radians(a)
    return cx + r * math.cos(t), cy + r * math.sin(t)

def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def drug(d, x, y, col=None):
    x, y = int(x), int(y)
    c = col or C['drug']
    # small hexagon-ish molecule with a tail
    d.rectangle((x - 2, y - 1, x + 2, y + 1), fill=c)
    d.rectangle((x - 1, y - 2, x + 1, y + 2), fill=c)
    d.point((x, y), fill=C['drugd'])
    d.point((x + 3, y - 2), fill=c); d.point((x + 4, y - 3), fill=c)

def draw_cell(d, f, state):
    # cytoplasm with checker dither
    d.ellipse((CX - R, CY - R, CX + R, CY + R), fill=C['cyto'])
    for yy in range(CY - R, CY + R):
        for xx in range(CX - R, CX + R):
            if (xx + yy) % 4 == 0 and (xx - CX) ** 2 + (yy - CY) ** 2 < (R - 3) ** 2:
                d.point((xx, yy), fill=C['cyto2'])
    # organelles
    for (mx, my) in [(52, 44), (82, 80), (50, 76)]:
        d.rectangle((mx, my, mx + 5, my + 2), fill=C['mito'])
        d.point((mx + 1, my + 1), fill=C['cyto']); d.point((mx + 4, my + 1), fill=C['cyto'])
    # membrane (wobbling)
    wob = 1 if state.get('stress') else 0
    for a in range(0, 360, 3):
        rr = R + (wob * math.sin(math.radians(a * 3) + f * 0.6))
        x, y = ang(a, rr)
        d.point((int(x), int(y)), fill=C['mem'])
        x, y = ang(a, rr - 1)
        d.point((int(x), int(y)), fill=C['memd'])
    # nucleus
    nc = state.get('nuc', C['nuc'])
    d.ellipse((NX - NR, NY - NR, NX + NR, NY + NR), fill=C['nucd'])
    d.ellipse((NX - NR + 1, NY - NR + 1, NX + NR - 1, NY + NR - 1), fill=nc)
    # DNA squiggle
    for i in range(-8, 9):
        yy = NY + int(3 * math.sin(i * 0.8 + f * 0.25))
        d.point((NX + i, yy), fill=C['dna'])
        d.point((NX + i, NY - (yy - NY)), fill=C['dna'])
    # receptors
    for i, a in enumerate(REC_ANG):
        x, y = ang(a, R + 1)
        col = C['rec']
        if i == TARGET and state.get('bound'):
            col = C['sig'] if (f // 2) % 2 == 0 else C['rec']
        d.rectangle((int(x) - 1, int(y) - 1, int(x) + 1, int(y) + 1), fill=col)
        x2, y2 = ang(a, R + 3)
        d.point((int(x2), int(y2)), fill=C['recd'])

def draw_panel(d, f, prog, pred, show_pred):
    x0, y0, x1, y1 = 120, 22, 194, 104
    d.rectangle((x0, y0, x1, y1), fill=C['panel'])
    d.rectangle((x0, y0, x1, y0), fill=C['panel2']); d.rectangle((x0, y1, x1, y1), fill=C['panel2'])
    d.rectangle((x0, y0, x0, y1), fill=C['panel2']); d.rectangle((x1, y0, x1, y1), fill=C['panel2'])
    text(d, x0 + 4, y0 + 4, 'GENE EXPRESSION', C['dim'])
    base = y1 - 14
    d.line((x0 + 4, base + 1, x1 - 4, base + 1), fill=C['panel2'])
    for i, (g, dl) in enumerate(zip(GENES, DELTA)):
        bx = x0 + 7 + i * 8
        v = g + dl * prog
        col = C['dim'] if prog < 0.05 or dl == 0 else (C['up'] if dl > 0 else C['down'])
        d.rectangle((bx, base - int(v * 2.2), bx + 4, base), fill=col)
        if show_pred:   # predicted marker
            pv = g + dl * pred
            py = base - int(pv * 2.2) - 2
            d.rectangle((bx, py, bx + 4, py), fill=C['txt'])
    text(d, x0 + 4, y1 - 9, 'G1 . . . . . . G8', C['dim'])
    if show_pred:
        d.rectangle((x0 + 4, y0 + 15, x0 + 8, y0 + 15), fill=C['txt'])
        text(d, x0 + 11, y0 + 13, 'PREDICTED', C['txt'])

STEPS = [
    ('1 DRUG ENTERS', 22),
    ('2 BINDS TARGET', 14),
    ('3 SIGNAL CASCADE', 22),
    ('4 GENES SHIFT', 18),
    ('5 MODEL PREDICTS', 24),
]

def frames():
    out = []
    rx, ry = ang(REC_ANG[TARGET], R + 5)
    path = [ang(REC_ANG[TARGET], R - 3)] + [(52, 56), (58, 64), (64, 60)] + [(NX - NR + 1, NY)]
    t = 0
    for si, (label, n) in enumerate(STEPS):
        for k in range(n):
            u = k / max(1, n - 1)
            im = Image.new('RGB', (W, H), C['bg'])
            d = ImageDraw.Draw(im)
            for gx in range(0, W, 8):
                for gy in range(0, H, 8):
                    d.point((gx, gy), fill=C['grid'])
            st = {}
            prog, pred, showp = 0.0, 0.0, False
            if si >= 1: st['bound'] = True
            if si >= 3: prog = ease(u) if si == 3 else 1.0
            if si >= 3: st['nuc'] = (175, 120, 235) if (t // 3) % 2 else C['nuc']
            if si == 4:
                showp = True; pred = ease(u * 1.4) * 0.95
                st['stress'] = True
            draw_cell(d, t, st)
            # drug
            if si == 0:
                sx, sy = 4, 30
                e = ease(u)
                x = sx + (rx - sx) * e
                y = sy + (ry - sy) * e + 3 * math.sin(u * 9)
                drug(d, x, y)
                text(d, int(x) - 7, int(y) - 9, 'DRUG', C['drug'])
                for j in range(1, 4):   # trail
                    if e - j * 0.06 > 0:
                        ee = e - j * 0.06
                        d.point((int(sx + (rx - sx) * ee), int(sy + (ry - sy) * ee)), fill=C['drugd'])
            else:
                drug(d, rx, ry)
            if si == 1:  # binding sparkle
                r = 2 + (k % 4)
                for a in range(0, 360, 45):
                    x, y = ang(a, r, rx, ry)
                    d.point((int(x), int(y)), fill=C['txt'])
            if si == 2 or si == 3:  # signal pulses along path
                L = len(path) - 1
                for p in range(3):
                    s = (u * 1.6 - p * 0.25) if si == 2 else ((k / n + p / 3) % 1)
                    if 0 <= s <= 1:
                        seg = min(int(s * L), L - 1)
                        lt = s * L - seg
                        (ax, ay), (bx, by) = path[seg], path[seg + 1]
                        x, y = ax + (bx - ax) * lt, ay + (by - ay) * lt
                        d.rectangle((int(x) - 1, int(y) - 1, int(x), int(y)), fill=C['sig'])
            if si >= 3:  # mRNA leaving nucleus
                for m in range(4):
                    a = (t * 7 + m * 90) % 360
                    r = NR + 3 + ((t + m * 5) % 9)
                    x, y = ang(a, r, NX, NY)
                    col = C['up'] if m % 2 == 0 else C['down']
                    d.point((int(x), int(y)), fill=col); d.point((int(x) + 1, int(y)), fill=col)
            draw_panel(d, t, prog, pred, showp)
            # header + step label
            text(d, 4, 4, 'VIRTUAL CELL LAB', C['txt'])
            text(d, 4 + tw('VIRTUAL CELL LAB') + 4, 4, '/ PERTURBATION', C['dim'])
            d.rectangle((4, H - 10, 4 + tw(label) + 3, H - 2), fill=C['panel'])
            text(d, 6, H - 8, label, C['ok'] if si == 4 else C['txt'])
            # progress dots
            for j in range(len(STEPS)):
                col = C['ok'] if j <= si else C['panel2']
                d.rectangle((W - 6 - (len(STEPS) - j) * 5, 6, W - 4 - (len(STEPS) - j) * 5, 8), fill=col)
            if si == 4 and u > 0.6 and (k // 2) % 2 == 0:
                text(d, 160, 35, 'MATCH', C['ok'])
            out.append(im.resize((W * SCALE, H * SCALE), Image.NEAREST))
            t += 1
    return out

fr = frames()
pal = [f.quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in fr]
durs = [90] * len(pal)
# hold the last frame of each step a little longer
idx = 0
for _, n in STEPS:
    idx += n
    durs[idx - 1] = 700
pal[0].save(OUT, save_all=True, append_images=pal[1:], duration=durs, loop=0, optimize=True, disposal=1)
print(OUT, len(pal), 'frames')
