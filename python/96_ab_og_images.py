"""
96 · Link preview images (1200 x 630) for the A/B testing essay: site/abtest/og_en.png and og_tr.png.

Left: the title. Right: the essay's main finding as two bars, the usual 7 day retention gap
next to the fair estimate. Numbers come from results/ab_guide.json, so run 21_ab_guide.py first.
Fonts: Bricolage Grotesque (SIL Open Font License, report/fonts/OFL.txt), the display font of duruunalan.com.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

wf = json.load(open("results/ab_guide.json", encoding="utf-8"))["waterfall_d7"]
RAW, FAIR = wf["raw"] * 100, wf["robust"] * 100

W, H, PAD = 1200, 630, 72
BG, CARD, INK, INK2, PINK, PURPLE, TRACK = "#2a1320", "#3a2230", "#f6e9ee", "#cdb7c1", "#f2558c", "#8f8cff", "#5c4050"
FONT = {k: f"report/fonts/Bricolage-{k}.ttf" for k in ("Regular", "SemiBold", "ExtraBold")}
font = lambda w, size: ImageFont.truetype(FONT[w], size)

COPY = {
    "en": {"kicker": "Essay  ·  Experiment design",
           "headline": "How an A/B test fools you",
           "sub": "Let’s look at Cookie Cats again",
           "card": "Gap in 7 day retention, gate 30 over gate 40, in points",
           "bars": ("Usual analysis", "Fair estimate"),
           },
    "tr": {"kicker": "Deneme  ·  Deney tasarımı",
           "headline": "Bir A/B testi seni nasıl yanıltır",
           "sub": "Cookie Cats’i yeniden inceleyelim",
           "card": "7. gün tutma farkı, kapı 30 lehine, puan olarak",
           "bars": ("Yaygın analiz", "Adil tahmin"),
           },
}


def wrap(draw, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur]


def number(x, lang):
    s = f"{x:.2f}"
    return s.replace(".", ",") if lang == "tr" else s


def make(lang):
    c = COPY[lang]
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    left_w = 580
    y = PAD
    d.text((PAD, y), c["kicker"].upper(), font=font("SemiBold", 22), fill=PINK)
    y += 56
    size = 70
    while True:  # the largest headline that fits in three lines
        lines = wrap(d, c["headline"], font("ExtraBold", size), left_w)
        if len(lines) <= 3 or size <= 48:
            break
        size -= 2
    for line in lines:
        d.text((PAD, y), line, font=font("ExtraBold", size), fill=INK)
        y += int(size * 1.06)
    y += 14
    for line in wrap(d, c["sub"], font("Regular", 34), left_w):
        d.text((PAD, y), line, font=font("Regular", 34), fill=INK2)
        y += 44
    d.text((PAD, H - PAD - 62), "Duru Ünalan", font=font("SemiBold", 30), fill=INK)
    d.text((PAD, H - PAD - 24), "duruunalan.com/abtest", font=font("Regular", 22), fill=PINK)

    # right: two bars, usual gap and fair estimate
    x0, y0, x1, y1 = 712, PAD, W - PAD, H - PAD
    d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=CARD)
    cx0, cx1 = x0 + 34, x1 - 34
    y = y0 + 30
    for line in wrap(d, c["card"], font("Regular", 22), cx1 - cx0):
        d.text((cx0, y), line, font=font("Regular", 22), fill=INK2)
        y += 30
    base = y1 - 74
    top = y + 70
    scale = (base - top) / 1.0  # axis 0 to 1 point
    bw, gap = 120, 84
    start = cx0 + ((cx1 - cx0) - (2 * bw + gap)) / 2
    bx = [start, start + bw + gap]
    d.line((cx0, base, cx1, base), fill=TRACK, width=3)
    for i, (v, col) in enumerate(((RAW, PINK), (FAIR, PURPLE))):
        h = v * scale
        d.rounded_rectangle((bx[i], base - h, bx[i] + bw, base), radius=10, fill=col)
        lab = f"{number(v, lang)}"
        f = font("ExtraBold", 40)
        lw = d.textlength(lab, font=f)
        d.text((bx[i] + (bw - lw) / 2, base - h - 54), lab, font=f, fill=INK)
        name = c["bars"][i]
        fn = font("SemiBold", 21)
        nw = d.textlength(name, font=fn)
        d.text((bx[i] + (bw - nw) / 2, base + 14), name, font=fn, fill=INK)

    out = f"site/abtest/og_{lang}.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, optimize=True)
    print(f"{out} written ({os.path.getsize(out) / 1024:.0f} KB)")


for lang in ("en", "tr"):
    make(lang)
