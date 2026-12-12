# -*- coding: utf-8 -*-
"""Measure the KiCad stroke font from a PDF KiCad plots (the stroke font is embedded as a Type3
font, so every character is a text character with an origin and a box).

    python calib_text.py <work dir>

Writes <dir>/calib.kicad_sch (one text item per character, plus strings), exports <dir>/calib.pdf
and writes <dir>/font_metrics.json, all in units of the text size:
  cell[char]  advance cell width of the character
  ink[char]   width of the drawn strokes of the character
  gap         extra advance between two characters
  space       advance of a space character
  pad_l, pad_r, pad_t, pad_b   box padding around the ink
  base        baseline offset below a bottom-justified anchor
  left        pen start offset left of a left-justified anchor
"""
import json
import os
import subprocess
import sys
import uuid

import pymupdf as m

CLI = r'C:/Users/14985/AppData/Local/Backplane/kicad/10.99.0-bp.10/bin/kicad-cli.exe'
work = sys.argv[1]
os.makedirs(work, exist_ok=True)

CHARS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.:/+()~#%&<=>[]?!*,;")
SIZE = 10.0
X0, Y0, DX, DY = 15.0, 30.0, 12.0, 16.0
PT = 72 / 25.4


def text_item(s, x, y, size):
    s = s.replace('\\', '\\\\').replace('"', '\\"')
    return ('\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %s %s 0)\n\t\t(effects\n\t\t\t(font\n'
            '\t\t\t\t(size %s %s)\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
            % (s, x, y, size, size, uuid.uuid4()))


items, at = [], []
for i, ch in enumerate(CHARS):
    col, row = i % 16, i // 16
    x, y = X0 + col * DX, Y0 + row * DY
    items.append(text_item(ch, x, y, SIZE))
    at.append((ch, x, y))
STRINGS = ['HHHHHHHHHH', 'HH HH HH', 'Hamburgefonstiz 0123', 'TC4054T', 'KEY_BOOT', 'gypqj', 'il.,']
sy = Y0 + ((len(CHARS) + 15) // 16) * DY + 6
for j, s in enumerate(STRINGS):
    y = sy + j * 14
    items.append(text_item(s, X0, y, SIZE))
    at.append((s, X0, y))

sch = ('(kicad_sch\n\t(version 20250114)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n'
       '\t(uuid "%s")\n\t(paper "A3")\n' % uuid.uuid4() + ''.join(items) +
       '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n')
open(work + '/calib.kicad_sch', 'w', encoding='utf-8').write(sch)
subprocess.run([CLI, 'sch', 'export', 'pdf', '-o', work + '/calib.pdf', work + '/calib.kicad_sch'],
               check=True, capture_output=True)
page = m.open(work + '/calib.pdf')[0]

chars = []          # (char, ox, baseline, x0, y0, x1, y1, size)
for b in page.get_text('rawdict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            for c in s['chars']:
                bb = c['bbox']
                chars.append((c['c'], c['origin'][0] / PT, c['origin'][1] / PT, bb[0] / PT, bb[1] / PT,
                              bb[2] / PT, bb[3] / PT, s['size'] / PT))

cell, ink, left_off, base_off = {}, {}, [], []
for ch, x, y in at[:len(CHARS)]:
    cand = [c for c in chars if c[0] == ch and abs(c[1] - x) < 2.5 and abs(c[2] - (y + 2.0)) < 3.0]
    if not cand:
        print('no char for', repr(ch))
        continue
    c = cand[0]
    cell[ch] = round((c[5] - c[3]) / SIZE, 4)
    left_off.append((c[1] - x) / SIZE)
    base_off.append((c[2] - y) / SIZE)
left = sum(left_off) / len(left_off)
base = sum(base_off) / len(base_off)
print('pen start offset %.4f, baseline offset %.4f' % (left, base))

adv = {}
space = 0.0
for s, x, y in at[len(CHARS):]:
    row = sorted([c for c in chars if c[0].strip() and abs(c[2] - (y + base * SIZE)) < 0.3 and x - 2 < c[1] < x + 200],
                 key=lambda c: c[1])
    if s == 'HH HH HH':
        steps = [(b[1] - a[1]) / SIZE for a, b in zip(row, row[1:])]
        space = sorted(steps)[-2] - steps[0]          # a jump over a space, minus a normal step
    else:
        for a, b in zip(row, row[1:]):
            if a[0] + b[0] != 'HH' or 'HHHHHHHHHH' == s:
                adv.setdefault((a[0], b[0]), round((b[1] - a[1]) / SIZE, 4))
gap = adv[('H', 'H')] - cell['H']
print('gap %.4f  space advance %.4f' % (gap, space))
odd = {k: v for k, v in adv.items() if abs(v - (cell[k[0]] + gap)) > 0.02}
print('irregular joints:', odd)

# ink boxes from a high resolution render
PPM = 40.0
pix = page.get_pixmap(matrix=m.Matrix(PPM / PT, PPM / PT), clip=m.Rect(0, 0, 420 * PT, 125 * PT), alpha=False)
Wp, Hp, n = pix.width, pix.height, pix.n
buf = pix.samples


def inkbox(x0, y0, x1, y1):
    px0, py0, px1, py1 = int(x0 * PPM), int(y0 * PPM), min(int(x1 * PPM), Wp), min(int(y1 * PPM), Hp)
    minx = miny = maxx = maxy = None
    for yy in range(py0, py1):
        rowb = yy * n * Wp
        for xx in range(px0, px1):
            if buf[rowb + xx * n] < 215:
                if minx is None or xx < minx:
                    minx = xx
                if maxx is None or xx > maxx:
                    maxx = xx
                if miny is None or yy < miny:
                    miny = yy
                if maxy is None or yy > maxy:
                    maxy = yy
    return None if minx is None else (minx / PPM, miny / PPM, (maxx + 1) / PPM, (maxy + 1) / PPM)


ink, off, top, bot = {}, {}, {}, {}
pen0 = x0_of = None
for (ch, x, y), c0 in zip(at[:len(CHARS)], CHARS):
    if ch == ' ':
        continue
    cand = [c for c in chars if c[0] == ch and abs(c[1] - x) < 2.5 and abs(c[2] - (y + 2.0)) < 3.0]
    if not cand:
        continue
    c = cand[0]
    # the character's own cell is the horizontal search window; the row extent the vertical one
    bx = inkbox(c[3] - 0.15, y - SIZE * 1.3, c[5] + 0.15, y + SIZE * 0.3)
    if bx is None:
        print('no ink for', repr(ch))
        continue
    ink[ch] = round((bx[2] - bx[0]) / SIZE, 4)
    off[ch] = round((bx[0] - x) / SIZE, 4)
    top[ch] = round((y - bx[1]) / SIZE, 4)
    bot[ch] = round((bx[3] - y) / SIZE, 4)


def model(s):
    """ink x0, x1 of a left/bottom justified string at anchor 0, in units of the size."""
    pos = first = last = None
    pen = 0.0
    for c in s:
        if c.strip():
            if first is None:
                first = pen + off[c]
            last = pen + off[c] + ink[c]
            pen += cell.get(c, 0.8) + gap
        else:
            pen += space
    return first, last


json.dump({'cell': cell, 'ink': ink, 'off': off, 'top': top, 'bot': bot, 'gap': gap, 'space': space, 'left': left,
           'base': base}, open(work + '/font_metrics.json', 'w'), indent=1)
print('cell:', json.dumps(cell))
print('ink :', json.dumps(ink))
print('off :', json.dumps(off))
print('top :', json.dumps(top))
print('bot :', json.dumps(bot))
