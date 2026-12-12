# -*- coding: utf-8 -*-
"""Contact sheet of exported symbol SVGs.  usage: sym_sheet.py <svg dir> <out.png> <px per mm> name1 name2 ..."""
import os
import sys
import pymupdf as m

d, out, ppm = sys.argv[1], sys.argv[2], float(sys.argv[3])
names = sys.argv[4:]
z = ppm / 2.8346
imgs = []
for name in names:
    path = os.path.join(d, name + '_unit1.svg')
    if not os.path.exists(path):
        print('missing', path)
        continue
    pg = m.open(path)[0]
    imgs.append((name, pg.get_pixmap(matrix=m.Matrix(z, z), alpha=False)))
gap, top, left = int(6 * ppm), int(5 * ppm), int(2 * ppm)
# wrap rows at ~ 1800 px
rows, cur, w = [], [], 0
for it in imgs:
    if cur and w + it[1].width + gap > 1900:
        rows.append(cur)
        cur, w = [], 0
    cur.append(it)
    w += it[1].width + gap
if cur:
    rows.append(cur)
W = max(sum(p.width + gap for _, p in r) for r in rows) + 2 * left
H = sum(max(p.height for _, p in r) + top + gap for r in rows) + gap
doc = m.open()
pg = doc.new_page(width=W, height=H)
pg.draw_rect(m.Rect(0, 0, W, H), color=None, fill=(1, 1, 1))
y = gap
for r in rows:
    x = left
    rh = max(p.height for _, p in r)
    for name, p in r:
        pg.insert_text((x, y + 9), name, fontsize=10, color=(0.2, 0.2, 0.6))
        pg.insert_image(m.Rect(x, y + top, x + p.width, y + top + p.height), pixmap=p)
        x += p.width + gap
    pg.draw_line((0, y + top + rh + gap / 2), (W, y + top + rh + gap / 2), color=(0.85, 0.85, 0.85), width=0.5)
    y += top + rh + gap
pix = pg.get_pixmap(matrix=m.Matrix(1, 1))
pix.save(out)
print(out, pix.width, pix.height)
