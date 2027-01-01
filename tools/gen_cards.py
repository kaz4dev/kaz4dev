"""Cartes du bas du profil : projet phare, frise du parcours, autres projets, whoami.

Même langage visuel que les tuiles (points lumineux, police monospace, fond
nuit), mais chaque section a sa propre forme. Chaque image est dessinée en
double résolution, pour rester nette sur les écrans haute densité.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
BANNER_STILL = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

BG = (11, 10, 20)
LINE = (44, 36, 80)
MUTED = (140, 128, 178)
TEXT = (226, 220, 245)
VIOLET, CYAN, PINK, GOLD = (167, 139, 250), (103, 232, 249), (244, 114, 182), (253, 224, 138)


def font(size, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf", size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def save_anim(frames, name, ms, still=0):
    frames[still].save(OUT / f"{name}-still.webp", quality=88, method=6)
    frames[0].save(OUT / f"{name}.webp", save_all=True, append_images=frames[1:],
                   duration=ms, loop=0, quality=82, method=6)
    print(f"{name}.webp {frames[0].size} {len(frames)} images, {(OUT / f'{name}.webp').stat().st_size // 1024} Ko")


def dots(img, box, draw_mask, color, t, sp=10):
    """Dessine une icône en points lumineux dans la zone box, avec un reflet qui passe."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    mask = Image.new("L", (w, h), 0)
    draw_mask(ImageDraw.Draw(mask), w, h)
    m = mask.load()
    d = ImageDraw.Draw(img)
    for y in range(sp // 2, h, sp):
        for x in range(sp // 2, w, sp):
            band = math.exp(-(((x + y) / (w + h) - (t * 1.6 - .3)) ** 2) / .004)
            if m[x, y] > 128:
                c, r = lerp(lerp(BG, color, .8), (255, 255, 255), band * .7), 2.6
            else:
                c, r = lerp(BG, (70, 60, 110), .3 + band * .45), 1.2
            d.ellipse([x0 + x - r, y0 + y - r, x0 + x + r, y0 + y + r], fill=c)


def frame_card(w, h):
    img = Image.new("RGB", (w, h), BG)
    ImageDraw.Draw(img).rectangle([0, 0, w - 1, h - 1], outline=LINE, width=2)
    return img


def chip(d, x, y, label, color):
    f = font(26)
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([x, y, x + tw + 28, y + 42], 21, outline=lerp(BG, color, .7), width=2)
    d.text((x + 14, y + 6), label, fill=lerp(color, (255, 255, 255), .3), font=f)
    return x + tw + 28 + 12


# ---------------------------------------------------------------- VulnTrack
def icon_vulntrack(d, w, h):
    # barres de gravité décroissantes (comme le tableau de bord) et un bouclier
    base = h - 60
    for i, bh in enumerate((230, 170, 120, 70)):
        x = 50 + i * 62
        d.rounded_rectangle([x, base - bh, x + 40, base], 6, fill=255)
    d.line([(40, base + 16), (300, base + 16)], fill=255, width=6)


def card_vulntrack():
    W, H, N = 1660, 420, 20
    frames = []
    for f in range(N):
        t = f / N
        img = frame_card(W, H)
        dots(img, (20, 20, 360, H - 20), icon_vulntrack, PINK, t)
        d = ImageDraw.Draw(img)
        d.line([(380, 40), (380, H - 40)], fill=LINE, width=2)
        x = 420
        d.text((x, 44), "VulnTrack", fill=TEXT, font=font(64, True))
        if f % 10 < 5:   # curseur qui clignote
            tx = x + d.textlength("VulnTrack", font=font(64, True)) + 14
            d.rectangle([tx, 56, tx + 24, 110], fill=VIOLET)
        d.text((x, 128), "vulnerability tracker · built, attacked and hardened in 6 levels",
               fill=MUTED, font=font(28))
        cx = x
        for label, c in (("Python", GOLD), ("Flask", TEXT), ("SQLite", CYAN), ("pytest", PINK)):
            cx = chip(d, cx, 192, label, c)
        stats = [("184", "tests"), ("2 / 6", "levels done"), ("SQL", "written by hand")]
        sx = x
        for big, small in stats:
            d.text((sx, 274), big, fill=VIOLET, font=font(54, True))
            bw = d.textlength(big, font=font(54, True))
            d.text((sx + bw + 14, 294), small, fill=MUTED, font=font(28))
            sx += bw + 14 + d.textlength(small, font=font(28)) + 56
        d.text((x, 360), "→ next: auditing it myself with Burp Suite and OWASP ZAP", fill=CYAN, font=font(26))
        frames.append(img)
    save_anim(frames, "vulntrack-card", 90)


# ---------------------------------------------------------------- frise
def timeline():
    W, H, N = 1660, 340, 24
    steps = [("CRUD", "hand-written SQL"), ("Accounts", "roles, sessions"), ("Audit", "Burp, ZAP"),
             ("Fixes", "a test per flaw"), ("Deploy", "Docker, CI"), ("Detect", "logs, alerts")]
    done, current = 2, 2          # niveaux 1 et 2 faits, le 3 est le prochain
    xs = [160 + i * 268 for i in range(6)]
    Y = 120
    frames = []
    for f in range(N):
        t = f / N
        img = frame_card(W, H)
        d = ImageDraw.Draw(img)
        # rail : pointillé gris partout, plein et lumineux sur la partie faite
        for x in range(xs[0], xs[-1], 18):
            d.line([(x, Y), (x + 8, Y)], fill=LINE, width=4)
        d.line([(xs[0], Y), (xs[current], Y)], fill=lerp(BG, VIOLET, .8), width=6)
        # une impulsion lumineuse parcourt la partie faite
        px = xs[0] + (xs[current] - xs[0]) * t
        for k in range(6):
            r = 14 - k * 2
            d.ellipse([px - r, Y - r, px + r, Y + r], fill=lerp(BG, (255, 255, 255), .9 - k * .14))
        for i, (x, (name, sub)) in enumerate(zip(xs, steps)):
            if i < done:
                d.ellipse([x - 30, Y - 30, x + 30, Y + 30], fill=VIOLET)
                d.line([(x - 13, Y), (x - 3, Y + 11), (x + 15, Y - 11)], fill=BG, width=7)
                col = TEXT
            elif i == current:
                pulse = .5 + .5 * math.sin(2 * math.pi * t)
                r = 30 + pulse * 10
                d.ellipse([x - r, Y - r, x + r, Y + r], outline=lerp(BG, CYAN, .4 + .4 * pulse), width=3)
                d.ellipse([x - 24, Y - 24, x + 24, Y + 24], outline=CYAN, width=6)
                d.ellipse([x - 9, Y - 9, x + 9, Y + 9], fill=CYAN)
                col = CYAN
            else:
                d.ellipse([x - 24, Y - 24, x + 24, Y + 24], fill=BG, outline=LINE, width=5)
                col = MUTED
            num = f"{i + 1:02d}"
            for txt, fy, fnt, c in ((num, 180, font(24), lerp(col, BG, .35)), (name, 212, font(36, True), col),
                                    (sub, 262, font(26), lerp(col, BG, .3))):
                tw = d.textlength(txt, font=fnt)
                d.text((x - tw / 2, fy), txt, fill=c, font=fnt)
        frames.append(img)
    save_anim(frames, "roadmap", 80)


# ---------------------------------------------------------------- autres projets
def icon_finance(d, w, h):
    # courbe qui monte et bougies
    pts = [(30, h - 70), (90, h - 110), (140, h - 95), (200, h - 160), (250, h - 140), (320, h - 220)]
    d.line(pts, fill=255, width=12, joint="curve")
    for i, (x, y) in enumerate(pts[1:]):
        d.rectangle([x - 8, y + 30, x + 8, y + 80], fill=255)
    d.polygon([(320, h - 250), (350, h - 215), (305, h - 205)], fill=255)


def icon_desktop(d, w, h):
    # écran découpé en fenêtres, façon gestionnaire en mosaïque
    x0, y0, x1, y1 = 30, 30, w - 30, h - 60
    d.rounded_rectangle([x0, y0, x1, y1], 14, outline=255, width=10)
    mx, my = (x0 + x1) // 2 + 20, (y0 + y1) // 2
    d.rounded_rectangle([x0 + 20, y0 + 20, mx - 10, y1 - 20], 8, fill=255)
    d.rounded_rectangle([mx + 10, y0 + 20, x1 - 20, my - 10], 8, outline=255, width=8)
    d.rounded_rectangle([mx + 10, my + 10, x1 - 20, y1 - 20], 8, outline=255, width=8)
    d.line([(x0 + 60, y1 + 30), (x1 - 60, y1 + 30)], fill=255, width=8)


def card_project(name, lines, tags, icon, color, fname):
    W, H, N = 820, 420, 20
    frames = []
    for f in range(N):
        t = f / N
        img = frame_card(W, H)
        dots(img, (14, 24, 394, 300), icon, color, t)
        d = ImageDraw.Draw(img)
        d.text((410, 48), name, fill=TEXT, font=font(40, True))
        for i, ln in enumerate(lines):
            d.text((410, 112 + i * 38), ln, fill=MUTED, font=font(26))
        d.line([(30, 318), (W - 30, 318)], fill=LINE, width=2)
        cx = 30
        for label, c in tags:
            cx = chip(d, cx, 346, label, c)
        frames.append(img)
    save_anim(frames, fname, 90)


# ---------------------------------------------------------------- whoami
def whoami():
    W, H = 1660, 440
    portrait = Image.open(BANNER_STILL).convert("RGB").crop((650, 0, 1010, 360)).resize((400, 400))
    script = [("$ ", "whoami", None), ("", "kaz · cybersecurity student · France", TEXT),
              ("$ ", "cat interests.txt", None), ("", "web security, reverse engineering, AI", TEXT),
              ("$ ", "cat now.txt", None), ("", "learning Burp Suite for VulnTrack level 3", TEXT),
              ("$ ", "echo $MODE", None), ("", "chill", GOLD)]
    total = sum(len(c) for _, c, _ in script)
    per = 3                      # caractères ajoutés par image
    n_type = math.ceil(total / per)
    frames = []
    for f in range(n_type + 16):
        img = frame_card(W, H)
        img.paste(portrait, (20, 20))
        d = ImageDraw.Draw(img)
        d.rectangle([20, 20, 420, 420], outline=LINE, width=2)
        # barre de fenêtre du terminal
        d.line([(440, 66), (W - 24, 66)], fill=LINE, width=2)
        for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
            d.ellipse([460 + i * 30, 32, 480 + i * 30, 52], fill=c)
        d.text((580, 28), "kaz@github: ~", fill=MUTED, font=font(24))
        budget = min(f * per, total)
        y, fnt = 90, font(30)
        cursor = None
        for prompt, content, col in script:
            if budget <= 0:
                break
            shown = content[:budget]
            budget -= len(content)
            x = 460
            if prompt:
                d.text((x, y), "kaz@github", fill=(52, 211, 153), font=fnt)
                x += d.textlength("kaz@github", font=fnt)
                d.text((x, y), ":~$ ", fill=MUTED, font=fnt)
                x += d.textlength(":~$ ", font=fnt)
            d.text((x, y), shown, fill=col or TEXT, font=fnt)
            cursor = (x + d.textlength(shown, font=fnt), y)
            y += 37
        if f >= n_type:          # texte complet : invite suivante et curseur qui clignote
            x = 460
            d.text((x, y), "kaz@github", fill=(52, 211, 153), font=fnt)
            x += d.textlength("kaz@github", font=fnt)
            d.text((x, y), ":~$ ", fill=MUTED, font=fnt)
            cursor = (x + d.textlength(":~$ ", font=fnt), y)
        if cursor and (f < n_type or f % 6 < 3):
            d.rectangle([cursor[0] + 2, cursor[1] + 4, cursor[0] + 18, cursor[1] + 32], fill=VIOLET)
        frames.append(img)
    save_anim(frames, "whoami", 70, still=n_type + 1)


card_vulntrack()
timeline()
card_project("nexora-finance", ["self-hosted finance", "dashboard: budget, crypto,", "live markets, paper-", "trading bot"],
             [("TypeScript", CYAN), ("Next.js", TEXT), ("FastAPI", (45, 212, 191))], icon_finance, GOLD, "nexora-card")
card_project("myos-crimson", ["a complete Linux", "desktop in crimson", "tones, with a Windows", "installer"],
             [("Arch", CYAN), ("Hyprland", PINK), ("QML", (52, 211, 153))], icon_desktop, PINK, "myos-card")
whoami()
