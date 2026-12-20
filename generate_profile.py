#!/usr/bin/env python3
"""
profile.svg generator: animated retro black & white (ASCII / dither / CRT) profile card
with ice-blue + mint accents. Pure SMIL, so it plays inside <img> on GitHub. Stdlib only.

    python generate_profile_svg.py                 # writes profile.svg
    ART=heart|radar|cup|bug|avatar python generate_profile_svg.py
"""
import math, os, random, sys
from datetime import datetime, timezone
from xml.sax.saxutils import escape

# ───────────────────────── CONFIG (edit me) ─────────────────────────
USER = "seea0956-svg"
NAME = "NAIYA"
TAGLINE = "a girl who codes"
CAPTION = "[ FIG.01 // A GIRL WHO CODES ]"
OUT = os.getenv("OUT", "profile.svg")

# Link buttons shown on the card. NOTE: links inside an <img> SVG are not clickable on GitHub,
# so put the same URLs in your README (the script prints a ready-made snippet when it runs).
LINKS = [("RESUME", "file:///Users/siya/Downloads/Naiya_Resume-3.pdf"),
         ("LINKEDIN", "https://www.linkedin.com/in/naiya-52503a33a/"),
         ("EMAIL", "mailto:seea0956@gmail.com")]

ABOUT = ["""## Hey, I'm Siya! ♡

I'm a second-year Computer Science student specializing in Data Science, curious about how technology works and excited about what I can build with it.

I enjoy exploring the intersection of software development, data and AI turning ideas into practical projects, learning by experimenting, and getting better with every line of code.

Currently, I'm focused on:
- Building a stronger foundation in Data Structures and Algorithms.
- Exploring Python, Data Science and AI/ML.
- Developing projects that solve real-world problems.
- Exploring open-source development and contributing to the community.

I believe in staying curious, building consistently and learning by doing.

*Still learning. Always building. ♡*."""]

W, H = 900, 496
FG, DIM, BG = "#f2f2f2", "#8c8c8c", "#0a0a0a"
ICE, MINT = "#a8dcff", "#7dffb4"          # accents: ice blue (main), mint green (sparingly)
FONT = "'SF Mono','Courier New',ui-monospace,Menlo,Consolas,monospace"
CW = 0.6  # monospace char width as a fraction of font-size

# Avatar density map (only used by ART=avatar). Regenerate with make_avatar_ascii.py
AVATAR_MAP = [
    "..............................................",
    "................01300000000000................",
    "............0000000000000000000000............",
    "..........00000000000000000000000000..........",
    "........211100000000000000000000000000........",
    "......2111100000000000000000000000000000......",
    ".....000000000000000000000000000000000000.....",
    "....00210000000000000000000000000000000000....",
    "...0002101110000012443000000000000000000000...",
    "..100120012000235667786100000000000000000000..",
    "..111010233446778766778766543346888500000000..",
    "..001011257767766677889999999999999950000000..",
    ".00000114666766678999999999999999999710000000.",
    ".00000025666667899999999999877655556653000000.",
    ".00000002543234432222333321000234543101210000.",
    "..000000000235666554100000004777899974013000..",
    "..000002004689877778601684028878879987224000..",
    "..000023037788778867502787306999999998433000..",
    "...0002323789999999830488873279999999733000...",
    "....00033358899999840278998720478787521000....",
    ".....000223345554310378998886200000122000.....",
    "......0000122111124688888888887666663000......",
    "........000035777888877777777677764100........",
    "..........00001466666556665555555200..........",
    "............0000344555555555555444............",
    "................34445554444455................",
    "..............................................",
]

# ───────────────────────── SVG HELPERS ────────────────────
_id = [0]
def uid(p="x"):
    _id[0] += 1
    return f"{p}{_id[0]}"


def text(x, y, s, size=12, fill=FG, weight="normal", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" xml:space="preserve" {extra}>{escape(s)}</text>')


def typed(x, y, s, size, begin, dur, fill=FG, weight="normal", keep_cursor=False):
    """Typewriter reveal with a block cursor (discrete steps = terminal feel)."""
    n = len(s)
    cw = CW * size * (1.08 if weight == "bold" else 1.0)
    ws = ";".join(f"{cw * i:.1f}" for i in range(n + 1))
    xs = ";".join(f"{x + cw * i:.1f}" for i in range(n + 1))
    kt = ";".join(f"{i / n:.4f}" for i in range(n + 1))
    cid = uid("c")
    tl = 'textLength="%.1f" lengthAdjust="spacing"' % (cw * n)
    out = [f'<clipPath id="{cid}"><rect x="{x}" y="{y - size}" width="0" height="{size * 1.5:.0f}">'
           f'<animate attributeName="width" values="{ws}" keyTimes="{kt}" calcMode="discrete" '
           f'begin="{begin}s" dur="{dur}s" fill="freeze"/></rect></clipPath>',
           f'<g clip-path="url(#{cid})">{text(x, y, s, size, fill, weight, extra=tl)}</g>']
    cur = (f'<rect x="{x}" y="{y - size + 2}" width="{cw:.1f}" height="{size}" fill="{MINT}" opacity="0">'
           f'<set attributeName="opacity" to="1" begin="{begin}s"/>'
           f'<animate attributeName="x" values="{xs}" keyTimes="{kt}" calcMode="discrete" '
           f'begin="{begin}s" dur="{dur}s" fill="freeze"/>')
    if keep_cursor:
        cur += (f'<animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1s" '
                f'begin="{begin + dur}s" repeatCount="indefinite"/>')
    else:
        cur += f'<set attributeName="opacity" to="0" begin="{begin + dur + 0.25:.2f}s"/>'
    return "".join(out) + cur + "</rect>"


def flicker_in(inner, begin):
    """Group that stutters into view like a CRT warming up."""
    return (f'<g opacity="0">{inner}<animate attributeName="opacity" '
            f'values="0;1;0.2;1;0.5;1" keyTimes="0;0.15;0.3;0.5;0.7;1" calcMode="discrete" '
            f'begin="{begin}s" dur="0.5s" fill="freeze"/></g>')

# ───────────────────────── ASCII AVATAR ───────────────────
RAMP = " .,:;-=+*x#%@"
ROWS, COLS = len(AVATAR_MAP), len(AVATAR_MAP[0])
CELL_W, CELL_H, FS = 6.6, 12.0, 11
NFRAMES, CYCLE = 6, 1.5
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def avatar_frame(i):
    """One animation frame: shifting dither + a scan band + occasional row glitches + dust."""
    rng = random.Random(4242 + i * 101)
    band = (i / NFRAMES) * (ROWS + 8) - 4
    glitch = {rng.randrange(ROWS): rng.choice([-2, -1, 1, 2]) for _ in range(2)} if i % 3 == 1 else {}
    rows = []
    for r in range(ROWS):
        line = []
        for c in range(COLS):
            ch = AVATAR_MAP[r][c]
            if ch == ".":
                line.append("." if rng.random() < 0.012 else " ")
                continue
            v = int(ch) / 9
            v += (BAYER[r % 4][(c + i) % 4] / 16 - 0.5) * 0.22
            v += 0.35 * math.exp(-((r - band) / 1.6) ** 2) * (v > 0.12)
            v += (rng.random() - 0.5) * 0.08
            line.append(RAMP[max(0, min(len(RAMP) - 1, int(v * (len(RAMP) - 1))))])
        s = "".join(line)
        if r in glitch:
            k = glitch[r]
            s = (s[-k:] + s[:-k]) if k > 0 else (s[-k:] + s[:-k])
        rows.append(s)
    return rows


def ascii_block(x0, y0):
    g = []
    kt = ";".join(f"{k / NFRAMES:.4f}" for k in range(NFRAMES)) + ";1"
    for i in range(NFRAMES):
        vals = ";".join("visible" if k == i else "hidden" for k in range(NFRAMES)) + ";" + (
            "visible" if i == NFRAMES - 1 else "hidden")
        rows = "".join(text(x0, y0 + r * CELL_H, row, FS, ICE,
                            extra=f'textLength="{COLS * CELL_W:.1f}" lengthAdjust="spacing"')
                       for r, row in enumerate(avatar_frame(i)))
        g.append(f'<g visibility="hidden">{rows}<animate attributeName="visibility" values="{vals}" '
                 f'keyTimes="{kt}" calcMode="discrete" dur="{CYCLE}s" repeatCount="indefinite"/></g>')
    return "".join(g)


# ───────────────────────── ALTERNATIVE ART PANELS ─────────────────────────
# Choose with:  ART=heart|radar|hands|cup|bug|avatar   (default: heart)
ART = os.getenv("ART", "heart")
for _a in sys.argv:
    if _a.startswith("--art="):
        ART = _a.split("=", 1)[1]
PW, PH = COLS * CELL_W, ROWS * CELL_H       # panel size in px (≈303 x 324)
PCX, PCY = PW / 2, PH / 2


def rchar(v):
    return RAMP[max(0, min(len(RAMP) - 1, int(v * (len(RAMP) - 1))))]


def px(c, r):
    return (c + 0.5) * CELL_W - PCX, (r + 0.5) * CELL_H - PCY       # centred px coords, y down


def dither(r, c, i=0, amp=0.22):
    return (BAYER[r % 4][(c + i) % 4] / 16 - 0.5) * amp


def frames_svg(frames, cycle, x0, y0, color=ICE, cw=CELL_W, ch=CELL_H, fs=FS, cols=COLS):
    n = len(frames)
    kt = ";".join(f"{k / n:.4f}" for k in range(n)) + ";1"
    out = []
    for i, fr in enumerate(frames):
        vals = ";".join("visible" if k == i else "hidden" for k in range(n)) + ";" + (
            "visible" if i == n - 1 else "hidden")
        rows = "".join(text(x0, y0 + r * ch, row, fs, color,
                            extra=f'textLength="{cols * cw:.1f}" lengthAdjust="spacing"')
                       for r, row in enumerate(fr))
        out.append(f'<g visibility="hidden">{rows}<animate attributeName="visibility" values="{vals}" '
                   f'keyTimes="{kt}" calcMode="discrete" dur="{cycle}s" repeatCount="indefinite"/></g>')
    return "".join(out)


def seg(px_, py_, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    t = max(0, min(1, ((px_ - x1) * dx + (py_ - y1) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px_ - (x1 + t * dx), py_ - (y1 + t * dy)), t


# 1) heart + bug ------------------------------------------------------------
def art_heart(x0, y0):
    scales = [1.0, 1.08, 1.02, 1.11, 1.0, 0.97]
    frames = []
    for i, sc in enumerate(scales):
        rng = random.Random(77 + i)
        unit = 112 * sc
        rows = []
        for r in range(ROWS):
            line = []
            for c in range(COLS):
                X, Y = px(c, r)
                x, y = X / unit, -Y / unit + 0.08
                f = (x * x + y * y - 1) ** 3 - x * x * y ** 3
                if f < 0:
                    v = 1.0 if f > -0.07 else 0.42 + 0.38 * min(1, (-f) ** 0.3)
                    v += dither(r, c, i, 0.10) + (rng.random() - 0.5) * 0.03
                    if (x + 0.45) ** 2 + (y - 0.45) ** 2 < 0.035:   # glossy highlight
                        v = 1.0
                else:
                    v = 0.2 * rng.random() if f < 0.10 and rng.random() < 0.35 else (0.3 if rng.random() < 0.01 else 0)
                line.append(rchar(v))
            rows.append("".join(line))
        frames.append(rows)
    g = frames_svg(frames, 1.5, x0, y0)
    bug = ("".join(text(0, k * 11, ln, 11, MINT, extra="") for k, ln in enumerate([r" \_/ ", r"(o.o)", r" /|\ "])))
    g += (f'<g transform="translate({x0},{y0})"><g>{bug}'
          f'<animateMotion dur="7s" repeatCount="indefinite" path="M 50 190 Q 105 110 150 190 T 255 195 T 50 190"/>'
          f'<animate attributeName="opacity" values="1;1;1;1;0;1;1;0;1;1" calcMode="discrete" dur="3.5s" repeatCount="indefinite"/>'
          f'</g></g>')
    return g, "[ FIG.01 // SOFT HEART, HARD BUGS ]"


# 2) lost & found radar -----------------------------------------------------
def art_radar(x0, y0):
    N, CY = 16, 4.0
    R = 138
    blip = (68, -46)
    blip_ang = math.atan2(blip[1], blip[0]) % (2 * math.pi)
    decoy = (-72, 52)
    decoy_ang = math.atan2(decoy[1], decoy[0]) % (2 * math.pi)
    frames = []
    for i in range(N):
        rng = random.Random(900 + i)
        a = 2 * math.pi * i / N
        rows = []
        for r in range(ROWS):
            line = []
            for c in range(COLS):
                X, Y = px(c, r)
                d = math.hypot(X, Y)
                ang = math.atan2(Y, X) % (2 * math.pi)
                v = 0.0
                if d < R + 4:
                    for k in (1, 2, 3):
                        if abs(d - R * k / 3) < 4.5:
                            v = max(v, 0.28 if k < 3 else 0.6)
                    if abs(X) < 3.5 or abs(Y) < 6:
                        v = max(v, 0.2)
                    delta = (a - ang) % (2 * math.pi)
                    if delta < 1.5:
                        v = max(v, 0.15) + 0.85 * math.exp(-delta * 2.4)
                    for (bx, by), ba in ((blip, blip_ang), (decoy, decoy_ang)):
                        bd = math.hypot(X - bx, Y - by)
                        dl = (a - ba) % (2 * math.pi)
                        glow = math.exp(-dl * 0.9)
                        if bd < 9:
                            v = max(v, 0.25 + 0.75 * glow)
                        elif bd < 18 and glow > 0.55 and (bx, by) == blip:
                            v = max(v, 0.5 * glow)
                    v += (rng.random() - 0.5) * 0.06
                line.append(rchar(v) if v > 0.04 else (" " if rng.random() > 0.01 else "."))
            rows.append("".join(line))
        frames.append(rows)
    g = frames_svg(frames, CY, x0, y0)
    bi = int(round(blip_ang / (2 * math.pi) * N)) % N
    vis = ";".join("1" if ((k - bi) % N) < 9 and ((k - bi) % N) >= 0 else "0" for k in range(N)) + ";0"
    kt = ";".join(f"{k / N:.4f}" for k in range(N)) + ";1"
    lx, ly = x0 + PCX + blip[0] + 14, y0 + PCY + blip[1] - 4
    lab = (f'<rect x="{lx - 4:.0f}" y="{ly - 12:.0f}" width="82" height="32" fill="{BG}" stroke="{MINT}"/>'
           + text(lx, ly, "ITEM #0421", 10, DIM) + text(lx, ly + 13, "FOUND ✓", 12, MINT, "bold"))
    g += (f'<g opacity="0">{lab}<animate attributeName="opacity" values="{vis}" keyTimes="{kt}" '
          f'calcMode="discrete" dur="{CY}s" repeatCount="indefinite"/></g>')
    g += text(x0, y0 + PH + 4, "SCANNING CAMPUS ZONE 07 ...", 10, DIM)
    return g, "[ FIG.01 // LOST & FOUND RADAR ]"


# 3) hands reaching ----------------------------------------------------------
def _hand(sign, dy, droop):
    caps = [(-155, 62, -100, 38, 24), (-100, 38, -62, 26, 28),                    # forearm, palm
            (-62, 8, -8, 0 + droop, 8.5),                                        # index finger (reaching)
            (-62, 32, -30, 34, 11), (-58, 50, -34, 50, 9),                         # curled fingers
            (-92, 66, -62, 66, 9)]                                                # thumb
    return [(sign * x1, y1 + dy, sign * x2, y2 + dy, r) for x1, y1, x2, y2, r in caps]


def art_hands(x0, y0):
    cw, ch, fs = 4.8, 8.8, 8
    cols, rows_n = int(PW / cw), int(PH / ch)
    caps = _hand(1, 16, 0) + _hand(-1, -4, 6)
    frames = []
    N = 6
    for i in range(N):
        rng = random.Random(55 + i)
        pulse = 8 + 5 * math.sin(2 * math.pi * i / N)
        rows = []
        for r in range(rows_n):
            line = []
            for c in range(cols):
                X, Y = (c + 0.5) * cw - PCX, (r + 0.5) * ch - PCY
                best = None
                for x1, y1, x2, y2, rad in caps:
                    d, t = seg(X, Y, x1, y1, x2, y2)
                    if d < rad and (best is None or d / rad < best[0]):
                        best = (d / rad, y1 + (y2 - y1) * t, rad)
                if best:
                    q, ay, rad = best
                    v = 0.35 + 0.35 * (1 - q) + 0.3 * max(-1, min(1, (ay - Y) / rad)) + (0.25 if q > 0.82 else 0)
                    v += (BAYER[r % 4][(c + i) % 4] / 16 - 0.5) * 0.2 + (rng.random() - 0.5) * 0.06
                else:
                    sd = math.hypot(X, Y - 6)
                    v = 0.95 * math.exp(-(sd / pulse) ** 2)
                    if v < 0.1:
                        v = 0.3 if rng.random() < 0.006 else 0
                line.append(rchar(v) if v > 0.05 else " ")
            rows.append("".join(line))
        frames.append(rows)
    return frames_svg(frames, 1.5, x0, y0, ICE, cw, ch, fs, cols), "[ FIG.01 // CONTACT ]"


# 4) java cup ------------------------------------------------------------------
def art_cup(x0, y0):
    N = 8
    frames = []
    for i in range(N):
        rng = random.Random(33 + i)
        ph = 2 * math.pi * i / N
        rows = []
        for r in range(ROWS):
            line = []
            for c in range(COLS):
                X, Y = px(c, r)
                ch = None
                hw = 62 - 16 * (Y + 5) / 100
                if -5 <= Y <= 95 and abs(X) < hw:
                    if Y < 3 and abs(X) < hw - 6:
                        v = 0.12
                    elif Y < 3:
                        v = 0.95
                    else:
                        v = 0.25 + 0.6 * math.sqrt(max(0, 1 - ((X + 18) / (hw + 18)) ** 2))
                    v += dither(r, c, 0, 0.2)
                    ch = rchar(v)
                else:
                    hx, hy = 70, 38
                    dh = math.hypot(X - hx, Y - hy)
                    if 17 < dh < 30 and X > hw - 8 and -5 <= Y <= 95:
                        ch = rchar(0.7 + dither(r, c, 0, 0.2))
                    elif 95 <= Y <= 108 and abs(X) < 104 * math.sqrt(max(0, 1 - ((Y - 101.5) / 7) ** 2)):
                        ch = rchar(0.75 + dither(r, c, 0, 0.2))
                    elif Y < -10 and Y > -150:
                        for k in (-26, 0, 26):
                            xk = k + 10 * math.sin(-Y / 19 - ph + k * 0.2)
                            if abs(X - xk) < 5.5 and rng.random() < 0.9 * (1 + Y / 155):
                                ch = "()~:)("[(r + c + i) % 6]
                                break
                line.append(ch if ch else (" " if rng.random() > 0.006 else "."))
            rows.append("".join(line))
        frames.append(rows)
    g = frames_svg(frames, 2.4, x0, y0)
    cx, cy = x0 + PCX, y0 + PCY + 48
    g += (f'<rect x="{cx - 30:.0f}" y="{cy - 14:.0f}" width="60" height="22" fill="{BG}" stroke="{ICE}"/>'
          + text(cx, cy + 3, "JAVA", 14, ICE, "bold", "middle"))
    g += text(x0, y0 + PH + 4, "> brewing", 10, MINT)
    g += (f'<rect x="{x0 + 9 * 6:.0f}" y="{y0 + PH - 6:.0f}" width="6" height="10" fill="{MINT}">'
          f'<animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1s" repeatCount="indefinite"/></rect>')
    return g, "[ FIG.01 // JAVA ]"


# 5) bug hunt -------------------------------------------------------------------
def art_bug(x0, y0):
    D = 8.0
    lines = ["class LostAndFound {", "  List<Item> items;", "", "  Item find(String id) {",
             "    for (Item i : items) {", "      if (i.id == id)", "        return i;", "    }",
             "    return null;", "  }", "}"]
    lh, top = 18, y0 + 38
    g = [text(x0, y0 + 10, "LostAndFound.java", 11, ICE),
         f'<line x1="{x0}" y1="{y0 + 18}" x2="{x0 + PW:.0f}" y2="{y0 + 18}" stroke="{ICE}" opacity="0.5"/>']
    for k, ln in enumerate(lines):
        y = top + k * lh
        g.append(text(x0, y, f"{k + 1:>2}", 10, DIM))
        if k == 5:
            continue
        g.append(text(x0 + 26, y, ln, 11, FG))
    by = top + 5 * lh
    anim = lambda vals, kt: (f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" '
                             f'calcMode="discrete" dur="{D}s" repeatCount="indefinite"/>')
    # buggy line (0-4.8s) ; highlight flashes 1.5-4.8s
    g.append(f'<g opacity="1">{text(x0 + 26, by, lines[5], 11, FG)}{anim("1;0", "0;0.6")}</g>')
    g.append(f'<g opacity="0"><rect x="{x0 + 22}" y="{by - 13}" width="{PW - 22:.0f}" height="17" fill="{FG}"/>'
             f'{text(x0 + 26, by, lines[5], 11, BG, "bold")}{text(x0 + 215, by, "◀ BUG", 11, BG, "bold")}'
             f'{anim("0;1;0;1;0", "0;0.19;0.3;0.38;0.6")}</g>')
    g.append(f'<g opacity="0">{text(x0 + 26, by + 18 * 7 + 6, "i.id == id  compares references", 10, DIM)}'
             f'{anim("0;1;0", "0;0.3;0.6")}</g>')
    # fixed line (4.8-8s)
    g.append(f'<g opacity="0"><rect x="{x0 + 22}" y="{by - 13}" width="{PW - 22:.0f}" height="17" fill="{MINT}" opacity="0.18"/>'
             f'{text(x0 + 26, by, "      if (i.id.equals(id))", 11, MINT, "bold")}{text(x0 + 215, by, "◀ FIXED", 11, MINT, "bold")}'
             f'{anim("0;1;0", "0;0.6;0.97")}</g>')
    # build status
    sy = y0 + PH - 40
    g.append(f'<line x1="{x0}" y1="{sy - 16}" x2="{x0 + PW:.0f}" y2="{sy - 16}" stroke="{ICE}" opacity="0.5"/>')
    g.append(f'<g opacity="1">{text(x0, sy, "$ javac LostAndFound.java", 10, DIM)}{text(x0, sy + 14, "✗ 1 error: bad string compare", 10, FG)}{anim("1;0", "0;0.6")}</g>')
    g.append(f'<g opacity="0">{text(x0, sy, "$ javac LostAndFound.java", 10, DIM)}{text(x0, sy + 14, "✓ BUILD OK · 0 bugs (for now)", 10, MINT)}{anim("0;1;0", "0;0.6;0.97")}</g>')
    return "".join(g), "[ FIG.01 // HARD BUGS ]"


def art_avatar(x0, y0):
    return ascii_block(x0, y0), CAPTION


def art_panel(kind, x0, y0):
    fn = {"avatar": art_avatar, "heart": art_heart, "radar": art_radar,
          "hands": art_hands, "cup": art_cup, "bug": art_bug}[kind]
    return fn(x0, y0)


# ───────────────────────── BUILD ──────────────────────────
def build():
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    P = []
    P.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
             f'font-family="{FONT}" role="img" aria-label="{escape(NAME)}, {escape(TAGLINE)}. animated profile card">')
    P.append(f"""<defs>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="2" fill="#000" opacity="0.28"/></pattern>
  <pattern id="dots" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="1" height="1" fill="#fff" opacity="0.06"/><rect x="2" y="2" width="1" height="1" fill="#fff" opacity="0.06"/></pattern>
  <radialGradient id="vig" cx="50%" cy="50%" r="75%">
    <stop offset="55%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity="0.65"/></radialGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#a8dcff" stop-opacity="0.14"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="frame"><rect x="4" y="4" width="{W - 8}" height="{H - 8}"/></clipPath>
</defs>""")
    P.append(f'<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#dots)"/>')
    P.append('<g clip-path="url(#frame)">')

    # window chrome
    P.append(f'<rect x="4.5" y="4.5" width="{W - 9}" height="{H - 9}" fill="none" stroke="{FG}"/>')
    P.append(f'<line x1="4" y1="32" x2="{W - 4}" y2="32" stroke="{FG}"/>')
    P.append(text(16, 23, f"■ {USER}@github:~/about.svg", 12, ICE))
    P.append(text(W - 16, 23, "● LIVE", 12, MINT, anchor="end").replace(
        "</text>", '<animate attributeName="opacity" values="1;0.15" calcMode="discrete" dur="1s" repeatCount="indefinite"/></text>'))
    P.append(text(W - 90, 23, "SYNC " + now[11:], 10, DIM, anchor="end"))

    # left: animated art
    art_svg, _cap = art_panel(ART, 20, 62)
    P.append(art_svg)
    P.append(text(20, 412, CAPTION, 10, ICE))
    P.append(text(20, 426, "LIVE LOOP · SMIL · NO JS", 10, DIM))
    P.append(f'<line x1="350" y1="32" x2="350" y2="440" stroke="{ICE}" opacity="0.5" stroke-dasharray="2 4"/>')

    # right: header
    X = 372
    P.append(typed(X, 64, f"> whoami  --user {USER}", 12, 0.3, 0.9, DIM))
    P.append(typed(X, 112, NAME, 38, 1.3, 0.8, FG, "bold"))
    P.append(f'<rect x="{X}" y="122" width="0" height="2" fill="{ICE}"><animate attributeName="width" '
             f'from="0" to="170" begin="2.2s" dur="0.4s" fill="freeze"/></rect>')
    P.append(typed(X, 154, TAGLINE, 17, 2.7, 1.3, MINT))

    # link buttons
    bx, by, bh = X, 180, 30
    for i, (label, _url) in enumerate(LINKS):
        bw = len(label) * 7.8 + 44
        chip = (f'<rect x="{bx:.0f}" y="{by}" width="{bw:.0f}" height="{bh}" fill="none" stroke="{ICE}"/>'
                f'<rect x="{bx + 3:.0f}" y="{by + 3}" width="{bw:.0f}" height="{bh}" fill="none" stroke="{DIM}" opacity="0.5"/>'
                + text(bx + 14, by + 20, label, 12, ICE, "bold") + text(bx + bw - 16, by + 20, "↗", 12, MINT, "bold", "middle"))
        P.append(flicker_in(chip, 4.4 + i * 0.3))
        bx += bw + 16

    # about
    P.append(flicker_in(text(X, 262, "ABOUT //", 11, ICE), 5.6))
    t = 5.9
    for k, line in enumerate(ABOUT):
        dur = 0.045 * len(line)
        P.append(typed(X, 286 + k * 19, line, 12, t, dur, FG, keep_cursor=(k == len(ABOUT) - 1)))
        t += dur + 0.2

    # ticker
    P.append(f'<rect x="4" y="448" width="{W - 8}" height="44" fill="{ICE}"/>')
    items = [f"LAST SYNC {now}", TAGLINE.upper(), "CHANDIGARH UNIVERSITY", "COMPUTER SCIENCE + DATA SCIENCE", "2ND YEAR"]
    S = "  ///  ".join(items) + "  ///  "
    L = len(S) * 0.6 * 13
    ticker = "".join(text(k * L, 475, S, 13, BG, "bold", extra=f'textLength="{L:.1f}" lengthAdjust="spacing"')
                     for k in (0, 1))
    P.append(f'<g>{ticker}<animateTransform attributeName="transform" type="translate" '
             f'from="0 0" to="{-L:.1f} 0" dur="{max(20, L / 70):.0f}s" repeatCount="indefinite"/></g>')

    # CRT overlays
    P.append(f'<rect width="{W}" height="{H}" fill="url(#scan)" pointer-events="none"/>')
    P.append(f'<rect x="0" y="-80" width="{W}" height="80" fill="url(#beam)">'
             f'<animate attributeName="y" from="-80" to="{H}" dur="5s" repeatCount="indefinite"/></rect>')
    P.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    P.append(f'<rect width="{W}" height="{H}" fill="#fff" opacity="0">'
             f'<animate attributeName="opacity" values="0;0.03;0;0.015;0;0" keyTimes="0;0.02;0.04;0.5;0.52;1" '
             f'calcMode="discrete" dur="4s" repeatCount="indefinite"/></rect>')
    P.append("</g></svg>")
    return "\n".join(P)


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build())
    print("wrote", OUT)
    print("\nPaste this into your README (the SVG itself can't hold clickable links):\n")
    print(f'<img src="assets/profile.svg" alt="{NAME}" width="100%">\n')
    print("<p align=\"center\">")
    print("  " + " &nbsp;·&nbsp; ".join(f'<a href="{u}"><b>{"LinkedIn" if l == "LINKEDIN" else l.title()}</b></a>' for l, u in LINKS))
    print("</p>")