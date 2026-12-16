#!/usr/bin/env python3
"""
95 · Build the essay pages duruunalan.com/abtest/ (English) and /abtest/tr/ (Turkish):
     "How an A/B test fools you: let’s look at Cookie Cats again".

Reads  essay_ab/essay_en.md, essay_ab/essay_tr.md, results/ab_guide.json, results/gate.json, web/abtest.js
Writes site/abtest/index.html, site/abtest/tr/index.html, site/abtest/abtest.js

The charts are plain HTML and CSS, so they show without JavaScript. abtest.js only runs the sample
size calculator. The site's Content Security Policy allows no inline scripts, so the page keeps all
JavaScript in that file. Every number the essay text quotes is checked against results/ab_guide.json.
Standard library only.
  python python/95_ab_essay_pages.py
"""
import hashlib
import html
import json
import math
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://duruunalan.com"
BASE = SITE + "/abtest/"
URL = {"en": BASE, "tr": BASE + "tr/"}
REPO = "https://github.com/durunalan/puzzle-game-analytics"
DATA_COPY = "https://github.com/robguilarr/ab_testing_cookie_cats"
PUBLISHED = "2026-12-13"
MODIFIED = {"en": "2026-12-13", "tr": "2026-12-13"}
OG_VERSION = "1"
WPM = {"en": 230, "tr": 170}
SECTION_IDS = ["game", "before", "split", "placebo", "fair", "peeking", "mean", "decision", "checklist",
               "method", "sources"]
CHARTS = ["split", "waterfall", "intervals", "peeking"]
NOTES_FROM = "method"
PERSON = {"@type": "Person", "name": "Duru Ünalan", "url": SITE + "/"}
CITATIONS = ["https://doi.org/10.1017/9781108653985", "https://doi.org/10.1145/3292500.3330722",
             "https://doi.org/10.2307/2343787", "https://doi.org/10.1145/3097983.3097992",
             "https://doi.org/10.1214/aos/1176344552"]
DASHES = "-‐‑‒–—―−"
SCRIPTS = ("20_gate_experiment.py", "21_ab_guide.py")

T = {
    "en": {
        "og_locale": "en_US", "og_locale_alt": "tr_TR",
        "title_tag": "How an A/B test fools you: let’s look at Cookie Cats again",
        "description": "A practical guide to A/B testing, built on one real test. In Cookie Cats, a split "
                       "check and a placebo group shrink the famous day 7 result by more than half.",
        "og_alt": "How an A/B test fools you: an essay on A/B testing with the Cookie Cats data, by Duru Ünalan.",
        "keywords": "A/B testing, sample ratio mismatch, SRM, peeking, statistical power, sample size calculator, "
                    "Cookie Cats, mobile games, retention, experimentation",
        "about": [("A/B testing", "https://en.wikipedia.org/wiki/A/B_testing"),
                  ("Statistical power", "https://en.wikipedia.org/wiki/Power_(statistics)")],
        "home": SITE + "/", "lang_nav": "Language",
        "eyebrow": "Essay · Experiment design",
        "date": "13 December 2026", "read": "{n} min read",
        "gh": "See the code on GitHub", "study": "Read the puzzle study",
        "study_url": "/puzzle/",
        "cards_aria": "Group sizes in the Cookie Cats test",
        "cards": [("Gate at level 30", "44,700", "players"), ("Gate at level 40", "45,489", "players")],
        "cards_note": "An even split would give each group about 45,094 players.",
        "table_view": "Table view",
        "code": "**Code.** Every number on this page comes from two scripts in the [puzzle study’s repository]({repo}) "
                "on GitHub, 20_gate_experiment.py and 21_ab_guide.py. The cleaned Cookie Cats data is also in "
                "the [puzzle study’s Excel file](/puzzle/puzzle_game_data.xlsx).",
        "footer": "By Duru Ünalan, December 2026. Independent analysis of a public copy of the Cookie Cats A/B test "
                  "data. It is not affiliated with or endorsed by Tactile Entertainment. Built with Python.",
        "dec": ".", "thou": ",", "pct": lambda v: v + "%",
        "g30": "Gate 30", "g40": "Gate 40",
        # chart split
        "s_title": "The missing players never reach the gate",
        "s_sub": "Players in each group, split by whether they could reach the gate (29 rounds or more).",
        "s_rows": ["Could never reach the gate", "Could reach the gate"],
        "s_gap": "{n} more in gate 40", "s_gap_small": "{n} more in gate 30",
        "s_aria": "Bar chart. Among players who could never reach the gate, gate 30 has {a} and gate 40 has {b}. "
                  "Among players who could reach it, gate 30 has {c} and gate 40 has {d}.",
        "s_head": ["Players", "Gate 30", "Gate 40", "Gap", "p value"],
        # chart waterfall
        "w_title": "How 0.82 points become 0.36",
        "w_sub": "Gap in day 7 retention between gate 30 and gate 40, in percentage points.",
        "w_steps": ["Usual analysis", "Different players in the groups", "Gap among players who never saw a gate",
                    "Fair estimate"],
        "w_aria": "Waterfall chart. The usual gap of {a} points loses {b} points to the different mix of players "
                  "and {c} points to the gap among players who never saw a gate, which leaves {d} points.",
        "w_head": ["Step", "Points"],
        "pts": "{v} pts", "down": "↓ {v}",
        # chart intervals
        "i_title": "The fair estimate’s interval includes zero",
        "i_sub": "Gap in day 7 retention in favour of gate 30, in percentage points, with a 95% interval.",
        "i_rows": ["Usual analysis", "Fair estimate"],
        "i_zero": "No difference",
        "i_aria": "Interval chart. The usual analysis gives {a} points, from {a1} to {a2}. The fair estimate gives "
                  "{b} points, from {b1} in favour of gate 40 to {b2} in favour of gate 30, so it includes zero.",
        "i_head": ["Estimate", "Gap", "95% interval", "p value"],
        "i_range": "{lo} to {hi}", "i_range_neg": "{lo} for gate 40 to {hi} for gate 30",
        # chart peeking
        "p_title": "Looking every day finds winners that are not there",
        "p_sub": "Share of A/A tests (no real difference) that come out significant, by how often the results are checked.",
        "p_looks": {1: "Once, at the end", 2: "2 times", 3: "3 times", 5: "5 times", 7: "7 times", 14: "Every day"},
        "p_axis": "Looks at the results over 14 days", "p_ref": "5%: the intended error rate",
        "p_aria": "Column chart. With one look at the end, {a} of A/A tests come out significant. With a look every "
                  "day, {b} do.",
        "p_head": ["Looks", "Significant by mistake"],
        # calculator
        "c_title": "Sample size calculator",
        "c_sub": "How many players does each group need. The calculation runs in your browser.",
        "c_base": "Current rate (%)", "c_base_hint": "for example day 7 retention",
        "c_mde": "Smallest change you care about (points)", "c_mde_hint": "in percentage points",
        "c_power": "Power", "c_alpha": "Significance level",
        "c_daily": "New players a day (optional)", "c_daily_hint": "to estimate how long the test runs",
        "c_per": "players in each group", "c_total": "players in total", "c_days": "days at this pace",
        "c_default": "With Cookie Cats’ day 7 retention of 18.2% and a change of 1 point, each group needs "
                     "{n} players at 80% power and a 5% significance level.",
        "c_bad": "Enter a rate above 0 and below 100, and a change that keeps it there.",
    },
    "tr": {
        "og_locale": "tr_TR", "og_locale_alt": "en_US",
        "title_tag": "Bir A/B testi seni nasıl yanıltır: Cookie Cats’i yeniden inceleyelim",
        "description": "Tek bir gerçek test üzerinden A/B testi rehberi. Cookie Cats’te grup büyüklüğü kontrolü ve "
                       "bir plasebo grubu, ünlü 7. gün sonucunu yarıdan fazla küçültüyor.",
        "og_alt": "Bir A/B testi seni nasıl yanıltır: Cookie Cats verisiyle A/B testi üzerine bir yazı, Duru Ünalan.",
        "keywords": "A/B testi, örneklem oranı uyumsuzluğu, SRM, erken bakma, istatistiksel güç, örneklem "
                    "hesaplayıcı, Cookie Cats, mobil oyun, tutma oranı, deney tasarımı",
        "about": [("A/B testi", "https://tr.wikipedia.org/wiki/A/B_testi"),
                  ("İstatistiksel güç", "https://en.wikipedia.org/wiki/Power_(statistics)")],
        "home": SITE + "/tr", "lang_nav": "Dil",
        "eyebrow": "Deneme · Deney tasarımı",
        "date": "13 Aralık 2026", "read": "{n} dakikalık okuma",
        "gh": "Kodu GitHub’da gör", "study": "Bulmaca çalışmasını oku",
        "study_url": "/puzzle/tr/",
        "cards_aria": "Cookie Cats testinde grupların büyüklüğü",
        "cards": [("Kapı 30. seviyede", "44.700", "oyuncu"), ("Kapı 40. seviyede", "45.489", "oyuncu")],
        "cards_note": "Eşit bir bölünmede iki grup da yaklaşık 45.094 oyuncu olurdu.",
        "table_view": "Tablo görünümü",
        "code": "**Kod.** Bu sayfadaki her sayı GitHub’daki [bulmaca çalışması deposunda]({repo}) duran iki "
                "dosyadan geliyor, 20_gate_experiment.py ve 21_ab_guide.py. Temizlenmiş Cookie Cats verisi de "
                "[bulmaca çalışmasının Excel dosyasında](/puzzle/puzzle_game_data.xlsx).",
        "footer": "Duru Ünalan, Aralık 2026. Cookie Cats A/B testi verisinin herkese açık bir kopyasıyla yapılmış "
                  "bağımsız bir analiz. Tactile Entertainment ile bir bağı yok. Python ile hazırlandı.",
        "dec": ",", "thou": ".", "pct": lambda v: "%" + v,
        "g30": "Kapı 30", "g40": "Kapı 40",
        "s_title": "Eksik oyuncular kapıya hiç ulaşmayanlar",
        "s_sub": "Her gruptaki oyuncu sayısı, kapıyı görebilecek olanlar (29 tur ve üstü) ve göremeyecek olanlar.",
        "s_rows": ["Kapıyı hiç göremeyecek oyuncular", "Kapıyı görebilecek oyuncular"],
        "s_gap": "Kapı 40’ta {n} fazla", "s_gap_small": "Kapı 30’da {n} fazla",
        "s_aria": "Çubuk grafik. Kapıyı hiç göremeyecek oyuncularda kapı 30 grubunda {a}, kapı 40 grubunda {b} "
                  "oyuncu var. Kapıyı görebilecek oyuncularda kapı 30 grubunda {c}, kapı 40 grubunda {d} oyuncu var.",
        "s_head": ["Oyuncular", "Kapı 30", "Kapı 40", "Fark", "p değeri"],
        "w_title": "0,82 puan nasıl 0,36 puana iniyor",
        "w_sub": "Kapı 30 ile kapı 40 arasındaki 7. gün tutma farkı, yüzde puanı olarak.",
        "w_steps": ["Yaygın analiz", "Gruplardaki farklı oyuncular", "Kapıyı hiç görmeyenlerdeki fark",
                    "Adil tahmin"],
        "w_aria": "Şelale grafiği. Yaygın analizdeki {a} puanlık farkın {b} puanı grupların farklı oyunculardan "
                  "oluşmasından, {c} puanı da kapıyı hiç görmeyenlerdeki farktan geliyor. Geriye {d} puan kalıyor.",
        "w_head": ["Adım", "Puan"],
        "pts": "{v} puan", "down": "↓ {v}",
        "i_title": "Adil tahminin aralığı sıfırı da kapsıyor",
        "i_sub": "Kapı 30 lehine 7. gün tutma farkı, yüzde puanı olarak, yüzde 95 güven aralığıyla.",
        "i_rows": ["Yaygın analiz", "Adil tahmin"],
        "i_zero": "Fark yok",
        "i_aria": "Aralık grafiği. Yaygın analiz {a} puan veriyor, aralığı {a1} ile {a2} arası. Adil tahmin {b} puan "
                  "veriyor, aralığı kapı 40 lehine {b1} ile kapı 30 lehine {b2} arası, yani sıfırı da kapsıyor.",
        "i_head": ["Tahmin", "Fark", "Yüzde 95 aralık", "p değeri"],
        "i_range": "{lo} ile {hi} arası", "i_range_neg": "kapı 40 lehine {lo} ile kapı 30 lehine {hi} arası",
        "p_title": "Her gün bakmak olmayan kazananlar buluyor",
        "p_sub": "Gerçek bir fark olmayan A/A testlerinden anlamlı çıkanların payı, sonuçlara kaç kez bakıldığına göre.",
        "p_looks": {1: "Sonda bir kez", 2: "2 kez", 3: "3 kez", 5: "5 kez", 7: "7 kez", 14: "Her gün"},
        "p_axis": "14 gün boyunca sonuçlara bakma sayısı", "p_ref": "%5: hedeflenen hata payı",
        "p_aria": "Sütun grafik. Sonda bir kez bakılınca A/A testlerinin {a} kadarı anlamlı çıkıyor. Her gün "
                  "bakılınca bu pay {b}.",
        "p_head": ["Bakma sayısı", "Yanlışlıkla anlamlı çıkan"],
        "c_title": "Örneklem hesaplayıcı",
        "c_sub": "Her grupta kaç oyuncu gerektiğini hesaplar. Hesap tarayıcının içinde yapılıyor.",
        "c_base": "Şu anki oran (%)", "c_base_hint": "örneğin 7. gün tutma oranı",
        "c_mde": "Önemsediğin en küçük değişim (puan)", "c_mde_hint": "yüzde puanı olarak",
        "c_power": "Güç", "c_alpha": "Anlamlılık düzeyi",
        "c_daily": "Günlük yeni oyuncu (isteğe bağlı)", "c_daily_hint": "testin kaç gün süreceği için",
        "c_per": "oyuncu, her grupta", "c_total": "oyuncu, toplamda", "c_days": "gün, bu hızla",
        "c_default": "Cookie Cats’in yüzde 18,2’lik 7. gün tutma oranı ve 1 puanlık bir değişim için, yüzde 80 güç ve "
                     "yüzde 5 anlamlılık düzeyinde her grupta {n} oyuncu gerekiyor.",
        "c_bad": "0 ile 100 arasında bir oran ve oranı bu aralıkta tutan bir değişim gir.",
    },
}


def esc(s):
    return html.escape(s, quote=True)


def num(x, lang, d=1):
    s = f"{x:,.{d}f}"
    if lang == "tr":
        s = s.replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    return s


def pct(share, lang, d=1):
    return T[lang]["pct"](num(share * 100, lang, d))


# ── markdown subset ──────────────────────────────────────────────────────────
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def md_text(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    return s.replace("'", "’")


def md_inline(s):
    out, pos = [], 0
    for m in LINK.finditer(s):
        out.append(md_text(s[pos:m.start()]))
        out.append(f'<a href="{esc(m.group(2))}">{md_text(m.group(1))}</a>')
        pos = m.end()
    out.append(md_text(s[pos:]))
    h = "".join(out)
    for name in SCRIPTS:
        h = h.replace(name, f'<a href="{REPO}/blob/main/python/{name}"><code>{name}</code></a>')
    return h


def parse_md(text):
    doc = {"title": None, "dek": None, "blocks": []}
    for b in re.split(r"\n\s*\n", text.strip()):
        b = b.strip("\n")
        if b.startswith("# "):
            doc["title"] = b[2:].strip()
        elif doc["dek"] is None and b.startswith("*") and b.endswith("*") and not b.startswith("**"):
            doc["dek"] = b[1:-1]
        elif b.startswith("## "):
            doc["blocks"].append(("h2", b[3:].strip()))
        elif b == "::: calculator":
            doc["blocks"].append(("calc", None))
        elif b.startswith("::: chart ") and b.endswith("\n:::"):
            lines = b.split("\n")[:-1]
            doc["blocks"].append(("chart", {"id": lines[0][10:].strip(), "note": " ".join(lines[1:])}))
        elif all(line.startswith("- ") for line in b.split("\n")):
            doc["blocks"].append(("ul", [line[2:] for line in b.split("\n")]))
        elif re.fullmatch(r"\*\*[^*]+\*\*", b):
            doc["blocks"].append(("refh", b[2:-2]))
        else:
            doc["blocks"].append(("p", " ".join(b.split("\n"))))
    return doc


# ── charts ───────────────────────────────────────────────────────────────────
def legend(items):
    return '<div class="lg">' + "".join(
        f'<span><i class="sw {c}" aria-hidden="true"></i>{esc(l)}</span>' for c, l in items) + "</div>"


def table(head, rows, right):
    th = "".join(f'<th{" class=r" if i in right else ""}>{esc(h)}</th>' for i, h in enumerate(head))
    body = "".join("<tr>" + "".join(f'<td{" class=r" if i in right else ""}>{esc(v)}</td>'
                                    for i, v in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="scroll"><table class="numtab"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def figure(fid, lang, title, sub, legend_html, plot_html, note, table_html):
    return f'''<figure class="fig" id="fig-{fid}">
  <figcaption><span class="ft">{esc(title)}</span><span class="fs">{esc(sub)}</span></figcaption>
  {legend_html}
  {plot_html}
  <p class="src">{md_inline(note)}</p>
  <details class="tv"><summary>{esc(T[lang]["table_view"])}</summary>{table_html}</details>
</figure>'''


def pval(p, lang):
    return num(p, lang, 4) if p < 0.01 else num(p, lang, 2)


def chart_split(lang, R, note):
    t = T[lang]
    st = R["srm"]["strata"]
    vmax = 30000
    rows_html, rows = [], []
    for key, label in zip(("could_not_reach", "could_reach"), t["s_rows"]):
        s = st[key]
        gap = s["gap"]
        gap_txt = (t["s_gap"] if gap > 0 else t["s_gap_small"]).format(n=num(abs(gap), lang, 0))
        bars = "".join(
            f'<div class="hb"><span class="hl">{esc(name)}</span><span class="ht"><span class="hv {c}" '
            f'style="--v:{n / vmax * 100:.2f}"></span><span class="hn">{num(n, lang, 0)}</span></span></div>'
            for name, c, n in ((t["g30"], "s1", s["n30"]), (t["g40"], "s2", s["n40"])))
        rows_html.append(f'<div class="hg"><p class="hgt">{esc(label)} <span class="gap">{esc(gap_txt)}</span></p>{bars}</div>')
        rows.append([label, num(s["n30"], lang, 0), num(s["n40"], lang, 0), num(gap, lang, 0).replace("-", ""),
                     pval(s["p_value"], lang)])
    a, b = st["could_not_reach"], st["could_reach"]
    aria = t["s_aria"].format(a=num(a["n30"], lang, 0), b=num(a["n40"], lang, 0), c=num(b["n30"], lang, 0),
                              d=num(b["n40"], lang, 0))
    plot = f'<div class="plot hbars" role="img" aria-label="{esc(aria)}">{"".join(rows_html)}</div>'
    return figure("split", lang, t["s_title"], t["s_sub"], legend([("s1", t["g30"]), ("s2", t["g40"])]), plot, note,
                  table(t["s_head"], rows, right={1, 2, 3, 4}))


def chart_waterfall(lang, R, note):
    t = T[lang]
    w = R["waterfall_d7"]
    raw, mix, plc, rob = (w["raw"] * 100, w["mix"] * 100, w["never_met_gate"] * 100, w["robust"] * 100)
    assert abs(raw - mix - plc - rob) < 1e-9
    ymax = 1.0
    steps = [(raw, 0.0, "s1", t["pts"].format(v=num(raw, lang, 2))),
             (raw, raw - mix, "dn", t["down"].format(v=num(mix, lang, 2))),
             (raw - mix, rob, "dn", t["down"].format(v=num(plc, lang, 2))),
             (rob, 0.0, "s2", t["pts"].format(v=num(rob, lang, 2)))]
    cols = "".join(
        f'<div class="wc"><span class="wb {c}" style="--top:{top / ymax * 100:.2f};--bot:{bot / ymax * 100:.2f}">'
        f'<span class="wv">{esc(lab)}</span></span></div>' for top, bot, c, lab in steps)
    grid = "".join(f'<span class="gl" style="--y:{y / ymax * 100:g}"></span>' for y in (0.25, 0.5, 0.75, 1.0))
    ylab = "".join(f'<span style="--y:{y / ymax * 100:g}">{num(y, lang, 2)}</span>' for y in (0, 0.25, 0.5, 0.75, 1.0))
    xl = "".join(f"<span>{esc(s)}</span>" for s in t["w_steps"])
    aria = t["w_aria"].format(a=num(raw, lang, 2), b=num(mix, lang, 2), c=num(plc, lang, 2), d=num(rob, lang, 2))
    plot = (f'<div class="plot cols wf" role="img" aria-label="{esc(aria)}">'
            f'<div class="yl" aria-hidden="true">{ylab}</div><div class="area">{grid}{cols}</div>'
            f'<div class="xl" aria-hidden="true">{xl}</div></div>')
    rows = [[t["w_steps"][0], num(raw, lang, 2)], [t["w_steps"][1], "↓ " + num(mix, lang, 2)],
            [t["w_steps"][2], "↓ " + num(plc, lang, 2)], [t["w_steps"][3], num(rob, lang, 2)]]
    return figure("waterfall", lang, t["w_title"], t["w_sub"], "", plot, note, table(t["w_head"], rows, right={1}))


def chart_intervals(lang, R, note):
    t = T[lang]
    e = R["effects"]["d7"]["all"]
    r = R["robust_d7"]
    lo_x, hi_x = -0.25, 1.5
    X = lambda v: (v * 100 - lo_x) / (hi_x - lo_x) * 100
    items = [(t["i_rows"][0], e["diff"], e["ci"], e["p_value"], "s1"),
             (t["i_rows"][1], r["estimate"], r["ci"], r["p_value_bootstrap"], "s2")]
    ticks = "".join(f'<span style="--x:{X(v / 100):.2f}">{num(v, lang, 1)}</span>' for v in (0, 0.5, 1.0, 1.5))
    lines = [f'<div class="irow xt" aria-hidden="true"><span class="lab"></span><span class="ticks">{ticks}</span></div>']
    rows = []
    for label, est, ci, p, c in items:
        lines.append(
            f'<div class="irow"><span class="lab">{esc(label)}</span><span class="trk">'
            f'<span class="zero" style="--x:{X(0):.2f}"></span>'
            f'<span class="rng {c}" style="--a:{X(ci[0]):.2f};--b:{X(ci[1]):.2f}"></span>'
            f'<span class="dot {c}" style="--x:{X(est):.2f}"></span>'
            f'<span class="an" style="--x:{X(ci[1]):.2f}">{num(est * 100, lang, 2)}</span></span></div>')
        lo, hi = ci[0] * 100, ci[1] * 100
        rng = (t["i_range_neg"] if lo < 0 else t["i_range"]).format(lo=num(abs(lo), lang, 2), hi=num(hi, lang, 2))
        rows.append([label, num(est * 100, lang, 2), rng, num(p, lang, 3)])
    lines.append(f'<div class="irow zl" aria-hidden="true"><span class="lab"></span><span class="ticks">'
                 f'<span class="zt" style="--x:{X(0):.2f}">{esc(t["i_zero"])}</span></span></div>')
    rl, rh = r["ci"][0] * 100, r["ci"][1] * 100
    aria = t["i_aria"].format(a=num(e["diff"] * 100, lang, 2), a1=num(e["ci"][0] * 100, lang, 2),
                              a2=num(e["ci"][1] * 100, lang, 2), b=num(r["estimate"] * 100, lang, 2),
                              b1=num(abs(rl), lang, 2), b2=num(rh, lang, 2))
    plot = f'<div class="plot ints" role="img" aria-label="{esc(aria)}">{"".join(lines)}</div>'
    return figure("intervals", lang, t["i_title"], t["i_sub"], "", plot, note, table(t["i_head"], rows, right={1, 3}))


def chart_peeking(lang, R, note):
    t = T[lang]
    fp = {int(k): v for k, v in R["peeking"]["false_positive_by_looks"].items()}
    ymax = 0.25
    cols = "".join(
        f'<div class="grp"><span class="bar {"s1" if k == 14 else "s2"}" style="--v:{v / ymax * 100:.2f}">'
        f'<span class="vl">{esc(pct(v, lang))}</span></span></div>' for k, v in fp.items())
    grid = "".join(f'<span class="gl{" ref" if y == 0.05 else ""}" style="--y:{y / ymax * 100:g}"></span>'
                   for y in (0.05, 0.10, 0.15, 0.20, 0.25))
    ylab = "".join(f'<span style="--y:{y / ymax * 100:g}">{esc(pct(y, lang, 0))}</span>' for y in (0, 0.05, 0.10, 0.15, 0.20, 0.25))
    xl = "".join(f"<span>{esc(t['p_looks'][k])}</span>" for k in fp)
    aria = t["p_aria"].format(a=pct(fp[1], lang), b=pct(fp[14], lang))
    plot = (f'<div class="plot cols pk" role="img" aria-label="{esc(aria)}" style="--n:{len(fp)}">'
            f'<div class="yl" aria-hidden="true">{ylab}</div><div class="area">{grid}{cols}</div>'
            f'<div class="xl" aria-hidden="true">{xl}</div>'
            f'<div class="xt" aria-hidden="true">{esc(t["p_axis"])}</div></div>')
    rows = [[t["p_looks"][k], pct(v, lang)] for k, v in fp.items()]
    return figure("peeking", lang, t["p_title"], t["p_sub"], legend([("ref", t["p_ref"])]), plot, note,
                  table(t["p_head"], rows, right={1}))


def calculator(lang, R):
    t = T[lang]
    d = R["calculator_default"]
    n = d["n_per_arm"]
    def field(fid, label, hint, value, extra=""):
        return (f'<label class="cf" for="{fid}"><span class="cl">{esc(label)}</span>'
                f'<input id="{fid}" type="text" inputmode="decimal" autocomplete="off" value="{value}" {extra}>'
                f'<span class="ch">{esc(hint)}</span></label>')
    def select(fid, label, opts):
        o = "".join(f'<option value="{v}"{" selected" if s else ""}>{esc(l)}</option>' for v, l, s in opts)
        return f'<label class="cf" for="{fid}"><span class="cl">{esc(label)}</span><select id="{fid}">{o}</select></label>'
    return f'''<form class="calc" id="calc" data-lang="{lang}" data-bad="{esc(t["c_bad"])}" novalidate>
  <p class="ft">{esc(t["c_title"])}</p><p class="fs">{esc(t["c_sub"])}</p>
  <div class="cg">
    {field("c-base", t["c_base"], t["c_base_hint"], num(d["p"] * 100, lang, 1), 'min="0.1" max="99.9" step="0.1"')}
    {field("c-mde", t["c_mde"], t["c_mde_hint"], num(d["d"] * 100, lang, 1), 'min="0.01" step="0.1"')}
    {select("c-power", t["c_power"], [("0.8", pct(0.8, lang, 0), True), ("0.9", pct(0.9, lang, 0), False)])}
    {select("c-alpha", t["c_alpha"], [("0.05", pct(0.05, lang, 0), True), ("0.01", pct(0.01, lang, 0), False)])}
    {field("c-daily", t["c_daily"], t["c_daily_hint"], "", 'min="1" step="1"')}
  </div>
  <div class="cr" aria-live="polite">
    <p><b id="c-per">{num(n, lang, 0)}</b> <span>{esc(t["c_per"])}</span></p>
    <p><b id="c-total">{num(2 * n, lang, 0)}</b> <span>{esc(t["c_total"])}</span></p>
    <p id="c-days-row" hidden><b id="c-days"></b> <span>{esc(t["c_days"])}</span></p>
    <p class="cbad" id="c-bad" hidden></p>
  </div>
  <p class="src">{esc(t["c_default"].format(n=num(n, lang, 0)))}</p>
</form>'''


# ── page ─────────────────────────────────────────────────────────────────────
CSS = r"""
:root{color-scheme:light;
  --page:#fff5ec;--surface:#fffaf6;--ink:#2a1320;--ink-2:#6b5560;--s1:#d92a6b;--s2:#5b45d6;--dn:#b9a3ad;
  --grid:#efdfdc;--axis:#d6c3c8;--line:rgba(42,19,32,.12);--wash:rgba(217,42,107,.10);--plum:#2a1320;
  --serif:"Fraunces",Georgia,"Times New Roman",serif;
  --sans:"Bricolage Grotesque",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
  --mono:"Space Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;
  --page:#160d12;--surface:#21141b;--ink:#f6e9ee;--ink-2:#b9a3ad;--s1:#f2558c;--s2:#8f8cff;--dn:#6b5560;
  --grid:#33232c;--axis:#4a3742;--line:rgba(255,255,255,.12);--wash:rgba(242,85,140,.14)}}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
body{margin:0;background:var(--page);color:var(--ink);font:18px/1.65 var(--sans);overflow-x:clip;-webkit-font-smoothing:antialiased;text-size-adjust:100%}
a{color:inherit;text-decoration-color:var(--s1);text-decoration-thickness:1.5px;text-underline-offset:3px}
a:hover{text-decoration-thickness:2.5px}
:focus-visible{outline:2px solid var(--s1);outline-offset:2px;border-radius:4px}
.wrap{max-width:1080px;margin:0 auto;padding:0 max(5vw,18px)}
.col{max-width:700px;margin:0 auto}
code{font:.86em var(--mono);overflow-wrap:anywhere}
.topbar,.hero{--ink:#f6e9ee;--ink-2:#cdb7c1;--s1:#f2558c;--line:rgba(255,255,255,.16);background:var(--plum);color:var(--ink)}
.topbar .wrap{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:56px}
.brand{font-weight:700;text-decoration:none;font-size:16px;padding:10px 0}
.langs{display:flex;gap:4px}
.langs a{display:inline-flex;align-items:center;justify-content:center;font-size:14px;font-weight:650;text-decoration:none;border:1px solid var(--line);border-radius:999px;min-width:48px;min-height:40px;padding:0 12px}
.langs a[aria-current=page]{background:var(--ink);color:var(--plum);border-color:var(--ink)}
.hero{padding:clamp(28px,5vw,64px) 0 clamp(44px,6vw,80px)}
.hero .wrap{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:clamp(32px,6vw,80px);align-items:center}
.eyebrow{font:400 13px/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--ink-2);margin:0 0 18px}
h1{font:500 clamp(38px,6vw,68px)/1.04 var(--serif);letter-spacing:-.02em;margin:0 0 22px;text-wrap:balance}
.dek{font:italic 400 clamp(18px,2.1vw,22px)/1.5 var(--serif);margin:0 0 18px;max-width:46ch}
.meta{font:13px/1.5 var(--mono);color:var(--ink-2);margin:0 0 28px}
.get{display:flex;flex-wrap:wrap;gap:10px;margin:0}
.dl{display:inline-flex;align-items:center;gap:10px;min-height:44px;padding:8px 18px;line-height:1.3;border:1px solid var(--line);border-radius:999px;background:rgba(255,255,255,.06);font-weight:650;font-size:15px;text-decoration:none}
.dl:hover{border-color:var(--s1)}
.tiles{display:grid;gap:14px;margin:0;align-content:center}
.tile{display:grid;grid-template-columns:auto 1fr;align-items:center;gap:6px 16px;border-radius:18px;padding:18px 20px;color:#2a1320;box-shadow:0 16px 32px rgba(0,0,0,.3)}
.tile.a{background:#f78db3}.tile.b{background:#c9c2ff}
.tile .k{grid-column:1/-1;font:700 12px/1.2 var(--mono);letter-spacing:.07em;text-transform:uppercase;margin:0}
.tile .n{font:700 clamp(30px,5vw,46px)/1 var(--mono);letter-spacing:-.03em;margin:0}
.tile .u{font-size:15px;margin:0}
.tnote{font:12px/1.5 var(--mono);color:var(--ink-2);margin:0}
@media (max-width:860px){.hero .wrap{grid-template-columns:minmax(0,1fr)}.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}.tnote{grid-column:1/-1}}
@media (max-width:520px){.tile{grid-template-columns:minmax(0,1fr);padding:14px 16px}}
main{padding-top:clamp(44px,6vw,84px)}
.essay p{margin:0 0 1.15em}
.essay h2{font:500 clamp(28px,3.6vw,38px)/1.14 var(--serif);letter-spacing:-.015em;margin:2.2em 0 .7em;text-wrap:balance}
.notes{background:var(--surface);margin-top:clamp(52px,7vw,96px);padding:clamp(44px,6vw,80px) 0;font-size:16px;line-height:1.6}
.notes h2{font:500 32px/1.15 var(--serif);letter-spacing:-.01em;margin:0 0 .8em}
.notes section+section{margin-top:3em}
.notes p{margin:0 0 1em}
.refh{font:700 12.5px/1.3 var(--mono);letter-spacing:.07em;text-transform:uppercase;color:var(--ink-2);margin:2em 0 .8em}
.refs{list-style:none;padding:0;margin:0}
.refs li{padding-left:1.4em;text-indent:-1.4em;margin:0 0 .6em;color:var(--ink-2)}
.refs a,.refs i{color:var(--ink)}
.refs a{overflow-wrap:anywhere}
.items{margin:0 0 1.15em;padding-left:1.3em}
.items li{margin:0 0 .6em;padding-left:.2em}
.items li::marker{color:var(--s1)}
#checklist .items{list-style:none;padding:0;counter-reset:c}
#checklist .items li{counter-increment:c;display:grid;grid-template-columns:2.2em 1fr;padding:12px 0;margin:0;border-top:1px solid var(--line)}
#checklist .items li::before{content:counter(c,decimal-leading-zero);font:700 14px/1.9 var(--mono);color:var(--s1)}
.fig,.calc{--figbg:var(--surface);margin:2.2em 0 2.4em;padding:20px 20px 4px;background:var(--figbg);border-radius:16px}
@media (min-width:900px){.fig,.calc{margin-inline:-30px;padding-inline:30px}}
.ft{display:block;font-size:18px;font-weight:700;line-height:1.3;margin:0 0 4px}
.fs{display:block;font-size:15px;line-height:1.5;color:var(--ink-2);margin:0 0 12px}
.lg{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:14px;color:var(--ink-2);margin:0 0 8px}
.lg span{display:inline-flex;align-items:center;gap:7px}
.sw{display:inline-block;width:12px;height:12px;border-radius:3px;flex:none}
.sw.s1{background:var(--s1)}.sw.s2{background:var(--s2)}
.sw.ref{width:0;height:14px;border-radius:0;border-left:1.5px dashed var(--ink-2)}
.src{font:12px/1.55 var(--mono);color:var(--ink-2);margin:14px 0 0}
.src a{color:inherit}
.plot{position:relative}
details.tv{border-top:1px solid var(--line);margin-top:12px}
details.tv summary{cursor:pointer;font-size:14px;color:var(--ink-2);min-height:44px;display:flex;align-items:center;gap:8px;list-style:none}
details.tv summary::-webkit-details-marker{display:none}
details.tv summary::before{content:"";width:7px;height:7px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:rotate(-45deg);transition:transform .15s}
details.tv[open] summary::before{transform:rotate(45deg)}
.scroll{overflow-x:auto;padding-bottom:14px}
.numtab{border-collapse:collapse;width:100%;font-size:14px}
.numtab th,.numtab td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
.numtab th{font-weight:650;color:var(--ink-2);font-size:13px}
.numtab .r{text-align:right;font-variant-numeric:tabular-nums}
/* horizontal bars */
.hbars{display:grid;gap:18px;margin:16px 0 0}
.hgt{font-weight:650;font-size:15px;margin:0 0 6px}
.gap{font:12px/1 var(--mono);color:var(--s1);margin-left:8px;white-space:nowrap}
.hb{display:grid;grid-template-columns:70px minmax(0,1fr);align-items:center;gap:10px;min-height:30px}
.hl{font:13px/1 var(--mono);color:var(--ink-2)}
.ht{display:flex;align-items:center;gap:8px}
.hv{display:block;height:20px;width:calc(var(--v) * .86%);border-radius:0 5px 5px 0}
.hv.s1{background:var(--s1)}.hv.s2{background:var(--s2)}
.hn{font:13px/1 var(--mono);white-space:nowrap}
/* columns */
.cols{--h:240px;display:grid;grid-template-columns:44px minmax(0,1fr);grid-template-rows:var(--h) auto auto;margin:30px 0 0}
.cols .yl{position:relative;grid-area:1/1}
.cols .yl span{position:absolute;right:8px;bottom:calc(var(--y) * 1%);transform:translateY(50%);font:12px/1 var(--mono);color:var(--ink-2)}
.cols .area{position:relative;grid-area:1/2;display:grid;grid-template-columns:repeat(var(--n,4),minmax(0,1fr));border-bottom:1px solid var(--axis)}
.cols .gl{position:absolute;left:0;right:0;bottom:calc(var(--y) * 1%);border-top:1px solid var(--grid)}
.cols .gl.ref{border-top:1.5px dashed var(--ink-2);opacity:.7}
.cols .xl{grid-area:2/2;display:grid;grid-template-columns:repeat(var(--n,4),minmax(0,1fr));text-align:center;font:12.5px/1.35 var(--sans);color:var(--ink-2);padding-top:8px;gap:6px}
.cols .xt{grid-area:3/2;text-align:center;font-size:13px;color:var(--ink-2);padding-top:8px}
.grp{position:relative;z-index:1;display:flex;align-items:flex-end;justify-content:center;height:100%;padding:0 22%}
.bar{position:relative;flex:1 1 0;max-width:46px;height:calc(var(--v) * 1%);border-radius:5px 5px 0 0}
.bar.s1{background:var(--s1)}.bar.s2{background:var(--s2)}
.vl{position:absolute;bottom:calc(100% + 4px);left:50%;transform:translateX(-50%);font:12px/1 var(--mono);color:var(--ink);white-space:nowrap}
.wc{position:relative;z-index:1;height:100%;padding:0 16%}
.wb{position:absolute;left:16%;right:16%;bottom:calc(var(--bot) * 1%);height:calc((var(--top) - var(--bot)) * 1%);border-radius:5px}
.wb.s1{background:var(--s1)}.wb.s2{background:var(--s2)}
.wb.dn{background:repeating-linear-gradient(135deg,var(--dn) 0 4px,transparent 4px 8px);border:1.5px solid var(--dn)}
.wv{position:absolute;bottom:calc(100% + 4px);left:50%;transform:translateX(-50%);font:12px/1 var(--mono);white-space:nowrap}
@media (max-width:520px){.cols{--h:200px;grid-template-columns:36px minmax(0,1fr)}.cols .xl{font-size:11px}.vl,.wv{font-size:11px}.grp{padding:0 12%}}
/* intervals */
.ints{display:grid;gap:4px;margin:18px 0 0}
.irow{display:grid;grid-template-columns:110px minmax(0,1fr);align-items:center;gap:8px;min-height:44px}
.irow .lab{font-size:14px;font-weight:650}
.irow.xt,.irow.zl{min-height:20px}
.ticks{position:relative;height:16px;margin:0 12px}
.ticks span{position:absolute;left:calc(var(--x) * 1%);transform:translateX(-50%);font:11.5px/1 var(--mono);color:var(--ink-2);white-space:nowrap}
.ticks .zt{color:var(--ink)}
.trk{position:relative;height:44px;margin:0 12px}
.zero{position:absolute;left:calc(var(--x) * 1%);top:-6px;bottom:-6px;border-left:1.5px dashed var(--ink-2)}
.rng{position:absolute;top:50%;height:4px;margin-top:-2px;left:calc(var(--a) * 1%);width:calc((var(--b) - var(--a)) * 1%);border-radius:2px;opacity:.55}
.rng.s1{background:var(--s1)}.rng.s2{background:var(--s2)}
.trk .dot{position:absolute;top:50%;left:calc(var(--x) * 1%);width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;box-shadow:0 0 0 2px var(--figbg)}
.dot.s1{background:var(--s1)}.dot.s2{background:var(--s2)}
.an{position:absolute;top:50%;left:calc(var(--x) * 1% + 10px);transform:translateY(-50%);font:12px/1 var(--mono);white-space:nowrap}
@media (max-width:520px){.irow{grid-template-columns:78px minmax(0,1fr)}.irow .lab{font-size:12.5px}}
/* calculator */
.calc{padding-bottom:18px}
.cg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 18px;margin:6px 0 18px}
@media (max-width:600px){.cg{grid-template-columns:minmax(0,1fr)}}
.cf{display:grid;gap:4px}
.cl{font-size:14px;font-weight:650}
.ch{font-size:12.5px;color:var(--ink-2)}
.cf input,.cf select{font:16px var(--mono);color:var(--ink);background:var(--page);border:1.5px solid var(--axis);border-radius:10px;min-height:44px;padding:8px 12px;width:100%}
.cf input:focus,.cf select:focus{border-color:var(--s1);outline:none}
.cr{display:flex;flex-wrap:wrap;gap:10px 28px;padding:16px 18px;border-radius:12px;background:var(--plum);color:#f6e9ee}
.cr p{margin:0;display:flex;align-items:baseline;gap:8px}
.cr b{font:700 clamp(24px,3.4vw,32px)/1.1 var(--mono);color:#f78db3}
.cr span{font-size:14px;color:#cdb7c1}
.cbad{font-size:14px;color:#f78db3}
footer{padding:36px 0 56px;font-size:14px;color:var(--ink-2);border-top:1px solid var(--line)}
footer p{margin:0;max-width:80ch}
@media (max-width:600px){body{font-size:17px}.fig,.calc{padding-inline:14px}.numtab{font-size:13px}}
@media print{.topbar,.get,details.tv{display:none}.hero{background:none;color:#000}.fig{break-inside:avoid}}
"""

ICON_GH = ('<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M5.5 4.5 2 8l3.5 3.5M10.5 '
           '4.5 14 8l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
           'stroke-linejoin="round"/></svg>')
ICON_DOC = ('<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5h5.5L12 5v8.5H4zM6 8h4M6 '
            '10.5h4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/></svg>')


def words(blocks):
    return sum(len(LINK.sub(r"\1", p).split()) for k, p in blocks if k == "p")


def build_body(lang, doc, R):
    t = T[lang]
    sections, cur, charts = [], None, []
    makers = {"split": chart_split, "waterfall": chart_waterfall, "intervals": chart_intervals, "peeking": chart_peeking}
    for kind, payload in doc["blocks"]:
        if kind == "h2":
            cur = {"id": SECTION_IDS[sum(1 for s in sections if s["id"])], "title": payload, "html": []}
            sections.append(cur)
            continue
        if cur is None:
            cur = {"id": None, "title": None, "html": []}
            sections.append(cur)
        if kind == "p":
            cur["html"].append(f"<p>{md_inline(payload)}</p>")
        elif kind == "refh":
            cur["html"].append(f'<p class="refh">{md_inline(payload)}</p>')
        elif kind == "ul":
            cls = "refs" if cur["id"] == "sources" else "items"
            cur["html"].append(f'<ul class="{cls}">' + "".join(f"<li>{md_inline(i)}</li>" for i in payload) + "</ul>")
        elif kind == "chart":
            charts.append(payload["id"])
            cur["html"].append(makers[payload["id"]](lang, R, payload["note"]))
        elif kind == "calc":
            cur["html"].append(calculator(lang, R))
    titled = [s for s in sections if s["id"]]
    assert len(titled) == len(SECTION_IDS), f"{lang}: expected {len(SECTION_IDS)} sections, got {len(titled)}"
    assert charts == CHARTS, f"{lang}: expected charts {CHARTS}, got {charts}"
    next(s for s in sections if s["id"] == "method")["html"].append("<p>" + md_inline(t["code"].format(repo=REPO)) + "</p>")

    def render(s):
        head = f'<h2>{md_inline(s["title"])}</h2>' if s["title"] else ""
        sid = f' id="{s["id"]}"' if s["id"] else ""
        return f"<section{sid}>{head}\n" + "\n".join(s["html"]) + "\n</section>"

    split = next(i for i, s in enumerate(sections) if s["id"] == NOTES_FROM)
    return "\n".join(render(s) for s in sections[:split]), "\n".join(render(s) for s in sections[split:])


def head(lang, doc, n_words, js_name):
    t = T[lang]
    url = URL[lang]
    title = doc["title"].replace("'", "’")
    og = f"{BASE}og_{lang}.png?v={OG_VERSION}"
    article = {
        "@type": "Article", "@id": url + "#article", "url": url, "mainEntityOfPage": url, "headline": title,
        "description": t["description"], "keywords": t["keywords"], "inLanguage": lang,
        "datePublished": PUBLISHED, "dateModified": MODIFIED[lang], "wordCount": n_words,
        "image": {"@type": "ImageObject", "url": f"{BASE}og_{lang}.png", "width": 1200, "height": 630},
        "author": PERSON, "publisher": PERSON, "isPartOf": {"@type": "WebSite", "name": "Duru Ünalan", "url": SITE + "/"},
        "isBasedOn": [DATA_COPY], "citation": CITATIONS,
        "about": [{"@type": "Thing", "name": n, "sameAs": s} for n, s in t["about"]],
    }
    article["workTranslation" if lang == "en" else "translationOfWork"] = {"@id": URL["tr" if lang == "en" else "en"] + "#article"}
    code = {"@type": "SoftwareSourceCode", "@id": REPO, "name": "puzzle-game-analytics", "codeRepository": REPO,
            "programmingLanguage": "Python", "license": "https://opensource.org/licenses/MIT", "author": PERSON}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Duru Ünalan", "item": t["home"]},
        {"@type": "ListItem", "position": 2, "name": title, "item": url}]}
    ld = json.dumps({"@context": "https://schema.org", "@graph": [article, code, crumbs]},
                    ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t["title_tag"])}</title>
<meta name="description" content="{esc(t["description"])}">
<meta name="author" content="Duru Ünalan">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="theme-color" content="#2a1320">
<meta name="color-scheme" content="light dark">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{URL["en"]}">
<link rel="alternate" hreflang="tr" href="{URL["tr"]}">
<link rel="alternate" hreflang="x-default" href="{URL["en"]}">
<link rel="icon" href="{SITE}/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="{SITE}/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Duru Ünalan">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(t["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(t["og_alt"])}">
<meta property="og:locale" content="{t["og_locale"]}">
<meta property="og:locale:alternate" content="{t["og_locale_alt"]}">
<meta property="article:published_time" content="{PUBLISHED}">
<meta property="article:modified_time" content="{MODIFIED[lang]}">
<meta property="article:author" content="{SITE}/">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(t["description"])}">
<meta name="twitter:image" content="{og}">
<meta name="twitter:image:alt" content="{esc(t["og_alt"])}">
<link rel="stylesheet" href="/fonts/fonts.css?v=1">
<script type="application/ld+json">{ld}</script>
<style>{CSS}</style>
<script src="/abtest/{js_name}" defer></script>
</head>'''


def page(lang, doc, R, js_name):
    t = T[lang]
    essay, notes = build_body(lang, doc, R)
    blocks = doc["blocks"]
    split = [i for i, b in enumerate(blocks) if b[0] == "h2"][SECTION_IDS.index(NOTES_FROM)]
    minutes = max(1, round(words(blocks[:split]) / WPM[lang]))
    tiles = "".join(f'<div class="tile {c}"><p class="k">{esc(k)}</p><p class="n">{esc(n)}</p><p class="u">{esc(u)}</p></div>'
                    for c, (k, n, u) in zip("ab", t["cards"]))
    cur = {l: ' aria-current="page"' if l == lang else "" for l in ("en", "tr")}
    return head(lang, doc, words(blocks), js_name) + f'''
<body>
<header class="topbar">
  <div class="wrap">
    <a class="brand" href="{t["home"]}">duruunalan.com</a>
    <nav class="langs" aria-label="{esc(t["lang_nav"])}">
      <a href="/abtest/" hreflang="en" lang="en" title="English"{cur["en"]}>EN</a>
      <a href="/abtest/tr/" hreflang="tr" lang="tr" title="Türkçe"{cur["tr"]}>TR</a>
    </nav>
  </div>
</header>

<section class="hero">
  <div class="wrap">
    <div>
      <p class="eyebrow">{esc(t["eyebrow"])}</p>
      <h1>{md_inline(doc["title"])}</h1>
      <p class="dek">{md_inline(doc["dek"])}</p>
      <p class="meta"><time datetime="{PUBLISHED}">{esc(t["date"])}</time> · {esc(t["read"].format(n=minutes))}</p>
      <p class="get"><a class="dl" href="{t["study_url"]}">{ICON_DOC}<span>{esc(t["study"])}</span></a><a class="dl" href="{REPO}">{ICON_GH}<span>{esc(t["gh"])}</span></a></p>
    </div>
    <aside class="tiles" aria-label="{esc(t["cards_aria"])}">{tiles}<p class="tnote">{esc(t["cards_note"])}</p></aside>
  </div>
</section>

<main>
<article class="essay">
<div class="wrap"><div class="col">
{essay}
</div></div>
<div class="notes"><div class="wrap"><div class="col">
{notes}
</div></div></div>
</article>
</main>

<footer><div class="wrap"><div class="col">
  <p>{esc(t["footer"])} <a href="{t["home"]}">duruunalan.com</a></p>
</div></div></footer>
</body>
</html>
'''


# ── checks ───────────────────────────────────────────────────────────────────
class Visible(HTMLParser):
    SHOWN = {"title", "aria-label", "alt", "placeholder", "data-bad"}
    SHOWN_META = {"description", "author", "og:site_name", "og:title", "og:description", "og:image:alt",
                  "twitter:title", "twitter:description", "twitter:image:alt"}

    def __init__(self):
        super().__init__()
        self.skip, self.parts = 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("style", "script"):
            self.skip += 1
        if tag == "meta" and (a.get("name") or a.get("property")) in self.SHOWN_META:
            self.parts.append(a.get("content") or "")
        self.parts += [v for k, v in attrs if k in self.SHOWN and v]

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def expected_numbers(R, lang):
    """numbers the essay text must quote, formatted for the language"""
    f = lambda x, d: num(x, lang, d)
    e, srm, pk = R["effects"], R["srm"], R["peeking"]
    return [f(R["n_total"], 0), f(R["n30"], 0), f(R["n40"], 0), f(srm["gap"], 0),
            f(math.floor(srm["expected_each"]), 0),
            f(srm["strata"]["could_not_reach"]["gap"], 0), f(srm["strata"]["could_reach"]["n30"], 0),
            f(srm["strata"]["could_reach"]["n40"], 0), f(srm["p_value"] * 100, 1),
            f(e["d7"]["all"]["p30"] * 100, 1), f(e["d7"]["all"]["p40"] * 100, 1), f(e["d7"]["all"]["diff"] * 100, 2),
            f(e["d1"]["all"]["diff"] * 100, 2),
            f(e["d7"]["could_not_reach"]["p30"] * 100, 2), f(e["d7"]["could_not_reach"]["p40"] * 100, 2),
            f(e["d7"]["could_not_reach"]["diff"] * 100, 2),
            f(R["share_could_reach_gate40"] * 100, 1), f(R["robust_d7"]["estimate"] * 100, 2),
            f(abs(R["robust_d7"]["ci"][0]) * 100, 2), f(R["robust_d7"]["ci"][1] * 100, 2),
            f(R["robust_d7"]["p_value_bootstrap"], 2),
            f(R["per_100k"]["raw"], 0), f(R["per_100k"]["robust"], 0), f(abs(R["per_100k"]["robust_ci"][0]), 0),
            f(R["mde"]["d7_all"] * 100, 2), f(R["mde"]["d7_could_reach"] * 100, 2),
            f(round(R["rerun"]["installs_total"], -2), 0), f(R["rerun"]["times_original"], 1),
            f(pk["sims"], 0), f(pk["p0"] * 100, 1), f(pk["false_positive_by_looks"]["1"] * 100, 1),
            f(pk["false_positive_by_looks"]["14"] * 100, 1), f(pk["mean_abs_diff_when_stopped_pp"], 2),
            f(pk["mean_abs_diff_at_end_stopped_pp"], 2), f(round(pk["stopped_share_significant_at_end"] * 100), 0),
            f(R["rounds"]["mean30"], 1), f(R["rounds"]["mean40"], 1), f(R["rounds"]["max30"], 0),
            f(R["rounds"]["second30"], 0), f(R["rounds"]["zero_rounds"], 0)]


def check(page_html, md, R, lang, where):
    v = Visible()
    v.feed(page_html)
    text = " ".join(v.parts)
    problems = []
    for ch in DASHES + "?":
        for m in re.finditer(re.escape(ch), text):
            problems.append(f"{where}: {ch!r} in ...{text[max(0, m.start() - 40):m.end() + 40]}...")
    for bad in ("**", "]("):
        if bad in text:
            problems.append(f"{where}: markdown left over: {bad}")
    if re.search(r"<script(?![^>]*\bsrc=)(?![^>]*application/ld\+json)", page_html):
        problems.append(f"{where}: inline script")
    prose = LINK.sub(r"\1", md)
    for n in expected_numbers(R, lang):
        if not re.search(r"(?<![\d.,])" + re.escape(n) + r"(?![\d]|[.,]\d)", prose):
            problems.append(f"{where}: the text does not quote {n}")
    return problems


def main():
    R = json.loads((ROOT / "results" / "ab_guide.json").read_text())
    out = ROOT / "site" / "abtest"
    (out / "tr").mkdir(parents=True, exist_ok=True)
    js = (ROOT / "web" / "abtest.js").read_bytes()
    js_name = f"abtest.js?v={hashlib.sha256(js).hexdigest()[:10]}"
    (out / "abtest.js").write_bytes(js)
    problems = []
    for lang in ("en", "tr"):
        md = (ROOT / "essay_ab" / f"essay_{lang}.md").read_text(encoding="utf-8")
        doc = parse_md(md)
        h = page(lang, doc, R, js_name)
        dest = out / ("index.html" if lang == "en" else "tr/index.html")
        dest.write_text(h, encoding="utf-8")
        problems += check(h, md, R, lang, dest.relative_to(ROOT).as_posix())
        print(f"wrote {dest.relative_to(ROOT)} ({len(h.encode()):,} bytes, {words(doc['blocks'])} words)")
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("checks: no dashes or question marks, no markdown left, no inline scripts, every number quoted")


if __name__ == "__main__":
    main()
