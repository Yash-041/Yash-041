"""Text cards: real sentences set in the profile's own type and colours.

The text itself never moves, so it stays readable. A marker travels down the rows and
highlighted phrases are underlined one after another, as if someone were reading along.
"""
import json
import re

from art import EASE, FONTS, at, rect, svg, text
from content import BOOK, CARDS, FACTS

WIDTHS = json.loads((FONTS / "widths.json").read_text())


def width(s, size, face="sans"):
    return sum(WIDTHS[face][c] for c in s) * size / 100


def plain(s):
    return s.replace("**", "")


def wrap(s, size, limit, face="sans"):
    """Lines of (word, highlighted) pairs that fit the limit."""
    lines, line, used, space = [], [], 0, width(" ", size, face)
    for n, part in enumerate(re.split(r"\*\*", s)):
        glue = bool(part) and n > 0 and not part[0].isspace()  # punctuation right after a highlight
        for i, word in enumerate(part.split()):
            w = width(word, size, face)
            if i == 0 and glue and n % 2 == 0 and line:
                line.append((word, False, True))
                used += w
                continue
            if line and used + space + w > limit:
                lines.append(line)
                line, used = [], 0
            used += w + (space if line else 0)
            line.append((word, n % 2 == 1, False))
    return lines + [line]


def paragraph(t, x, y, s, size, limit, leading, marks, face="sans", fill="muted"):
    """Draws wrapped text; returns (svg, height) and appends underline rects to marks."""
    out, lines = "", wrap(s, size, limit, face)
    for n, line in enumerate(lines):
        runs, cx = [], x
        for word, strong, glued in line:
            gap = 0 if glued or cx == x else width(" ", size, face)
            if runs and runs[-1][1] == strong:
                runs[-1][0] += (" " if gap else "") + word
            else:
                runs.append([word, strong, cx + gap])
            cx += gap + width(word, size, face)
        ly = y + n * leading
        for run, strong, rx in runs:
            out += text(f"{rx:.1f}", f"{ly:g}", run, size, t["paper"] if strong else t[fill], face,
                        f'textLength="{width(run, size, face):.1f}"' if strong else "")
            if strong:
                marks.append((rx, ly + size * .3, width(run, size, face)))
    return out, len(lines) * leading


def label(card):
    parts = [card.get("title"), card.get("note"), card.get("lead")] + [f"{a}: {plain(b)}" for a, b in card["rows"]]
    if card.get("tags"):
        parts.append("Built with " + ", ".join(card["tags"]) + ".")
    return " ".join(p if p[-1] in ".:" else p + "." for p in parts if p)


def draw_card(t, card, w):
    wide = w == 900
    pad, size, lead, gap = (34, 17, 25, 15) if wide else (28, 21, 30, 22)
    marks, spans, body, y = [], [], "", 0
    if card.get("title"):
        y = 48 if wide else 56
        body += text(pad, y, card["title"], 27 if wide else 30, t["paper"], "display")
        if card.get("note"):
            y += 0
            part, high = paragraph(t, pad, y + 27, card["note"], size, w - 2 * pad, lead, marks)
            body += part
            y += high
        y += 18 if wide else 18
    if card.get("lead"):
        big = 23 if wide else 26
        part, high = paragraph(t, pad, y + (46 if wide else 54), card["lead"], big, w - 2 * pad, big * 1.42, marks, "display", "paper")
        body += part
        y += high + (28 if wide else 36)
    colors = [t["a"], t["c"], t["d"]]
    inset = pad + 22
    for i, (name, words) in enumerate(card["rows"]):
        top = y + gap
        if wide:
            body += text(inset, top + 17, name, 18, colors[i % 3])
            part, high = paragraph(t, 236, top + 17, words, size, w - pad - 236, lead, marks)
        else:
            body += text(inset, top + 17, name, 23, colors[i % 3])
            part, high = paragraph(t, inset, top + 17 + 33, words, size, w - pad - inset, lead, marks)
            high += 33
        body += part
        spans.append((top - 3, high, colors[i % 3]))
        y = top + high
    if card.get("tags"):
        y += 16 if wide else 24
        x = inset
        small, tall = (14, 28) if wide else (18, 34)
        for tag in card["tags"]:
            tw = width(tag, small, "mono") + 22
            if x + tw > w - pad:
                x, y = inset, y + tall + 9
            body += rect(round(x, 1), y, round(tw, 1), tall, t["panel"], 7) + text(round(x + 11, 1), y + tall * .68, tag, small, t["paper"], "mono")
            x += tw + 10
        y += tall
    h = round(y + (24 if wide else 28))

    # the marker rests beside each row in turn; the underlines follow the reading order
    turn, n = 3.4, len(spans)
    dur = turn * n
    y0, h0, _ = spans[0]
    rail = "".join(rect(pad, a, 4, b - 8, t["line"], 2) for a, b, _ in spans)
    css = f".mk{{transform-origin:0 0;animation:mk {dur:g}s {EASE} infinite}}@keyframes mk{{"
    for i, (a, b, color) in enumerate(spans):
        state = f"transform:translateY({a:g}px) scaleY({b - 8:g});fill:{color}"
        css += f"{i / n * 100:.2f}%,{(i + .8) / n * 100:.2f}%{{{state}}}"
    css += f"100%{{transform:translateY({y0:g}px) scaleY({h0 - 8:g});fill:{spans[0][2]}}}}}.mk{{transform:translateY({y0:g}px) scaleY({h0 - 8:g})}}"
    lines = ""
    for i, (x, ly, lw) in enumerate(marks):
        row = next((k for k, (a, b, _) in enumerate(spans) if a <= ly <= a + b + 8), 0)
        before = sum(1 for m in marks[:i] if spans[row][0] <= m[1] <= spans[row][0] + spans[row][1] + 8)
        start = (row + .1 + before * .13) / n * 100
        css += (f".m{i}{{animation:m{i} {dur:g}s {EASE} infinite}}@keyframes m{i}{{0%,{start:.2f}%{{transform:scaleX(0)}}"
                f"{start + 16 / n:.2f}%,95%{{transform:none;opacity:1}}99%{{transform:none;opacity:0}}100%{{transform:scaleX(0);opacity:0}}}}")
        lines += f'<rect class="fb m{i}" x="{x:.1f}" y="{ly:.1f}" width="{lw:.1f}" height="2.5" rx="1.2" fill="{spans[row][2]}"/>'
    body = rail + f'<rect class="mk" x="{pad}" width="4" height="1" fill="{spans[0][2]}"/>' + lines + body
    fonts = ["sans"] + (["display"] if card.get("title") or card.get("lead") else []) + (["mono"] if card.get("tags") else [])
    return svg(w, h, label(card), css, body, fonts, t)


def facts(t, w):
    cols = 4 if w == 900 else 2
    css = f".fc{{animation:fc 8s {EASE} infinite}}@keyframes fc{{0%,3%{{transform:scaleX(0)}}14%,80%{{transform:none}}92%,100%{{transform:scaleX(0)}}}}"
    size = 17 if cols == 4 else 19
    widths = [width(value, size) for _, value in FACTS]
    gap = (w - 72 - sum(widths)) / 3  # equal space between the four facts
    body = ""
    for i, (name, value) in enumerate(FACTS):
        x = 36 + (sum(widths[:i]) + i * gap if cols == 4 else i % 2 * 240)
        y = (30 if cols == 4 else 36) + i // cols * 76
        body += text(round(x), y, name, size - 1, t["acdb"[i]]) + text(round(x), y + 25, value, size, t["paper"])
        body += f'<rect class="fb fc" style="animation-delay:{i * .25}s" x="{x:.0f}" y="{y + 34}" width="{width(value, size):.0f}" height="2.5" rx="1.2" fill="{t["acdb"[i]]}"/>'
    return svg(w, 80 if cols == 4 else 164, ". ".join(f"{a}: {b}" for a, b in FACTS), css, body, ("sans",), t, 14)


def book_label():
    return f"{BOOK['title']}, {BOOK['note']}. " + " ".join(f"{a}, {b.lower()}: {c}" for a, b, c in BOOK["volumes"])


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
    for filename, w, h, spots, zoom, size, room in (
            ("publications.svg", 900, 208, ((30, 32), (462, 32)), .73, 15.5, 274),
            ("publications-mobile.svg", 520, 482, ((26, 28), (26, 256)), .86, 19.5, 324)):
        body = ""
        inside = rect(4, 5, 142, 186, t["muted"], 5) + rect(0, 4, 141, 184, P, 4)
        inside += "".join(rect(62 if i % 2 else 58, 30 + i * 18, 66 - i % 3 * 12, 5, t["muted"], 2.5) for i in range(8))
        draft = f'<rect class="dr" width="142" height="192" rx="6" fill="{t["panel"]}" stroke="{t["c"]}" stroke-width="3"/>'
        draft += "".join(f'<path class="wr" style="animation-delay:{i * .55:.2f}s" pathLength="1" d="M22 {34 + i * 21}H{x}" stroke="{P if i else t["c"]}" stroke-width="5" stroke-linecap="round"/>'
                         for i, x in enumerate((84, 118, 108, 120, 96, 74)))
        draft += at(82, 158, f'<g class="pen"><path d="M0 0L6 -16L52 -62L64 -50L18 -4Z" fill="{t["b"]}"/><path d="M0 0L6 -16L18 -4Z" fill="{P}"/></g>')
        art = (inside + f'<g class="cv">{cover(t["a"], G, "Volume 1")}</g>', draft)
        for i, (x, y) in enumerate(spots):
            name, status, words = BOOK["volumes"][i]
            left = x + 142 * zoom + 24
            body += at(x, y, art[i], zoom) + text(f"{left:g}", y + 20, name, size * 1.55, P, "display")
            body += text(f"{left:g}", y + 20 + size * 1.5, status, size, t["ac"[i]])
            body += paragraph(t, left, y + 20 + size * 3.1, words, size, room, size * 1.42, [])[0]
        files[filename] = svg(w, h, book_label(), css, body, ("display", "sans"), t)
    return files


def draw_all(t):
    files = publications(t) | {"facts.svg": facts(t, 900), "facts-mobile.svg": facts(t, 520)}
    for name, card in CARDS.items():
        files[f"text-{name}.svg"] = draw_card(t, card, 900)
        files[f"text-{name}-mobile.svg"] = draw_card(t, card, 520)
    return files
