"""Bannière et tuiles du profil GitHub de kaz, en art ASCII animé.

Principe : on dessine d'abord la scène en couleur à haute résolution (Pillow),
puis on la découpe en cellules ; chaque cellule devient un caractère choisi
selon sa luminosité (« .:-=+*#%@ »), dessiné dans sa couleur. On recommence
pour chaque image de l'animation et on enregistre un WebP animé, plus une
image fixe pour les visiteurs qui ont réduit les animations.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
FONT = "C:/Windows/Fonts/consola.ttf"
RAMP = " .:-=+*#%@"
BG = (11, 10, 20)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def to_ascii(scene, cw, ch, font, boost=1.9):
    """Transforme une image couleur en image d'art ASCII de même taille."""
    w, h = scene.size
    cols, rows = w // cw, h // ch
    small = scene.resize((cols, rows), Image.BOX)
    out = Image.new("RGB", (cols * cw, rows * ch), BG)
    d = ImageDraw.Draw(out)
    px = small.load()
    for y in range(rows):
        for x in range(cols):
            r, g, b = px[x, y]
            lum = ((0.3 * r + 0.59 * g + 0.11 * b) / 255) ** 0.55
            i = min(int(lum * len(RAMP) * 1.05), len(RAMP) - 1)
            c = RAMP[i]
            if c == " ":
                continue
            col = tuple(min(255, int(v * boost) + 18) for v in (r, g, b))
            d.text((x * cw, y * ch - 1), c, fill=col, font=font)
    return out


def save_anim(frames, name, ms):
    frames[0].save(OUT / f"{name}-still.webp", quality=88, method=6)
    frames[0].save(OUT / f"{name}.webp", save_all=True, append_images=frames[1:],
                   duration=ms, loop=0, quality=80, method=6)
    size = (OUT / f"{name}.webp").stat().st_size // 1024
    print(f"{name}.webp {frames[0].size} {len(frames)} images, {size} Ko")


# ---------------------------------------------------------------- bannière
def banner():
    W, H, CW, CH = 1200, 360, 6, 10
    font = ImageFont.truetype(FONT, 10)
    rnd = random.Random(7)
    N = 18

    # Éléments fixes tirés une fois : étoiles, immeubles, fenêtres, pluie.
    stars = [(rnd.uniform(0, W), rnd.uniform(0, H * .55), rnd.random()) for _ in range(120)]
    MX, MY, MR = 820, 175, 112

    def skyline(hmin, hmax, gap_h, wmin, wmax, seed):
        r = random.Random(seed); x, out = -10, []
        while x < W:
            w = r.randint(wmin, wmax); h = r.randint(hmin, hmax)
            if x + w > MX - 150 and x < MX + 150:
                h = r.randint(*gap_h)
            wins = [(wx, wy, r.random()) for wy in range(H - h + 10, H - 10, 20)
                    for wx in range(x + 6, x + w - 12, 12) if r.random() < .3]
            out.append((x, w, h, wins))
            x += w + r.randint(3, 10)
        return out

    far = skyline(90, 170, (40, 60), 30, 64, 1)
    near = skyline(120, 230, (22, 36), 50, 96, 2)
    rain = [(rnd.uniform(0, W + 80), rnd.uniform(0, H), rnd.uniform(14, 24)) for _ in range(110)]

    frames = []
    for f in range(N):
        t = f / N
        img = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(img)
        # ciel en dégradé
        for y in range(H):
            k = y / H
            col = lerp((8, 6, 22), (34, 16, 70), min(k / .6, 1)) if k < .6 else lerp((34, 16, 70), (150, 56, 150), (k - .6) / .4)
            d.line([(0, y), (W, y)], fill=col)
        # étoiles qui scintillent
        for sx, sy, ph in stars:
            a = .35 + .65 * (0.5 + 0.5 * math.sin(2 * math.pi * (t + ph)))
            c = int(200 * a)
            d.ellipse([sx - 1.6, sy - 1.6, sx + 1.6, sy + 1.6], fill=(c, c, min(255, c + 40)))
        # halo et lune
        for r in range(260, MR, -6):
            k = (260 - r) / (260 - MR)
            d.ellipse([MX - r, MY - r, MX + r, MY + r], fill=lerp((34, 16, 70), (120, 80, 170), k * k))
        d.ellipse([MX - MR, MY - MR, MX + MR, MY + MR], fill=(245, 236, 255))
        for cx, cy, r in [(-32, -30, 15), (28, 10, 10), (8, -44, 7), (-14, 34, 8), (48, -20, 6)]:
            d.ellipse([MX + cx - r, MY + cy - r, MX + cx + r, MY + cy + r], fill=(205, 185, 240))
        # nuage fin qui passe devant la lune
        cx0 = MX + 260 - t * 520
        d.rounded_rectangle([cx0 - 110, MY + 22, cx0 + 110, MY + 40], 9, fill=(70, 40, 120))
        # villes (lointaine puis proche)
        for layer, col, wincol in ((far, (44, 24, 86), (150, 120, 220)), (near, (26, 14, 56), None)):
            for x, w, h, wins in layer:
                d.rectangle([x, H - h, x + w, H], fill=col)
                # liseré : le haut et le côté droit des immeubles captent la lumière de la lune
                rim = (96, 66, 160) if wincol else (120, 84, 190)
                d.rectangle([x, H - h, x + w, H - h + 9], fill=rim)
                if x + w < MX:
                    d.rectangle([x + w - 6, H - h, x + w, H], fill=lerp(col, rim, .6))
                for wx, wy, ph in wins:
                    on = wincol or [(240, 170, 250), (125, 211, 252), (253, 230, 138)][int(ph * 3)]
                    if ph < .12 and (f + int(ph * 100)) % 9 < 3:
                        continue  # fenêtre qui s'éteint par moments
                    d.rectangle([wx, wy, wx + 6, wy + 10], fill=on)
        # enseigne néon </> qui grésille
        if f % 9 != 4:
            nx, ny = 470, 170
            d.rounded_rectangle([nx, ny, nx + 56, ny + 40], 6, outline=(244, 114, 182), width=4)
            d.line([(nx + 18, ny + 10), (nx + 10, ny + 20), (nx + 18, ny + 30)], fill=(251, 207, 232), width=4)
            d.line([(nx + 38, ny + 10), (nx + 46, ny + 20), (nx + 38, ny + 30)], fill=(251, 207, 232), width=4)
        # pluie
        for rx, ry, ln in rain:
            y = (ry + t * H * 2) % (H + 40) - 40
            x = rx - (y / H) * 40
            d.line([(x, y), (x - ln * .3, y + ln)], fill=(120, 105, 175), width=1)
        # toit au premier plan
        d.rectangle([640, H - 44, W, H], fill=(4, 3, 10))
        d.rectangle([1090, H - 104, 1160, H - 44], fill=(4, 3, 10))
        # personnage de dos, en silhouette devant la lune
        S, ox, oy = 2.2, 800, H - 44
        def P(pts):
            return [(ox + x * S, oy + y * S) for x, y in pts]
        sil = (4, 3, 10)
        d.line(P([(-9, -2), (-12, 26)]), fill=sil, width=int(10 * S))
        d.line(P([(9, -2), (13, 26)]), fill=sil, width=int(10 * S))
        d.polygon(P([(-25, 0), (-27, -24), (-22, -44), (-15, -51), (0, -55), (15, -51), (22, -44), (27, -24), (25, 0)]), fill=sil)
        d.ellipse([ox - 13 * S, oy - 85 * S, ox + 13 * S, oy - 59 * S], fill=sil)
        d.polygon(P([(-14, -67), (-24, -74), (-14, -79), (-22, -90), (-8, -86), (-8, -100), (0, -88), (6, -102),
                     (7, -88), (18, -97), (13, -83), (26, -85), (15, -76), (23, -70), (14, -65), (0, -60)]), fill=sil)
        d.arc([ox - 15 * S, oy - 97 * S, ox + 15 * S, oy - 55 * S], 190, 350, fill=(167, 139, 250), width=int(3 * S))
        d.rounded_rectangle([ox - 18 * S, oy - 77 * S, ox - 11 * S, oy - 65 * S], 4, fill=(167, 139, 250))
        d.rounded_rectangle([ox + 11 * S, oy - 77 * S, ox + 18 * S, oy - 65 * S], 4, fill=(167, 139, 250))
        # ordinateur portable : lueur cyan qui pulse
        glow = .6 + .4 * math.sin(2 * math.pi * t)
        d.polygon(P([(-46, -6), (-24, -14), (-20, 4), (-42, 10)]), fill=lerp((10, 40, 60), (103, 232, 249), glow))
        # chat, queue qui se balance
        cx, cy = 905, H - 44
        k = 1.5
        d.ellipse([cx - 15 * k, cy - 38 * k, cx + 15 * k, cy], fill=sil)
        d.ellipse([cx - 12 * k, cy - 56 * k, cx + 12 * k, cy - 32 * k], fill=sil)
        d.polygon([(cx - 11 * k, cy - 46 * k), (cx - 13 * k, cy - 66 * k), (cx - 2 * k, cy - 54 * k)], fill=sil)
        d.polygon([(cx + 3 * k, cy - 53 * k), (cx + 11 * k, cy - 66 * k), (cx + 12 * k, cy - 46 * k)], fill=sil)
        sw = math.sin(2 * math.pi * t) * 14
        d.line([(cx + 16 * k, cy - 6), (cx + 44 * k, cy - 12 + sw * .3), (cx + 50 * k + sw * .4, cy - 46 * k + sw)], fill=sil, width=10)
        frames.append(to_ascii(img, CW, CH, font))
    save_anim(frames, "banner", 110)


# ---------------------------------------------------------------- tuiles
def tile(name, label, draw_icon, color):
    W, H = 550, 400      # affichées à 275 × 200 : nettes sur les écrans haute densité
    SP = 10              # espacement de la grille de points
    font = ImageFont.truetype(FONT, 28)
    mask = Image.new("L", (W, H), 0)
    draw_icon(ImageDraw.Draw(mask), W, H)
    mpx = mask.load()
    frames = []
    N = 20
    for f in range(N):
        t = f / N
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        for y in range(SP // 2, H - 70, SP):
            for x in range(SP // 2, W, SP):
                on = mpx[x, y] > 128
                # bande lumineuse qui traverse l'icône en diagonale
                band = math.exp(-(((x + y) / (W + H) - (t * 1.6 - .3)) ** 2) / .004)
                if on:
                    c = lerp(lerp(BG, color, .75), (255, 255, 255), band * .7)
                    r = 2.6
                else:
                    c = lerp(BG, (70, 60, 110), .35 + band * .5)
                    r = 1.2
                d.ellipse([x - r, y - r, x + r, y + r], fill=c)
        tw = d.textlength(label, font=font)
        d.text(((W - tw) / 2, H - 58), label, fill=lerp(color, (255, 255, 255), .35), font=font)
        d.rectangle([0, 0, W - 1, H - 1], outline=(44, 36, 80), width=2)
        frames.append(img)
    save_anim(frames, name, 90)


def icon_web(d, W, H):
    # bouclier et cadenas
    cx, top = W // 2, 50
    d.polygon([(cx, top), (cx + 95, top + 35), (cx + 85, top + 160), (cx, top + 240),
               (cx - 85, top + 160), (cx - 95, top + 35)], fill=255)
    d.polygon([(cx, top + 22), (cx + 74, top + 50), (cx + 66, top + 152), (cx, top + 214),
               (cx - 66, top + 152), (cx - 74, top + 50)], fill=0)
    d.rounded_rectangle([cx - 40, top + 105, cx + 40, top + 170], 8, fill=255)
    d.arc([cx - 28, top + 62, cx + 28, top + 130], 180, 360, fill=255, width=14)
    d.ellipse([cx - 9, top + 125, cx + 9, top + 143], fill=0)


def icon_reverse(d, W, H):
    # un vidage mémoire stylisé (adresses et octets) sous une loupe
    for i in range(5):
        y = 62 + i * 46
        d.rounded_rectangle([40, y, 92, y + 22], 5, fill=255)          # adresse
        for j, w in enumerate((30, 30, 30, 30)):
            if (i * 3 + j) % 5 != 4:
                x = 116 + j * 44
                d.rounded_rectangle([x, y, x + w, y + 22], 5, fill=255)  # octets
    d.ellipse([250, 60, 430, 240], fill=0)
    d.ellipse([250, 60, 430, 240], outline=255, width=18)
    d.line([(415, 225), (495, 300)], fill=255, width=28)
    for k, (x, y) in enumerate([(296, 120), (340, 120), (296, 164)]):
        d.rounded_rectangle([x, y, x + 32, y + 24], 5, fill=255)       # octets grossis


def icon_dev(d, W, H):
    # fenêtre de terminal avec </>
    d.rounded_rectangle([85, 50, 465, 300], 18, outline=255, width=14)
    d.line([(85, 100), (465, 100)], fill=255, width=10)
    for i in range(3):
        d.ellipse([110 + i * 30, 66, 126 + i * 30, 82], fill=255)
    d.line([(235, 150), (185, 200), (235, 250)], fill=255, width=18)
    d.line([(315, 150), (365, 200), (315, 250)], fill=255, width=18)
    d.line([(295, 140), (255, 260)], fill=255, width=14)


def icon_ai(d, W, H):
    # un petit réseau de neurones : 3 entrées, 4 neurones cachés, 2 sorties
    layers = [(130, [90, 180, 270]), (275, [60, 140, 220, 300]), (420, [130, 230])]
    for (x1, ys1), (x2, ys2) in zip(layers, layers[1:]):
        for y1 in ys1:
            for y2 in ys2:
                d.line([(x1, y1), (x2, y2)], fill=255, width=9)
    for x, ys in layers:
        for y in ys:
            d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=255)
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=0)


if "--tiles-only" not in sys.argv:
    banner()
tile("development", "Development", icon_dev, (244, 114, 182))
tile("cybersecurity", "Cybersecurity", icon_web, (167, 139, 250))
tile("ai-models", "AI & models", icon_ai, (103, 232, 249))
