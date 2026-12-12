# -*- coding: utf-8 -*-
"""Geometric lint for a generated sheet.

The PDF KiCad plots carries every character as text, so the boxes checked here are the real
ink boxes of the plotted sheet.  Checks:
  A  two characters overlap
  B  a wire runs through a character
  C  wires cross or overlap (any nets; same-net crossings are reported too)
  D  a wire touches a pin of another net, or runs along a foreign pin
  E  a wire enters a symbol body
  F  symbol bodies overlap each other
  G  a placed text (field, label, note) overlaps a foreign symbol body
  I  a character sits inside a power symbol's graphic
  H  an item leaves its block, crosses a block border, or sits in the frame / title block
"""
import os
import sys

import pymupdf as m

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sch_core as C      # noqa: E402

PT = 72 / 25.4
DESC = set('gjpqy()[]/')


def pdf_chars(pdf):
    page = m.open(pdf)[0]
    out = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            d = l.get('dir', (1, 0))
            for s in l['spans']:
                size = s['size'] / PT
                for c in s['chars']:
                    if c['c'].strip():
                        x0, y0, x1, y1 = [v / PT for v in c['bbox']]
                        out.append((c['c'], x0, y0, x1, y1, d[0], d[1], size))
    return sorted(set(out), key=lambda t: (t[1], t[2]))      # KiCad plots each stroke twice: keep one


def ink(ch, x0, y0, x1, y1, dx, dy, s):
    if dx:
        b = y1 - 0.38 * s
        if ch in DESC:
            b = y1 - 0.05 * s
        return (x0 + 0.10 * s, y0 + 0.143 * s, x1 - 0.10 * s, b)
    if dy < 0:       # reads upward: glyph tops face left
        return (x0 + 0.143 * s, y0 + 0.10 * s, x1 - 0.38 * s, y1 - 0.10 * s)
    return (x0 + 0.38 * s, y0 + 0.10 * s, x1 - 0.143 * s, y1 - 0.10 * s)


def ovl(a, b, tol=0.15):
    return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol


def seg_box(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


def seg_hit(p, q, a, b):
    """Do segments pq and ab share a point?  Returns the shared point or None."""
    ax, ay, bx, by = p[0], p[1], q[0], q[1]
    cx, cy, dx_, dy_ = a[0], a[1], b[0], b[1]
    r = (bx - ax, by - ay)
    s2 = (dx_ - cx, dy_ - cy)
    den = r[0] * s2[1] - r[1] * s2[0]
    if abs(den) < 1e-9:                      # parallel
        if abs((cx - ax) * r[1] - (cy - ay) * r[0]) > 1e-6:
            return None                      # different lines
        lo = max(min(ax, bx), min(cx, dx_))
        hi = min(max(ax, bx), max(cx, dx_))
        lo2 = max(min(ay, by), min(cy, dy_))
        hi2 = min(max(ay, by), max(cy, dy_))
        if lo <= hi + 1e-6 and lo2 <= hi2 + 1e-6:
            return ('overlap', lo, lo2, hi, hi2)
        return None
    t = ((cx - ax) * s2[1] - (cy - ay) * s2[0]) / den
    u = ((cx - ax) * r[1] - (cy - ay) * r[0]) / den
    if -1e-6 <= t <= 1 + 1e-6 and -1e-6 <= u <= 1 + 1e-6:
        return (round(ax + t * r[0], 2), round(ay + t * r[1], 2))
    return None


def body_box(part):
    """Sheet bbox of a symbol's graphics."""
    pts = []
    for sh in part.sym.shapes:
        if sh[0] == 'rect':
            pts += [C.Sheet.lib_pt(part, sh[1], sh[2]), C.Sheet.lib_pt(part, sh[3], sh[4])]
        elif sh[0] == 'poly':
            pts += [C.Sheet.lib_pt(part, x, y) for x, y in sh[1]]
        elif sh[0] == 'circle':
            cx, cy = C.Sheet.lib_pt(part, sh[1], sh[2])
            pts += [(cx - sh[3], cy - sh[3]), (cx + sh[3], cy + sh[3])]
        else:
            pts += [C.Sheet.lib_pt(part, sh[1], sh[2]), C.Sheet.lib_pt(part, sh[3], sh[4]),
                    C.Sheet.lib_pt(part, sh[5], sh[6])]
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def seg_through_box(a, b, box, pad=0.0):
    """Does the axis aligned segment ab pass through the box (inflated by pad)?"""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    if a[1] == b[1]:
        return y0 < a[1] < y1 and max(a[0], b[0]) > x0 and min(a[0], b[0]) < x1
    return x0 < a[0] < x1 and max(a[1], b[1]) > y0 and min(a[1], b[1]) < y1


def lint(sheet, pdf, verbose=True):
    issues = []
    chars = pdf_chars(pdf)
    boxes = [ink(*c) for c in chars]

    # A: characters overlap
    grid = {}
    for i, bx in enumerate(boxes):
        for gx in range(int(bx[0] // 8), int(bx[2] // 8) + 1):
            for gy in range(int(bx[1] // 8), int(bx[3] // 8) + 1):
                grid.setdefault((gx, gy), []).append(i)
    seen = set()
    for cell in grid.values():
        for ii in range(len(cell)):
            for jj in range(ii + 1, len(cell)):
                a, b = cell[ii], cell[jj]
                if (a, b) in seen:
                    continue
                seen.add((a, b))
                if ovl(boxes[a], boxes[b], 0.2):
                    issues.append('A text overlap: %r at %s  x  %r at %s' % (
                        chars[a][0], [round(v, 1) for v in boxes[a]], chars[b][0], [round(v, 1) for v in boxes[b]]))

    segs, junctions = sheet.split_and_junctions()
    nets, wnet, find = sheet.nets()
    wname = [wnet.get(find(a), '?') for a, b in segs]

    # B: wire through a character
    for i, (a, b) in enumerate(segs):
        sb = seg_box(a, b)
        cellkeys = set()
        for gx in range(int((sb[0] - 1) // 8), int((sb[2] + 1) // 8) + 1):
            for gy in range(int((sb[1] - 1) // 8), int((sb[3] + 1) // 8) + 1):
                cellkeys.add((gx, gy))
        cand = set()
        for k in cellkeys:
            cand.update(grid.get(k, []))
        for j in cand:
            if seg_through_box(a, b, boxes[j], 0.1):
                issues.append('B wire %s runs through %r at (%.1f, %.1f)' % (wname[i], chars[j][0], boxes[j][0], boxes[j][1]))

    # C: wires crossing
    for i in range(len(segs)):
        a, b = segs[i]
        for j in range(i + 1, len(segs)):
            c, d = segs[j]
            if max(a[0], b[0]) < min(c[0], d[0]) - 1e-6 or max(c[0], d[0]) < min(a[0], b[0]) - 1e-6:
                continue
            if max(a[1], b[1]) < min(c[1], d[1]) - 1e-6 or max(c[1], d[1]) < min(a[1], b[1]) - 1e-6:
                continue
            hit = seg_hit(a, b, c, d)
            if hit is None:
                continue
            if isinstance(hit, tuple) and hit and hit[0] == 'overlap':
                if wname[i] == wname[j] and (abs(hit[1] - hit[3]) < 1e-6 and abs(hit[2] - hit[4]) < 1e-6):
                    continue                        # same net, collinear, merely touching end to end
                issues.append('C wires of %s and %s overlap along %s' % (wname[i], wname[j], hit[1:]))
                continue
            ends = {tuple(round(v, 3) for v in p) for p in (a, b, c, d)}
            if tuple(hit) in ends and wname[i] == wname[j]:
                continue
            issues.append('C wires of %s and %s cross at %s' % (wname[i], wname[j], hit))

    # pins, pin lines and bodies
    pins = []          # (part, num, x, y, prot, net)
    bodies = []
    for p in sheet.parts:
        bb = body_box(p)
        if bb:
            bodies.append((p, bb))
        for num, (x, y, prot) in p.pins.items():
            net = None
            for n, s in nets.items():
                if (p.ref, num) in s:
                    net = n
            if net is None and p.is_power:
                net = p.value
            pins.append((p, num, x, y, prot, net))
    pin_pts = {p: {(x, y) for (x, y, _) in p.pins.values()} for p in sheet.parts}
    for i, (a, b) in enumerate(segs):
        for (p, num, x, y, prot, net) in pins:
            if net == wname[i] or p.value == 'PWR_FLAG':
                continue
            L = p.sym.table()[num]
            # D: touches the pin end
            if seg_through_box(a, b, (x, y, x, y), 0.05):
                issues.append('D wire %s touches pin %s.%s (%s) at (%.1f, %.1f)' % (wname[i], p.ref, num, net, x, y))
                continue
            # D2: runs along a foreign pin
            dx, dy = C.Sheet.outdir(prot, 1.0)
            q = (round(x - dx * 2.54, 3), round(y - dy * 2.54, 3))
            if seg_hit(a, b, (x, y), q) is not None and not p.is_power:
                issues.append('D wire %s runs along pin %s.%s (%s)' % (wname[i], p.ref, num, net))
        # E: wire inside a symbol body.  A line symbol (diode, switch, MOSFET) is only boxed by its span,
        # which reaches past a pin end (the arrows of an LED), so a wire ending on one of its pins is fine.
        for (p, bb) in bodies:
            boxed = any(sh[0] == 'rect' for sh in p.sym.shapes)
            if not p.is_power and seg_through_box(a, b, bb, -0.3) and \
                    (boxed or not (a in pin_pts[p] or b in pin_pts[p])):
                issues.append('E wire %s enters body of %s at (%.1f, %.1f)' % (wname[i], p.ref, a[0], a[1]))

    # F: bodies overlap
    for i in range(len(bodies)):
        for j in range(i + 1, len(bodies)):
            (p, a), (q, b) = bodies[i], bodies[j]
            if ovl(a, b, 0.3):
                issues.append('F bodies of %s and %s overlap at %s' % (p.ref, q.ref, [round(v, 1) for v in a]))

    # G: placed texts against foreign bodies
    for (owner, s, box) in sheet.all_texts:
        for (p, bb) in bodies:
            small = p.is_power or p.sym.name in C.PASSIVE
            if small or p is owner or not any(sh[0] == 'rect' for sh in p.sym.shapes):
                continue           # only boxed symbols (ICs, connectors); line symbols have text beside them
            if ovl(box, bb, 0.2):
                issues.append('G text %r at (%.1f, %.1f) overlaps body of %s' % (s, box[0], box[1], p.ref))

    # I: a character sits inside a power symbol's graphic (flags, arrows, ground bars)
    pbox = [(p, body_box(p)) for p in sheet.parts if p.is_power]
    for ch in chars:
        box = ink(*ch)
        for (p, bb) in pbox:
            if bb and ovl(box, bb, 0.05):
                issues.append('I text %r at (%.1f, %.1f) inside the %s symbol' % (ch[0], box[0], box[1], p.value))
                break

    # H: blocks, frame, title block
    items = [(None, 'body ' + p.ref, bb) for (p, bb) in bodies]
    items += [(None, 'block ' + repr(t), (x0, y0, x1, y1)) for (t, x0, y0, x1, y1, col) in sheet.blocks]
    items += [(o, 'text ' + repr(s), bx) for (o, s, bx) in sheet.all_texts]
    items += [(None, 'wire ' + wname[i], seg_box(a, b)) for i, (a, b) in enumerate(segs)]
    titles = [tuple(round(v, 3) for v in t[1]) for t in sheet.title_boxes]
    for (owner, name, bx) in items:
        if tuple(round(v, 3) for v in bx) in titles:
            continue
        if bx[0] < 12 or bx[1] < 12 or bx[2] > 408 or bx[3] > 285:        # inside the frame's inner line
            issues.append('H %s outside the drawing area: %s' % (name, [round(v, 1) for v in bx]))
        if bx[2] > 298 and bx[3] > 252:           # the title block of this page starts at x 300, y 253
            issues.append('H %s in the title block: %s' % (name, [round(v, 1) for v in bx]))
        if name.startswith('block '):
            continue
        inside = [bl for bl in sheet.blocks if bl[1] - 0.01 <= bx[0] and bl[2] - 0.01 <= bx[1] and bx[2] <= bl[3] + 0.01 and bx[3] <= bl[4] + 0.01]
        if not inside:
            issues.append('H %s not inside a block: %s' % (name, [round(v, 1) for v in bx]))
    if verbose:
        print('lint: %d issues (%d characters, %d wire segments)' % (len(issues), len(chars), len(segs)))
        for s in issues:
            print('  ' + s)
    return issues
