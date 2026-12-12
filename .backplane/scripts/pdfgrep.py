# -*- coding: utf-8 -*-
"""Print lines of a PDF that match a regex, with context.  usage: pdfgrep.py file.pdf regex [before] [after] [maxhits]"""
import sys, re
import pymupdf

path, pat = sys.argv[1], sys.argv[2]
before = int(sys.argv[3]) if len(sys.argv) > 3 else 2
after = int(sys.argv[4]) if len(sys.argv) > 4 else 2
maxhits = int(sys.argv[5]) if len(sys.argv) > 5 else 12
doc = pymupdf.open(path)
rx = re.compile(pat, re.I)
hits = 0
for pno, page in enumerate(doc):
    lines = page.get_text().splitlines()
    for i, ln in enumerate(lines):
        if rx.search(ln):
            hits += 1
            if hits > maxhits:
                print('... more hits truncated')
                sys.exit(0)
            print('--- page %d ---' % (pno + 1))
            for j in range(max(0, i - before), min(len(lines), i + after + 1)):
                mark = '>' if j == i else ' '
                print('%s %s' % (mark, lines[j]))
