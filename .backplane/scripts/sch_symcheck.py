# -*- coding: utf-8 -*-
"""Every pin of every symbol must cross its outline: connection point outside, inner end on or inside
the body (a rectangle, or one of the drawn lines / the area they enclose).  Runs on every build since
a pin that stops short of its body, or sits above it, looks like a wire that is not connected.

Symbols of the official library are line symbols with diagonal zigzags and arrows (R_Small_US, LED),
so for a symbol without a rectangle the inner end may also simply lie within the box its lines span.
A symbol may also use its rectangles as parts of the drawing rather than as a body (Device:Battery_Cell:
two plates, each reached from its pin by a drawn line): such a pin passes when its inner end lies on one
of the drawn lines."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_symbols as GS      # noqa: E402

DIR = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}


def _inside(r, x, y, pad=0.0):
    x0, y0, x1, y1 = r[1:]
    return min(x0, x1) - pad <= x <= max(x0, x1) + pad and min(y0, y1) - pad <= y <= max(y0, y1) + pad


def _on_edge(r, x, y, eps=0.01):
    x0, y0, x1, y1 = r[1:]
    lo_x, hi_x, lo_y, hi_y = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    if not (lo_x - eps <= x <= hi_x + eps and lo_y - eps <= y <= hi_y + eps):
        return False
    return min(abs(x - lo_x), abs(x - hi_x), abs(y - lo_y), abs(y - hi_y)) <= eps


def _points(sh):
    """Corner points of one graphic."""
    if sh[0] == 'poly':
        return list(sh[1])
    if sh[0] == 'rect':
        return [(sh[1], sh[2]), (sh[3], sh[2]), (sh[3], sh[4]), (sh[1], sh[4])]
    if sh[0] == 'circle':
        return [(sh[1] - sh[3], sh[2] - sh[3]), (sh[1] + sh[3], sh[2] + sh[3])]
    if sh[0] == 'arc':
        return [(sh[1], sh[2]), (sh[3], sh[4]), (sh[5], sh[6])]
    return []


def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return ((px - ax) ** 2 + (py - ay) ** 2) ** 0.5
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return ((px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2) ** 0.5


def _touches_graphic(shapes, ix, iy):
    """The point lies on one of the drawn lines (any direction), or on or inside a circle."""
    for sh in shapes:
        pts = _points(sh)
        if sh[0] == 'circle':
            if ((ix - sh[1]) ** 2 + (iy - sh[2]) ** 2) ** 0.5 <= sh[3] + 0.02:
                return True
            continue
        if sh[0] == 'rect':
            pts.append(pts[0])
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            if _seg_dist(ix, iy, ax, ay, bx, by) <= 0.02:
                return True
    return False


def _in_span(shapes, x, y, pad=0.001):
    """Inside the box the graphics span."""
    pts = [p for sh in shapes for p in _points(sh)]
    if not pts:
        return False
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs) - pad <= x <= max(xs) + pad and min(ys) - pad <= y <= max(ys) + pad


def check(verbose=True):
    bad = 0
    placed = []                      # every symbol, a multi-unit one unit by unit
    for s in GS.parts() + GS.power_symbols():
        placed += s.units or [s]
    for s in placed:
        rects = [sh for sh in s.shapes if sh[0] == 'rect']
        for (etype, num, name, x, y, rot, length) in s.pins:
            dx, dy = DIR[rot % 360]
            ix, iy = round(x + dx * length, 3), round(y + dy * length, 3)
            if not rects:
                ok = _touches_graphic(s.shapes, ix, iy) or _in_span(s.shapes, ix, iy)
                why = 'inner end touches no graphic and lies outside their span'
                if ok and length > 0 and _in_span(s.shapes, x, y) and not _touches_graphic(s.shapes, ix, iy):
                    ok, why = False, 'inner end only inside the span, connection point too'
            else:
                ok = all(not _inside(r, x, y, -0.001) for r in rects) and (any(_inside(r, ix, iy, 0.001) for r in rects)
                                                                           or _touches_graphic([sh for sh in s.shapes if sh[0] != 'rect'], ix, iy))
                why = 'INNER OUTSIDE' if not any(_inside(r, ix, iy, 0.001) for r in rects) else 'CONNECTION INSIDE'
                if ok and any(_on_edge(r, x, y) for r in rects):
                    ok, why = False, 'connection point on the outline, pin drawn only inside'
            if not ok:
                bad += 1
                if verbose:
                    print('  %s pin %s (%s): %s' % (s.name, num, name, why))
    return bad


if __name__ == '__main__':
    sys.exit(1 if check() else 0)
