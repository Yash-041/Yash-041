"""The contribution calendar as a self-playing hamster hammer game (assets/game.svg).

The green boxes are the real calendar, one per day, and never change during the game.
Hamsters pop out of the busiest days and every hit names the date and its count.
"""
import datetime as dt
import random

from art import EASE, MIDDLE, rect, stroke, svg, text
from contributions import streaks

GREENS = ["#3A7350", "#52976A", "#74BC87", "#ABE0B2"]
ROUNDS, STEP, INTRO, OUTRO = 14, 1.05, 1.2, 1.4
END = 'text-anchor="end"'


def level(count, top):
    """0 for an empty day, then four equal steps up to the busiest day."""
    return 0 if not count else min(4, 1 + (count * 4 - 1) // max(top, 1))


def hamster(t, fur, k):
    ink, paper = t["ground"], t["paper"]
    ears = "".join(f'<circle cx="{x}" cy="-50" r="9" fill="{fur}"/><circle cx="{x}" cy="-50" r="4.5" fill="{t["panel"]}"/>' for x in (-19, 19))
    body = f'<path d="M-30 30V-26C-30 -64 30 -64 30 -26V30Z" fill="{fur}"/>'
    face = f'<ellipse cx="-11" cy="-19" rx="13" ry="11" fill="{paper}"/><ellipse cx="11" cy="-19" rx="13" ry="11" fill="{paper}"/>'
    nose = f'<path d="M-4 -26H4L0 -21Z" fill="{ink}"/>' + rect(-4, -14, 8, 7, "#FFFFFF", 1.5, f'stroke="{ink}" stroke-width="1.5"')
    eyes = f'<g class="e e{k}"><circle cx="-12" cy="-37" r="4.5" fill="{ink}"/><circle cx="12" cy="-37" r="4.5" fill="{ink}"/></g>'
    dizzy = f'<g class="x x{k}">' + "".join(stroke(f"M{x - 5} -42l10 10M{x + 5} -42l-10 10", ink, 3.5) for x in (-12, 12)) + "</g>"
    return ears + body + face + nose + eyes + dizzy


def draw(t, days):
    first = dt.date.fromisoformat(days[0][0])
    offset = first.isoweekday() % 7  # Sunday = 0
    top = max(c for _, c in days)
    cells = [((i + offset) // 7, (i + offset) % 7, date, c) for i, (date, c) in enumerate(days)]
    now, longest = streaks(days)
    streak = f"{now}-day streak now, best {longest}"
    files = {}
    for filename, w, weeks, pitch, x0, size, zoom, period in (
            ("game.svg", 900, 53, 15.2, 72, 16, .62, "last 12 months"),
            ("game-mobile.svg", 520, 26, 17, 62, 20, .74, "last 6 months")):
        skip = max(cells[-1][0] + 1 - weeks, 0)
        shown = [(week - skip, day, date, c) for week, day, date, c in cells if week >= skip]
        total, box, y0 = sum(c for *_, c in shown), pitch * .8, 130 if w == 900 else 192
        h = round(y0 + 7 * pitch + 50)
        label = f"GitHub contribution calendar: {total:,} contributions in the {period}, one box per day, greener for more. {streak}. A hammer bonks hamsters popping out of the busiest days."
        body = text(34, 48 if w == 900 else 60, f"{total:,} contributions", 30 if w == 900 else 38, t["paper"], "display")
        body += text(35, 74 if w == 900 else 90, f"in the {period}, one box per day", size + 3, t["muted"])

        body += text(w - 36, 48, streak, size + 3, t["a"], "sans", END) if w == 900 else text(35, 121, streak, size + 3, t["a"])

        # the calendar; the group lets the board shake when the hammer lands
        seen, months, boxes = None, [], []
        for week, day, date, count in shown:
            x, y = x0 + week * pitch, y0 + day * pitch
            month = date[:7]
            if month != seen and (day == 0 or seen is None):
                seen = month
                months.append((x, f"{dt.date.fromisoformat(date):%b}"))
            fill = GREENS[level(count, top) - 1] if count else t["line"]
            extra = "" if count else 'opacity=".6"'
            boxes.append(rect(round(x, 1), round(y, 1), round(box, 1), round(box, 1), fill, 2.5, extra))
        body += '<g class="quake">' + "".join(boxes) + "</g>"
        for i, (x, name) in enumerate(months):  # a month cut short by the next one gets no label
            if i + 1 == len(months) or months[i + 1][0] - x > size * 2.2:
                body += text(f"{x:g}", y0 - 12, name, size, t["muted"])
        for day, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            body += text(x0 - 10, round(y0 + day * pitch + box - .5, 1), name, size - 2, t["muted"], "sans", END)
        ly = round(y0 + 7 * pitch + 20)
        lx = w - 36 - size * 2.6 - 5 * (box + 4)
        body += text(round(lx - 8), ly + box - 1, "Less", size, t["muted"], "sans", END)
        for i, fill in enumerate([t["line"], *GREENS]):
            body += rect(lx + i * (box + 4), ly, box, box, fill, 2.5, 'opacity=".6"' if not i else "")
        body += text(round(lx + 5 * (box + 4) + 4), ly + box - 1, "More", size, t["muted"])

        # the game: the busiest day of each of the busiest weeks, in a new order every day
        best = {}
        for cell in shown:
            if cell[3] and cell[3] > best.get(cell[0], cell[:3] + (0,))[3]:
                best[cell[0]] = cell
        targets = sorted(best.values(), key=lambda c: -c[3])[:ROUNDS]
        random.Random(days[-1][0]).shuffle(targets)
        dur = INTRO + STEP * len(targets) + OUTRO
        pc = lambda s: f"{min(max(s / dur * 100, 0), 100):.2f}%"
        css = (f".h,.e,.x,.n,.o,.hm,.sw{{animation:{dur:.2f}s infinite}}.x,.n{{opacity:0}}.o{{transform-origin:center}}"
               f".quake{{animation:quake {dur:.2f}s linear infinite}}.b{{opacity:0;animation:{dur:.2f}s ease-out infinite}}"
               "@media (prefers-reduced-motion:reduce){.play{display:none}}")
        holes, tags, burst, moves, swings, shakes = "", "", "", [], [], []
        for k, (week, day, date, count) in enumerate(targets):
            x, y = x0 + week * pitch + box / 2, y0 + day * pitch + box * .7
            hit, up = INTRO + k * STEP, max(INTRO + k * STEP - 1.9, 0)
            css += (f".o{k}{{animation-name:o{k}}}@keyframes o{k}{{0%,{pc(up)}{{transform:scale(0)}}{pc(up + .2)},{pc(hit + .45)}{{transform:none}}{pc(hit + .65)},100%{{transform:scale(0)}}}}"
                    f".h{k}{{animation-name:h{k}}}@keyframes h{k}{{0%,{pc(up + .12)}{{transform:translateY(92px);animation-timing-function:{EASE}}}"
                    f"{pc(up + .5)},{pc(hit)}{{transform:none;animation-timing-function:ease-out}}"
                    f"{pc(hit + .07)},{pc(hit + .32)}{{transform:translateY(7px) scale(1.14,.62);animation-timing-function:ease-in}}"
                    f"{pc(hit + .5)},100%{{transform:translateY(92px)}}}}"
                    f".e{k}{{animation-name:e{k};animation-timing-function:steps(1)}}@keyframes e{k}{{0%{{opacity:1}}{pc(hit)},100%{{opacity:0}}}}"
                    f".x{k}{{animation-name:x{k};animation-timing-function:steps(1)}}@keyframes x{k}{{0%{{opacity:0}}{pc(hit)},100%{{opacity:1}}}}"
                    f".n{k}{{animation-name:n{k}}}@keyframes n{k}{{0%,{pc(hit)}{{opacity:0;transform:translateY(8px)}}{pc(hit + .12)},{pc(hit + .9)}{{opacity:1;transform:none}}{pc(hit + 1.04)},100%{{opacity:0;transform:translateY(-4px)}}}}")
            fur = (t["a"], t["b"])[k % 2]
            holes += (f'<g transform="translate({x:.1f} {y:.1f}) scale({zoom})"><g class="fb o o{k}"><ellipse rx="42" ry="13" fill="#0B1014"/></g>'
                      f'<g clip-path="url(#pop)"><g class="h h{k}">{hamster(t, fur, k)}</g></g></g>')
            d = dt.date.fromisoformat(date)
            css += (f".b{k}{{animation-name:b{k}}}@keyframes b{k}{{0%,{pc(hit)}{{opacity:0;transform:scale(.25)}}{pc(hit + .04)}{{opacity:1;transform:scale(.35)}}"
                    f"{pc(hit + .5)}{{opacity:1;transform:scale(1) rotate(18deg)}}{pc(hit + .8)},100%{{opacity:0;transform:scale(1.1) rotate(24deg)}}}}")
            bits = "".join(f'<rect x="-5" y="-5" width="10" height="10" rx="2.5" fill="{GREENS[1 + n % 3]}" transform="rotate({n * 36 - 162}) translate({66 + n % 2 * 16} 0)"/>' for n in range(10))
            burst += f'<g transform="translate({x:.1f} {y - 14 * zoom:.1f}) scale({zoom})"><g class="b b{k}">{bits}</g></g>'
            message = f"{d.day} {d:%b}: {count}"
            tw, th = len(message) * size * .58 + 20, size + 14
            tx = min(max(x - tw / 2, 12), w - 12 - tw)
            ty = y - 62 * zoom - th - 12
            tags += (f'<g class="n n{k}">{rect(round(tx, 1), round(ty, 1), round(tw, 1), th, t["paper"], 7)}'
                     f'{text(round(tx + tw / 2, 1), round(ty + th / 2 + size * .36, 1), message, size, t["ground"], "sans", MIDDLE)}</g>')
            px, py = x + 66 * zoom, y - 56 * zoom
            moves += [(hit - .3, px, py), (hit + .3, px, py)]
            shakes += [(hit, 0), (hit + .05, 3), (hit + .12, -2), (hit + .19, 1), (hit + .26, 0)]
            swings += [(hit - .15, 52, "ease-in"), (hit, -5, "ease-out"), (hit + .14, -5, "ease-in-out"), (hit + .36, 48, "ease-in-out")]
        if targets:
            rest = moves[0][1:]
            place = lambda p: f"transform:translate({p[0]:.1f}px,{p[1]:.1f}px)"
            css += (f"@keyframes hm{{0%{{{place(rest)}}}" + "".join(f"{pc(s)}{{{place((x, y))};animation-timing-function:{EASE}}}" for s, x, y in moves)
                    + f"{pc(dur - .3)},100%{{{place(rest)}}}}}@keyframes sw{{0%{{transform:rotate(48deg)}}"
                    + "".join(f"{pc(s)}{{transform:rotate({a}deg);animation-timing-function:{e}}}" for s, a, e in swings)
                    + "100%{transform:rotate(48deg)}}.hm{animation-name:hm}.sw{animation-name:sw}")
            css += "@keyframes quake{0%{transform:none}" + "".join(f"{pc(s)}{{transform:translateY({d}px)}}" for s, d in shakes) + "100%{transform:none}}"
            mallet = (rect(-62, -5, 78, 10, t["paper"], 5) + rect(-88, -27, 42, 54, t["d"], 8)
                      + rect(-91, -30, 48, 13, t["paper"], 5) + rect(-91, 17, 48, 13, t["paper"], 5))
            body += ('<clipPath id="pop"><path d="M-60 -90H60V0H40A40 12 0 0 1 -40 0H-60Z"/></clipPath>'
                     f'<g class="play">{holes}<g class="hm"><g transform="scale({zoom})"><g class="sw">{mallet}</g></g></g>{burst}{tags}</g>')
        files[filename] = svg(w, h, label, css, body, ("display", "sans"), t)
    return files
