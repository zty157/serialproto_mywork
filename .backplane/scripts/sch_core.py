# -*- coding: utf-8 -*-
"""Schematic sheet model and writer for the wifi-uart project.

Sheet coordinates are millimetres, y down, origin at the top left of the page.  Everything that is
drawn goes through this class so the lint (sch_lint.py) sees the same geometry as the file.
"""
import json
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_symbols as GS       # noqa: E402

PARTS = {s.name: s for s in GS.parts()}
PARTS.update({key: PARTS[name] for key, name in GS.ALIASES.items()})     # the short names the layout uses
PASSIVE = frozenset(('R_Small_US', 'C_Small', 'L_Small', 'Fuse'))        # two-pin line symbols
POWER = {s.name: s for s in GS.power_symbols()}
ROOT = 'e021d707-3854-4c38-b4c9-2ab941203894'
PROJ = 'wifi-uart'
S = 1.27                      # default text size

HERE = os.path.dirname(os.path.abspath(__file__))
_FM = os.path.join(HERE, 'font_metrics.json')
if not os.path.exists(_FM):
    _FM = os.path.join(HERE, '..', '..', 'build', 'calib', 'font_metrics.json')
FM = json.load(open(_FM))
CELL, INK, OFF, TOP, BOT = FM['cell'], FM['ink'], FM['off'], FM['top'], FM['bot']
SPACE = FM['space']


def uid():
    return str(uuid.uuid4())


STABLE = {}         # reference -> uuid of the symbols of the landed sheet, see load_uuids()


def load_uuids(path):
    """Keep the uuid of every symbol of a schematic file (the landed one, normally).  A rebuilt sheet
    then carries the same uuids, so the footprints of a PCB made from the previous build stay linked
    to their symbols: KiCad matches a footprint to its symbol by uuid, not by reference."""
    import re
    STABLE.clear()
    if not path or not os.path.exists(path):
        return 0
    text = open(path, encoding='utf-8', errors='replace').read()
    # the symbol blocks of the sheet, one tab deep; neither newline is consumed, or every other block is skipped
    blocks = re.findall(r'(?<=\n)\t\(symbol\n(.*?)(?=\n\t\)\n)', text, re.S)
    for b in blocks:
        ref = re.search(r'\(property "Reference" "([^"]*)"', b)
        u = re.search(r'\(uuid "([0-9a-fA-F-]{36})"\)', b)
        if ref and u and ref.group(1) not in STABLE:
            STABLE[ref.group(1)] = u.group(1)
    return len(STABLE)


def r2(v):
    return round(v + 0.0, 3)


def text_w(s, size=S):
    """Ink width of a string."""
    a, b = text_x(s, 0.0, size)
    return b - a


def cjk(c):
    """Advance of a Chinese character relative to the text size, as this KiCad plots it (stroke
    font, system fallback for CJK: measured on a plot); 0 for every other character."""
    o = ord(c)
    if 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or 0xF900 <= o <= 0xFAFF or 0x3040 <= o <= 0x30FF:
        return 1.48
    if 0x3000 <= o <= 0x303F or 0xFF00 <= o <= 0xFFEF:
        return 1.05
    return 0.0


def text_x(s, x, size=S):
    """Ink x0, x1 of a left anchored string."""
    pen = first = last = 0.0
    seen = False
    for c in s:
        if c.strip():
            k = cjk(c)
            o, w, cell = (0.05 * k, 0.92 * k, k) if k else (OFF.get(c, 0.2), INK.get(c, 0.7), CELL.get(c, 0.9))
            if not seen:
                first = pen + o * size
                seen = True
            last = pen + (o + w) * size
            pen += cell * size
        else:
            pen += SPACE * size
    return x + first, x + last


DESC = set('gjpqy()[]/_,;')


def text_box(s, x, y, size=S, justify='lb'):
    """Ink box (x0, y0, x1, y1) of a horizontal text anchored at x, y.
    justify: [l|c|r][b|c] (horizontal, vertical)."""
    x0, x1 = text_x(s, 0.0, size)
    if justify[0] == 'c':
        cx = (x0 + x1) / 2
        x0, x1 = x0 - cx, x1 - cx
    elif justify[0] == 'r':
        x0, x1 = x0 - x1, 0.0
    top = max(1.57 if cjk(c) > 1.2 else (1.0 if cjk(c) else TOP.get(c, 1.0)) for c in s) if s.strip() else 1.0
    bot = max(0.0 if cjk(c) else BOT.get(c, -0.14) for c in s if c not in DESC) if s.strip() else -0.14
    desc = max([BOT.get(c, -0.14) for c in s if c in DESC] or [bot])
    if justify[1] == 'b':
        y0, y1 = y - top * size, y + desc * size
    else:                       # vertically centred on y
        h = (top - bot) * size
        y0, y1 = y - h / 2, y + h / 2
        if desc > bot:
            y1 += (desc - bot) * size
    return (x + x0, y0, x + x1, y1)


def jtok(j):
    """KiCad justify tokens (without parentheses) from 'lb' style; '' means centred both ways."""
    if j == 'cc':
        return ''
    t = {'l': 'left', 'r': 'right', 'c': ''}[j[0]]
    if j[1] != 'c':
        t = (t + ' ' + {'b': 'bottom', 't': 'top'}[j[1]]).strip()
    return t


def jline(j):
    t = jtok(j)
    return '(justify %s)' % t if t else ''


class Part:
    """A placed symbol instance: the whole symbol, or one body unit of a multi-unit symbol."""

    def __init__(self, sheet, sym, lib, ref, value, x, y, rot, **kw):
        self.sheet, self.sym, self.lib = sheet, sym, lib
        self.ref, self.value, self.x, self.y, self.rot = ref, value, r2(x), r2(y), rot
        self.unit = kw.get('unit', 1)
        self.mirror = kw.get('mirror')        # 'x': flipped top to bottom; only unrotated
        self.pins = {}
        for p in sym.pins:
            self.pins[p[1]] = sheet.pin_pos(self, p[3], p[4], p[5])
        self.fields = kw.get('fields', {})
        self.dnp = kw.get('dnp', False)
        self.in_bom = kw.get('in_bom', True)
        self.footprint = kw.get('footprint', '')
        self.is_power = lib == 'power'
        self.texts = []            # (kind, text, box) for the lint

    def pin(self, num):
        return self.pins[num]

    def add_text(self, kind, s, box):
        self.texts.append((kind, s, box))


class Sheet:
    def __init__(self):
        self.parts, self.wires, self.labels, self.ncs, self.blocks, self.texts = [], [], [], [], [], []
        self.uuids = {}       # reference -> uuid of its symbol (the units of one part share it)
        self.npw = self.nfl = 0
        self.all_texts = []      # (owner part or None, text, ink box) for the lint
        self.title_boxes = []    # (title, box, block rect)
        self.colors = {}         # net name -> (r, g, b) for its labels and power symbol text

    # ---------------------------------------------------------------- geometry helpers
    @staticmethod
    def pin_pos(part, px, py, prot):
        x, y, rot = part.x, part.y, part.rot
        if getattr(part, 'mirror', None):
            if rot:
                raise ValueError('a mirrored symbol is only placed unrotated')
            return (r2(x + px), r2(y + py), (360 - prot) % 360)      # library y is up, so this flips top to bottom
        if rot == 0:
            return (r2(x + px), r2(y - py), prot % 360)
        if rot == 90:
            return (r2(x - py), r2(y - px), (prot + 90) % 360)
        if rot == 180:
            return (r2(x - px), r2(y + py), (prot + 180) % 360)
        if rot == 270:
            return (r2(x + py), r2(y + px), (prot + 270) % 360)
        raise ValueError('rotation must be 0, 90, 180 or 270')

    @staticmethod
    def lib_pt(part, px, py):
        """Where a library point lands on the sheet."""
        x, y, _ = Sheet.pin_pos(part, px, py, 0)
        return (x, y)

    @staticmethod
    def outdir(prot, d=2.54):
        return {0: (-d, 0), 90: (0, d), 180: (d, 0), 270: (0, -d)}[prot % 360]

    # ---------------------------------------------------------------- items
    def part(self, name, ref, value, x, y, rot=0, unit=1, **kw):
        """Place a part symbol (from the parts library) and return it.  `unit` is the body unit of a
        multi-unit symbol: the units of one reference are separate placements of one part."""
        sym = PARTS[name]
        p = Part(self, sym.view(unit), 'wifi-uart', ref, value, x, y, rot, unit=unit, **kw)
        p.units_total = max(1, len(sym.units))
        self.parts.append(p)
        self.place_fields(p, kw)
        self.register(p)
        return p

    def register(self, p, field_size=None):
        size = field_size or S
        if not p.hide_ref:
            t = p.ref + chr(64 + p.unit) if getattr(p, 'units_total', 1) > 1 else p.ref     # KiCad adds the unit letter
            self.all_texts.append((p, t, text_box(t, p.x + p.ref_at[0], p.y + p.ref_at[1], size, p.ref_j)))
        if not p.hide_val:
            self.all_texts.append((p, p.value, text_box(p.value, p.x + p.val_at[0], p.y + p.val_at[1], size, p.val_j)))

    def place_fields(self, p, kw):
        """Default reference / value placement, overridable through ref_at / val_at / ref_j / val_j."""
        ref_at, val_at = kw.get('ref_at'), kw.get('val_at')
        ref_j, val_j = kw.get('ref_j'), kw.get('val_j')
        name = p.sym.name
        rot = p.rot
        two_pin = name in PASSIVE
        if ref_at is None:
            if two_pin and rot in (0, 180):
                ref_at, ref_j = (1.6, -1.27), 'lc'
            else:
                ref_at, ref_j = self.ic_ref(p)
                if two_pin:
                    ref_at, ref_j = (0.0, -2.9), 'cc'
        if val_at is None:
            if two_pin and rot in (0, 180):
                val_at, val_j = (1.6, 1.27), 'lc'
            elif two_pin:
                val_at, val_j = (0.0, 3.3), 'cc'
            elif name == 'D_Schottky':
                val_at, val_j = (0.0, 3.5), 'cb'
            elif name == 'LED':
                val_at, val_j = (0.0, 4.2), 'cb'
            elif name == 'SW_Push':
                val_at, val_j = (0.0, 3.9), 'cb'
            elif name == 'TestPoint':
                val_at, val_j = (1.9, 1.5), 'lb'
            elif name.startswith('Q_'):
                val_at, val_j = (2.2, 4.2), 'cb'
            else:
                val_at, val_j = self.ic_val(p)
        p.ref_at, p.val_at = ref_at, val_at
        p.ref_j, p.val_j = ref_j or 'cb', val_j or 'cb'
        p.hide_val = kw.get('hide_val', False)
        p.hide_ref = kw.get('hide_ref', False)
        if p.rot in (90, 270) and not p.is_power:       # turned sideways: the file carries no anchor,
            p.ref_j = p.val_j = 'cc'                    # KiCad centres such a field both ways

    def ic_ref(self, p):
        """Reference centred above the topmost pin end."""
        ys = [v[1] for v in p.pins.values()]
        return ((0.0, min(ys) - p.y - 2.2), 'cb')

    def ic_val(self, p):
        """Value centred below the lowest pin end (bottom pins print their name below)."""
        ys = [v[1] for v in p.pins.values()]
        return ((0.0, max(ys) - p.y + 4.2), 'cb')

    def power(self, net, x, y, rot=0, text_at=None, text_j='cb', hide=False):
        """Power symbol for net `net` with its pin at x, y.  rot 0: arrow up, 180: arrow down."""
        sym = POWER[net]
        self.npw += 1
        p = Part(self, sym, 'power', '#PWR%03d' % self.npw, net, x, y, rot, in_bom=False)
        self.parts.append(p)
        if text_at is None:
            text_at = {0: (0.0, -3.81), 180: (0.0, 3.81)}[rot]
        p.ref_at, p.val_at = (0, 0), text_at
        p.ref_j, p.val_j = 'cc', text_j
        p.hide_ref, p.hide_val = True, (hide or net == 'GND')
        self.register(p)
        return p

    def gnd(self, x, y):
        return self.power('GND', x, y, 0, hide=True)

    def flag(self, x, y, rot=0):
        """PWR_FLAG with its pin at x, y.  rot 0: diamond above the pin, 180: below."""
        self.nfl += 1
        p = Part(self, POWER['PWR_FLAG'], 'power', '#FLG%03d' % self.nfl, 'PWR_FLAG', x, y, rot, in_bom=False)
        self.parts.append(p)
        p.ref_at, p.val_at = (0, 0), (0, 0)
        p.ref_j, p.val_j = 'cc', 'cc'
        p.hide_ref, p.hide_val = True, True
        return p

    def wire(self, *pts):
        """Polyline of axis aligned segments.  Accepts points or a list of points."""
        if len(pts) == 1 and isinstance(pts[0], (list, tuple)) and isinstance(pts[0][0], (list, tuple)):
            pts = tuple(pts[0])
        pts = [(r2(a[0]), r2(a[1])) for a in pts]          # points or pin tuples (x, y, direction)
        for a, b in zip(pts, pts[1:]):
            if a == b:
                continue
            if a[0] != b[0] and a[1] != b[1]:
                raise ValueError('diagonal wire %r -> %r' % (a, b))
            self.wires.append((a, b))

    def stub(self, pin, d=2.54):
        """Short wire leaving a pin and the point where it ends: (x, y, prot) -> (x, y)."""
        dx, dy = self.outdir(pin[2], d)
        end = (r2(pin[0] + dx), r2(pin[1] + dy))
        self.wire((pin[0], pin[1]), end)
        return end

    def label(self, text, x, y, side='r', stub=0.0, prot=None):
        """Local label.  side 'r': text right of the anchor, 'l': text left, 'u': upward."""
        if prot is not None and stub:
            dx, dy = self.outdir(prot, stub)
            x, y = r2(x + dx), r2(y + dy)
        rot = {'r': 0, 'l': 180, 'u': 90, 'd': 270}[side]
        j = {'r': 'left bottom', 'l': 'right bottom', 'u': 'left bottom', 'd': 'right bottom'}[side]
        self.labels.append((text, r2(x), r2(y), rot, j))
        jj = {'r': 'lb', 'l': 'rb'}.get(side)
        if jj == 'lb':
            self.all_texts.append((None, text, text_box(text, x + 0.4, y - 0.4, S, 'lb')))
        elif jj == 'rb':
            self.all_texts.append((None, text, text_box(text, x - 0.4, y - 0.4, S, 'rb')))
        return (x, y)

    def net_at(self, pin, text, side=None, stub=2.54):
        """Label on a short stub leaving a pin."""
        dx, dy = self.outdir(pin[2], stub)
        if side is None:
            side = {0: 'l', 180: 'r', 90: 'd', 270: 'u'}[pin[2]]
        x, y = r2(pin[0] + dx), r2(pin[1] + dy)
        self.wire((pin[0], pin[1]), (x, y))
        return self.label(text, x, y, side)

    def power_at(self, net, pin, stub=2.54, **kw):
        """Power symbol on a short stub leaving a pin (must leave the pin straight)."""
        dx, dy = self.outdir(pin[2], stub)
        x, y = r2(pin[0] + dx), r2(pin[1] + dy)
        if net == 'GND' and pin[2] == 270:        # pin already points down: hang the symbol on the pin end
            return self.gnd(pin[0], pin[1])
        rot = 180 if dy > 0 or dx else 0
        if net == 'GND':
            if dy < 0:
                raise ValueError('GND must hang below its pin')
            if dx != 0:
                raise ValueError('GND symbol needs a vertical stub')
        else:
            if dy > 0:
                raise ValueError('power arrow must point up')
        self.wire((pin[0], pin[1]), (x, y))
        return self.power(net, x, y, 0, **kw)

    def nc(self, x, y):
        self.ncs.append((r2(x), r2(y)))

    def nc_pin(self, pin):
        self.nc(pin[0], pin[1])

    def text(self, s, x, y, size=S, bold=False, justify='lb'):
        self.texts.append((s, r2(x), r2(y), size, bold, justify))
        self.all_texts.append((None, s, text_box(s, x, y, size, justify)))

    def block(self, title, x0, y0, x1, y1, color):
        self.blocks.append((title, x0, y0, x1, y1, color))
        self.text(title, x0 + 2.54, y0 + 4.318, 1.524, bold=True)        # title inside the top left corner
        self.title_boxes.append((title, text_box(title, x0 + 2.54, y0 + 4.318, 1.524, 'lb'), (x0, y0, x1, y1)))

    # ---------------------------------------------------------------- connectivity
    def connection_points(self):
        pts = {}
        for p in self.parts:
            for num, (x, y, _) in p.pins.items():
                pts.setdefault((x, y), {'pins': [], 'labels': 0})['pins'].append((p, num))
        for (t, x, y, rot, j) in self.labels:
            pts.setdefault((x, y), {'pins': [], 'labels': 0})['labels'] += 1
        return pts

    def split_and_junctions(self):
        """Split wires where something connects in their middle; return (segments, junction points)."""
        cpts = self.connection_points()
        ends = set()
        for a, b in self.wires:
            ends.add(a)
            ends.add(b)
        cut = set(cpts) | ends
        segs = []
        for (x1, y1), (x2, y2) in self.wires:
            if x1 == x2:
                inside = [p for p in cut if p[0] == x1 and min(y1, y2) < p[1] < max(y1, y2)]
                inside.sort(key=lambda p: p[1], reverse=(y2 < y1))
            else:
                inside = [p for p in cut if p[1] == y1 and min(x1, x2) < p[0] < max(x1, x2)]
                inside.sort(key=lambda p: p[0], reverse=(x2 < x1))
            chain = [(x1, y1)] + inside + [(x2, y2)]
            for a, b in zip(chain, chain[1:]):
                segs.append((a, b))
        at = {}
        for a, b in segs:
            at.setdefault(a, []).append((a, b))
            at.setdefault(b, []).append((a, b))
        junctions = []
        for pt, info in cpts.items():
            ws = at.get(pt, [])
            if len(ws) >= 3:
                junctions.append(pt)
            elif len(ws) == 2 and info['pins']:
                (a1, b1), (a2, b2) = ws
                o1 = (b1[0] - a1[0], b1[1] - a1[1])
                o2 = (b2[0] - a2[0], b2[1] - a2[1])
                if abs(o1[0] * o2[1] - o1[1] * o2[0]) > 1e-6:        # not collinear
                    junctions.append(pt)
            elif len(ws) == 1 and len(info['pins']) >= 2:
                junctions.append(pt)
        return segs, junctions

    def nets(self):
        """{net name: {(ref, pin)}} computed from the sheet model (used by the lint)."""
        segs, _ = self.split_and_junctions()
        parent = {}

        def find(a):
            parent.setdefault(a, a)
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
        for a, b in segs:
            union(a, b)
        names = {}
        for (t, x, y, rot, j) in self.labels:
            names.setdefault(find((x, y)), t)
        for p in self.parts:
            if p.is_power and p.value not in ('PWR_FLAG',):
                names.setdefault(find((p.x, p.y)), p.value)
        out = {}
        for p in self.parts:
            if p.is_power:
                continue
            for num, (x, y, _) in p.pins.items():
                out.setdefault(names.get(find((x, y)), 'N%x' % (hash(find((x, y))) & 0xffffff)), set()).add((p.ref, num))
        wnet = {}
        for a, b in segs:
            r = find(a)
            wnet.setdefault(r, names.get(r, 'N%x' % (hash(r) & 0xffffff)))
        return out, wnet, find

    # ---------------------------------------------------------------- output
    @staticmethod
    def field_justify(part, j):
        """Justification tokens for the file.  KiCad mirrors both anchors of the fields of a symbol
        turned 180 deg or flipped, so such a part gets the mirrored tokens for the look `j` describes;
        a symbol turned 90 or 270 deg gets none (its fields are centred either way)."""
        if part.is_power or part.rot in (0, 180):
            if part.rot == 180 or getattr(part, 'mirror', None):
                j = {'l': 'r', 'r': 'l'}.get(j[0], 'c') + {'b': 't', 't': 'b'}.get(j[1], 'c')
            return jtok(j)
        return ''

    def prop(self, name, value, x, y, rot, hide, justify, size=S, color=None):
        h = '\n\t\t\t(hide yes)' if hide else ''
        j = ('\n\t\t\t\t(justify %s)' % justify) if justify else ''
        if color:
            j += '\n\t\t\t\t(color %d %d %d 1)' % color
        return ('\t\t(property "%s" "%s"\n\t\t\t(at %s %s %s)\n\t\t\t(show_name no)\n'
                '\t\t\t(do_not_autoplace yes)%s\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size %s %s)\n'
                '\t\t\t\t)%s\n\t\t\t)\n\t\t)\n') % (name, value, r2(x), r2(y), rot, h, size, size, j)

    def lib_block(self, prefix, sym):
        s = sym.sexpr()
        head = '(symbol "%s"' % sym.name
        i = s.index(head)
        s = s[:i] + '(symbol "%s:%s"' % (prefix, sym.name) + s[i + len(head):]
        return s + '\n'

    def write(self, path, title='', rev='', date='', comment=''):
        used = sorted(set(p.sym.name for p in self.parts if not p.is_power))
        usedp = sorted(set(p.sym.name for p in self.parts if p.is_power))
        libsec = '(lib_symbols\n' + ''.join(self.lib_block('wifi-uart', PARTS[n]) for n in used) + \
            ''.join(self.lib_block('power', POWER[n]) for n in usedp) + ')\n'
        out = []
        for p in self.parts:
            pt = 90 if p.rot in (90, 270) else 0
            on_board = 'no' if p.is_power else 'yes'
            in_bom = 'no' if (p.is_power or not p.in_bom) else 'yes'
            u = self.uuids.setdefault(p.ref, STABLE.get(p.ref) or uid())
            L = ['\t(symbol\n\t\t(lib_id "%s:%s")\n\t\t(at %s %s %s)\n\t\t(unit %d)\n\t\t(body_style 1)\n'
                 '\t\t(exclude_from_sim no)\n\t\t(in_bom %s)\n\t\t(on_board %s)\n\t\t(dnp %s)\n\t\t(uuid "%s")\n'
                 % (p.lib, p.sym.name, p.x, p.y, p.rot, p.unit, in_bom, on_board, 'yes' if p.dnp else 'no', u)]
            mir = '\n\t\t(mirror x)' if getattr(p, 'mirror', None) else ''
            jref = self.field_justify(p, p.ref_j)
            jval = self.field_justify(p, p.val_j)
            size = p.field_size if hasattr(p, 'field_size') else S
            L[-1] = L[-1].replace('\t\t(unit %d)\n' % p.unit, mir + '\n\t\t(unit %d)\n' % p.unit, 1)
            L.append(self.prop('Reference', p.ref, p.x + p.ref_at[0], p.y + p.ref_at[1], pt, p.hide_ref, jref, size))
            L.append(self.prop('Value', p.value, p.x + p.val_at[0], p.y + p.val_at[1], pt, p.hide_val, jval, size))
            for k in ('Footprint', 'Datasheet'):
                v = p.footprint if k == 'Footprint' else ''
                L.append(self.prop(k, v, p.x, p.y, pt, True, '', size))
            for k, v in p.fields.items():
                if v:
                    L.append(self.prop(k, v, p.x, p.y, pt, True, '', size))
            for num in p.sym.table():
                L.append('\t\t(pin "%s"\n\t\t\t(uuid "%s")\n\t\t)\n' % (num, uid()))
            L.append('\t\t(instances\n\t\t\t(project "%s"\n\t\t\t\t(path "/%s"\n\t\t\t\t\t(reference "%s")\n'
                     '\t\t\t\t\t(unit %d)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n' % (PROJ, ROOT, p.ref, p.unit))
            out.append(''.join(L))
        segs, junctions = self.split_and_junctions()
        for (x1, y1), (x2, y2) in segs:
            out.append('\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n'
                       '\t\t\t(type default)\n\t\t)\n\t\t(uuid "%s")\n\t)\n' % (x1, y1, x2, y2, uid()))
        for (x, y) in sorted(set(junctions)):
            out.append('\t(junction\n\t\t(at %s %s)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "%s")\n\t)\n'
                       % (x, y, uid()))
        for (t, x, y, rot, j) in self.labels:
            col = self.colors.get(t)
            cj = (' (color %d %d %d 1)' % col) if col else ''      # inside the font block, where this KiCad reads it
            out.append('\t(label "%s"\n\t\t(at %s %s %s)\n\t\t(fields_autoplaced yes)\n\t\t(effects\n'
                       '\t\t\t(font\n\t\t\t\t(size %s %s)%s\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n'
                       '\t)\n' % (t, x, y, rot, S, S, cj, j, uid()))
        for (x, y) in self.ncs:
            out.append('\t(no_connect\n\t\t(at %s %s)\n\t\t(uuid "%s")\n\t)\n' % (x, y, uid()))
        for (btitle, x0, y0, x1, y1, col) in self.blocks:      # not `title`: that is the sheet title
            out.append('\t(rectangle\n\t\t(start %s %s)\n\t\t(end %s %s)\n\t\t(stroke\n\t\t\t(width 0.254)\n'
                       '\t\t\t(type default)\n\t\t\t(color %s %s %s 1)\n\t\t)\n\t\t(fill\n\t\t\t(type none)\n\t\t)\n'
                       '\t\t(uuid "%s")\n\t)\n' % (x0, y0, x1, y1, col[0], col[1], col[2], uid()))
        for (s, x, y, size, bold, justify) in self.texts:
            b = '\n\t\t\t\t(bold yes)' if bold else ''
            out.append('\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %s %s 0)\n\t\t(effects\n\t\t\t(font\n'
                       '\t\t\t\t(size %s %s)%s\n\t\t\t)\n\t\t\t%s\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
                       % (s.replace('\\', '\\\\').replace('"', '\\"'), x, y, size, size, b, jline(justify), uid()))
        sch = ('(kicad_sch\n\t(version 20250114)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n'
               '\t(uuid "%s")\n\t(paper "A3")\n' % ROOT)
        if title:
            sch += '\t(title_block\n\t\t(title "%s")\n\t\t(date "%s")\n\t\t(rev "%s")\n%s\t)\n' % (
                title, date, rev, ('\t\t(comment 1 "%s")\n' % comment) if comment else '')
        sch += libsec + ''.join(out) + '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'
        open(path, 'w', encoding='utf-8').write(sch)
        return len(self.parts), len(segs), len(self.labels), len(junctions)
