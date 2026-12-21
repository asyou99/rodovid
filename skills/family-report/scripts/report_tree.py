#!/usr/bin/env python3
"""Layout of the family tree: one drawing for the HTML page, the large PDF and
the overview in the report. Used by family_report.py; not run on its own.

Generations are rows, the oldest on top. A couple stands side by side; the
line to the children starts between them when both parents are known equally
well, and from each parent separately when the levels differ. The style of a
line shows the level of the link: solid — підтверджено, dashed — ймовірно,
dotted — гіпотеза.
"""
from __future__ import annotations

from html import escape

CARD_W, PAD = 196, 11
SPOUSE_GAP, UNIT_GAP, LABEL_W = 28, 26, 150
LANE, ABOVE_LANES, BELOW_LANES = 9, 16, 24
LEVEL_STYLE = {                       # colour, dash, words
    "підтверджено": ("#2E7D4F", (), "підтверджено"),
    "ймовірно": ("#2F6DA8", (7, 4), "ймовірно"),
    "гіпотеза": ("#B7791F", (1.6, 4), "гіпотеза"),
}
INK, MUTED, ROOT_FILL = "#1F2A24", "#5A6660", "#214E42"
FILLS = {"ч": ("#EDF3F1", "#7C9A8F"), "ж": ("#F7F1E8", "#B39B76"), "": ("#F2F3F2", "#9AA39E")}


def text_width(text, size, bold=False) -> float:
    """Width without a font file: close enough to break lines; the PDF
    shrinks a line that still does not fit."""
    w = 0.0
    for ch in text:
        if ch in " .,:;·'’іїІЇjlf|!()[]-":
            w += 0.34
        elif ch in "жшщюмфыъЖШЩЮМФЫ—mwMW":
            w += 0.82
        elif ch.isupper():
            w += 0.70
        else:
            w += 0.55
    return w * size * (1.06 if bold else 1.0)


def wrap(text, size, width, bold=False, most=3) -> list:
    out, line = [], ""
    for word in str(text).split():
        trial = f"{line} {word}".strip()
        if line and text_width(trial, size, bold) > width:
            out.append(line)
            line = word
        else:
            line = trial
    out.append(line)
    if len(out) > most:
        out = out[:most - 1] + [" ".join(out[most - 1:])]
        while text_width(out[-1] + "…", size, bold) > width and " " in out[-1]:
            out[-1] = out[-1].rsplit(" ", 1)[0]
        out[-1] += "…"
    return out


def spread(desired, gaps) -> list:
    """Positions closest to the desired ones (least squares) that keep the
    order and the distances: pool adjacent violators."""
    shift, total = [0.0], 0.0
    for g in gaps:
        total += g
        shift.append(total)
    blocks = []                                        # [sum, count]
    for d, s in zip(desired, shift):
        blocks.append([d - s, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            b = blocks.pop()
            blocks[-1][0] += b[0]
            blocks[-1][1] += b[1]
    flat = [b[0] / b[1] for b in blocks for _ in range(b[1])]
    return [f + s for f, s in zip(flat, shift)]


def generation_label(g) -> str:
    named = {0: "Покоління початкової особи", 1: "Батьки", 2: "Діди й баби", 3: "Прадіди й прабаби",
             -1: "Діти", -2: "Онуки", -3: "Правнуки"}
    return named.get(g, f"{abs(g)}-те покоління {'предків' if g > 0 else 'нащадків'}")


class Tree:
    """The people joined to the root (or only `only`, a set of IDs)."""

    def __init__(self, report, only=None):
        self.rep = report
        gen = report.generations()
        self.gen = {p: g for p, g in gen.items() if only is None or p in only}
        self._units()
        self._cards()
        self._place()
        self._route()

    # ------------------------------------------------------------ couples
    def _units(self):
        rep, gen = self.rep, self.gen
        near = {p: [] for p in gen}

        def join(a, b):
            if a != b and a in near and b in near and gen[a] == gen[b] and b not in near[a]:
                near[a].append(b)
                near[b].append(a)

        for p in gen:
            for s, _ in rep.spouses.get(p, ()):
                join(p, s)
            parents = [b for b, _ in rep.parents.get(p, ())]
            for a in parents:
                for b in parents:
                    join(a, b)
        self.units, self.unit_of = [], {}
        for p in rep.people:                            # order of the sheet: stable output
            if p not in gen or p in self.unit_of:
                continue
            group, todo = [], [p]
            while todo:
                cur = todo.pop()
                if cur not in group:
                    group.append(cur)
                    todo += [n for n in near[cur] if n not in group]
            order = self._line_up(group, near)
            for q in order:
                self.unit_of[q] = len(self.units)
            self.units.append(order)

    def _line_up(self, group, near):
        """Partners next to each other; the man on the left when known."""
        if len(group) == 1:
            return group
        if len(group) == 2:
            return sorted(group, key=lambda p: {"ч": 0, "": 1, "ж": 2}[self.rep.people[p]["sex"]])
        hub = max(group, key=lambda p: len(near[p]))
        order, left = [hub], True
        todo = [(hub, n) for n in near[hub]]
        while todo:
            _, n = todo.pop(0)
            if n in order:
                continue
            order = [n] + order if left else order + [n]
            left = not left
            todo += [(n, m) for m in near[n] if m not in order]
        return order

    # -------------------------------------------------------------- cards
    def _cards(self):
        from family_report import nice_date
        rep = self.rep
        self.cards = {}
        for p in self.gen:
            person, root = rep.people[p], p == rep.root
            lines = [(t, 13, True) for t in wrap(rep.shown_name(p), 13, CARD_W - 2 * PAD, True)]
            if rep.details(p):
                if person["maiden"]:
                    lines += [(t, 10.5, False) for t in wrap("дівоче " + person["maiden"], 10.5, CARD_W - 2 * PAD)]
                for field, short in (("birth", "нар."), ("death", "пом.")):
                    if not person[field]:
                        continue
                    level = person[field + "_level"]
                    mark = {"підтверджено": "", "": " · без доказу"}.get(level, f" · {level}")
                    where = person[field + "_place"]
                    text = f"{short} {nice_date(person[field])}" + (f", {where}" if where else "") + mark
                    lines += [(t, 10.5, False) for t in wrap(text, 10.5, CARD_W - 2 * PAD, most=2)]
            else:
                lines.append(("відомості не показано", 10.5, False))
            y, placed = PAD - 2, []
            for text, size, bold in lines:
                y += size
                placed.append((text, size, bold, y))
                y += 4
            fill, stroke = (ROOT_FILL, ROOT_FILL) if root else FILLS[person["sex"]]
            self.cards[p] = {"id": p, "w": CARD_W, "h": y + PAD - 4, "lines": placed, "fill": fill,
                             "stroke": stroke, "ink": "#FFFFFF" if root else INK,
                             "soft": "#D5E8DF" if root else MUTED, "x": 0.0, "y": 0.0}

    # ---------------------------------------------------------- positions
    def _width(self, u):
        return len(self.units[u]) * CARD_W + (len(self.units[u]) - 1) * SPOUSE_GAP

    def _dx(self, p):
        """Centre of a card relative to the left edge of its unit."""
        return self.units[self.unit_of[p]].index(p) * (CARD_W + SPOUSE_GAP) + CARD_W / 2

    def _place(self):
        rep, gen = self.rep, self.gen
        rows = {}
        for u, unit in enumerate(self.units):
            rows.setdefault(gen[unit[0]], []).append(u)
        up = {u: [] for u in range(len(self.units))}      # (own person, parent)
        down = {u: [] for u in range(len(self.units))}    # (own person, child)
        for p in gen:
            for q, _ in rep.parents.get(p, ()):
                if q in gen and gen[q] != gen[p]:
                    up[self.unit_of[p]].append((p, q))
                    down[self.unit_of[q]].append((q, p))
        from family_report import year
        born = {u: min((year(rep.people[p]["birth"]) or 9999) for p in unit) for u, unit in enumerate(self.units)}
        x = {}
        for g, row in rows.items():
            at = 0.0
            for u in row:
                x[u] = at
                at += self._width(u) + UNIT_GAP

        def centre(p):
            return x[self.unit_of[p]] + self._dx(p)

        def pulls(u, sides):
            out = []
            if "up" in sides:
                out += [centre(q) - self._dx(p) for p, q in up[u]]
            if "down" in sides:
                out += [centre(q) - self._dx(p) for p, q in down[u]]
            return out

        def settle(row, sides):
            want = [sum(w) / len(w) if (w := pulls(u, sides)) else x[u] for u in row]
            gaps = [self._width(u) + UNIT_GAP for u in row[:-1]]
            for u, at in zip(row, spread(want, gaps)):
                x[u] = at

        def crossings():
            total = 0
            for row in rows.values():
                ends = [(centre(q), centre(p)) for u in row for p, q in up[u]]
                ends.sort()
                for i in range(len(ends)):
                    for j in range(i + 1, min(len(ends), i + 400)):
                        total += ends[i][1] > ends[j][1] + 1 and ends[j][0] > ends[i][0] + 1
            return total

        levels = sorted(rows, reverse=True)
        best = None
        for turn in range(16):
            sides, order = ("up", levels) if turn % 2 == 0 else ("down", levels[::-1])
            for g in order:
                row = rows[g]

                def key(u):
                    ends = [centre(q) for _, q in (up if sides == "up" else down)[u]]
                    return (round(sum(ends) / len(ends) if ends else x[u] + self._width(u) / 2, 1), born[u])
                row.sort(key=key)
                settle(row, (sides,))
            score = crossings()
            if best is None or score < best[0]:
                best = (score, {g: list(r) for g, r in rows.items()}, dict(x))
        rows, kept = best[1], best[2]
        x.update(kept)
        for turn in range(24):
            for g in (levels if turn % 2 else levels[::-1]):
                settle(rows[g], ("up", "down"))
        left = min(x.values())
        for u, unit in enumerate(self.units):
            for p in unit:
                self.cards[p]["x"] = LABEL_W + x[u] - left + self._dx(p) - CARD_W / 2
        self.rows = rows

    # -------------------------------------------------------------- lines
    def _mid(self, p):
        return self.cards[p]["x"] + CARD_W / 2

    def _route(self):
        rep, gen = self.rep, self.gen
        shift = {"підтверджено": 0, "ймовірно": 5, "гіпотеза": -5}
        families = {}
        for p in gen:
            known = [(q, l) for q, l in rep.parents.get(p, ()) if q in gen and gen[q] > gen[p]]
            couple = len(known) == 2 and self.unit_of[known[0][0]] == self.unit_of[known[1][0]] and \
                known[0][1]["level"] == known[1][1]["level"] and self._side_by_side(known[0][0], known[1][0])
            if couple:
                pair = tuple(sorted((known[0][0], known[1][0]), key=self._mid))
                families.setdefault((pair, known[0][1]["level"]), []).append((p, 0, [l for _, l in known]))
            else:
                for n, (q, l) in enumerate(sorted(known, key=lambda k: self._mid(k[0]))):
                    port = 0 if len(known) == 1 else (-14, 14)[min(n, 1)]
                    families.setdefault(((q,), l["level"]), []).append((p, port, [l]))
        # lanes between the rows
        levels = sorted(self.rows, reverse=True)
        lanes, lane_of = {g: [] for g in levels}, {}
        for key in sorted(families, key=lambda k: min(self._mid(c) for c, _, _ in families[k])):
            pair, level = key
            start = sum(self._mid(p) for p in pair) / len(pair) + shift[level]
            ends = [self._mid(c) + port for c, port, _ in families[key]] + [start]
            lo, hi = min(ends), max(ends)
            g = min(gen[p] for p in pair)
            if hi - lo < 1.5:
                lane_of[key] = 0
                continue
            for n, lane in enumerate(lanes[g]):
                if all(hi + 10 < a or lo - 10 > b for a, b in lane):
                    break
            else:
                n = len(lanes[g])
                lanes[g].append([])
            lanes[g][n].append((lo, hi))
            lane_of[key] = n
        y, self.labels, bottom = 34.0, [], {}
        for g in levels:
            tall = max(self.cards[p]["h"] for u in self.rows[g] for p in self.units[u])
            self.labels.append((y + 14, generation_label(g)))
            for u in self.rows[g]:
                for p in self.units[u]:
                    self.cards[p]["y"] = y
            bottom[g] = y + tall
            y += tall + ABOVE_LANES + max(1, len(lanes[g])) * LANE + BELOW_LANES
        self.height = max(bottom.values()) + 24
        self.width = max(c["x"] + CARD_W for c in self.cards.values()) + 20
        self.edges = []
        drawn = set()
        for p in gen:
            for q, link in rep.spouses.get(p, ()):
                if q in gen and (q, p) not in drawn:
                    drawn.add((p, q))
                    self._marriage(p, q, link["level"], bottom)
        for (pair, level), kids in families.items():
            if len(pair) == 2 and pair not in drawn and pair[::-1] not in drawn:
                drawn.add(pair)
                self._marriage(*pair, None, bottom)
            start = sum(self._mid(p) for p in pair) / len(pair) + shift[level]
            g = min(gen[p] for p in pair)
            top = self._line_y(*pair) if len(pair) == 2 else self.cards[pair[0]]["y"] + self.cards[pair[0]]["h"]
            lane = bottom[g] + ABOVE_LANES + lane_of[(pair, level)] * LANE
            whole = list(pair) + [c for c, _, _ in kids]
            if len(kids) > 1:                           # the shared part once, or dashes would overlap
                ends = [self._mid(c) + port for c, port, _ in kids] + [start]
                for pts in ([(start, top), (start, lane)], [(min(ends), lane), (max(ends), lane)]):
                    self.edges.append({"points": pts, "level": level, "people": whole, "kind": "child"})
            for child, port, _ in kids:
                end = self._mid(child) + port
                if len(kids) > 1:
                    self.edges.append({"points": [(end, lane), (end, self.cards[child]["y"])], "level": level,
                                       "people": list(pair) + [child], "kind": "child"})
                    continue
                pts = [(start, top), (start, lane), (end, lane), (end, self.cards[child]["y"])]
                if abs(start - end) < 1.5:
                    pts = [(start, top), (start, self.cards[child]["y"])]
                self.edges.append({"points": pts, "level": level, "people": list(pair) + [child], "kind": "child"})

    def _side_by_side(self, a, b):
        unit = self.units[self.unit_of[a]]
        return abs(unit.index(a) - unit.index(b)) == 1

    def _line_y(self, a, b):
        ca, cb = self.cards[a], self.cards[b]
        return ca["y"] + min(ca["h"], cb["h"]) / 2

    def _marriage(self, a, b, level, bottom):
        if self.gen[a] != self.gen[b]:
            return
        a, b = sorted((a, b), key=self._mid)
        if self._side_by_side(a, b):
            y = self._line_y(a, b)
            pts = [(self.cards[a]["x"] + CARD_W, y), (self.cards[b]["x"], y)]
        else:                                           # a third partner: under the cards between
            y = bottom[self.gen[a]] + 7
            pts = [(self._mid(a), self.cards[a]["y"] + self.cards[a]["h"]), (self._mid(a), y), (self._mid(b), y),
                   (self._mid(b), self.cards[b]["y"] + self.cards[b]["h"])]
        self.edges.append({"points": pts, "level": level, "people": [a, b], "kind": "marriage"})

    # ---------------------------------------------------------------- SVG
    def svg(self) -> str:
        out = [f'<svg id="tree" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width:.0f} {self.height:.0f}" '
               f'role="group" aria-label="Родинне дерево"><g id="scene">']
        for y, text in self.labels:
            for n, line in enumerate(wrap(text, 11, LABEL_W - 26)):
                out.append(f'<text x="8" y="{y + n * 14:.1f}" class="gen">{escape(line)}</text>')
        for e in self.edges:
            colour, dash, _ = LEVEL_STYLE.get(e["level"], ("#9AA39E", (), ""))
            style = f' stroke-dasharray="{" ".join(map(str, dash))}"' if dash else ""
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in e["points"])
            out.append(f'<polyline class="edge" data-p="{" ".join(e["people"])}" points="{pts}" '
                       f'stroke="{colour}"{style}/>')
        for c in self.cards.values():
            name = " ".join(t for t, _, bold, _ in c["lines"] if bold)
            out.append(f'<g class="card" data-id="{c["id"]}" tabindex="0" role="button" aria-label="{escape(name, True)}" '
                       f'transform="translate({c["x"]:.1f} {c["y"]:.1f})">'
                       f'<rect width="{c["w"]}" height="{c["h"]:.1f}" rx="6" fill="{c["fill"]}" stroke="{c["stroke"]}"/>')
            for text, size, bold, y in c["lines"]:
                fit = ""
                if text_width(text, size, bold) > CARD_W - 2 * PAD:
                    fit = f' textLength="{CARD_W - 2 * PAD}" lengthAdjust="spacingAndGlyphs"'
                out.append(f'<text x="{PAD}" y="{y:.1f}" font-size="{size}"{" font-weight=%s700%s" % (chr(34), chr(34)) if bold else ""} '
                           f'fill="{c["ink"] if bold else c["soft"]}"{fit}>{escape(text)}</text>')
            out.append("</g>")
        return "".join(out) + "</g></svg>"


if __name__ == "__main__":
    import family_report                               # noqa: F401  (UTF-8 console)
    print("Допоміжний модуль: запускайте family_report.py build …")
