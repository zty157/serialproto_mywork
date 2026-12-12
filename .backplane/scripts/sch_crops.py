# -*- coding: utf-8 -*-
"""Render every block of the plotted PDF to its own PNG, plus a whole page overview.

    called from sch_build.py: crops(sheet, pdf, outdir)
"""
import os
import pymupdf as m

PT = 72 / 25.4


def crops(sheet, pdf, outdir, names=None, ppm=10.0):
    os.makedirs(outdir, exist_ok=True)
    page = m.open(pdf)[0]
    made = []
    for i, (title, x0, y0, x1, y1, col) in enumerate(sheet.blocks):
        key = 'b%02d' % i
        if names and key not in names and str(i) not in names:
            continue
        clip = m.Rect((x0 - 1) * PT, (y0 - 7) * PT, (x1 + 1) * PT, (y1 + 1) * PT)
        z = min(ppm, 1880.0 / (clip.width / PT), 1400.0 / (clip.height / PT))
        pix = page.get_pixmap(matrix=m.Matrix(z / PT, z / PT), clip=clip, alpha=False)
        path = os.path.join(outdir, '%s.png' % key)
        pix.save(path)
        made.append('%s %s -> %dx%d' % (key, title[:34], pix.width, pix.height))
    if not names:
        z = 1860.0 / 420.0
        pix = page.get_pixmap(matrix=m.Matrix(z / PT, z / PT), alpha=False)
        pix.save(os.path.join(outdir, 'page.png'))
        made.append('page %dx%d' % (pix.width, pix.height))
    for s in made:
        print('  ' + s)
