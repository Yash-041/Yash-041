"""The profile illustrations. Every function returns a complete SVG string.

Motion is CSS inside the SVG, so it stops for visitors who prefer reduced motion. The
resting state of every element is its finished state, so nothing goes missing without it.
Page turns need a changing path, which only SMIL can do; those are hidden instead (.turn).
"""
import base64
import math
import random
from html import escape
from pathlib import Path

FONTS = Path(__file__).resolve().parent / "fonts"
FACES = {
    "display": ("Literata", 600, "Georgia,serif"),
    "sans": ("Plex Sans", 500, "'Segoe UI',Helvetica,sans-serif"),
    "mono": ("Plex Mono", 500, "Consolas,Menlo,monospace"),
}
EASE = "cubic-bezier(.22,1,.36,1)"
TIGHT, MIDDLE = 'letter-spacing="-2"', 'text-anchor="middle"'


def svg(w, h, label, css, body, fonts, theme, radius=20):
    face = "".join(
        f"@font-face{{font-family:'{FACES[f][0]}';font-weight:{FACES[f][1]};"
        f"src:url(data:font/woff2;base64,{base64.b64encode((FONTS / f'{f}.woff2').read_bytes()).decode()}) format('woff2')}}"
        f".{f}{{font-family:'{FACES[f][0]}',{FACES[f][2]};font-weight:{FACES[f][1]}}}" for f in fonts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(label)}"><style>{face}.fb{{transform-box:fill-box}}{css}'
            f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.turn{{display:none}}}}</style>'
            f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath><g clip-path="url(#card)">'
            f'<rect width="{w}" height="{h}" fill="{theme["ground"]}"/>{body}</g></svg>')


def text(x, y, s, size, fill, face="sans", extra=""):
    return f'<text x="{x}" y="{y}" class="{face}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" {extra}/>'


def stroke(d, color, width=3, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round" {extra}/>')


def at(x, y, inner, scale=1):
    return f'<g transform="translate({x:g} {y:g}) scale({scale:g})">{inner}</g>'


# ---------------------------------------------------------------- open book

def page(theta):
    """Outline of a page turned by theta (0 = flat on the right, pi = flat on the left)."""
    c, s = math.cos(theta), math.sin(theta)
    lift, bend = 118 * s, 26 * abs(c)
    top, low = (176 * c, -10 - lift), (198 * c, 66 - lift)
    return (f"M0 0C{52 * c:.1f} {-bend - lift * .15:.1f} {122 * c:.1f} {-bend - lift * .55:.1f} {top[0]:.1f} {top[1]:.1f}"
            f"L{low[0]:.1f} {low[1]:.1f}C{136 * c:.1f} {74 - bend - lift * .55:.1f} {58 * c:.1f} {74 - bend - lift * .15:.1f} 0 78Z")


def open_book(t, seconds=6, lines=True):
    right, left = page(0), page(math.pi)
    out = (f'<path d="M0 90C60 62 140 62 210 78L186 -4L-186 -4L-210 78C-140 62 -60 62 0 90Z" fill="{t["b"]}"/>'
           f'<g transform="translate(0 6)" fill="{t["muted"]}"><path d="{left}"/><path d="{right}"/></g>'
           f'<path d="{left}" fill="{t["paper"]}"/><path d="{right}" fill="{t["paper"]}"/>')
    if lines:
        for i in range(4):
            y, k = 2 + i * 15, 1 + i * .035
            for sign in (-1, 1):
                end = 150 if i < 3 else 96
                out += stroke(f"M{sign * 22 * k:.0f} {y - 6}C{sign * 60 * k:.0f} {y - 20} {sign * 110 * k:.0f} {y - 20} "
                              f"{sign * end * k:.0f} {y - 10}", t["muted"], 3.5)
    out += stroke("M0 2V78", t["muted"], 2)
    steps = [page(math.pi * i / 16) for i in range(17)]
    for start in (.13, 0):  # the follower is drawn first, so it lies under the leading page
        times = [start + .34 * (.5 - .5 * math.cos(math.pi * i / 16)) for i in range(17)]
        out += (f'<path class="turn" d="{steps[0]}" fill="{t["paper"]}" stroke="{t["muted"]}" stroke-width="1.5" opacity="0">'
                f'<animate attributeName="d" dur="{seconds}s" repeatCount="indefinite" values="{";".join([steps[0]] + steps + steps[-1:])}" '
                f'keyTimes="0;{";".join(f"{x:.4f}" for x in times)};1"/>'
                f'<animate attributeName="opacity" dur="{seconds}s" repeatCount="indefinite" values="0;0;1;1;0;0" '
                f'keyTimes="0;{start + .001:.3f};{start + .02:.3f};{start + .35:.3f};{start + .42:.3f};1"/></path>')
    return out


# ---------------------------------------------------------------- hero: a model predicting the next words

PHRASES = ["agentic RAG systems", "async AI services", "tools that read code"]
LOOP = 13.5  # three predictions of 4.5 seconds


def during(name, k, frames, rest):
    """Keyframes for prediction k. frames = [(second, css)]; outside its turn the element is at rest."""
    start = k * LOOP / len(PHRASES)
    out = "".join(f"{(start + s) / LOOP * 100:.2f}%{{{css}}}" for s, css in frames)
    first = "" if start + frames[0][0] == 0 else f"0%{{{rest}}}"
    return f"@keyframes {name}{{{first}{out}100%{{{rest}}}}}"


def model_scene(t):
    """Signals cross a small network, three candidates are scored, the best one wins. 520 x 340."""
    layers = [(34, 3), (112, 5), (190, 5), (268, 3)]
    nodes = [[(x, 192 + (i - (n - 1) / 2) * (46 if n == 5 else 82)) for i in range(n)] for x, n in layers]
    chains = [(1, 1, 2, 0), (0, 3, 1, 1), (2, 2, 4, 2)]
    scores = [(1, .42, .3), (.36, 1, .5), (.28, .46, 1)]
    beat = LOOP / len(PHRASES)
    body = rect(0, 0, 520, 340, t["panel"], 18) + text(26, 42, "Predicting the next words", 19, t["muted"])
    css = (f".sig{{opacity:0;animation:{beat}s linear infinite}}.nd{{transform-origin:center;animation:{beat}s ease-in-out infinite}}"
           f".ch{{stroke-dasharray:1 1.2;animation:{LOOP}s linear infinite}}.br{{transform-origin:left;animation:{LOOP}s {EASE} infinite}}.win{{animation:{LOOP}s infinite}}")
    edges = [(l, a, b) for l in range(3) for a in range(len(nodes[l])) for b in range(len(nodes[l + 1]))]
    line = lambda p, q: f"M{p[0]} {p[1]:g}L{q[0]} {q[1]:g}"
    body += f'<path d="{"".join(line(nodes[l][a], nodes[l + 1][b]) for l, a, b in edges)}" fill="none" stroke="{t["line"]}" stroke-width="1.6"/>'
    # many small signals per gap, sweeping left to right
    pick = random.Random(4)
    for l in range(3):
        for i, (_, a, b) in enumerate(pick.sample([e for e in edges if e[0] == l], 8)):
            (x1, y1), (x2, y2) = nodes[l][a], nodes[l + 1][b]
            s = .15 + l * .42 + i * .035
            p = lambda q: f"{q / beat * 100:.2f}%"
            css += (f".s{l}{i}{{animation-name:s{l}{i}}}@keyframes s{l}{i}{{0%,{p(s)}{{opacity:0;transform:translate({x1}px,{y1:g}px)}}{p(s + .04)}{{opacity:1;transform:translate({x1}px,{y1:g}px)}}"
                    f"{p(s + .42)}{{opacity:1;transform:translate({x2}px,{y2:g}px)}}{p(s + .5)},100%{{opacity:0;transform:translate({x2}px,{y2:g}px)}}}}")
            body += f'<circle class="sig s{l}{i}" r="3.6" fill="{t["c"]}"/>'
    # the path that decided this prediction
    for k, chain in enumerate(chains):
        pts = [nodes[l][n] for l, n in enumerate(chain)]
        d = "M" + "L".join(f"{x} {y:g}" for x, y in pts)
        css += (f".ch{k}{{animation-name:ch{k};stroke-dashoffset:{0 if k == 0 else 1.1}}}"
                + during(f"ch{k}", k, [(0, "stroke-dashoffset:1.1;opacity:1"), (.2, "stroke-dashoffset:1.1;opacity:1"), (1.6, "stroke-dashoffset:0;opacity:1"),
                                       (4, "stroke-dashoffset:0;opacity:1"), (4.3, "stroke-dashoffset:0;opacity:0")], "stroke-dashoffset:1.1;opacity:0"))
        body += f'<path class="ch ch{k}" pathLength="1" d="{d}" fill="none" stroke="{t["a"]}" stroke-width="4" stroke-linejoin="round"/>'
    for l, layer in enumerate(nodes):
        css += (f".y{l}{{animation-name:y{l}}}@keyframes y{l}{{0%,{(.1 + l * .42) / beat * 100:.1f}%,{(.9 + l * .42) / beat * 100:.1f}%,100%{{transform:none}}"
                f"{(.3 + l * .42) / beat * 100:.1f}%{{transform:scale(1.32)}}}}")
        for i, (x, y) in enumerate(layer):
            color = (t["d"], t["c"], t["c"], t["b"])[l]
            body += f'<circle class="fb nd y{l}" style="animation-delay:{i * .05:.2f}s" cx="{x}" cy="{y:g}" r="{11 if len(layer) == 3 else 9}" fill="{color}" stroke="{t["panel"]}" stroke-width="3"/>'
    # candidates and their scores
    for r, phrase in enumerate(PHRASES):
        y = nodes[3][r][1]
        body += text(296, f"{y - 6:g}", phrase, 19, t["muted"]) + rect(296, y + 5, 198, 9, t["line"], 4.5)
        frames = []
        for k in range(len(PHRASES)):
            s = k * beat
            frames += [(s + 1.35, .04), (s + 2.05, scores[k][r]), (s + 4.1, scores[k][r]), (s + 4.45, .04)]
        css += (f".b{r}{{animation-name:b{r};transform:scaleX({scores[0][r]})}}@keyframes b{r}{{0%{{transform:scaleX(.04)}}"
                + "".join(f"{s / LOOP * 100:.2f}%{{transform:scaleX({v})}}" for s, v in frames) + "100%{transform:scaleX(.04)}}")
        body += f'<rect class="fb br b{r}" x="296" y="{y + 5:g}" width="198" height="9" rx="4.5" fill="{t["c"]}"/>'
        css += (f".v{r}{{opacity:{int(r == 0)};animation-name:v{r}}}"
                + during(f"v{r}", r, [(0, "opacity:0"), (1.9, "opacity:0"), (2.1, "opacity:1"), (4.1, "opacity:1"), (4.35, "opacity:0")], "opacity:0"))
        body += f'<g class="win v{r}">{text(296, f"{y - 6:g}", phrase, 19, t["paper"])}{rect(296, y + 5, 198, 9, t["a"], 4.5)}</g>'
    return css, body


def streamed(t, x, y, size):
    """The winning words arrive one token at a time, then make room for the next prediction."""
    css, out = f".tk{{animation:{LOOP}s infinite}}", ""
    for k, phrase in enumerate(PHRASES):
        spans = ""
        for i, word in enumerate(phrase.split()):
            at_ = 2.15 + i * .22
            name = f"w{k}{i}"
            css += (f".{name}{{opacity:{int(k == 0)};animation-name:{name}}}"
                    + during(name, k, [(0, "opacity:0"), (at_, "opacity:0"), (at_ + .18, "opacity:1"), (4.15, "opacity:1"), (4.4, "opacity:0")], "opacity:0"))
            spans += f'<tspan class="tk {name}">{" " if i else ""}{word}</tspan>'
        out += f'<text x="{x}" y="{y}" class="display" font-size="{size}" fill="{t["a"]}" xml:space="preserve">{spans}</text>'
    # three waiting dots while the model is thinking
    beat = LOOP / len(PHRASES)
    css += (f".dt{{opacity:0;animation:dt {beat}s infinite}}@keyframes dt{{0%,3%{{opacity:0}}8%{{opacity:1}}14%{{opacity:.25}}20%{{opacity:1}}26%{{opacity:.25}}"
            f"32%{{opacity:1}}44%{{opacity:1}}47%,100%{{opacity:0}}}}")
    for i in range(3):
        out += f'<circle class="dt" style="animation-delay:{i * .1:.1f}s" cx="{x + 8 + i * 20}" cy="{y - size * .3:g}" r="5.5" fill="{t["a"]}"/>'
    return css, out


def hero(t):
    label = "Yash Sharma. Software engineer, AI and generative AI. Yash builds agentic RAG systems, async AI services and tools that read code."
    scene_css, scene = model_scene(t)
    rise = (f".in{{animation:in .5s {EASE} backwards}}.d1{{animation-delay:.12s}}.d2{{animation-delay:.2s}}.d3{{animation-delay:.28s}}"
            f".up{{animation:up .8s {EASE} backwards}}@keyframes up{{from{{transform:translateY(110px)}}}}"
            "@keyframes in{from{opacity:0;transform:translateY(12px)}}")
    files = {}
    for filename, w, h, (x, y, name, role, lead, big), place in (
            ("hero.svg", 1200, 440, (56, 150, 88, 29, 26, 42), (632, 50)),
            ("hero-mobile.svg", 600, 716, (36, 112, 82, 28, 27, 44), (40, 340))):
        css, words = streamed(t, x + 4, y + (184 if w == 1200 else 170), big)
        body = (f'<clipPath id="name"><rect y="{y - name}" width="{w}" height="{name + 26}"/></clipPath>'
                f'<g clip-path="url(#name)"><g class="up">{text(x, y, "Yash Sharma", name, t["paper"], "display", TIGHT)}</g></g>'
                f'<g class="in d1">{text(x + 4, y + 52, "Software engineer, AI and generative AI", role, t["paper"])}</g>'
                f'<g class="in d2">{text(x + 4, y + (134 if w == 1200 else 118), "Yash builds", lead, t["muted"])}</g>{words}'
                + at(*place, f'<g class="in d3">{scene}</g>'))
        files[filename] = svg(w, h, label, scene_css + css + rise, body, ("display", "sans"), t, 24)
    return files


# ---------------------------------------------------------------- about: the same facts as code

def about(t):
    K, N, V, D = t["b"], t["paper"], t["c"], t["muted"]
    code = [
        [("class ", K), ("Yash", t["a"]), ("(Engineer):", N)],
        [("    studies ", N), (" = ", D), ('"B.Tech CSE, 2023-2027"', V)],
        [("    interned", N), (" = ", D), ('"Tridevum Technology"', V)],
        [("    building", N), (" = ", D), ('["PrepMind", "CODEREVEAL"]', V)],
        [("    co_wrote", N), (" = ", D), ('"Code in Python, Think in AI"', V)],
        [("", N)],
        [("    def ", K), ("open_to", t["a"]), ("(self):", N)],
        [("        return ", K), ('["Software", "AI", "GenAI"]', V)],
    ]
    files, dur = {}, 16
    for filename, w, size, step, side in (("about.svg", 900, 19, 33, True), ("about-mobile.svg", 520, 17, 33, False)):
        cw, x0, y0 = size * .6, 62 if side else 44, 92
        h = y0 + len(code) * step + (12 if side else 112)
        css = f".cv{{animation:{dur}s infinite}}.ct{{animation:{dur}s steps(1) infinite}}"
        body = rect(0, 0, w, 50, t["panel"])
        for i, c in enumerate((t["b"], t["a"], t["c"])):
            body += f'<circle cx="{26 + i * 20}" cy="25" r="6" fill="{c}"/>'
        body += text(98, 31, "about_yash.py", 17, t["muted"], "mono")
        clock = .5
        for i, parts in enumerate(code):
            y, n = y0 + i * step, sum(len(s) for s, _ in parts)
            typed = n * .028
            if n:
                width = n * cw
                a, b = clock / dur * 100, (clock + typed) / dur * 100
                css += (f".c{i}{{transform:translateX({width:.0f}px);animation-name:c{i}}}@keyframes c{i}{{0%,{a:.2f}%{{transform:none;animation-timing-function:steps({n})}}"
                        f"{b:.2f}%,97%{{transform:translateX({width:.0f}px);opacity:1}}98%{{transform:translateX({width:.0f}px);opacity:0}}98.1%{{transform:none;opacity:0}}100%{{transform:none;opacity:1}}}}")
                spans = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in parts)
                body += (f'<clipPath id="ln{i}">{rect(x0 - 2, y - step + 9, width + cw, step, "#000")}</clipPath><g clip-path="url(#ln{i})">'
                         f'<text x="{x0}" y="{y}" class="mono" font-size="{size}" xml:space="preserve" textLength="{width:.0f}">{spans}</text>'
                         f'<g class="cv c{i}">{rect(x0, y - step + 9, width + cw * 2, step, t["ground"])}{rect(x0 + 1, y - size + 1, 3, size + 5, t["a"], 1, f'class="ct t{i}"')}</g></g>')
                # one caret on screen: it shows only on the line being typed and stays on the last one
                last = i + 1 == len(code)
                gone = "97%" if last else f"{(clock + typed + .18) / dur * 100:.2f}%"
                css += (f".t{i}{{opacity:{int(last)};animation-name:t{i}}}@keyframes t{i}{{0%{{opacity:{int(i == 0)}}}{a:.2f}%{{opacity:1}}{gone},100%{{opacity:0}}}}")
            body += text(x0 - 18, y, str(i + 1), size - 4, t["muted"], "mono", 'text-anchor="end" opacity=".6"')
            clock += typed + .18
        # running it
        a = clock + .4
        ox, oy = (618, 92) if side else (28, y0 + len(code) * step + 8)
        pc = lambda s: f"{s / dur * 100:.2f}%"
        css += (f".out{{animation:out {dur}s {EASE} infinite}}@keyframes out{{0%,{pc(a)}{{opacity:0;transform:translateY(12px)}}{pc(a + .5)},96%{{opacity:1;transform:none}}98%,100%{{opacity:0;transform:none}}}}"
                f".yes{{animation:yes {dur}s {EASE} infinite}}@keyframes yes{{0%,{pc(a + .9)}{{opacity:0;transform:translateY(8px)}}{pc(a + 1.3)},96%{{opacity:1;transform:none}}98%,100%{{opacity:0}}}}")
        out = rect(ox, oy - 24, 250 if side else 464, 118 if side else 88, t["panel"], 12)
        out += text(ox + 20, oy + 10, ">>> Yash().open_to()", 17, t["paper"], "mono")
        if side:
            out += '<g class="yes">' + "".join(text(ox + 20, oy + 42 + i * 26, s, 17, t["c"], "mono") for i, s in enumerate(("['Software',", " 'AI', 'GenAI']"))) + "</g>"
        else:
            out += f'<g class="yes">{text(ox + 20, oy + 42, "[" + repr("Software") + ", " + repr("AI") + ", " + repr("GenAI") + "]", 17, t["c"], "mono")}</g>'
        body += f'<g class="out">{out}</g>'
        files[filename] = svg(w, h, "Yash as a Python class. Studies B.Tech CSE, 2023 to 2027. Interned at Tridevum Technology. Building PrepMind and CODEREVEAL. "
                              "Co-wrote Code in Python, Think in AI. Open to software, AI and GenAI roles.", css, body, ("mono",), t)
    return files


# ---------------------------------------------------------------- links

def buttons(t):
    icons = {
        "portfolio": ("Portfolio", "M3 5h18v14H3zM3 9.5h18M6.5 7.3h.01"),
        "repos": ("Repositories", "M5 4h13v16H7a2 2 0 0 1-2-2zM5 18a2 2 0 0 1 2-2h11M9 8h5"),
        "linkedin": ("LinkedIn", "M8 11v6M8 7.5v.01M12 17v-6M12 13.5c0-3.4 5-3.4 5 0V17M4 3.5h16v17H4z"),
        "email": ("Email", "M3 5.5h18v13H3zM3.5 6l8.5 7 8.5-7"),
    }
    files = {}
    for i, (key, (label, d)) in enumerate(icons.items()):
        color = t["acdb"[i]]
        css = (f".s{{transform:scaleX(.16);animation:s 6s {EASE} {i * .35:.2f}s infinite}}"
               "@keyframes s{0%,8%{transform:scaleX(.16)}26%,62%{transform:scaleX(1)}82%,100%{transform:scaleX(.16)}}")
        body = (f'<rect class="s" y="52" width="200" height="4" fill="{color}"/>'
                + at(18, 16, stroke(d, color, 1.8)) + text(54, 35, label, 19, t["paper"]))
        files[f"btn-{key}.svg"] = svg(200, 56, label, css, body, ("sans",), t, 10)
    return files


# ---------------------------------------------------------------- section headings

def headings(t):
    P, L = t["paper"], t["line"]
    scenes = {}
    scenes["about"] = ("About",
        "".join(f'<path class="w" style="animation-delay:{i * .5}s" pathLength="1" d="M0 {14 + i * 16}H{w}" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
                for i, (w, c) in enumerate([(150, P), (118, t["a"]), (136, P), (70, t["c"])])),
        ".w{stroke-dasharray:1 1.2;animation:w 7s ease-in-out infinite}@keyframes w{0%{stroke-dashoffset:1.1}22%,80%{stroke-dashoffset:0}100%{stroke-dashoffset:-1.1}}")
    lanes = "".join(rect(0, 14 + i * 23, 160, 3, L, 1.5) + f'<circle class="r" style="animation-duration:{s}s;animation-delay:-{i * .7}s" cy="{15.5 + i * 23}" cx="150" r="7" fill="{c}"/>'
                    for i, (s, c) in enumerate([(3.2, t["a"]), (4.6, t["c"]), (3.8, t["b"])]))
    scenes["experience"] = ("Experience", lanes, f".r{{animation:r 4s {EASE} infinite}}@keyframes r{{0%{{transform:translateX(-142px)}}70%,100%{{transform:none}}}}")
    slab = lambda c: f'<path d="M0 0L60 -20L120 0L60 20Z" fill="{c}"/>'
    scenes["stack"] = ("Tech stack", at(32, 14, "".join(f'<g class="k k{i}">{at(0, 56 - i * 14, slab(c))}</g>' for i, c in enumerate([t["d"], t["c"], t["b"], t["a"]])), .78),
        "".join(f".k{i}{{animation:k{i} 5s {EASE} {i * .08}s infinite}}@keyframes k{i}{{0%,20%,80%,100%{{transform:none}}35%,65%{{transform:translateY({(1.5 - i) * 5:g}px)}}}}" for i in range(4)))
    tiles = [(40, 8, t["a"]), (76, 8, P), (112, 8, t["c"]), (40, 44, t["d"]), (76, 44, t["b"]), (112, 44, P)]
    scenes["projects"] = ("Projects", "".join(f'<rect class="fb g" style="animation-delay:{i * .12:.2f}s" x="{x}" y="{y}" width="30" height="30" rx="6" fill="{c}"/>' for i, (x, y, c) in enumerate(tiles)),
        f".g{{transform-origin:center;animation:g 5s {EASE} infinite}}@keyframes g{{0%,10%,90%,100%{{transform:none}}30%{{transform:rotate(90deg) scale(.72)}}50%{{transform:rotate(180deg)}}}}")
    scenes["publications"] = ("Publications", at(80, 38, open_book(t, 4.5), .4), "")
    bars = [18, 34, 26, 52, 40, 62, 48, 30]
    scenes["activity"] = ("GitHub activity", "".join(f'<rect class="fb v" style="animation-delay:{i * .1:.1f}s" x="{i * 20}" y="{76 - h}" width="13" height="{h}" rx="3" fill="{t["acbd"[i % 4]]}"/>' for i, h in enumerate(bars)),
        ".v{transform-origin:bottom;animation:v 3.6s ease-in-out infinite}@keyframes v{50%{transform:scaleY(.45)}}")
    line = f".u{{transform:scaleX(.12);animation:u 7s {EASE} infinite}}@keyframes u{{0%,6%{{transform:scaleX(.12)}}26%,70%{{transform:none}}90%,100%{{transform:scaleX(.12)}}}}"
    return {f"h-{k}.svg": svg(900, 88, name, css + line,
                              text(32, 52, name, 38, P, "display") + at(33, 66, f'<rect class="u" width="{len(name) * 18.5:.0f}" height="4" rx="2" fill="{t["acbd"[i % 4]]}"/>')
                              + at(706, 2, art), ("display",), t, 14)
            for i, (k, (name, art, css)) in enumerate(scenes.items())}


# ---------------------------------------------------------------- RAG pipeline

def pipeline(t):
    P, A = t["paper"], t["a"]
    sheet = lambda dx, dy, c: rect(-20 + dx, -26 + dy, 40, 52, c, 4)
    icons = [
        ("Query", "A question comes in", stroke("M9 9L24 24", P, 6) + f'<circle cx="-5" cy="-5" r="19" fill="none" stroke="{P}" stroke-width="5"/>'),
        ("Retrieve", "Pull candidate pages", f'<g class="f0">{sheet(-12, 6, t["d"])}</g>{sheet(0, 0, t["c"])}<g class="f2">{sheet(12, -6, P)}</g>'),
        ("Grade", "Keep what is relevant", sheet(0, 0, P) + stroke("M-10 1L-2 9L11 -8", t["ground"], 5, 'class="ok" pathLength="1"')
         + stroke("M-9 -9L9 9M9 -9L-9 9", "#A8432F", 5, 'class="no"')),
        ("Generate", "Write from the evidence", "".join(stroke(f"M-26 {-18 + i * 12}H{x}", t["line"], 5) for i, x in enumerate((26, 14, 22, 2))) + "".join(stroke(f"M-26 {-18 + i * 12}H{x}", c, 5, f'class="g{i}" pathLength="1"') for i, (x, c) in enumerate([(26, P), (14, A), (22, P), (2, P)]))),
        ("Cite", "Point to the page", sheet(0, 0, P) + '<g class="hi">' + rect(-13, -4, 26, 9, A, 2) + "</g>" + "".join(rect(-13, y, w, 4, t["muted"], 2) for y, w in ((-16, 26), (12, 18)))),
    ]
    stops = [0, 1, 2, 1, 2, 3, 4]  # grade sends the search back once, then it passes
    n, dur = len(stops), 11.2
    seg = 100 / n
    # what each icon does while its step is running; every element rests in its finished state
    at_step = lambda k: k * seg
    inner = f".f0,.f2,.ok,.no,.g0,.g1,.g2,.g3,.hi{{animation:{dur}s {EASE} infinite}}.ok,.g0,.g1,.g2,.g3{{stroke-dasharray:1 1.3}}.no{{opacity:0}}"
    for cls, off in (("f0", "translate(12px,-6px)"), ("f2", "translate(-12px,6px)")):
        inner += (f".{cls}{{animation-name:{cls}}}@keyframes {cls}{{0%,{at_step(1):.1f}%,{at_step(2):.1f}%,{at_step(3):.1f}%{{transform:{off}}}"
                  f"{at_step(1.45):.1f}%,{at_step(1.8):.1f}%,{at_step(3.45):.1f}%,96%{{transform:none}}100%{{transform:{off}}}}}")
    inner += (f".no{{animation-name:no}}@keyframes no{{0%,{at_step(2.1):.1f}%{{opacity:0;transform:scale(.4)}}{at_step(2.3):.1f}%,{at_step(3.4):.1f}%{{opacity:1;transform:none}}{at_step(3.6):.1f}%,100%{{opacity:0;transform:none}}}}"
              f".ok{{animation-name:ok}}@keyframes ok{{0%,{at_step(4.1):.1f}%{{stroke-dashoffset:1.15}}{at_step(4.5):.1f}%,97%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:1.15}}}}"
              f".hi{{animation-name:hi}}@keyframes hi{{0%,{at_step(6.1):.1f}%{{transform:scaleX(0)}}{at_step(6.5):.1f}%,97%{{transform:none}}100%{{transform:scaleX(0)}}}}")
    for i in range(4):
        inner += f".g{i}{{animation-name:g{i}}}@keyframes g{i}{{0%,{at_step(5 + i * .13):.1f}%{{stroke-dashoffset:1.15}}{at_step(5.35 + i * .13):.1f}%,97%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:1.15}}}}"
    files = {}
    for filename, w, h, vertical in (("rag-pipeline.svg", 900, 250, 0), ("rag-pipeline-mobile.svg", 520, 720, 1)):
        pos = [(92, 92 + i * 134) if vertical else (90 + i * 180, 130) for i in range(5)]
        (x1, y1), (x2, y2) = pos[1], pos[2]
        back = f"M{x2 + 54} {y2}C{x2 + 120} {y2} {x1 + 120} {y1} {x1 + 54} {y1}" if vertical else f"M{x2} {y2 - 54}C{x2} {y2 - 104} {x1} {y1 - 104} {x1} {y1 - 54}"
        css = inner + (f".back{{stroke-dasharray:2 10;animation:back 1.2s linear infinite}}@keyframes back{{to{{stroke-dashoffset:-24}}}}"
               f".tile{{animation:{dur}s ease-in-out infinite}}.pk{{opacity:0;animation:pk {dur}s ease-in-out infinite}}"
               f".again{{opacity:.75;animation:again {dur}s ease-in-out infinite}}@keyframes again{{0%,{2.7 * seg:.1f}%,{4.2 * seg:.1f}%,100%{{opacity:.75}}{3 * seg:.1f}%,{3.8 * seg:.1f}%{{opacity:1}}}}")
        body = stroke(f"M{pos[0][0]} {pos[0][1]}L{pos[4][0]} {pos[4][1]}", t["line"], 5)
        # the packet: moves tile to tile on the track, along the arc when it is sent back
        frames = []
        for k, s in enumerate(stops):
            x, y = pos[s]
            frames.append((k * seg, x, y, 1))
            frames.append(((k + .62) * seg, x, y, 1))
            if k + 1 < n and stops[k + 1] < s:
                for f in range(1, 8):
                    u = f / 8
                    ends = ((x2 + 54, y2), (x2 + 120, y2), (x1 + 120, y1), (x1 + 54, y1)) if vertical else ((x2, y2 - 54), (x2, y2 - 104), (x1, y1 - 104), (x1, y1 - 54))
                    bx, by = (sum(c * p[q] for c, p in zip(((1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3), ends)) for q in (0, 1))
                    frames.append(((k + .62 + .38 * u) * seg, bx, by, 1))
        frames.append((100, *pos[4], 0))
        css += "@keyframes pk{" + "".join(f"{p:.2f}%{{transform:translate({x:.0f}px,{y:.0f}px);opacity:{o};animation-timing-function:linear}}" for p, x, y, o in frames) + "}"
        body += stroke(back, t["b"], 4, 'class="back"')
        body += "".join(f'<circle class="pk" style="animation-delay:{lag}s" r="{size}" fill="{A}" fill-opacity="{fade}"/>'
                        for lag, size, fade in ((.14, 5, .35), (.07, 8, .6), (0, 11, 1)))
        for i, ((x, y), (name, note, icon)) in enumerate(zip(pos, icons)):
            on = [k for k, s in enumerate(stops) if s == i]
            keys = {0: 0, 100: 0}
            for k in on:
                keys |= {max(k * seg - 1, 0): 0, k * seg + 2: 1, (k + .6) * seg: 1, min((k + .6) * seg + 5, 100): 0}
            css += f".t{i}{{animation-name:t{i}}}@keyframes t{i}{{" + "".join(
                f"{p:.2f}%{{stroke:{A if v else t['line']}}}" for p, v in sorted(keys.items())) + "}"
            css += (f".i{i}{{animation:i{i} {dur}s {EASE} infinite}}@keyframes i{i}{{" + "".join(
                f"{p:.2f}%{{transform:{'scale(1.12)' if v else 'none'}}}" for p, v in sorted(keys.items())) + "}")
            pulse = "".join(f"{max(k * seg - .1, 0):.2f}%{{opacity:0;transform:none}}{k * seg + 1:.2f}%{{opacity:.9;transform:none}}{k * seg + 9:.2f}%{{opacity:0;transform:scale(1.24)}}" for k in on)
            css += f".r{i}{{opacity:0;transform-origin:center;animation:r{i} {dur}s ease-out infinite}}@keyframes r{i}{{{pulse}100%{{opacity:0;transform:none}}}}"
            body += f'<rect class="fb r{i}" x="{x - 52}" y="{y - 52}" width="104" height="104" rx="16" fill="none" stroke="{A}" stroke-width="3"/>'
            body += f'<rect class="tile t{i}" x="{x - 52}" y="{y - 52}" width="104" height="104" rx="16" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="4"/>'
            body += at(x, y, f'<g class="i{i}">{icon}</g>')
            body += (text(172, y + 0, name, 32, P) + text(172, y + 32, note, 22, t["muted"])) if vertical and i not in (1, 2) else ""
            if vertical and i in (1, 2):
                body += text(218, y, name, 32, P) + text(218, y + 32, note, 22, t["muted"])
            if not vertical:
                body += text(x, y + 88, name, 22, P, "sans", MIDDLE)
        if vertical:
            body += f'<g class="again">{text(218, (y1 + y2) // 2 + 14, "Not relevant? Search again", 21, t["b"])}</g>'
        else:
            body += f'<g class="again">{text((x1 + x2) // 2, 26, "Not relevant? Search again", 19, t["b"], "sans", MIDDLE)}</g>'
        caption = text(36, 56, "How my RAG pipeline answers a question", 30 if not vertical else 22, P, "display")
        files[filename] = svg(w, h + 72, "How my RAG pipeline answers a question: query, retrieve, grade, generate, cite. Pages graded as not relevant trigger another search.", css, caption + at(0, 72, body), ("display", "sans"), t)
    return files


# ---------------------------------------------------------------- tech stack bookshelf

def bookshelf(t):
    layers = [
        ("a", "Languages", ["Python", "SQL", "Java", "C++", "Bash"]),
        ("c", "Machine learning", ["PyTorch", "Scikit-Learn", "NumPy", "Pandas", "OpenCV", "Pydantic"]),
        ("d", "GenAI and agents", ["LangChain", "LangGraph", "LlamaIndex", "FastAPI", "Streamlit", "Gradio"]),
        ("b", "Data and vector search", ["pgvector", "ChromaDB", "FAISS", "Pinecone", "PostgreSQL", "MySQL"]),
        ("paper", "DevOps and cloud", ["Docker", "Git", "Postman", "Linux", "OCI"]),
    ]
    books = [(name, t[c]) for c, _, names in layers for name in names]
    files = {}
    for filename, w, rows, size in (("stack.svg", 900, 2, 21), ("stack-mobile.svg", 520, 4, 24)):
        per, tall, pad = math.ceil(len(books) / rows), 228 if size == 21 else 250, 34
        css = (f".bk{{animation:bk 9s {EASE} infinite}}@keyframes bk{{0%,17%,100%{{transform:none}}4%{{transform:translateY(-20px)}}8%{{transform:translateY(-20px) rotate(-2.6deg)}}12%{{transform:translateY(3px)}}14.5%{{transform:translateY(-3px)}}}}"
               ".bk{transform-origin:bottom}")
        body = ""
        for r in range(rows):
            row = books[r * per:(r + 1) * per]
            base = (r + 1) * tall - 8
            weights = [1 + (i * 7 + r * 3) % 4 * .12 for i in range(len(row))]
            unit = (w - 2 * pad - 5 * (len(row) - 1)) / sum(weights)
            x = pad
            for i, (name, color) in enumerate(row):
                bw = weights[i] * unit
                bh = min(max(len(name) * size * .56 + 52, 134) + (i * 5 + r) % 4 * 8, tall - 34)
                mid = x + bw / 2
                spine = rect(x, base - bh, bw, bh, color, 4)
                spine += rect(x, base - bh + 11, bw, 3, t["ground"]) + rect(x, base - 15, bw, 3, t["ground"])
                spine += (f'<text transform="translate({mid + size * .34:.1f} {base - 26:.0f}) rotate(-90)" class="sans" '
                          f'font-size="{size}" fill="{t["ground"]}">{name}</text>')
                body += f'<g class="fb bk" style="animation-delay:{(r * per + i) * .3 - 9:.1f}s">{spine}</g>'
                x += bw + 5
            body += rect(pad - 14, base, w - 2 * pad + 28, 9, t["line"], 3)
        x, y = pad - 8, rows * tall + 38
        for c, layer, _ in layers:
            wide = 24 + len(layer) * (8 if rows == 2 else 11.6) + 12
            if x + wide > w - 16:
                x, y = pad - 8, y + 36
            body += rect(x, y - 12, 14, 14, t[c], 3) + text(round(x + 22), y, layer, 16 if rows == 2 else 21, t["paper"])
            x += wide
        files[filename] = svg(w, y + 26, "Tech stack drawn as books on a shelf: " + ", ".join(n for n, _ in books), css, body, ("sans",), t)
    return files


# ---------------------------------------------------------------- projects

def project(t, title, line, scene, css):
    css += f".go{{animation:go 3s {EASE} infinite}}@keyframes go{{0%,55%,100%{{transform:none}}75%{{transform:translateX(7px)}}}}"
    body = text(36, 82, title, 46, t["paper"], "display") + text(38, 124, line, 23, t["muted"])
    body += text(38, 184, "Open repository", 21, t["a"]) + f'<g class="go">{stroke("M200 177H222M214 169L222 177L214 185", t["a"], 2.8)}</g>'
    return svg(900, 224, f"{title}. {line}. Open repository", css, body + scene, ("display", "sans"), t)


def projects(t):
    P, L, files = t["paper"], t["line"], {}
    # PrepMind: twenty daily questions fill in while the source passage is highlighted
    scene, css = "", (".c{transform-origin:center;animation:c 8s infinite}"
                      ".hl{transform-origin:left;animation:hl 8s ease-in-out infinite}@keyframes hl{0%,8%{transform:scaleX(0)}30%,88%{transform:scaleX(1)}100%{transform:scaleX(0)}}")
    for i in range(20):
        x, y = 530 + i % 5 * 32, 48 + i // 5 * 34
        color = t["b"] if i in (6, 13) else t["c"]
        a = 6 + i * 3
        css += f".c{i}{{animation-name:c{i}}}@keyframes c{i}{{0%,{a}%{{fill:{L};transform:none}}{a + 1.5}%{{fill:{color};transform:scale(.62)}}{a + 4}%{{fill:{color};transform:scale(1.14)}}{a + 6}%,93%{{fill:{color};transform:none}}98%,100%{{fill:{L};transform:none}}}}"
        scene += f'<rect class="fb c c{i}" x="{x}" y="{y}" width="24" height="24" rx="6" fill="{color}"/>'
    scene += rect(724, 30, 136, 166, P, 6)
    for i, w in enumerate((100, 84, 100, 92, 60, 100, 72)):
        if i in (2, 3):
            scene += f'<rect class="fb hl" style="animation-delay:{(i - 2) * .3}s" x="738" y="{44 + i * 20}" width="{w + 8}" height="16" rx="3" fill="{t["a"]}"/>'
        scene += rect(742, 49 + i * 20, w, 5, t["ground"] if i in (2, 3) else t["muted"], 2.5)
    files["project-prepmind.svg"] = project(t, "PrepMind AI", "Agentic IIT-JEE prep platform", scene, css)
    # CODEREVEAL: a scan reads the file, and each definition it finds joins the graph
    css = (".sn{transform:translateY(138px);animation:sn 8s ease-in-out infinite}@keyframes sn{0%,6%{transform:none;opacity:1}46%,90%{transform:translateY(138px);opacity:1}95%{opacity:0;transform:translateY(138px)}96%{opacity:0;transform:none}100%{opacity:1;transform:none}}"
           ".eg{stroke-dasharray:1 1.2;animation:8s ease-in-out infinite}.nd{transform-origin:center;animation:8s infinite}")
    scene = rect(500, 26, 134, 172, P, 8)
    for i, (dx, w) in enumerate(((0, 76), (14, 62), (14, 84), (0, 58), (14, 78), (28, 48), (0, 70), (14, 60))):
        scene += rect(516 + dx, 44 + i * 19, w, 6, t["b"] if dx == 0 else t["muted"], 3)
    nodes = [(700, 112, 15, t["a"]), (766, 54, 12, t["c"]), (772, 150, 12, t["d"]), (838, 38, 9, t["c"]), (846, 98, 10, P), (842, 176, 9, t["d"])]
    links = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 4), (2, 5)]
    for i, (a, b) in enumerate(links):
        s = 14 + i * 6
        css += f".eg{i}{{animation-name:eg{i}}}@keyframes eg{i}{{0%,{s}%{{stroke-dashoffset:1.1}}{s + 9}%,92%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-1.1}}}}"
        scene += f'<path class="eg eg{i}" pathLength="1" d="M{nodes[a][0]} {nodes[a][1]}L{nodes[b][0]} {nodes[b][1]}" stroke="{t["muted"]}" stroke-width="3.5"/>'
    for i, (x, y, r, c) in enumerate(nodes):
        s = 8 + i * 8
        css += f".nd{i}{{animation-name:nd{i}}}@keyframes nd{i}{{0%,{s}%{{transform:scale(0);animation-timing-function:{EASE}}}{s + 8}%,93%{{transform:none}}100%{{transform:scale(0)}}}}"
        scene += f'<circle class="fb nd nd{i}" cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
    for k, (a, b) in enumerate(links):
        s = 58 + (k // 2) * 9
        (ax, ay, *_), (bx, by, *_) = nodes[a], nodes[b]
        css += f".sg{k}{{opacity:0;animation:sg{k} 8s ease-in-out infinite}}@keyframes sg{k}{{0%,{s}%{{opacity:0;transform:translate({ax}px,{ay}px)}}{s + 1}%{{opacity:1;transform:translate({ax}px,{ay}px)}}{s + 9}%{{opacity:1;transform:translate({bx}px,{by}px)}}{s + 10}%,100%{{opacity:0;transform:translate({bx}px,{by}px)}}}}"
        scene += f'<circle class="sg{k}" r="5.5" fill="{P}" stroke="{t["ground"]}" stroke-width="2"/>'
    scene += f'<rect class="sn" x="490" y="40" width="154" height="4" rx="2" fill="{t["a"]}"/>'
    files["project-codereveal.svg"] = project(t, "CODEREVEAL", "Makes unfamiliar codebases readable", scene, css)
    return files


# ---------------------------------------------------------------- publications

def publications(t):
    P, G = t["paper"], t["ground"]

    def cover(color, ink, volume, extra=""):
        out = rect(0, 0, 142, 192, color, 6, extra) + rect(13, 0, 3, 192, ink, 0, 'opacity=".35"')
        for i, s in enumerate(("Code in", "Python,", "Think in AI")):
            out += text(28, 44 + i * 24, s, 18, ink, "display")
        return out + text(28, 170, volume, 16, ink)

    css = (f".cv{{animation:cv 7s {EASE} infinite}}@keyframes cv{{0%,12%,88%,100%{{transform:none}}34%,66%{{transform:skewY(-9deg) scaleX(.62)}}}}"
           ".wr{stroke-dasharray:1 1.2;animation:wr 8s ease-in-out infinite}@keyframes wr{0%{stroke-dashoffset:1.1}16%,88%{stroke-dashoffset:0}100%{stroke-dashoffset:-1.1}}"
           ".pen{animation:pen 1.4s ease-in-out infinite}@keyframes pen{50%{transform:translate(9px,-5px)}}"
           ".dr{stroke-dasharray:9 8;animation:dr 2.4s linear infinite}@keyframes dr{to{stroke-dashoffset:-34}}")
    files = {}
    for filename, w, h, spots in (("publications.svg", 900, 260, ((40, 34), (482, 34))),
                                  ("publications-mobile.svg", 520, 500, ((36, 34), (36, 274)))):
        (x1, y1), (x2, y2) = spots
        inside = rect(4, 5, 142, 186, t["muted"], 5) + rect(0, 4, 141, 184, P, 4)
        inside += "".join(rect(62 if i % 2 else 58, 30 + i * 18, 66 - i % 3 * 12, 5, t["muted"], 2.5) for i in range(8))
        body = at(x1, y1, inside + f'<g class="cv">{cover(t["a"], G, "Volume 1")}</g>')
        body += text(x1 + 172, y1 + 82, "Volume 1", 32, P, "display") + text(x1 + 172, y1 + 118, "Published August 2026", 22, t["muted"])
        draft = f'<rect class="dr" width="142" height="192" rx="6" fill="{t["panel"]}" stroke="{t["c"]}" stroke-width="3"/>'
        draft += "".join(f'<path class="wr" style="animation-delay:{i * .55:.2f}s" pathLength="1" d="M22 {34 + i * 21}H{x}" stroke="{P if i else t["c"]}" stroke-width="5" stroke-linecap="round"/>'
                         for i, x in enumerate((84, 118, 108, 120, 96, 74)))
        draft += at(82, 158, f'<g class="pen"><path d="M0 0L6 -16L52 -62L64 -50L18 -4Z" fill="{t["b"]}"/><path d="M0 0L6 -16L18 -4Z" fill="{P}"/></g>')
        body += at(x2, y2, draft)
        body += text(x2 + 172, y2 + 82, "Volume 2", 32, P, "display") + text(x2 + 172, y2 + 118, "Being written now", 22, t["muted"])
        files[filename] = svg(w, h, "Code in Python, Think in AI. Volume 1 was published in August 2026. Volume 2 is being written.", css, body, ("display", "sans"), t)
    return files


def draw_all(t):
    return hero(t) | about(t) | buttons(t) | headings(t) | pipeline(t) | bookshelf(t) | projects(t) | publications(t)
