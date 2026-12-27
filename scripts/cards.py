"""Text cards: real sentences set in the profile's own type and colours.

The text itself never moves, so it stays readable. A marker travels down the rows and
highlighted phrases are underlined one after another, as if someone were reading along.
"""
import json
import re

from art import EASE, FONTS, rect, svg, text
from content import CARDS, FACTS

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
    pad, size, lead, gap = (40, 20, 31, 26) if wide else (30, 23, 34, 30)
    marks, spans, body, y = [], [], "", 0
    if card.get("title"):
        y = 66
        body += text(pad, y, card["title"], 34 if wide else 32, t["paper"], "display")
        if card.get("note"):
            y += 6
            part, high = paragraph(t, pad, y + 28, card["note"], size, w - 2 * pad, lead, marks)
            body += part
            y += high
        y += 26
    if card.get("lead"):
        big = 29 if wide else 28
        part, high = paragraph(t, pad, y + 62, card["lead"], big, w - 2 * pad, big * 1.42, marks, "display", "paper")
        body += part
        y += high + 44
    colors = [t["a"], t["c"], t["d"]]
    inset = pad + 22
    for i, (name, words) in enumerate(card["rows"]):
        top = y + gap
        if wide:
            body += text(inset, top + 17, name, 21, colors[i % 3])
            part, high = paragraph(t, 306, top + 17, words, size, w - pad - 306, lead, marks)
        else:
            body += text(inset, top + 17, name, 25, colors[i % 3])
            part, high = paragraph(t, inset, top + 17 + 38, words, size, w - pad - inset, lead, marks)
            high += 38
        body += part
        spans.append((top - 3, high, colors[i % 3]))
        y = top + high
    if card.get("tags"):
        y += 30
        x = inset
        for tag in card["tags"]:
            tw = width(tag, size - 4, "mono") + 24
            if x + tw > w - pad:
                x, y = inset, y + 44
            body += rect(round(x, 1), y, round(tw, 1), 34, t["panel"], 8) + text(round(x + 12, 1), y + 23, tag, size - 4, t["paper"], "mono")
            x += tw + 10
        y += 34
    h = round(y + 34)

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
        y = 40 + i // cols * 88
        body += text(round(x), y, name, size - 1, t["acdb"[i]]) + text(round(x), y + 28, value, size, t["paper"])
        body += f'<rect class="fb fc" style="animation-delay:{i * .25}s" x="{x:.0f}" y="{y + 40}" width="{width(value, size):.0f}" height="2.5" rx="1.2" fill="{t["acdb"[i]]}"/>'
    return svg(w, 100 if cols == 4 else 190, ". ".join(f"{a}: {b}" for a, b in FACTS), css, body, ("sans",), t, 14)


def draw_all(t):
    files = {"facts.svg": facts(t, 900), "facts-mobile.svg": facts(t, 520)}
    for name, card in CARDS.items():
        files[f"text-{name}.svg"] = draw_card(t, card, 900)
        files[f"text-{name}-mobile.svg"] = draw_card(t, card, 520)
    return files
