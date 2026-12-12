# -*- coding: utf-8 -*-
"""Helpers for generating a KiCad schematic directly."""
import re
import uuid


def block_at(txt, start):
    depth = 0
    j = start
    while j < len(txt):
        if txt[j] == '(':
            depth += 1
        elif txt[j] == ')':
            depth -= 1
            if depth == 0:
                return txt[start:j + 1], j + 1
        j += 1
    return txt[start:], len(txt)


def parse_lib(path):
    txt = open(path, encoding='utf-8').read()
    out = {}
    i = 0
    while True:
        m = re.search(r'\(symbol "([^"]+)"', txt[i:])
        if not m:
            break
        start = i + m.start()
        name = m.group(1)
        blk, end = block_at(txt, start)
        if not name.endswith('_0_1') and not name.endswith('_1_1'):
            pins = {}
            p = 0
            while True:
                pm = re.search(r'\(pin\s', blk[p:])
                if not pm:
                    break
                ps = p + pm.start()
                pb, pe = block_at(blk, ps)
                at = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\)', pb)
                nu = re.search(r'\(number "(.*?)"', pb, re.S)
                if at and nu:
                    pins[nu.group(1)] = (float(at.group(1)), float(at.group(2)), int(at.group(3)))
                p = pe
            out[name] = (blk, pins)
        i = end
    return out


def prefix_block(blk, name, newname):
    return blk.replace('(symbol "%s"' % name, '(symbol "%s"' % newname, 1)


def uid():
    return str(uuid.uuid4())


def prop(name, value, x, y, hide=False, size=1.27, rot=0, justify=None):
    h = '\n\t\t\t(hide yes)' if hide else ''
    j = ('\n\t\t\t\t(justify %s bottom)' % justify) if justify else ''
    return ('\t\t(property "%s" "%s"\n'
            '\t\t\t(at %s %s %s)\n'
            '\t\t\t(show_name no)\n'
            '\t\t\t(do_not_autoplace yes)%s\n'
            '\t\t\t(effects\n'
            '\t\t\t\t(font\n'
            '\t\t\t\t\t(size %s %s)\n'
            '\t\t\t\t)%s\n'
            '\t\t\t)\n'
            '\t\t)\n') % (name, value, x, y, rot, h, size, size, j)


def inst(lib, ref, value, x, y, rot, fields, pin_nums, in_bom=True, on_board=None, dnp=False, ref_off=(0, -3), val_off=(0, 3), hide_ref=False, hide_val=False, ref_size=1.27, val_size=1.27, val_justify=None):
    lines = ['\t(symbol',
             '\t\t(lib_id "%s")' % lib,
             '\t\t(at %s %s %s)' % (x, y, rot),
             '\t\t(unit 1)',
             '\t\t(body_style 1)',
             '\t\t(exclude_from_sim no)',
             '\t\t(in_bom %s)' % ('yes' if in_bom else 'no'),
             '\t\t(on_board %s)' % ('yes' if (in_bom if on_board is None else on_board) else 'no'),
             '\t\t(in_pos_files yes)',
             '\t\t(dnp %s)' % ('yes' if dnp else 'no'),
             '\t\t(uuid "%s")' % uid()]
    pt = 90 if rot in (90, 270) else 0
    lines.append(prop('Reference', ref, round(x + ref_off[0], 2), round(y + ref_off[1], 2), hide=hide_ref, size=ref_size, rot=pt))
    lines.append(prop('Value', value, round(x + val_off[0], 2), round(y + val_off[1], 2), hide=hide_val, size=val_size, rot=pt, justify=val_justify))
    for k in ('Footprint', 'Datasheet', 'MPN', 'LCSC Part', 'Manufacturer'):
        if fields.get(k):
            lines.append(prop(k, fields[k], round(x, 2), round(y, 2), hide=True, rot=pt))
    for n in pin_nums:
        lines.append('\t\t(pin "%s"\n\t\t\t(uuid "%s")\n\t\t)\n' % (n, uid()))
    lines.append('\t\t(instances\n\t\t\t(project "%s"\n\t\t\t\t(path "/%s"\n'
                 '\t\t\t\t\t(reference "%s")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n'
                 '\t\t\t)\n\t\t)\n\t)\n' % (PROJ, ROOT, ref))
    return ''.join(lines)


PROJ = 'wifi-uart'
ROOT = 'e021d707-3854-4c38-b4c9-2ab941203894'


def wire(x1, y1, x2, y2):
    if x1 == x2 and y1 == y2:
        return ''
    return ('\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n'
            '\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n'
            '\t\t(uuid "%s")\n\t)\n') % (x1, y1, x2, y2, uid())


def junction(x, y):
    return ('\t(junction\n\t\t(at %s %s)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n'
            '\t\t(uuid "%s")\n\t)\n') % (x, y, uid())


def label(text, x, y, rot=0, justify='left'):
    return ('\t(label "%s"\n\t\t(at %s %s %s)\n\t\t(fields_autoplaced yes)\n'
            '\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n'
            '\t\t\t(justify %s bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n') % (text, x, y, rot, justify, uid())


def no_connect(x, y):
    return '\t(no_connect\n\t\t(at %s %s)\n\t\t(uuid "%s")\n\t)\n' % (x, y, uid())


def rect(x0, y0, x1, y1, color):
    return ('\t(rectangle\n\t\t(start %s %s)\n\t\t(end %s %s)\n'
            '\t\t(stroke\n\t\t\t(width 0.2)\n\t\t\t(type default)\n'
            '\t\t\t(color %s %s %s 1)\n\t\t)\n\t\t(fill\n\t\t\t(type none)\n\t\t)\n'
            '\t\t(uuid "%s")\n\t)\n') % (x0, y0, x1, y1, color[0], color[1], color[2], uid())


def text(s, x, y, size=2.0, bold=True):
    b = '\n\t\t\t\t(bold yes)' if bold else ''
    return ('\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %s %s 0)\n'
            '\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)%s\n\t\t\t)\n'
            '\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n') % (s, x, y, size, size, b, uid())
