"""Build the profile: five animated SVGs in assets/ and README.md.

Stdlib only. Reads GitHub data with GH_TOKEN / GITHUB_TOKEN (or `gh auth token`
when run locally). Run: python scripts/build.py
"""

from __future__ import annotations

import datetime as dt
import base64
import html
import json
import os
import subprocess
import urllib.request
from pathlib import Path

USER = "SmitHunter"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
W = 900

# Production palette
INK = "#0E0D0C"
PANEL = "#16140F"
LINE = "#2A251E"
PAPER = "#F2EBDD"
MUTED = "#8C8475"
AMBER = "#F2A93B"
TALLY = "#E4572E"
TEAL = "#2EC4B6"
STEEL = "#7A9CC6"
MAUVE = "#B784A7"
TAGLINE = "I build AI tools and automation for businesses."
SWATCHES = [AMBER, TALLY, TEAL, PAPER, STEEL, MAUVE]

STYLE = f"""<style>
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}}
.disp{{font-family:'Arial Black','Helvetica Neue',Arial,sans-serif;font-weight:900}}
.sans{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.piece{{font-family:'Segoe UI Symbol','DejaVu Sans','Noto Sans Symbols2','Apple Symbols','Arial Unicode MS',serif}}
</style>"""


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


# ---------------------------------------------------------------- data

def token() -> str:
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if t:
        return t
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def api(url: str, body: dict | None = None):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"bearer {token()}", "User-Agent": "profile-build",
                 "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch() -> dict:
    q = """query($u:String!){user(login:$u){name bio location
      pinnedItems(first:6,types:REPOSITORY){nodes{... on Repository{name description url stargazerCount primaryLanguage{name}}}}
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""
    user = api("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}})["data"]["user"]
    langs: dict[str, int] = {}
    for repo in api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"):
        if repo["fork"]:
            continue
        for name, size in api(repo["languages_url"]).items():
            langs[name] = langs.get(name, 0) + size
    user["langs"] = langs
    return user


# ---------------------------------------------------------------- shared bits

def svg(h: int, body: str, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>{STYLE}'
            f'<rect width="{W}" height="{h}" rx="14" fill="{INK}"/>{body}</svg>')


def slug(text: str, x: int, y: int, sub: str = "") -> str:
    """Section heading in the style of a slate label."""
    out = (f'<rect x="{x}" y="{y - 13}" width="8" height="16" fill="{TALLY}"/>'
           f'<text x="{x + 16}" y="{y}" class="mono" font-size="13" letter-spacing="3" fill="{AMBER}">{esc(text)}</text>')
    if sub:
        out += f'<text x="{W - x}" y="{y}" text-anchor="end" class="mono" font-size="12" fill="{MUTED}">{esc(sub)}</text>'
    return out


def sprockets(y: int, step: int = 30, dur: float = 1.2) -> str:
    """A row of film sprocket holes that runs left forever."""
    holes = "".join(f'<rect x="{x}" y="{y}" width="14" height="9" rx="2" fill="{LINE}"/>'
                    for x in range(-step, W + step, step))
    return (f'<g>{holes}<animateTransform attributeName="transform" type="translate" '
            f'from="0 0" to="-{step} 0" dur="{dur}s" repeatCount="indefinite"/></g>')


def wrap(text: str, width: int, lines: int) -> list[str]:
    words, out, cur = (text or "").split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f"{cur} {w}".strip()
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][: width - 1].rstrip() + "…"
    return out


# ---------------------------------------------------------------- 1. title card

def art(name: str) -> str | None:
    """A Higgsfield still from art/, as a data URI (GitHub won't load outside images inside an SVG)."""
    f = ROOT / "art" / f"{name}.jpg"
    return "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode() if f.exists() else None


def hero(user: dict, total: int) -> str:
    h = 400
    name = (user["name"] or USER).upper()
    year = dt.date.today().year
    frames = "".join(
        f'<text x="842" y="96" text-anchor="end" class="mono" font-size="14" fill="{PAPER}" opacity="0">'
        f'{f:02d}<animate attributeName="opacity" values="0;1;0" keyTimes="0;{f / 24:.4f};{(f + 1) / 24:.4f}" '
        f'calcMode="discrete" dur="1s" repeatCount="indefinite"/></text>'
        for f in range(24))
    photo = art("hero")
    still = ""
    if photo:
        # Slow push-in on the set, like a dolly move.
        still = f"""<image href="{photo}" x="0" y="0" width="{W}" height="{h}" preserveAspectRatio="xMidYMid slice">
    <animate attributeName="width" values="{W};{W * 1.06:.0f};{W}" dur="24s" repeatCount="indefinite"/>
    <animate attributeName="height" values="{h};{h * 1.06:.0f};{h}" dur="24s" repeatCount="indefinite"/>
    <animate attributeName="x" values="0;{-W * .03:.0f};0" dur="24s" repeatCount="indefinite"/>
    <animate attributeName="y" values="0;{-h * .03:.0f};0" dur="24s" repeatCount="indefinite"/>
  </image>
  <rect width="{W}" height="{h}" fill="url(#shade)"/>
  <rect width="{W}" height="{h}" fill="url(#floor)"/>"""
    body = f"""
<defs>
  <radialGradient id="leak"><stop offset="0" stop-color="{AMBER}" stop-opacity=".16"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
  <linearGradient id="shade"><stop offset="0" stop-color="{INK}" stop-opacity=".92"/><stop offset=".45" stop-color="{INK}" stop-opacity=".55"/><stop offset=".75" stop-color="{INK}" stop-opacity="0"/></linearGradient>
  <linearGradient id="floor" x2="0" y2="1"><stop offset=".6" stop-color="{INK}" stop-opacity="0"/><stop offset="1" stop-color="{INK}" stop-opacity=".85"/></linearGradient>
  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .06 0"/></filter>
  <clipPath id="frame"><rect width="{W}" height="{h}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  {still}
  <ellipse cx="0" cy="200" rx="260" ry="220" fill="url(#leak)">
    <animate attributeName="cx" values="-200;1100" dur="9s" repeatCount="indefinite"/>
  </ellipse>
  <rect width="{W}" height="{h}" filter="url(#grain)"/>
  <rect width="{W}" height="34" fill="{INK}"/><rect y="{h - 34}" width="{W}" height="34" fill="{INK}"/>
</g>
{sprockets(12)}
{sprockets(h - 21)}
<text x="58" y="96" class="mono" font-size="13" letter-spacing="3" fill="{AMBER}">PROD. {USER.upper()}  ·  SCENE 01  ·  TAKE {total}</text>
<circle cx="732" cy="91" r="6" fill="{TALLY}"><animate attributeName="opacity" values="1;.15;1" dur="1.4s" repeatCount="indefinite"/></circle>
<text x="746" y="96" class="mono" font-size="14" fill="{TALLY}">REC</text>
<text x="822" y="96" text-anchor="end" class="mono" font-size="14" fill="{MUTED}">{year % 100:02d}:12:</text>
{frames}
<text x="54" y="232" class="disp" font-size="112" letter-spacing="6" fill="{PAPER}">{esc(name)}</text>
<line x1="58" y1="256" x2="458" y2="256" stroke="{AMBER}" stroke-width="3" stroke-dasharray="400" stroke-dashoffset="400">
  <animate attributeName="stroke-dashoffset" values="400;0;0" keyTimes="0;.25;1" dur="6s" repeatCount="indefinite"/>
</line>
<text x="58" y="292" class="sans" font-size="22" fill="{PAPER}">AI engineer  ·  Melbourne, Australia</text>
<text x="58" y="320" class="sans" font-size="15" fill="#B8AE9C">{esc(TAGLINE)}</text>"""
    return svg(h, body, f"{name}: AI engineer in {user.get('location') or 'Melbourne'}")


# ---------------------------------------------------------------- 2. production palette

def palette(langs: dict[str, int]) -> str:
    h = 250
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    n = max(len(top), 1)
    gap, x0 = 14, 40
    cw = (W - 2 * x0 - gap * (n - 1)) / n
    cards = []
    for i, (lang, size) in enumerate(top):
        pct = size / total * 100
        label = f"{pct:.0f}%" if pct >= 1 else "<1%"
        col = SWATCHES[i % len(SWATCHES)]
        x = x0 + i * (cw + gap)
        delay = i * 0.15
        cards.append(f"""
<g opacity="0">
  <set attributeName="opacity" to="1" begin="{delay}s" fill="freeze"/>
  <animateTransform attributeName="transform" type="translate" values="0 18;0 0" dur=".6s" begin="{delay}s" fill="freeze"/>
  <rect x="{x:.1f}" y="58" width="{cw:.1f}" height="110" rx="6" fill="{col}"/>
  <rect x="{x:.1f}" y="146" width="{cw:.1f}" height="22" fill="{INK}" opacity=".18"/>
  <rect x="{x:.1f}" y="146" width="0" height="22" fill="{INK}" opacity=".35">
    <animate attributeName="width" from="0" to="{cw * max(pct, 1.5) / 100:.1f}" dur="1.4s" begin="{delay + .3}s" fill="freeze"/>
  </rect>
  <text x="{x + 10:.1f}" y="162" class="mono" font-size="12" fill="{INK}">{esc(label)}</text>
  <text x="{x:.1f}" y="192" class="sans" font-size="15" font-weight="700" fill="{PAPER}">{esc(lang)}</text>
  <text x="{x:.1f}" y="212" class="mono" font-size="12" fill="{MUTED}">{col}</text>
</g>""")
    scan = (f'<rect x="0" y="58" width="3" height="110" fill="{PAPER}" opacity=".5">'
            f'<animate attributeName="x" values="{x0};{W - x0}" dur="5s" begin="1.5s" repeatCount="indefinite"/></rect>')
    body = slug("PRODUCTION PALETTE", 40, 36, "the stack, colour graded") + "".join(cards) + scan
    return svg(h, body, "Production palette: " + ", ".join(l for l, _ in top))


# ---------------------------------------------------------------- 3. featured reel

def reel(repos: list[dict]) -> str:
    h = 330
    fw, fh, step, ih = 270, 236, 300, 104
    def still(i: int, r: dict, x: int) -> str:
        photo = art(r["name"].lower())
        if photo:
            return (f'<image href="{photo}" x="{x + 1}" y="63" width="{fw - 2}" height="{ih}" preserveAspectRatio="xMidYMid slice"/>'
                    f'<rect x="{x + 1}" y="{63 + ih - 30}" width="{fw - 2}" height="30" fill="url(#stillfade)"/>')
        return (f'<rect x="{x + 1}" y="63" width="{fw - 2}" height="{ih}" fill="#1E1B17"/>'
                f'<text x="{x + fw / 2}" y="{63 + ih / 2 + 4}" text-anchor="middle" class="mono" font-size="11" letter-spacing="3" fill="{LINE}">STILL TO SHOOT</text>')
    def frame(i: int, r: dict, x: int) -> str:
        lines = wrap(r.get("description") or "", 34, 3)
        desc = "".join(f'<text x="{x + 18}" y="{ih + 132 + j * 18}" class="sans" font-size="13" fill="{MUTED}">{esc(t)}</text>'
                       for j, t in enumerate(lines))
        lang = (r.get("primaryLanguage") or {}).get("name") or "Code"
        return f"""
<rect x="{x}" y="62" width="{fw}" height="{fh}" rx="4" fill="{PANEL}" stroke="{LINE}"/>
{still(i, r, x)}
<text x="{x + 18}" y="{ih + 86}" class="mono" font-size="11" letter-spacing="2" fill="{AMBER}">TAKE {i + 1:02d}</text>
<text x="{x + fw - 18}" y="{ih + 86}" text-anchor="end" class="mono" font-size="11" fill="{MUTED}">★ {r.get("stargazerCount", 0)}</text>
<text x="{x + 18}" y="{ih + 112}" class="disp" font-size="20" fill="{PAPER}">{esc(r["name"])}</text>
{desc}
<circle cx="{x + 22}" cy="{62 + fh - 14}" r="4" fill="{SWATCHES[i % len(SWATCHES)]}"/>
<text x="{x + 32}" y="{62 + fh - 10}" class="mono" font-size="11" fill="{MUTED}">{esc(lang)}</text>"""
    n = max(len(repos), 1)
    loop = n * step
    copies = -(-(W + step) // loop) + 1
    strip = "".join(frame(i, r, 30 + c * loop + i * step) for c in range(copies) for i, r in enumerate(repos))
    holes = "".join(f'<rect x="{x}" y="{y}" width="14" height="9" rx="2" fill="{INK}"/>'
                    for x in range(0, copies * loop + W, 30) for y in (49, 62 + fh + 10))
    body = f"""
<rect x="0" y="40" width="{W}" height="{fh + 42}" fill="#1A1712"/>
<clipPath id="strip"><rect x="0" y="40" width="{W}" height="{fh + 42}"/></clipPath>
<g clip-path="url(#strip)">
  <g>{holes}{strip}
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-{loop} 0" dur="{n * 6}s" repeatCount="indefinite"/>
  </g>
</g>
<rect x="0" y="40" width="60" height="{fh + 42}" fill="url(#fadeL)"/><rect x="{W - 60}" y="40" width="60" height="{fh + 42}" fill="url(#fadeR)"/>
<defs>
  <linearGradient id="stillfade" x2="0" y2="1"><stop offset="0" stop-color="{PANEL}" stop-opacity="0"/><stop offset="1" stop-color="{PANEL}"/></linearGradient>
  <linearGradient id="fadeL"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>
  <linearGradient id="fadeR"><stop offset="0" stop-color="{INK}" stop-opacity="0"/><stop offset="1" stop-color="{INK}"/></linearGradient>
</defs>"""
    body = slug("FEATURED REEL", 40, 26, f"{len(repos)} takes, rolling") + body
    return svg(h, body, "Featured reel: " + ", ".join(r["name"] for r in repos))


# ---------------------------------------------------------------- 4. contribution trail

def trail(cal: dict) -> str:
    h = 250
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    nz = sorted(c for c in counts if c)
    def level(c: int) -> int:
        if not c:
            return 0
        q = [nz[int(len(nz) * f)] for f in (.25, .5, .75)]
        return 1 + sum(c > t for t in q)
    shades = ["#1E1B17", "#5A3A12", "#9A5E17", "#D4861F", AMBER]

    longest = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    streak = 0
    for c in reversed(counts[:-1] if counts and not counts[-1] else counts):
        if not c:
            break
        streak += 1

    pitch, size, gx, gy = 15, 11, 52, 78
    cells = {}
    for wi, w in enumerate(cal["weeks"]):
        for d in w["contributionDays"]:
            cells[(wi, d["weekday"])] = d
    # Boustrophedon: down one week, up the next.
    order = []
    for wi in range(len(cal["weeks"])):
        rows = range(7) if wi % 2 == 0 else range(6, -1, -1)
        order += [(wi, r) for r in rows if (wi, r) in cells]
    pts = [(gx + wi * pitch + size / 2, gy + r * pitch + size / 2) for wi, r in order]
    dist = [0.0]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        dist.append(dist[-1] + ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5)
    length = dist[-1] or 1
    dur = 26.0
    run = .92  # share of the loop spent moving; the rest is a beat before the next take

    rects = []
    for (wi, r), dd in zip(order, dist):
        d = cells[(wi, r)]
        lv = level(d["contributionCount"])
        x, y = gx + wi * pitch, gy + r * pitch
        tip = f'<title>{d["date"]}: {d["contributionCount"]}</title>'
        if lv:
            f = max(min(dd / length * run, .999), .001)
            rects.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2" fill="{shades[lv]}">{tip}'
                         f'<animate attributeName="fill" values="{shades[lv]};{shades[0]}" keyTimes="0;{f:.4f}" '
                         f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>')
        else:
            rects.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2" fill="{shades[0]}">{tip}</rect>')

    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    seg_n, lag = 10, .06
    snake = []
    for k in range(seg_n):
        r_ = 6.5 if k == 0 else 5.5 - k * .35
        col = AMBER if k == 0 else TALLY
        op = 1 - k * .07
        # Same loop length as the cells, so the snake and the eaten squares stay in step.
        snake.append(
            f'<circle r="{r_:.2f}" fill="{col}" opacity="0"><set attributeName="opacity" to="{op:.2f}" begin="{k * lag:.2f}s"/>'
            f'<animateMotion path="{path}" begin="{k * lag:.2f}s" dur="{dur}s" repeatCount="indefinite" '
            f'keyPoints="0;1;1" keyTimes="0;{run};1" calcMode="linear"/></circle>')

    months, last = [], None
    for wi, w in enumerate(cal["weeks"]):
        m = w["contributionDays"][0]["date"][5:7]
        if m != last and wi < len(cal["weeks"]) - 2:
            name = dt.date(2000, int(m), 1).strftime("%b").upper()
            months.append(f'<text x="{gx + wi * pitch}" y="{gy - 10}" class="mono" font-size="10" fill="{MUTED}">{name}</text>')
            last = m
    legend = "".join(f'<rect x="{W - 150 + i * 16}" y="{h - 30}" width="11" height="11" rx="2" fill="{c}"/>' for i, c in enumerate(shades))
    stats = (f'<text x="52" y="{h - 20}" class="mono" font-size="12" fill="{PAPER}">{cal["totalContributions"]:,} takes this year'
             f'<tspan fill="{MUTED}">  ·  longest streak {longest} days  ·  current {streak}  ·  best day {max(counts)}</tspan></text>'
             f'<text x="{W - 160}" y="{h - 20}" text-anchor="end" class="mono" font-size="10" fill="{MUTED}">less</text>'
             f'<text x="{W - 64}" y="{h - 20}" class="mono" font-size="10" fill="{MUTED}">more</text>')
    body = (slug("CONTRIBUTION TRAIL", 40, 30, "every square a day on set")
            + "".join(months) + "".join(rects) + "".join(reversed(snake)) + legend + stats)
    return svg(h, body, f"Contribution trail: {cal['totalContributions']} contributions in the last year")


# ---------------------------------------------------------------- 5. play the next move

PUZZLES = [
    {"title": "The Légal trap", "year": 1750, "goal": "White to move. Mate in one.",
     "moves": "e2e4 e7e5 g1f3 d7d6 f1c4 c8g4 b1c3 g7g6 f3e5 g4d1 c4f7 e8e7",
     "san": "e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7"},
    {"title": "The Blackburne Shilling", "year": 1880, "goal": "Black to move. Mate in one.",
     "moves": "e2e4 e7e5 g1f3 b8c6 f1c4 c6d4 f3e5 d8g5 e5f7 g5g2 h1f1 g2e4 c4e2",
     "san": "e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2"},
    {"title": "Four moves, one mistake", "year": 1600, "goal": "White to move. Mate in one.",
     "moves": "e2e4 e7e5 f1c4 b8c6 d1h5 g8f6",
     "san": "e4 e5 Bc4 Nc6 Qh5 Nf6"},
    {"title": "The fastest finish", "year": 1959, "goal": "Black to move. Mate in one.",
     "moves": "f2f3 e7e5 g2g4",
     "san": "f3 e5 g4"},
]
GLYPH = {"k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟"}


def puzzle_of_week(today: dt.date | None = None) -> dict:
    today = today or dt.date.today()
    return PUZZLES[today.isocalendar()[1] % len(PUZZLES)]


def play(pz: dict) -> tuple[list[dict], str]:
    """Replay the moves. Returns piece tracks and the final FEN."""
    back = "rnbqkbnr"
    pieces = []
    for f in range(8):
        pieces.append({"t": back[f].upper(), "sq": (f, 0)})
        pieces.append({"t": "P", "sq": (f, 1)})
        pieces.append({"t": back[f], "sq": (f, 7)})
        pieces.append({"t": "p", "sq": (f, 6)})
    for p in pieces:
        p["path"] = [(0, p["sq"])]
        p["dead"] = None
    for ply, mv in enumerate(pz["moves"].split()):
        a = (ord(mv[0]) - 97, int(mv[1]) - 1)
        b = (ord(mv[2]) - 97, int(mv[3]) - 1)
        for p in pieces:
            if p["dead"] is None and p["sq"] == b:
                p["dead"] = ply
        mover = next(p for p in pieces if p["dead"] is None and p["sq"] == a)
        mover["sq"] = b
        mover["path"].append((ply, b))
    rows = []
    for rank in range(7, -1, -1):
        row, empty = "", 0
        for file in range(8):
            p = next((p for p in pieces if p["dead"] is None and p["sq"] == (file, rank)), None)
            if p:
                row += (str(empty) if empty else "") + p["t"]
                empty = 0
            else:
                empty += 1
        rows.append(row + (str(empty) if empty else ""))
    side = "w" if len(pz["moves"].split()) % 2 == 0 else "b"
    return pieces, "/".join(rows) + f" {side} - - 0 1"


def chess(pz: dict) -> str:
    h = 440
    pieces, fen = play(pz)
    plies = pz["moves"].split()
    san = pz["san"].split()
    sq, bx, by = 46, 40, 40
    intro, gap, mv_t, hold = 1.2, 1.5, .55, 7.0
    dur = intro + len(plies) * gap + hold
    start = lambda k: intro + k * gap
    fr = lambda t: max(min(t / dur, .999), .001)
    xy = lambda s: (bx + s[0] * sq, by + (7 - s[1]) * sq)

    board = []
    for f in range(8):
        for r in range(8):
            x, y = xy((f, r))
            board.append(f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" fill="{"#3A332A" if (f + r) % 2 else "#231F19"}"/>')
    for i in range(8):
        board.append(f'<text x="{bx + i * sq + sq - 4}" y="{by + 8 * sq - 4}" text-anchor="end" class="mono" font-size="9" fill="{MUTED}">{"abcdefgh"[i]}</text>')
        board.append(f'<text x="{bx + 3}" y="{by + i * sq + 11}" class="mono" font-size="9" fill="{MUTED}">{8 - i}</text>')

    marks = []
    for k, mv in enumerate(plies):
        on = fr(start(k) + mv_t)
        off = fr(start(k + 1) + mv_t) if k + 1 < len(plies) else .9995
        for s in (mv[:2], mv[2:]):
            x, y = xy((ord(s[0]) - 97, int(s[1]) - 1))
            marks.append(f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" fill="{AMBER}" opacity="0">'
                         f'<animate attributeName="opacity" values="0;.28;0" keyTimes="0;{on:.4f};{off:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>')

    men = []
    for p in pieces:
        x0, y0 = xy(p["path"][0][1])
        times, vals = [0.0], ["0 0"]
        cur = (0, 0)
        for ply, s in p["path"][1:]:
            x, y = xy(s)
            nxt = (x - x0, y - y0)
            times += [fr(start(ply)), fr(start(ply) + mv_t)]
            vals += [f"{cur[0]} {cur[1]}", f"{nxt[0]} {nxt[1]}"]
            cur = nxt
        times.append(1.0)
        vals.append(f"{cur[0]} {cur[1]}")
        white = p["t"].isupper()
        anim = ""
        if len(times) > 2:
            anim += (f'<animateTransform attributeName="transform" type="translate" values="{";".join(vals)}" '
                     f'keyTimes="{";".join(f"{t:.4f}" for t in times)}" dur="{dur}s" repeatCount="indefinite"/>')
        if p["dead"] is not None:
            anim += (f'<animate attributeName="opacity" values="1;0" keyTimes="0;{fr(start(p["dead"]) + mv_t * .6):.4f}" '
                     f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>')
        men.append(f'<g><text x="{x0 + sq / 2}" y="{y0 + sq / 2 + 13}" text-anchor="middle" class="piece" font-size="36" '
                   f'fill="{PAPER if white else TALLY}" stroke="{INK}" stroke-width="1.2" paint-order="stroke">'
                   f'{GLYPH[p["t"].lower()]}︎</text>{anim}</g>')

    # move list, one ply at a time
    log = []
    for k, s in enumerate(san):
        col, row = k % 2, k // 2
        x = 520 + col * 110
        y = 150 + row * 22
        num = f'<tspan fill="{MUTED}">{row + 1}.</tspan> ' if col == 0 else ""
        log.append(f'<text x="{x if col else x - 26}" y="{y}" class="mono" font-size="14" fill="{PAPER}" opacity="0">{num}{esc(s)}'
                   f'<animate attributeName="opacity" values="0;1" keyTimes="0;{fr(start(k) + mv_t):.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></text>')
    ask = fr(start(len(plies)) + .2)
    cue = (f'<g opacity="0"><animate attributeName="opacity" values="0;1" keyTimes="0;{ask:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
           f'<text x="520" y="{h - 92}" class="disp" font-size="26" fill="{AMBER}">YOUR MOVE.</text>'
           f'<text x="520" y="{h - 66}" class="sans" font-size="15" fill="{PAPER}">{esc(pz["goal"])}</text>'
           f'<text x="520" y="{h - 42}" class="mono" font-size="12" fill="{MUTED}">click the board to play it on Lichess</text>'
           f'<rect x="{bx - 3}" y="{by - 3}" width="{8 * sq + 6}" height="{8 * sq + 6}" fill="none" stroke="{AMBER}" stroke-width="2">'
           f'<animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></rect></g>')
    side = f'<text x="520" y="80" class="disp" font-size="22" fill="{PAPER}">{esc(pz["title"])}</text>' \
           f'<text x="520" y="102" class="mono" font-size="12" fill="{MUTED}">a short film, c. {pz["year"]}  ·  new scene every week</text>'
    body = (f'<text x="520" y="48" class="mono" font-size="13" letter-spacing="3" fill="{AMBER}">PLAY THE NEXT MOVE</text>'
            f'<rect x="508" y="35" width="6" height="16" fill="{TALLY}"/>'
            + "".join(board) + "".join(marks) + "".join(men) + side + "".join(log) + cue)
    return svg(h, body, f"Chess: {pz['title']}. {pz['goal']}"), fen


# ---------------------------------------------------------------- README

def readme(repos: list[dict], fen: str, pz: dict) -> str:
    lichess = "https://lichess.org/analysis/" + fen.replace(" ", "_")
    links = " · ".join(f'<a href="{r["url"]}"><b>{esc(r["name"])}</b></a>' for r in repos)
    return f"""<!-- Built by scripts/build.py. Edit that, not this file. -->
<p align="center">
  <img src="assets/title-card.svg" width="100%" alt="Hunter: AI engineer in Melbourne. I build AI tools and automation for businesses." />
</p>

<p align="center">
  <img src="assets/reel.svg" width="100%" alt="Featured reel of pinned repositories" />
</p>
<p align="center">{links}</p>

<p align="center">
  <img src="assets/palette.svg" width="100%" alt="Production palette: languages used across my repositories" />
</p>

<p align="center">
  <img src="assets/trail.svg" width="100%" alt="Contribution trail for the last year" />
</p>

<p align="center">
  <a href="{lichess}"><img src="assets/chess.svg" width="100%" alt="Chess: {esc(pz['title'])}. {esc(pz['goal'])}" /></a>
</p>
<p align="center"><a href="{lichess}"><b>▶ Play the next move on Lichess</b></a></p>

<p align="center"><sub>Cut. · Recut every Monday by a GitHub Action · <a href="scripts/build.py">how it's made</a></sub></p>
"""


def main() -> None:
    user = fetch()
    cal = user["contributionsCollection"]["contributionCalendar"]
    repos = user["pinnedItems"]["nodes"]
    pz = puzzle_of_week()
    ASSETS.mkdir(exist_ok=True)
    chess_svg, fen = chess(pz)
    files = {
        "title-card.svg": hero(user, cal["totalContributions"]),
        "palette.svg": palette(user["langs"]),
        "reel.svg": reel(repos),
        "trail.svg": trail(cal),
        "chess.svg": chess_svg,
    }
    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8")
    (ROOT / "README.md").write_text(readme(repos, fen, pz), encoding="utf-8")
    print("built", ", ".join(files), "+ README.md")


if __name__ == "__main__":
    main()
