#!/usr/bin/env python3
"""Render animated SVG cards for sibananda67 — exact layout of the blog
'I Redesigned My GitHub Profile README With Animated SVG Cards':
paper #f3f3f1, ink #111111, blue #2f55ff, Instrument Serif (subset,
embedded as base64 WOFF), Geist/Geist Mono fallbacks, one Python script
drawing every card from real contribution data, GitHub Action redraws
daily. Cards are shown through <img>, so only an inline <style> with
CSS keyframes + SMIL <set>/<animateTransform> is used — no JS.
Usage: python3 scripts/render_readme_cards.py   (STATIC=1 = final frame)
Data: data/contributions.json — 22 contributions last year, 8 active
days, Sep 10 / Oct 12, busiest 28 Sep 2026 (4). Verified 2026-12-02.
ASCII portrait: generated from the GitHub avatar (460x460 face photo),
110 cols x 96 rows, prints row by row like the blog's hero.
"""
import base64, json, os
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "contributions.json").read_text())
STATIC = os.environ.get("STATIC") == "1"
OUT = ROOT / "cards"
OUT.mkdir(parents=True, exist_ok=True)

PAPER = "#f3f3f1"; INK = "#111111"; MUTED = "#6e6e73"; FAINT = "#3a3a3c"
BLUE = "#2f55ff"; BLUE_D = "#1a3be0"; RED = "#ef3b2d"; YELLOW = "#ffc81a"

def font_css():
    def b64(p):
        return base64.b64encode((ROOT / "fonts" / p).read_bytes()).decode()
    return (
        "@font-face{font-family:'Instrument Serif';font-style:normal;font-weight:400;"
        f"src:url(data:font/woff;base64,{b64('serif-400.woff')}) format('woff')}}"
        "@font-face{font-family:'Instrument Serif';font-style:italic;font-weight:400;"
        f"src:url(data:font/woff;base64,{b64('serif-400i.woff')}) format('woff')}}"
    )

CSS = "" if STATIC else ("<style>" + font_css() +
"""
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes pop{0%{opacity:0;transform:scale(.3)}70%{opacity:1;transform:scale(1.15)}100%{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes nudge{0%,100%{transform:none}50%{transform:translateX(4px)}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(3px,-3px)}}
@keyframes tilein{0%{opacity:0;transform:translateY(90px) scale(.6) rotate(-9deg)}55%{opacity:1;transform:translateY(-10px) scale(1.05) rotate(2deg)}75%{transform:translateY(3px) scale(.98) rotate(-.8deg)}90%{transform:translateY(-1px) scale(1.01) rotate(.2deg)}100%{opacity:1;transform:none}}
@keyframes slidein{from{opacity:0;transform:translateX(-26px)}to{opacity:1;transform:none}}
@keyframes arrowin{0%{opacity:0;transform:translateX(-30px)}60%{opacity:1;transform:translateX(6px)}100%{opacity:1;transform:none}}
@keyframes roll{from{transform:translateY(62px)}to{transform:none}}
@keyframes sheen{0%,55%{transform:translate(-260px,0)}85%,100%{transform:translate(560px,0)}}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes ring{0%{opacity:.7;transform:scale(.2)}100%{opacity:0;transform:scale(2.4)}}
.r{opacity:0;animation:rise .8s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .9s ease-out both}
.g{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .8s cubic-bezier(.2,.7,.2,1) both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .4s ease-out both}
.live{animation:pulse 1.6s ease-in-out infinite}
.n{transform-box:fill-box;animation:nudge 1.8s ease-in-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 1.8s ease-in-out infinite}
.ti{opacity:0;transform-box:fill-box;transform-origin:50% 60%;animation:tilein 1.1s cubic-bezier(.2,.8,.2,1) both}
.sl{opacity:0;transform-box:fill-box;animation:slidein .6s cubic-bezier(.2,.7,.2,1) both}
.ai{opacity:0;transform-box:fill-box;animation:arrowin .7s cubic-bezier(.2,.7,.2,1) both}
.ro{transform-box:fill-box;animation:roll .8s cubic-bezier(.15,.8,.2,1) both}
.floaty{transform-box:fill-box;animation:floaty 6s ease-in-out infinite}
.blink{animation:blink 1.1s steps(1) infinite}
.sh{animation:sheen 5s ease-in-out infinite}
.rg{opacity:0;transform-box:fill-box;transform-origin:center;animation:ring 1s ease-out both}
@media (prefers-reduced-motion: reduce){.r,.f,.g,.p,.live,.n,.nu,.ti,.sl,.ai,.ro,.rg,.floaty,.blink{animation:none!important;opacity:1!important;transform:none!important}.sh,.rg{display:none}}
</style>""")

SERIF = "'Instrument Serif', Georgia, serif"
SANS = "Geist, system-ui, -apple-system, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

def wrap(inner, w, h, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{CSS}{inner}</svg>')

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

# ---------- ASCII art from the coding scene (him, glasses, typing code) ----------
def ascii_rows():
    from PIL import Image, ImageOps
    img = Image.open(ROOT / "coding-scene.png").convert("L")
    # fit the whole scene into 110x96, keep proportions, pad with paper-white
    img = ImageOps.contain(img, (110, 96))
    canvas = Image.new("L", (110, 96), 255)
    canvas.paste(img, ((110 - img.width) // 2, (96 - img.height) // 2))
    img = ImageOps.autocontrast(canvas)
    chars = "@%#*+=-:. "
    rows = []
    px = img.load()
    for y in range(96):
        row = "".join(" " if px[x, y] >= 210 else chars[min(9, (255 - px[x, y]) * 10 // 256)] for x in range(110))
        rows.append(row)
    return rows

def hero():
    rows = ascii_rows()
    ascii_text = "".join(
        f'<text class="f" style="animation-delay:{0.25 + i * 0.018:.3f}s;animation-duration:.35s" '
        f'xml:space="preserve" x="20" y="{43.2 + i * 8.3:.1f}" fill="{INK}" font-size="7.2" '
        f'textLength="800" lengthAdjust="spacing">{esc(r)}</text>'
        for i, r in enumerate(rows))
    if STATIC:
        name1 = (f'<text x="44" y="190" font-family="{SERIF}" font-size="100" letter-spacing="-2.5" '
                  f'fill="{INK}">Shibananda</text>')
        name2 = (f'<text x="44" y="290" font-family="{SERIF}" font-style="italic" font-size="100" '
                  f'letter-spacing="-2.5" fill="{INK}">Ber<tspan fill="{BLUE}">a</tspan></text>')
        shine_def = ""
    else:
        name1 = (f'<text class="r" style="animation-delay:0.15s" x="44" y="190" font-family="{SERIF}" '
                  f'font-size="100" letter-spacing="-2.5" fill="url(#shine)">Shibananda</text>')
        name2 = (f'<text class="r" style="animation-delay:0.30s" x="44" y="290" font-family="{SERIF}" '
                  f'font-style="italic" font-size="100" letter-spacing="-2.5" fill="url(#shine)">Bera</text>')
        shine_def = f"""<defs><linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="600" y2="0">
<stop offset="0" stop-color="{INK}"/><stop offset=".42" stop-color="{INK}"/>
<stop offset=".5" stop-color="{BLUE}"/><stop offset=".58" stop-color="{INK}"/>
<stop offset="1" stop-color="{INK}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-600 0;600 0;600 0" keyTimes="0;.45;1" dur="7s" begin="1.6s" repeatCount="indefinite"/>
</linearGradient></defs>"""
    # typing code lines on the laptop screen inside the ASCII scene:
    # screen sits at cols 72-106, rows 46-77 of the 110x96 ASCII grid.
    # Text coords: x = 20 + col*7.27, y = 43.2 + row*8.3. Lines type in
    # one by one (SMIL, looping), like code being written live.
    typing = ""
    for i, (row, ln) in enumerate([(50, 175), (56, 140), (62, 160), (68, 120)]):
        y = 43.2 + row * 8.3
        typing += (f'<rect x="572" y="{y:.1f}" width="{ln}" height="5" fill="{INK}" opacity="0">'
                   f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.8;1" '
                   f'dur="8s" begin="{2.2 + i * 0.9:.1f}s" repeatCount="indefinite"/></rect>')
    typing += (f'<rect class="blink" x="700" y="{43.2 + 68 * 8.3 - 8:.1f}" width="8" height="14" fill="{BLUE}"/>')
    cursor = "" if STATIC else f'<rect class="blink" x="389" y="349" width="9" height="20" fill="{BLUE}"/>'
    inner = f"""
{shine_def}
<rect width="880" height="420" rx="14" fill="{PAPER}"/>
<g class="f" style="animation-delay:0s"><rect class="live" x="48" y="49" width="8" height="8" rx="2" fill="{BLUE}"/>
<text x="66" y="57" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{MUTED}">FOUNDER @ SCALVTEK</text></g>
{name1}
{name2}
<g class="r" style="animation-delay:0.55s">
<text x="48" y="338" font-family="{SANS}" font-size="18" fill="{FAINT}">I build digital systems, automate workflows,</text>
<text x="48" y="365" font-family="{SANS}" font-size="18" fill="{FAINT}">and help businesses grow with them.</text>{cursor}</g>
<g class="f" style="animation-delay:0.80s">
<text x="48" y="396" font-family="{MONO}" font-size="13" fill="{INK}">scalvtek.com</text>
<text class="nu" x="160" y="396" font-family="{MONO}" font-size="13" fill="{BLUE}">&#8599;</text></g>
<g class="floaty"><g transform="translate(520 46) scale(0.41) translate(-20 -37)" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">{ascii_text}{typing}</g></g>
"""
    (OUT / "hero.svg").write_text(wrap(inner, 880, 432,
        "Shibananda Bera. Founder @ Scalvtek. I build digital systems, automate workflows, and help businesses grow with them."))

# ---------- tiles: BUILD blue, BRAND red, LEARN yellow ----------
def countup_frames(values, unit, base_delay):
    """18 SMIL <set> frames, one text element per value — CSS can't change text.
    STATIC=1 shows only the final value (the end state, for screenshots)."""
    if STATIC:
        return (f'<text x="22" y="112" font-family="{SERIF}" font-size="44" fill="CURRENT">'
                f'{values[-1]} {unit}</text>')
    out = []
    n = len(values)
    for i, v in enumerate(values):
        begin = base_delay + i * 0.061
        end = begin + 0.061
        last = (i == n - 1)
        sets = (f'<set attributeName="opacity" to="1" begin="{begin:.3f}s"/>'
                if last else
                f'<set attributeName="opacity" to="1" begin="{begin:.3f}s"/>'
                f'<set attributeName="opacity" to="0" begin="{end:.3f}s"/>')
        out.append(f'<text x="22" y="112" font-family="{SERIF}" font-size="44" fill="CURRENT" opacity="0">{v} {unit}{sets}</text>')
    return "".join(out)

def tile(fname, color, fg, label, final_num, unit, desc1, desc2, delay, aria):
    steps = 18
    vals = []
    for i in range(steps):
        v = round(final_num * (i + 1) / steps, 1) if isinstance(final_num, float) else round(final_num * (i + 1) / steps)
        vals.append(v)
    # dedupe consecutive equal values, keep the last frame exact
    uniq = []
    for v in vals:
        if not uniq or uniq[-1] != v:
            uniq.append(v)
    if uniq[-1] != final_num:
        uniq.append(final_num)
    frames = countup_frames(uniq, unit, delay + 0.45).replace("CURRENT", fg)
    inner = f"""
<defs><clipPath id="card"><rect width="285.3333333333333" height="210" rx="14"/></clipPath>
<clipPath id="slot"><rect x="0" y="62" width="285.3333333333333" height="62"/></clipPath>
<linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
<stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<g class="ti" style="animation-delay:{delay:.2f}s"><g clip-path="url(#card)">
<rect width="285.3333333333333" height="210" fill="{color}"/>
<circle class="rg" style="animation-delay:{delay + 0.5:.2f}s" cx="245.33333333333331" cy="170" r="60" fill="none" stroke="{fg}" stroke-opacity=".5" stroke-width="2"/>
<rect class="sh" style="animation-delay:{delay + 1.4:.2f}s" x="0" y="-20" width="90" height="250" fill="url(#gl)" transform="translate(-260 0)"/>
<text class="sl" style="animation-delay:{delay + 0.35:.2f}s" x="24" y="38" font-family="{MONO}" font-size="12" letter-spacing="1.2" fill="{fg}">{label}</text>
<g class="ai" style="animation-delay:{delay + 0.5:.2f}s"><text class="n" style="animation-delay:{delay + 1.3:.2f}s" x="250" y="38" font-family="{MONO}" font-size="14" fill="{fg}">&#8594;</text></g>
<g clip-path="url(#slot)"><g class="ro" style="animation-delay:{delay + 0.45:.2f}s">{frames}</g></g>
<text class="r" style="animation-delay:{delay + 0.75:.2f}s" x="24" y="150" font-family="{SANS}" font-size="14" fill="{fg}" opacity=".92">{esc(desc1)}</text>
<text class="r" style="animation-delay:{delay + 0.85:.2f}s" x="24" y="170" font-family="{SANS}" font-size="14" fill="{fg}" opacity=".92">{esc(desc2)}</text>
</g></g>
"""
    (OUT / fname).write_text(wrap(inner, 293.333, 222, aria))

# ---------- activity: monthly bars ----------
def activity():
    keys = ["2025-12", "2026-01", "2026-02", "2026-03", "2026-04", "2026-05",
            "2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
    months = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
    vals = [DATA["monthly"].get(k, 0) for k in keys]
    mx = max(vals) or 1
    bars = ""
    for i, (m, v) in enumerate(zip(months, vals)):
        x = 40.0 + i * 47.5
        h = max(6, v / mx * 140) if v else 6
        col = BLUE if v == mx and v else (INK if v else "#c9c9c4")
        bars += (f'<rect class="g" style="animation-delay:{2.20 + i * 0.07:.2f}s" x="{x}" y="{292 - h:.0f}" '
                 f'width="37.5" height="{h:.0f}" rx="4" fill="{col}"/>'
                 f'<text class="f" style="animation-delay:{2.20 + i * 0.07:.2f}s" x="{x + 18.8:.1f}" y="314" '
                 f'text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">{m}</text>')
        if v == mx and v:
            bars += (f'<text class="p" style="animation-delay:3.2s" x="{x + 18.8:.1f}" y="{292 - h - 10:.0f}" '
                     f'text-anchor="middle" font-family="{MONO}" font-size="11" fill="{BLUE}">{v}</text>')
    inner = f"""
<rect width="880" height="340" rx="14" fill="{PAPER}"/>
<text class="f" style="animation-delay:1.90s" x="40" y="58" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{MUTED}">THE LAST 12 MONTHS ON GITHUB</text>
<text class="r" style="animation-delay:2.00s" x="38" y="114" font-family="{SERIF}" font-size="52" fill="{INK}">{DATA["total_last_year"]} contributions</text>
{bars}
<rect class="f" style="animation-delay:2.60s" x="650" y="148" width="190" height="1" fill="#dcdcd7"/>
<rect class="f" style="animation-delay:2.60s" x="650" y="240" width="190" height="1" fill="#dcdcd7"/>
<text class="r" style="animation-delay:2.60s" x="650" y="104" font-family="{SERIF}" font-size="40" fill="{INK}">{DATA["active_days"]} days</text>
<text class="r" style="animation-delay:2.65s" x="650" y="128" font-family="{SANS}" font-size="13" fill="{MUTED}">active days in the last year</text>
<text class="r" style="animation-delay:2.70s" x="650" y="196" font-family="{SERIF}" font-size="40" fill="{INK}">12</text>
<text class="r" style="animation-delay:2.75s" x="650" y="220" font-family="{SANS}" font-size="13" fill="{MUTED}">in the best month — Oct 2026</text>
<text class="r" style="animation-delay:2.80s" x="650" y="288" font-family="{SERIF}" font-size="40" fill="{INK}">4</text>
<text class="r" style="animation-delay:2.85s" x="650" y="312" font-family="{SANS}" font-size="13" fill="{MUTED}">on the busiest day — 28 Sep 2026</text>
"""
    (OUT / "activity.svg").write_text(wrap(inner, 880, 352,
        f"THE LAST 12 MONTHS ON GITHUB: {DATA['total_last_year']} contributions"))

# ---------- heatmap: blue contribution graph ----------
def heatmap():
    counts = DATA.get("counts_by_date", {})
    start = date(2025, 11, 30)  # Sunday, 53 weeks ending 2 Dec 2026
    cells = ""
    for w in range(53):
        for d in range(7):
            day = start + timedelta(days=w * 7 + d)
            if day > date(2026, 12, 2):
                continue
            c = counts.get(day.isoformat(), 0)
            col = "#e2e2de" if c == 0 else "#c8d3ff" if c == 1 else "#94a8ff" if c == 2 else "#6280ff" if c == 3 else BLUE if c == 4 else BLUE_D
            x = 44 + w * 15; y = 96 + d * 15
            delay = 1.00 + w * 0.02 + d * 0.01
            cells += (f'<rect class="p" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="12" height="12" '
                      f'rx="3" fill="{col}"><title>{day} — {c} contributions</title></rect>')
    month_x = {"Dec": 104, "Jan": 164, "Feb": 224, "Mar": 284, "Apr": 359, "May": 419, "Jun": 494, "Jul": 554, "Aug": 614}
    labels = "".join(f'<text class="f" style="animation-delay:2.40s" x="{x}" y="217" font-family="{MONO}" font-size="11" fill="{MUTED}">{m}</text>'
                     for m, x in month_x.items())
    legend = "".join(f'<rect x="{752 + i * 14}" y="207" width="11" height="11" rx="2.5" fill="{c}"/>'
                     for i, c in enumerate(["#e2e2de", "#c8d3ff", "#94a8ff", "#6280ff", "#2f55ff", "#1a3be0"]))
    inner = f"""
<rect width="880" height="245" rx="14" fill="{PAPER}"/>
<text class="r" style="animation-delay:0.80s" x="42" y="62" font-family="{SERIF}" font-size="34" fill="{INK}">Every day, <tspan fill="{BLUE}">in blue</tspan></text>
<text class="f" style="animation-delay:0.80s" x="836" y="60" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{MUTED}">REFRESHED DAILY</text>
{cells}
<g class="f" style="animation-delay:2.40s">{labels}
<text x="744" y="217" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">less</text>
{legend}
<text x="838" y="217" font-family="{MONO}" font-size="11" fill="{MUTED}">more</text></g>
"""
    (OUT / "heatmap.svg").write_text(wrap(inner, 880, 257,
        f"Contribution graph: {DATA['total_last_year']} contributions in the last year"))

# ---------- featured repos, same paper + serif language ----------
def repo(fname, name, desc, lang, delay):
    inner = f"""
<rect width="880" height="104" rx="14" fill="{PAPER}"/>
<rect x="0" y="0" width="6" height="104" fill="{BLUE}"/>
<text class="r" style="animation-delay:{delay:.2f}s" x="28" y="38" font-family="{SERIF}" font-size="28" fill="{BLUE}">{esc(name)}</text>
<text class="r" style="animation-delay:{delay + 0.1:.2f}s" x="28" y="66" font-family="{SANS}" font-size="14" fill="{FAINT}">{esc(desc)}</text>
<text class="f" style="animation-delay:{delay + 0.2:.2f}s" x="28" y="90" font-family="{MONO}" font-size="12" fill="{MUTED}">● {lang}  •  Public  •  github.com/sibananda67/{esc(name)}</text>
"""
    (OUT / fname).write_text(wrap(inner, 880, 104, f"Featured repo: {name}"))

hero()
tile("build.svg", BLUE, "#ffffff", "BUILD", 23, "repos",
     "Websites, e-commerce and CRM", "systems, built for real businesses.", 3.10,
     "BUILD: 23 repos. Websites, e-commerce and CRM systems, built for real businesses.")
tile("brand.svg", RED, "#ffffff", "BRAND", 10, "domains",
     "Digital systems, automation", "and growth — 10 service domains.", 3.30,
     "BRAND: 10 domains. Digital systems, automation and growth — 10 service domains.")
tile("learn.svg", YELLOW, INK, "LEARN", 5, "steps",
     "My method, in five phases —", "Understand to Optimize, every time.", 3.50,
     "LEARN: 5 steps. My method, in five phases — Understand to Optimize, every time.")
activity()
heatmap()
repo("repo-chaiwallaaa.svg", "chaiwallaaa-cafe-website",
     "Official website for Chaiwallaaa Café — interactive menu, cinematic visuals, café location.", "TypeScript", 4.6)
repo("repo-soumya.svg", "soumya-fabrication-signage",
     "Official website for Soumya Fabrication & Signage — GI products, metal fabrication, signage.", "TypeScript", 4.7)
repo("repo-talent-forge.svg", "talent-forge-hiring-intelligence",
     "Talent Forge Hiring Friction Intelligence Agent.", "TypeScript", 4.8)
print("cards written:", sorted(p.name for p in OUT.glob("*.svg")))
