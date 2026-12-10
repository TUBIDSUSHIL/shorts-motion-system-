"""Render the style-system images (original illustrations, blue / purple / white palette).

Usage:
  FONTS_DIR=./fonts python tools/render_diagrams.py assets
  (optional) CHROME=/path/to/chrome
"""
import os, sys, math, random, pathlib
from playwright.sync_api import sync_playwright

FONTS = pathlib.Path(os.environ.get("FONTS_DIR", "fonts")).resolve()
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "assets")
OUT.mkdir(parents=True, exist_ok=True)

# ---------------- palette tokens (change these to recolor everything) ----------------
P = dict(
    bg="#000000",      # base background, pure black
    bg2="#000000",     # secondary background (kept black)
    p1="#141414",      # panel gradient top (near-black card)
    p2="#050505",      # panel gradient bottom
    bar="#1F1F1F",     # highlight bar behind title words
    ink="#E8E8E8",     # text, lines, strokes (soft white)
    dim="rgba(255,255,255,.38)",  # inactive words, faint lines
    acc="#FFFFFF",     # accent: pure white + glow (the answer, active UI)
    hi="#FFFFFF",      # highlight: pure white + strong bloom (payoff, once per reel)
    glow="#FFFFFF",    # spotlight / bloom color, always at low opacity
    lav="#D9D9D9",     # stipple / particle tint
)

def F(name, f):
    return f"url(file://{FONTS}/fontsource-{name}/files/{f})"

CSS = """
@font-face{font-family:Mont;font-weight:500;src:%(m5)s}
@font-face{font-family:Mont;font-weight:600;src:%(m6)s}
@font-face{font-family:Mont;font-weight:700;src:%(m7)s}
@font-face{font-family:Serif;font-style:italic;src:%(si)s}
@font-face{font-family:Serif;font-style:normal;src:%(sn)s}
@font-face{font-family:Big;font-weight:800;src:%(i8)s}
@font-face{font-family:Didone;font-weight:800;src:%(pf)s}
:root{--bg:%(bg)s;--bg2:%(bg2)s;--p1:%(p1)s;--p2:%(p2)s;--bar:%(bar)s;--ink:%(ink)s;--dim:%(dim)s;--acc:%(acc)s;--hi:%(hi)s;--glow:%(glow)s;--lav:%(lav)s}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#000000;color:var(--ink);font-family:Mont,sans-serif}
.sheet{padding:56px 64px 64px}
.h1{font-family:Serif;font-style:italic;font-size:56px;line-height:1.05}
.kick{font-weight:600;font-size:15px;letter-spacing:.18em;text-transform:uppercase;color:#9A9A9A;margin-bottom:12px}
.sub{color:var(--dim);font-size:17px;margin-top:10px;font-weight:500;line-height:1.5}
.phone{position:relative;background:radial-gradient(ellipse 75%% 36%% at 50%% 84%%,rgba(255,255,255,.07),transparent 70%%),linear-gradient(180deg,var(--bg),var(--bg2));border-radius:28px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,255,255,.14),0 30px 80px rgba(0,0,0,.6)}
.grid{background-image:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px);background-size:28px 28px}
.panel{position:absolute;border-radius:14px;background:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px) 0 0/28px 28px,linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px) 0 0/28px 28px,linear-gradient(160deg,var(--p1),var(--p2));border:1px solid rgba(255,255,255,.22);box-shadow:0 0 44px rgba(255,255,255,.06);overflow:hidden}
.tile{position:relative;border-radius:14px;background:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px) 0 0/28px 28px,linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px) 0 0/28px 28px,linear-gradient(160deg,var(--p1),var(--p2));border:1px solid rgba(255,255,255,.22);overflow:hidden}
.tile.dark{background:radial-gradient(ellipse 60%% 55%% at 50%% 30%%,rgba(255,255,255,.08),transparent 70%%),var(--bg)}
.cap{position:absolute;left:0;right:0;text-align:center;font-weight:600;color:var(--dim)}
.cap b{color:var(--ink);font-weight:600}
.cap u{color:var(--ink);text-decoration:none;border-bottom:2px solid var(--ink);padding-bottom:2px}
.label{font-weight:700;font-size:18px;color:var(--ink);margin-top:14px}
.label span{color:rgba(255,255,255,.58);font-weight:500;display:block;font-size:14.5px;margin-top:5px;line-height:1.45}
.raw{position:absolute;background:repeating-linear-gradient(135deg,#1c1c1c 0 14px,#161616 14px 28px)}
.raw i{position:absolute;right:12px;top:10px;font-style:normal;font-size:11px;letter-spacing:.14em;font-weight:600;color:rgba(255,255,255,.55)}
.hbar{background:var(--bar);padding:0 .18em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
""" % dict(
    m5=F("montserrat", "montserrat-latin-500-normal.woff2"), m6=F("montserrat", "montserrat-latin-600-normal.woff2"),
    m7=F("montserrat", "montserrat-latin-700-normal.woff2"), si=F("instrument-serif", "instrument-serif-latin-400-italic.woff2"),
    sn=F("instrument-serif", "instrument-serif-latin-400-normal.woff2"), i8=F("inter", "inter-latin-800-normal.woff2"),
    pf=F("playfair-display", "playfair-display-latin-800-normal.woff2"), **P)

DEFS = f"""<defs>
 <pattern id="stip" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="{P['lav']}"/><circle cx="1.5" cy="1.5" r=".9" fill="#8a8a8a"/><circle cx="4.5" cy="4" r=".7" fill="#a3a3a3"/></pattern>
 <filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <filter id="soft"><feGaussianBlur stdDeviation="1.2"/></filter>
 <radialGradient id="spot" cx="50%" cy="20%" r="70%"><stop offset="0" stop-color="{P['glow']}" stop-opacity=".16"/><stop offset="1" stop-color="{P['glow']}" stop-opacity="0"/></radialGradient>
 <linearGradient id="dev" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b3b3b"/><stop offset=".5" stop-color="#1a1a1a"/><stop offset="1" stop-color="#0b0b0b"/></linearGradient>
 <linearGradient id="scr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5a5a5a"/><stop offset="1" stop-color="#1e1e1e"/></linearGradient>
</defs>"""
INK, DIM, ACC, HI, LAV = P["ink"], "rgba(255,255,255,.38)", P["acc"], P["hi"], P["lav"]


def svg(body, w=540, h=320):
    return f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%">{DEFS}{body}</svg>'


def speaker(w, h, label="SPEAKER CUTOUT"):
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 300 260" style="position:absolute;left:50%;bottom:0;transform:translateX(-50%)">
 <defs><linearGradient id="sk" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2a2a2a"/><stop offset="1" stop-color="#101010"/></linearGradient></defs>
 <path d="M30 260 C40 190 90 170 150 168 C210 170 260 190 270 260 Z" fill="url(#sk)" stroke="rgba(255,255,255,.25)"/>
 <rect x="128" y="130" width="44" height="46" rx="14" fill="#222222"/>
 <ellipse cx="150" cy="92" rx="52" ry="62" fill="url(#sk)" stroke="rgba(255,255,255,.25)"/>
 <text x="150" y="236" text-anchor="middle" font-family="Mont" font-weight="600" font-size="11" fill="rgba(255,255,255,.45)" letter-spacing="2">{label}</text></svg>"""


# ============================ visual library tiles ============================
def v_plateau():
    random.seed(3); ls = ""
    for i in range(14):
        x0 = 40 + i * 14
        ls += f'<path d="M{x0} 290 C{x0+40} 270 {x0+60} 140 {x0+95} 112 L500 {112+random.uniform(-2,2):.1f}" stroke="rgba(255,255,255,{0.10+0.02*i:.2f})" fill="none"/>'
    return svg(f"""{ls}<line x1="30" y1="112" x2="510" y2="112" stroke="{INK}" stroke-width="1.6"/>
 <text x="34" y="98" font-family="Mont" font-weight="700" font-size="24" fill="{INK}">STUCK AT 5-6 CR</text>
 <path d="M30 292 C90 270 120 140 168 112 L380 112 C410 112 420 40 450 36 L510 36" stroke="{INK}" stroke-width="2.4" fill="none"/>
 <text x="506" y="24" text-anchor="end" font-family="Mont" font-weight="700" font-size="22" fill="{HI}">10 CR</text>
 <circle cx="510" cy="36" r="5" fill="#fff" filter="url(#glow)"/>""")


def v_bars():
    hs = [40, 62, 88, 120, 160, 210]
    b = "".join(f'<rect x="{80+i*66}" y="{290-h}" width="44" height="{h}" rx="3" fill="{INK if i<5 else ACC}" opacity="{0.35+i*0.11:.2f}"/>' for i, h in enumerate(hs))
    return svg(f"""{b}<path d="M70 250 C200 240 330 170 470 62" stroke="{INK}" stroke-width="1.6" fill="none" stroke-dasharray="4 5"/>
 <circle cx="470" cy="62" r="6" fill="#fff" filter="url(#glow)"/><text x="40" y="44" font-family="Mont" font-weight="700" font-size="18" fill="{INK}">deals at YAAS</text>
 <text x="40" y="66" font-family="Mont" font-weight="500" font-size="14" fill="{DIM}">several million dollars</text>""")


def v_compare():
    return svg(f"""<rect x="150" y="262" width="56" height="28" rx="3" fill="{INK}"/><rect x="330" y="40" width="56" height="250" rx="3" fill="{ACC}"/>
 <g fill="none" stroke="rgba(255,255,255,.35)"><line x1="358" y1="70" x2="358" y2="260" stroke-dasharray="3 6"/></g>
 <text x="178" y="250" text-anchor="middle" font-family="Mont" font-weight="700" font-size="16" fill="{INK}">you</text>
 <text x="410" y="60" font-family="Mont" font-weight="700" font-size="16" fill="{INK}">top 1%</text>
 <text x="60" y="80" font-family="Big" font-weight="800" font-size="46" fill="{INK}">$1</text>
 <text x="60" y="106" font-family="Mont" font-weight="500" font-size="14" fill="{DIM}">per 1,000 views</text>""")


def v_paths():
    return svg(f"""<text x="500" y="46" text-anchor="end" font-family="Serif" font-size="30" fill="{INK}" letter-spacing="2">TRUTH</text>
 <path d="M40 140 C180 110 360 90 470 64" stroke="{INK}" stroke-width="2" fill="none"/><path d="M40 294 C200 300 380 200 470 64" stroke="{ACC}" stroke-width="2.2" fill="none"/>
 <g fill="{INK}"><circle cx="150" cy="122" r="4"/><circle cx="260" cy="106" r="4"/><circle cx="370" cy="88" r="4"/></g>
 <g fill="{ACC}"><circle cx="110" cy="293" r="4"/><circle cx="170" cy="286" r="4"/><circle cx="230" cy="272" r="4"/><circle cx="290" cy="248" r="4"/><circle cx="350" cy="212" r="4"/><circle cx="410" cy="160" r="4"/></g>
 <circle cx="470" cy="64" r="8" fill="#fff" filter="url(#glow)"/><circle cx="200" cy="282" r="7" fill="#fff" filter="url(#glow)"/>
 <g font-family="Mont" fill="{INK}"><text x="54" y="94" font-size="16" font-weight="500">some other people</text><text x="54" y="118" font-size="20" font-weight="700">3 YEARS</text>
 <text x="54" y="226" font-size="16" font-weight="500">people like me</text><text x="54" y="250" font-size="20" font-weight="700">10 YEARS</text></g>""")


def v_half():
    return svg(f"""<path d="M190 50 A110 110 0 0 0 190 270 Z" fill="url(#stip)"/><circle cx="190" cy="160" r="110" fill="none" stroke="{INK}" stroke-width="2.4"/>
 <line x1="190" y1="50" x2="190" y2="270" stroke="{INK}" stroke-width="2"/><line x1="190" y1="160" x2="300" y2="160" stroke="rgba(255,255,255,.4)"/>
 <text x="330" y="150" font-family="Mont" font-weight="700" font-size="20" fill="{INK}">not enough</text><text x="330" y="176" font-family="Mont" font-weight="700" font-size="20" fill="{INK}">customers</text>
 <rect x="236" y="50" width="70" height="11" rx="5" fill="{INK}" transform="rotate(-40 271 55)"/>""")


def v_chain():
    cust = "".join(f'<rect x="{50+c*22}" y="{y}" width="18" height="4" fill="rgba(255,255,255,.78)"/>' for c in range(2) for y in range(80, 290, 6))
    coins = "".join(f'<rect x="226" y="{y}" width="64" height="14" rx="7" fill="url(#stip)" stroke="{P["p2"]}"/>' for y in range(126, 290, 16))
    ppl = "".join(f'<g fill="{LAV}"><circle cx="{370+i*28}" cy="242" r="7"/><rect x="{361+i*28}" y="252" width="18" height="34" rx="6"/></g>' for i in range(5))
    return svg(f"""<g font-family="Mont" font-weight="700" font-size="17" fill="{INK}"><text x="40" y="44">customers</text><text x="220" y="44">money</text><text x="400" y="44">people</text></g>
 <g font-family="Mont" font-weight="700" font-size="17" fill="{ACC}"><text x="100" y="76">x10</text><text x="250" y="76">x10</text></g>{cust}
 <path d="M140 200 L200 200 M190 193 L200 200 L190 207" stroke="{INK}" stroke-width="2" fill="none"/>{coins}
 <path d="M304 240 L340 240 M332 234 L340 240 L332 246" stroke="{INK}" stroke-width="2" fill="none"/>{ppl}""")


def v_signal():
    def wave(y, amp, freq, col, n=0.0):
        pts = " ".join(f"{x},{y+amp*math.sin(x/freq+n):.1f}" for x in range(40, 500, 4))
        return f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"/>'
    return svg(f"""<g font-family="Mont" font-weight="600" font-size="14" fill="{DIM}"><text x="40" y="52">saying</text><text x="40" y="142">thinking</text><text x="40" y="232">doing</text></g>
 {wave(84,18,9,INK)}{wave(174,12,14,'rgba(255,255,255,.55)',1)}<polyline points="40,270 150,270 150,250 260,250 260,226 370,226 370,200 500,200" fill="none" stroke="{ACC}" stroke-width="2.4"/>""")


def v_gauge():
    ticks = "".join(f'<line x1="{262 if i%5 else 252}" y1="{40+i*12}" x2="278" y2="{40+i*12}" stroke="rgba(255,255,255,{.8 if i%5==0 else .35})"/>' for i in range(21))
    return svg(f"""<line x1="270" y1="36" x2="270" y2="284" stroke="{INK}" stroke-width="2"/>{ticks}
 <path d="M300 220 l18 -10 v20 z" fill="{ACC}"/><text x="326" y="226" font-family="Mont" font-weight="700" font-size="16" fill="{INK}">your ambition</text>
 <path d="M300 64 l18 -10 v20 z" fill="{INK}" opacity=".5"/><text x="326" y="70" font-family="Mont" font-weight="600" font-size="14" fill="{DIM}">the room you sit in</text>""")


def v_counter():
    return svg(f"""<text x="70" y="150" font-family="Serif" font-style="italic" font-size="150" fill="rgba(255,255,255,.22)">24</text>
 <text x="70" y="270" font-family="Serif" font-style="italic" font-size="150" fill="{INK}">25</text>
 <path d="M300 120 l0 120 M290 230 l10 12 l10 -12" stroke="{ACC}" stroke-width="2" fill="none"/>
 <text x="340" y="170" font-family="Mont" font-weight="600" font-size="16" fill="{DIM}">already making</text><text x="340" y="196" font-family="Mont" font-weight="700" font-size="20" fill="{INK}">a living at</text>""")


def v_globe():
    random.seed(11); d = ""
    for i in range(900):
        th = random.uniform(0, math.pi); ph = random.uniform(0, 2 * math.pi)
        x, y, z = math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)
        if z < 0: continue
        d += f'<circle cx="{270+x*120:.1f}" cy="{165+y*120:.1f}" r="{0.8+z*1.2:.1f}" fill="{LAV}" opacity="{0.25+z*0.7:.2f}"/>'
    return svg(f'<circle cx="270" cy="165" r="128" fill="url(#spot)" opacity=".7"/>{d}<text x="270" y="312" text-anchor="middle" font-family="Serif" font-style="italic" font-size="26" fill="{INK}">bubbled</text>')


def v_crowd():
    random.seed(7); d = ""
    for x in range(30, 510, 9):
        for y in range(120, 300, 11):
            a = 0.2 + random.random() * 0.55
            d += f'<g fill="rgba(255,255,255,{a:.2f})"><circle cx="{x}" cy="{y}" r="1.9"/><rect x="{x-1.6}" y="{y+2.5}" width="3.2" height="5" rx="1"/></g>'
    return svg(f'{d}<text x="270" y="84" text-anchor="middle" font-family="Serif" font-style="italic" font-size="60" fill="{INK}">everybody</text>')


def v_funnel():
    random.seed(5); d = ""
    for i in range(420):
        t = random.random(); y = 30 + t * 190
        half = (1 - t) ** 1.6 * 230 + 8
        x = 270 + random.uniform(-half, half)
        d += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.3" fill="{LAV}" opacity="{0.25+t*0.7:.2f}"/>'
    return svg(f"""{d}<rect x="246" y="228" width="48" height="48" rx="8" fill="{ACC}" filter="url(#glow)"/>
 <path d="M258 240 l12 14 l12 -14 M270 254 v12" stroke="#000" stroke-width="3" fill="none"/>""")


def v_devices():
    return svg(f"""<ellipse cx="270" cy="292" rx="220" ry="14" fill="rgba(0,0,0,.5)"/><rect x="0" y="0" width="540" height="320" fill="url(#spot)"/>
 <rect x="120" y="120" width="260" height="160" rx="8" fill="url(#dev)" stroke="rgba(255,255,255,.4)"/><rect x="132" y="132" width="236" height="136" rx="3" fill="#0a0a0a"/>
 <g fill="{ACC}" opacity=".9"><rect x="150" y="220" width="18" height="34"/><rect x="176" y="200" width="18" height="54"/><rect x="202" y="186" width="18" height="68"/><rect x="228" y="166" width="18" height="88" fill="{HI}"/></g>
 <path d="M100 280 h300 l-14 12 h-272 z" fill="#262626"/>
 <rect x="370" y="90" width="92" height="186" rx="16" fill="url(#dev)" stroke="rgba(255,255,255,.45)"/><rect x="378" y="100" width="76" height="166" rx="10" fill="url(#scr)" opacity=".85"/>
 <rect x="388" y="116" width="56" height="8" rx="4" fill="rgba(255,255,255,.7)"/><rect x="388" y="132" width="40" height="6" rx="3" fill="rgba(255,255,255,.45)"/>""")


def v_comments():
    rows = ""
    for i in range(4):
        y = 92 + i * 52
        rows += f'<circle cx="62" cy="{y}" r="11" fill="rgba(255,255,255,.22)" filter="url(#soft)"/><rect x="84" y="{y-10}" width="{150-i*12}" height="7" rx="3" fill="rgba(255,255,255,.25)" filter="url(#soft)"/><rect x="84" y="{y+4}" width="{200-i*20}" height="7" rx="3" fill="rgba(255,255,255,.15)" filter="url(#soft)"/>'
    return svg(f"""<rect x="36" y="34" width="290" height="260" rx="10" fill="#0a0a0a" stroke="rgba(255,255,255,.3)"/>
 <text x="56" y="64" font-family="Mont" font-weight="700" font-size="15" fill="{INK}">448 Comments</text><text x="190" y="64" font-family="Mont" font-weight="500" font-size="12" fill="{DIM}">Sort by</text>{rows}
 <rect x="300" y="70" width="200" height="230" rx="6" fill="#F2F2F2" transform="rotate(2 400 185)"/>
 <text x="400" y="106" text-anchor="middle" font-family="Serif" font-style="italic" font-size="19" fill="#111111">Why haven't I built</text><text x="400" y="128" text-anchor="middle" font-family="Serif" font-style="italic" font-size="19" fill="#111111">a big business?</text>
 <g font-family="Mont" font-weight="600" font-size="11" fill="#111111"><text x="322" y="160">- stuck at 5-6 crores</text><text x="322" y="176">- best years: 10 crores</text><text x="322" y="192">- why?</text></g>""")


def v_chat_toggle():
    return svg(f"""<rect x="60" y="54" width="420" height="58" rx="29" fill="#0a0a0a" stroke="rgba(255,255,255,.45)"/>
 <text x="92" y="90" font-family="Mont" font-weight="500" font-size="17" fill="{DIM}">Ask anything</text><circle cx="446" cy="83" r="17" fill="{ACC}"/><path d="M446 92 v-16 M439 82 l7 -7 l7 7" stroke="#000" stroke-width="2.2" fill="none"/>
 <rect x="130" y="176" width="280" height="64" rx="32" fill="#0a0a0a" stroke="rgba(255,255,255,.45)"/><rect x="272" y="182" width="132" height="52" rx="26" fill="{ACC}"/>
 <text x="200" y="216" text-anchor="middle" font-family="Mont" font-weight="600" font-size="18" fill="{DIM}">easy</text><text x="338" y="216" text-anchor="middle" font-family="Mont" font-weight="700" font-size="18" fill="#000">hard</text>""")


def v_board(callback=False):
    body = (f'<text x="270" y="236" text-anchor="middle" font-family="Mont" font-weight="700" font-size="25" fill="#000">NEED MORE</text><text x="270" y="266" text-anchor="middle" font-family="Mont" font-weight="700" font-size="25" fill="#000">CUSTOMERS</text><ellipse cx="270" cy="250" rx="134" ry="46" fill="none" stroke="#000" stroke-width="2.4" transform="rotate(-3 270 250)"/>'
            if callback else '<g font-family="Mont" font-weight="600" font-size="14" fill="#111111"><text x="120" y="218">- stuck at 5-6 crores</text><text x="120" y="240">- best years: 10 crores</text><text x="120" y="262">- every business</text><text x="120" y="284">- why?</text></g>')
    return svg(f"""<rect x="70" y="40" width="400" height="262" rx="4" fill="#F2F2F2" stroke="#333333" stroke-width="5"/>
 <text x="270" y="112" text-anchor="middle" font-family="Serif" font-style="italic" font-size="38" fill="#111111">Why haven't I built</text><text x="270" y="156" text-anchor="middle" font-family="Serif" font-style="italic" font-size="38" fill="#111111">a big business?</text>
 <path d="M168 170 C230 176 320 172 376 168" stroke="#111111" stroke-width="2" fill="none"/>{body}""")


def v_frames():
    return svg(f"""<rect x="40" y="60" width="300" height="180" rx="12" fill="none" stroke="{ACC}" stroke-width="1.6"/>
 <rect x="48" y="68" width="284" height="164" rx="8" fill="#262626"/><path d="M48 200 l70 -60 l60 40 l50 -30 l104 66 v16 h-284 z" fill="#333333"/><circle cx="270" cy="110" r="16" fill="#4a4a4a"/>
 <text x="190" y="270" text-anchor="middle" font-family="Mont" font-weight="600" font-size="12" letter-spacing="2" fill="{DIM}">FILM / NEWS CLIP</text>
 <circle cx="430" cy="130" r="62" fill="#262626" stroke="{INK}" stroke-width="1.6"/><circle cx="430" cy="114" r="20" fill="#4a4a4a"/><path d="M394 176 c10 -30 62 -30 72 0" fill="#4a4a4a"/>
 <text x="430" y="226" text-anchor="middle" font-family="Mont" font-weight="600" font-size="12" letter-spacing="2" fill="{DIM}">PHOTO IN CIRCLE</text>""")


def v_icons():
    return svg(f"""<g fill="none" stroke="{INK}" stroke-width="1.5">
 <path d="M40 250 H500"/><rect x="60" y="150" width="90" height="100"/><path d="M60 150 l45 -36 l45 36"/><rect x="92" y="200" width="26" height="50"/>
 <path d="M190 250 V120 h80 v130"/><path d="M200 140 h60 M200 160 h60 M200 180 h60 M200 200 h60"/>
 <path d="M310 250 v-60 h100 v60 M330 190 v-26 h60 v26"/><circle cx="460" cy="214" r="8"/><path d="M460 222 v28 M448 232 h24"/></g>
 <g fill="none" stroke="{ACC}" stroke-width="1.5"><path d="M300 90 a40 40 0 0 1 80 0" /><path d="M340 90 l18 -22"/></g>
 <text x="40" y="290" font-family="Mont" font-weight="600" font-size="13" letter-spacing="2" fill="{DIM}">THIN WHITE STROKES, ONE ACCENT OBJECT</text>""")


def v_quote():
    return f"""<div style="position:absolute;inset:0;padding:26px 30px;display:flex;flex-direction:column;justify-content:center">
 <div style="font-family:Didone;font-weight:800;font-size:27px;line-height:1.12;letter-spacing:.5px;text-transform:uppercase">The world <span style="color:{DIM}">doesn't care about better or worse.</span> It cares about <span style="color:{HI}">different.</span></div></div>"""


def v_title():
    return f"""<div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">
 <div style="font-family:Big;font-weight:800;font-style:italic;font-size:50px;line-height:1.02;letter-spacing:-1px"><span class="hbar">FRAME</span></div>
 <div style="font-family:Big;font-weight:800;font-style:italic;font-size:50px;line-height:1.02;letter-spacing:-1px;margin-left:56px"><span class="hbar">SHIFTING</span></div></div>"""


def v_payoff():
    random.seed(9); d = ""
    for x in range(40, 500, 9):
        for y in range(196, 300, 11):
            d += f'<g fill="rgba(255,255,255,{0.2+random.random()*0.5:.2f})"><circle cx="{x}" cy="{y}" r="1.9"/><rect x="{x-1.6}" y="{y+2.5}" width="3.2" height="5" rx="1"/></g>'
    return svg(f"""{d}<text x="270" y="56" text-anchor="middle" font-family="Mont" font-weight="500" font-size="22" fill="{INK}">Somehow I need</text>
 <text x="270" y="84" text-anchor="middle" font-family="Mont" font-weight="500" font-size="22" fill="{DIM}">to find a way to get</text>
 <text x="270" y="148" text-anchor="middle" font-family="Serif" font-style="italic" font-size="64" fill="{HI}" filter="url(#glow)">10 times</text>
 <text x="270" y="180" text-anchor="middle" font-family="Mont" font-weight="600" font-size="22" fill="{INK}">more customers.</text>""")



def v_bignum():
    return f"""<div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center">
 <div style="font-family:Mont;font-weight:500;font-size:16px;color:{DIM}">office space at that time</div>
 <div style="font-family:Big;font-weight:800;font-size:76px;letter-spacing:-2px;line-height:1.05">25,000 <span style="font-size:34px;letter-spacing:0">sq ft</span></div>
 <div style="width:120px;height:3px;background:{ACC};margin-top:10px"></div></div>"""


def v_curve():
    return svg(f"""<path d="M30 290 C200 288 330 250 420 140 S490 40 510 30" stroke="{INK}" stroke-width="2.4" fill="none"/>
 <path d="M30 290 C200 288 330 250 420 140 S490 40 510 30 L510 300 L30 300 Z" fill="{ACC}" opacity=".16"/>
 <circle cx="510" cy="30" r="7" fill="#fff" filter="url(#glow)"/><text x="40" y="60" font-family="Serif" font-style="italic" font-size="44" fill="{INK}">editing</text>
 <text x="42" y="88" font-family="Mont" font-weight="500" font-size="15" fill="{DIM}">people started making money</text>""")


LIB = [
    ("Plateau / breakout", "stuck, ceiling, breakthrough", v_plateau, "panel"),
    ("Growth bars", "revenue, deals, scale over time", v_bars, "panel"),
    ("Tall vs tiny", "you vs the top, gap in money or effort", v_compare, "panel"),
    ("Two paths, one goal", "fast vs slow route to the same result", v_paths, "panel"),
    ("Half reveal", "'half the reason', percentages", v_half, "panel"),
    ("Cause-effect chain", "if A then B then C, x10 logic", v_chain, "panel"),
    ("Signal waveforms", "saying vs thinking vs doing", v_signal, "panel"),
    ("Vertical gauge", "ambition, level, threshold", v_gauge, "dark"),
    ("Rolling counter", "ages, years, counts ticking over", v_counter, "dark"),
    ("Particle globe / map", "the world, markets, scale", v_globe, "dark"),
    ("Crowd grid", "everybody, the audience, the market", v_crowd, "dark"),
    ("Particle funnel to logo", "filtering, selection, an institution", v_funnel, "dark"),
    ("3D device stage", "products, apps, tools, the internet", v_devices, "dark"),
    ("UI mock + notes", "comments, feedback, self-critique", v_comments, "panel"),
    ("Chat box + toggle", "AI tools, easy vs hard choices", v_chat_toggle, "dark"),
    ("Story object", "the recurring board or notebook", v_board, "panel"),
    ("Framed footage", "film clips, news, people in circles", v_frames, "dark"),
    ("Line-art icon strip", "scene setting above every visual", v_icons, "dark"),
    ("Quote card", "the whole sentence is the point", v_quote, "dark"),
    ("Title card", "naming a concept, chapter breaks", v_title, "dark"),
    ("Callback + answer", "the realization, closing the loop", lambda: v_board(True), "panel"),
    ("Full-frame payoff", "last line before the end card", v_payoff, "dark"),
    ("Big number stat", "years, sizes, revenue, any hard figure", v_bignum, "dark"),
    ("Glowing growth curve", "a skill or market taking off", v_curve, "panel"),
]


# ============================ page helpers ============================
def phone(w, inner, extra=""):
    return f'<div class="phone" style="width:{w}px;height:{w*16/9}px;{extra}">{inner}</div>'


def page(body, w):
    return f'<html><head><style>{CSS}</style></head><body style="width:{w}px">{body}</body></html>'


def tile_html(fn, kind, w, h):
    return f'<div class="tile {"dark" if kind=="dark" else ""}" style="width:{w}px;height:{h}px">{fn()}</div>'


# ============================ layouts ============================
def L_panel(W):
    s = W / 540
    return f"""<div style="position:absolute;left:0;top:{14*s}px;width:{W}px;height:{70*s}px">{v_icons()}</div>
 <div class="panel" style="left:{14*s}px;top:{92*s}px;width:{512*s}px;height:{300*s}px">{v_plateau()}</div>
 <div class="cap" style="top:{430*s}px;font-size:{19*s}px"><b>I keep getting</b> <u>stuck</u> at</div>{speaker(int(480*s), int(420*s))}"""


def L_stage(W):
    s = W / 540
    return f"""<div style="position:absolute;left:0;top:0;width:{W}px;height:{400*s}px">{v_devices()}</div>
 <div class="cap" style="top:{430*s}px;font-size:{19*s}px"><b>the internet</b> <u>thinks</u> that</div>{speaker(int(480*s), int(420*s), "SPEAKER, LIT DARK")}"""


def L_event(W):
    s = W / 540; H = W * 16 / 9
    return f"""<div style="position:absolute;left:{14*s}px;top:{60*s}px;width:{512*s}px;height:{300*s}px">{v_frames()}</div>
 <div class="cap" style="top:{410*s}px;font-size:{17*s}px"><b>I put three</b> <u>seconds</u> of that</div>
 <div class="raw" style="left:0;right:0;top:{H/2}px;bottom:0"><i>RAW EVENT FOOTAGE, UNTOUCHED</i></div>
 <div style="position:absolute;left:0;right:0;top:{H/2-1}px;height:2px;background:{ACC}"></div>{speaker(int(400*s), int(350*s), "SPEAKER ON STAGE")}"""


def L_selfie(W):
    s = W / 540; H = W * 16 / 9
    return f"""<div class="raw" style="left:0;right:0;top:{H*0.36}px;bottom:0"><i>ORIGINAL ROOM, NO CUTOUT</i></div>
 <div style="position:absolute;left:0;right:0;top:{H*0.36}px;height:{H*0.16}px;background:linear-gradient({P['bg']},rgba(0,0,0,.6) 40%,transparent)"></div>
 <div style="position:absolute;left:0;top:{30*s}px;width:{W}px;height:{290*s}px">{v_chain()}</div>
 <div class="cap" style="top:{330*s}px;font-size:{18*s}px"><b>if I had</b> <u>ten</u> times</div>{speaker(int(560*s), int(490*s), "SELFIE SPEAKER")}"""


def L_interlude(W):
    s = W / 540; H = W * 16 / 9
    return f"""{speaker(int(760*s), int(660*s), "")}<div style="position:absolute;left:0;right:0;top:{H*0.52}px;text-align:center;font-family:Didone;font-weight:800;font-size:{86*s}px;letter-spacing:1px;color:#fff;text-shadow:0 4px 30px rgba(0,0,0,.6)">ATTEMPTS</div>
 <div class="cap" style="top:{H*0.52+105*s}px;font-size:{18*s}px"><b>luck with</b> <u>attempts</u> is</div>"""


LAYOUTS = [
    ("A. Panel split", "Studio interview. Cut-out speaker on pure black with a faint white glow, near-black card above, captions between.", L_panel),
    ("B. Dark stage", "No card. Graphics float in the top half under a soft white spotlight; the speaker is lit dark and blends in.", L_stage),
    ("C. Event split", "Stage or podcast clip. Graphics on top, raw footage untouched below, a thin white rule on the seam.", L_event),
    ("D. Selfie band", "Phone or webcam recording. Room kept; a dark band with line art fades into the footage.", L_selfie),
    ("E. Text interlude", "1 to 2 second punctuation. Full-frame speaker with one huge serif caps word.", L_interlude),
]


# ============================ sheets ============================
def hero():
    W = 330
    frames = "".join(f'<div>{phone(W, fn(W))}<div style="text-align:center;margin-top:16px;font-weight:700;font-size:16px;color:{LAV}">{t.split(". ")[1]}</div></div>' for t, _, fn in [LAYOUTS[0], LAYOUTS[1], LAYOUTS[4]])
    body = f"""<div class="sheet grid" style="background-color:{P['bg']};position:relative;overflow:hidden">
 <div style="display:flex;gap:70px;align-items:center;position:relative">
 <div style="width:620px">
  <div class="kick" style="color:#9a9a9a">Founder shorts / motion style system</div>
  <div style="font-family:Big;font-weight:800;font-style:italic;font-size:92px;line-height:.98;letter-spacing:-2px"><span class="hbar">EVERY CLAIM</span><br><span class="hbar" style="margin-left:60px">GETS A PICTURE</span></div>
  <div class="sub" style="font-size:20px;margin-top:30px;color:rgba(255,255,255,.7)">A talking head cut from long-form, with an animated visual for every sentence. 5 layouts, 24 visuals, 2 caption modes, one pure black and white palette.</div>
  <div style="display:flex;gap:10px;margin-top:30px">{''.join(f'<div style="width:46px;height:46px;border-radius:10px;background:{c};border:1px solid rgba(255,255,255,.18)"></div>' for c in ['#000000',P['p1'],P['bar'],'#6B6B6B',P['lav'],'#FFFFFF'])}</div>
 </div>
 <div style="display:flex;gap:30px">{frames}</div></div></div>"""
    return page(body, 1820)


def layouts_sheet():
    W = 300
    cards = "".join(f'<div style="width:{W}px">{phone(W, fn(W))}<div class="label">{t}<span>{d}</span></div></div>' for t, d, fn in LAYOUTS)
    body = f"""<div class="sheet"><div class="kick">01 / Layouts</div><div class="h1">Five frames, one system</div>
 <div class="sub">Pick the layout from the source footage, not the topic. Everything else (visuals, captions, palette) stays the same.</div>
 <div style="display:flex;gap:40px;margin-top:40px">{cards}</div></div>"""
    return page(body, 1820)


def palette_sheet():
    sw = [(P['bg'], "Background", "pure black, everywhere"), (P['p1'], "Card top", "near-black card gradient"),
          (P['p2'], "Card bottom", "card gradient end"), (P['bar'], "Title bar", "block behind title words"),
          ("#2B2B2B", "Line grey", "borders, grid at 4.5%"), ("rgba(255,255,255,.38)", "Dim ink", "white at 38%, inactive words"),
          (P['lav'], "Particle grey", "stipple, dots, crowds"), (P['ink'], "Ink", "soft white, all text and lines"),
          (P['acc'], "Pure white + glow", "the answer, active UI"), ("radial-gradient(circle,#fff 0,#fff 22%,rgba(255,255,255,.35) 40%,#000 75%)", "Bloom", "payoff only, once per reel")]
    sws = "".join(f'<div style="width:150px"><div style="height:110px;border-radius:12px;background:{c};border:1px solid rgba(255,255,255,.14)"></div><div class="label" style="font-size:16px">{n}<span style="font-size:13px">{c if c.startswith("#") else ("#FFFFFF at 38%" if c.startswith("rgba") else "white glow")}<br>{d}</span></div></div>' for c, n, d in sw)
    rows = [
        ('font-family:Mont;font-weight:600;font-size:34px', 'I wrote down all <span style="border-bottom:3px solid #fff">the</span> <span style="color:rgba(255,255,255,.38)">points</span>', "Montserrat SemiBold", "Running captions, labels, UI text"),
        ('font-family:Serif;font-style:italic;font-size:78px;line-height:1', 'the quest of truth.', "Instrument Serif Italic", "Idea lockups, emotional words, handwriting"),
        ('font-family:Big;font-weight:800;font-size:78px;letter-spacing:-2px;line-height:1', '10 times', "Inter ExtraBold", "Number lockups, hard claims"),
        ('font-family:Didone;font-weight:800;font-size:44px;line-height:1.05;text-transform:uppercase', 'It <span style="color:rgba(255,255,255,.38)">doesn\'t care.</span> <span style="color:%s">Different.</span>' % HI, "Playfair Display ExtraBold caps", "Quote cards, text interludes"),
        ('font-family:Big;font-weight:800;font-style:italic;font-size:60px;letter-spacing:-1px;line-height:1', '<span class="hbar">THE ATTEMPT GAP</span>', "Inter ExtraBold Italic + bar", "Title cards (bar = Highlight bar color)"),
    ]
    trs = "".join(f'<div style="display:flex;align-items:center;justify-content:space-between;padding:26px 0;border-top:1px solid rgba(255,255,255,.14)"><div style="{st}">{tx}</div><div style="width:420px"><div style="font-weight:700;font-size:19px">{n}</div><div style="color:rgba(255,255,255,.6);font-size:15.5px;margin-top:6px;font-weight:500">{d}</div></div></div>' for st, tx, n, d in rows)
    body = f"""<div class="sheet"><div class="kick">02 / Palette and type</div><div class="h1">Pure black, white ink, one glow moment</div>
 <div style="display:flex;gap:18px;margin-top:38px;flex-wrap:wrap">{sws}</div>
 <div class="sub" style="margin-top:26px">Rationing rule: no hue at all. Emphasis comes from brightness and glow: soft white carries everything, pure white with a glow marks the answer, one strong bloom on the payoff.</div>
 <div style="margin-top:30px">{trs}</div></div>"""
    return page(body, 1820)


def captions_sheet():
    W = 380; s = W / 540

    def fr(panel_fn, cap, top):
        return phone(W, f"""<div class="panel" style="left:{14*s}px;top:{60*s}px;width:{512*s}px;height:{300*s}px">{panel_fn()}</div>
 <div style="position:absolute;left:0;right:0;top:{top*s}px;text-align:center">{cap}</div>{speaker(int(470*s), int(410*s))}""")
    a = fr(v_board, f'<div class="cap" style="position:static;font-size:{20*s}px"><b>So I</b> <u>wrote</u> down all</div>', 420)
    b = fr(v_half, f'<div style="font-weight:500;font-size:{20*s}px">So I wrote down and I realized</div><div style="font-family:Serif;font-style:italic;font-size:{120*s}px;line-height:1.05;margin-bottom:{14*s}px">half</div><div style="font-weight:500;font-size:{20*s}px">of the reason I have <span style="color:{DIM}">not done well</span></div>', 396)
    c = fr(v_chain, f'<div style="font-weight:500;font-size:{20*s}px">because I\'d have</div><div style="font-family:Big;font-weight:800;font-size:{92*s}px;letter-spacing:-2px;line-height:1">10 times</div><div style="font-weight:500;font-size:{20*s}px">more <span style="color:{DIM}">money.</span></div>', 400)
    d = phone(W, f"""<div class="tile dark" style="position:absolute;left:{14*s}px;top:{60*s}px;width:{512*s}px;height:{360*s}px;border:none">{v_quote()}</div>{speaker(int(470*s), int(410*s))}""")
    cols = [(a, "A. Running caption", "Default. Current word white + underlined, upcoming words dim. No pop, no bounce."),
            (b, "B. Idea lockup", "Setup line, one huge serif italic word, tail. Words fade and blur up."),
            (c, "C. Number lockup", "Same structure, bold sans number. Max one lockup per beat."),
            (d, "D. Statement card", "Serif caps sentence, key words white, rest dim, one glowing word.")]
    html = "".join(f'<div style="width:{W}px">{f}<div class="label">{t}<span>{dd}</span></div></div>' for f, t, dd in cols)
    body = f"""<div class="sheet"><div class="kick">03 / Captions</div><div class="h1">Run quietly, then land one big word</div>
 <div style="display:flex;gap:44px;margin-top:40px">{html}</div></div>"""
    return page(body, 1820)


def library_sheet():
    w, h = 390, 231
    cards = "".join(f'<div style="width:{w}px">{tile_html(fn, k, w, h)}<div class="label" style="font-size:16px">{i+1:02d}  {t}<span style="font-size:13.5px">Use for: {u}</span></div></div>' for i, (t, u, fn, k) in enumerate(LIB))
    body = f"""<div class="sheet"><div class="kick">04 / Visual library</div><div class="h1">24 visuals, one per sentence</div>
 <div class="sub">Near-black card = panel visuals (layout A). Spotlight on black = floating visuals (layouts B to D). Any visual works in either container.</div>
 <div style="display:flex;flex-wrap:wrap;gap:36px 32px;margin-top:38px">{cards}</div></div>"""
    return page(body, 1820)


def structure_sheet():
    tpl = [(0, 4, "Hook", "number + plateau", "#3a3a3a"), (4, 12, "Method", "story object appears", "#3a3a3a"),
           (12, 19, "Reframe", "comparison visual", "#2b2b2b"), (19, 27, "Insight", "the big lockup", "#3a3a3a"),
           (27, 31, "Callback", "same object, answer", "#2b2b2b"), (31, 33.5, "Payoff", "one glowing white line", P['hi']), (33.5, 35, "End card", "brand + follow", "#1f1f1f")]
    width, total = 1690, 35
    blocks = "".join(f'<div style="position:absolute;left:{a/total*width}px;width:{(b-a)/total*width-4}px;top:0;height:70px;border-radius:8px;background:{c};color:{"#000" if c in ("#FFFFFF","#E8E8E8") else "#fff"};padding:10px;font-weight:700;font-size:15px;white-space:nowrap;overflow:hidden;border:1px solid rgba(255,255,255,.18)">{i+1}  {n if (b-a)/total*width>120 else ""}</div>' for i, (a, b, n, v, c) in enumerate(tpl))
    leg = "".join(f'<div style="border-top:3px solid {c};padding-top:10px;font-size:14.5px;line-height:1.45;font-weight:500;color:rgba(255,255,255,.7)"><b style="color:#fff">{i+1}. {n}</b><br>{v}<br><span style="color:{DIM}">{a:g}s to {b:g}s</span></div>' for i, (a, b, n, v, c) in enumerate(tpl))
    rules = [("Open on a number", "The first 3 seconds name a specific figure or problem."), ("One story object", "Introduce a board, notebook or graph in beat 2 and return to it in beat 5."),
             ("A beat every 3 to 6s", "Timed to sentences. Morph inside the container; hard cut only on a new concept."), ("Ration the light", "Soft white for everything, pure white + glow for the answer, one bloom moment for the payoff.")]
    rl = "".join(f'<div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.18);border-radius:14px;padding:22px"><div style="font-weight:700;font-size:19px">{t}</div><div style="color:rgba(255,255,255,.62);font-size:15px;margin-top:8px;line-height:1.45">{d}</div></div>' for t, d in rules)
    body = f"""<div class="sheet"><div class="kick">05 / Story structure</div><div class="h1">Open on a number, close the loop on the same object</div>
 <div style="font-weight:700;font-size:20px;margin:40px 0 14px">Template for a 30 to 40s cut (35s shown)</div>
 <div style="position:relative;width:{width}px;height:70px">{blocks}</div>
 <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:18px;margin-top:18px;width:{width}px">{leg}</div>
 <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:44px;width:{width}px">{rl}</div></div>"""
    return page(body, 1820)


PAGES = {"00-hero": hero, "01-layouts": layouts_sheet, "02-palette-type": palette_sheet, "03-captions": captions_sheet,
         "04-visual-library": library_sheet, "05-story-structure": structure_sheet}

if __name__ == "__main__":
    only = sys.argv[2:] or list(PAGES)
    with sync_playwright() as p:
        kw = {"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}
        br = p.chromium.launch(args=["--allow-file-access-from-files"], **kw)
        for name in only:
            f = OUT / f"_{name}.html"
            f.write_text(PAGES[name]())
            pg = br.new_page(device_scale_factor=1.25)
            pg.goto(f"file://{f.resolve()}")
            pg.wait_for_timeout(400)
            pg.locator("body").screenshot(path=str(OUT / f"{name}.png"))
            pg.close(); f.unlink()
            print("ok", name)
        br.close()
