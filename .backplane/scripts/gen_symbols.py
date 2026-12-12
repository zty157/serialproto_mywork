# -*- coding: utf-8 -*-
"""The project's self-contained symbol libraries.

    python gen_symbols.py <libs dir>

Writes <dir>/wifi-uart.kicad_sym (parts) and <dir>/wifi-uart-power.kicad_sym (power symbols).
The symbols the official KiCad library has are taken from there unchanged (official(), below);
only what it does not have is drawn here from the datasheet, so the sheet stays readable and
every pad number is listed.  Nothing points to a system library: the build copies what it uses
into the project library, so the project opens anywhere.
An official symbol with several body units (BAT54SDW: four single diodes) keeps them: its Sym
carries one Sym per unit in .units, and the sheet places the units one by one (sch_core.Sheet.part).
The cell is the official Device:Battery_Cell: its leads are soldered to two pads of the board
(gen_footprints.DERIVED), there is no battery connector.

Library frame: x right, y up (KiCad convention).  All pin ends sit on the 1.27 mm grid.
Pin numbers come from:
  ESPC5-32-H4  ESP32-C5-WROOM-1 datasheet v1.3 table 3-1 (DOIT module is pin compatible)
  TP4054       TOPPOWER TP4054 datasheet, pin functions (SOT23-5)
  SX1308       SX1308 datasheet pin description
  RT9013       MSKSEMI RT9013 datasheet (pin table, SOT-23-5)
  RCLAMP0522P  the fab's catalog symbol (1,2 in; 3,4 GND; 5,6 out)
  diodes/LEDs  official Device:D_Schottky and Device:LED: pin 1 = K, pin 2 = A, as the official footprints
"""
import os
import sys
import uuid

PW = 'passive'
BI = 'bidirectional'


def n(v):
    """Round to 0.001 mm and print without float noise (12.700000000000001 -> 12.7)."""
    if isinstance(v, (int, float)):
        return ('%.3f' % v).rstrip('0').rstrip('.') if v != int(v) else '%d' % v
    return v


class Sym:
    def __init__(self, name, ref, value, offset=1.016, hide_names=False, hide_numbers=False,
                 power=False, fill='background'):
        self.name, self.ref, self.value = name, ref, value
        self.opts = []
        if hide_numbers:
            self.opts.append('(pin_numbers hide)')
        self.opts.append('(pin_names (offset %s)%s)' % (offset, ' hide' if hide_names else ''))
        self.power = power
        self.fill = fill
        self.g = []       # graphics (s-expression strings)
        self.shapes = []  # ('rect', x0, y0, x1, y1) | ('poly', [(x, y), ...]) | ('circle', cx, cy, r) | ('arc', sx, sy, mx, my, ex, ey)
        self.pins = []    # (etype, num, name, x, y, rot, length)
        self.fields = []  # (name, value, x, y, hide, justify)
        self.desc = ''
        self.units = []   # a symbol with several body units (official multi-unit symbols): one Sym per
                          # unit, each with the graphics it shows (shared ones included) and its own pins
        self.common = None  # the Sym holding the graphics every unit shows, written once as _0_1
        self.own = []     # of a unit: the graphics that belong to that unit alone

    def view(self, unit=1):
        """What a placed body unit looks like: the unit's own Sym, or the whole symbol when it has
        only one unit."""
        return self.units[unit - 1] if self.units and unit <= len(self.units) else self

    # ---- graphics
    def rect(self, x0, y0, x1, y1, fill=None, width=0.254):
        self.g.append('(rectangle (start %s %s) (end %s %s) (stroke (width %s) (type default)) (fill (type %s)))'
                      % (n(x0), n(y0), n(x1), n(y1), n(width), fill or self.fill))
        self.shapes.append(('rect', x0, y0, x1, y1))

    def poly(self, pts, fill='none', width=0.254):
        p = ' '.join('(xy %s %s)' % (n(x), n(y)) for x, y in pts)
        self.g.append('(polyline (pts %s) (stroke (width %s) (type default)) (fill (type %s)))' % (p, n(width), fill))
        self.shapes.append(('poly', list(pts)))

    def circle(self, cx, cy, r, fill='none', width=0.254):
        self.g.append('(circle (center %s %s) (radius %s) (stroke (width %s) (type default)) (fill (type %s)))'
                      % (n(cx), n(cy), n(r), n(width), fill))
        self.shapes.append(('circle', cx, cy, r))

    def arc(self, sx, sy, mx, my, ex, ey, width=0.254):
        self.g.append('(arc (start %s %s) (mid %s %s) (end %s %s) (stroke (width %s) (type default)) (fill (type none)))'
                      % (n(sx), n(sy), n(mx), n(my), n(ex), n(ey), n(width)))
        self.shapes.append(('arc', sx, sy, mx, my, ex, ey))

    def text(self, s, x, y, size=1.27, justify='bottom'):
        """Text inside a symbol.  This KiCad's library parser only accepts the plain form
        (text "..." (at x y 0) (effects ...)), so no exclude_from_sim or uuid token is written."""
        j = ' (justify %s)' % justify if justify else ''
        self.g.append('(text "%s" (at %s %s 0) (effects (font (size %s %s))%s))'
                      % (s, n(x), n(y), n(size), n(size), j))

    # ---- pins
    def pin(self, etype, num, name, x, y, rot, length=2.54):
        """rot: the direction the pin runs from its connection end toward the body.
        0: toward +x (pin on the LEFT of the body); 90: toward +y (pin BELOW the body);
        180: toward -x (pin on the RIGHT); 270: toward -y (pin ABOVE the body)."""
        self.pins.append((etype, num, name, round(x, 3), round(y, 3), rot, round(length, 3)))
        return self

    def pins_side(self, items, x, y0, step, rot, length=2.54):
        """items: [(num, name, etype)], laid out from y0 downward (step negative) or upward."""
        y = y0
        for num, name, et in items:
            if num is not None:
                self.pin(et, num, name, x, y, rot, length)
            y += step
        return self

    def field(self, name, value, x, y, hide=False, justify=''):
        self.fields.append((name, value, x, y, hide, justify))
        return self

    # ---- output
    def sexpr(self):
        o = ['  (symbol "%s"%s' % (self.name, '\n    (power)' if self.power else '')]
        o += ['    ' + x for x in self.opts]
        o += ['    (exclude_from_sim no)', '    (in_bom yes)', '    (on_board yes)']
        for (name, value, x, y, hide, justify) in self.fields:
            o.append('    (property "%s" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))%s%s))'
                     % (name, value, n(x), n(y), (' (justify %s)' % justify) if justify else '',
                        ' (hide yes)' if hide else ''))
        if self.desc:
            o.append('    (property "Description" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))' % self.desc)

        def pins(pins):
            for (etype, num, name, x, y, rot, length) in pins:
                o.append('      (pin %s line (at %s %s %s) (length %s) (name "%s" (effects (font (size 1.27 1.27))))'
                         ' (number "%s" (effects (font (size 1.27 1.27)))))' % (etype, n(x), n(y), n(rot), n(length), name, num))

        if self.units:                # one sub-symbol per body unit, the shared graphics in _0_1
            if self.common and self.common.g:
                o.append('    (symbol "%s_0_1"' % self.name)
                o += ['      ' + g for g in self.common.g]
                o.append('    )')
            for k, u in enumerate(self.units, 1):
                o.append('    (symbol "%s_%d_1"' % (self.name, k))
                o += ['      ' + g for g in u.own]
                pins(u.pins)
                o.append('    )')
        else:
            if self.g:
                o.append('    (symbol "%s_0_1"' % self.name)
                o += ['      ' + g for g in self.g]
                o.append('    )')
            o.append('    (symbol "%s_1_1"' % self.name)
            pins(self.pins)
            o.append('    )')
        o.append('  )')
        return '\n'.join(o)

    def table(self):
        """{pin number: (name, x, y, rot)} for the layout script."""
        return {p[1]: (p[2], p[3], p[4], p[5]) for p in self.pins}


def _std_fields(s, ref_x, ref_y, val_x, val_y):
    s.field('Reference', s.ref, ref_x, ref_y).field('Value', s.value, val_x, val_y)
    s.field('Footprint', '', 0, 0, hide=True).field('Datasheet', '~', 0, 0, hide=True)


# ---------------------------------------------------------------- official library symbols
KICAD_SYMBOLS = 'D:/Program Files/KiCad/10.0/share/kicad/symbols/'
ALIASES = {'R': 'R_Small_US', 'C': 'C_Small', 'L': 'L_Small'}    # keys the layout scripts place these under


def _parse(txt):
    """Parse one s-expression into nested lists; quoted strings keep their quotes."""
    def parse(s, i):
        out = []
        while i < len(s):
            c = s[i]
            if c.isspace():
                i += 1
            elif c == '(':
                sub, i = parse(s, i + 1)
                out.append(sub)
            elif c == ')':
                return out, i + 1
            elif c == '"':
                j = i + 1
                while s[j] != '"':
                    j += 2 if s[j] == chr(92) else 1
                out.append(s[i:j + 1])
                i = j + 1
            else:
                j = i
                while j < len(s) and not s[j].isspace() and s[j] not in '()':
                    j += 1
                out.append(s[i:j])
                i = j
        return out, i
    return parse(txt, 0)[0]


def _kids(node, tag):
    return [x for x in node if isinstance(x, list) and x and x[0] == tag]


def _node_end(txt, i):
    depth, quoted = 0, False
    while i < len(txt):
        c = txt[i]
        if c == '"':
            quoted = not quoted
        elif not quoted:
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    return i + 1
        i += 1
    raise ValueError('unbalanced s-expression')


_OFFICIAL = {}


def official(lib, name):
    """A symbol of the official KiCad library, kept as it is (name, pins, graphics), read from the
    KiCad 10 installation of this machine and written into the project library."""
    if lib not in _OFFICIAL:
        _OFFICIAL[lib] = {}
    if name not in _OFFICIAL[lib]:
        txt = open(KICAD_SYMBOLS + lib + '.kicad_sym', encoding='utf-8').read()
        i = txt.index('(symbol "%s"' % name)
        node = _parse(txt[i:_node_end(txt, i)])[0]

        def prop(key):
            return [q[2].strip('"') for q in _kids(node, 'property') if q[1].strip('"') == key][0]

        def hidden(part):
            return any(k[1] == 'yes' for k in _kids(part, 'hide'))

        names = _kids(node, 'pin_names')
        style = dict(offset=float(_kids(names[0], 'offset')[0][1]) if names else 1.016,
                     hide_names=bool(names and hidden(names[0])),
                     hide_numbers=any(hidden(k) for k in _kids(node, 'pin_numbers')))
        s = Sym(name, prop('Reference'), name, **style)

        def read(unit, target, own=None):
            """The graphics and pins of one sub-symbol into `target`; what it adds to the graphics goes
            to `own` as well when given."""
            before = len(target.g)
            for g in unit:
                if not isinstance(g, list):
                    continue
                stroke, fill = _kids(g, 'stroke'), _kids(g, 'fill')
                width = float(_kids(stroke[0], 'width')[0][1]) if stroke else 0.254
                kind = _kids(fill[0], 'type')[0][1] if fill else 'none'
                num = lambda v: float(v[1])       # noqa: E731
                pts = lambda tag: [float(c) for v in _kids(_kids(g, tag)[0], 'xy') for c in v[1:3]]     # noqa: E731
                if g[0] == 'rectangle':
                    a, b = _kids(g, 'start')[0], _kids(g, 'end')[0]
                    target.rect(num(a), float(a[2]), num(b), float(b[2]), fill=kind, width=width)
                elif g[0] == 'polyline':
                    target.poly(list(zip(pts('pts')[0::2], pts('pts')[1::2])), fill=kind, width=width)
                elif g[0] == 'circle':
                    c = _kids(g, 'center')[0]
                    target.circle(num(c), float(c[2]), float(_kids(g, 'radius')[0][1]), fill=kind, width=width)
                elif g[0] == 'arc':
                    a, m, b = (_kids(g, t)[0] for t in ('start', 'mid', 'end'))
                    target.arc(num(a), float(a[2]), num(m), float(m[2]), num(b), float(b[2]), width=width)
                elif g[0] == 'text':
                    at = _kids(g, 'at')[0]
                    target.text(g[1].strip('"'), num(at), float(at[2]))
            if own is not None:
                own.extend(target.g[before:])
            for q in _kids(unit, 'pin'):
                at = _kids(q, 'at')[0]
                if not hidden(q):
                    target.pin(q[1], _kids(q, 'number')[0][1].strip('"'), _kids(q, 'name')[0][1].strip('"'),
                               num(at), float(at[2]), int(float(at[3])), float(_kids(q, 'length')[0][1]))

        # "NAME_a_b": a is the body unit (0 = graphics every unit shows), b the body style
        subs = _kids(node, 'symbol')
        unit_of = lambda un: int(un[1].strip('"').rsplit('_', 2)[1])     # noqa: E731
        nums = sorted({unit_of(un) for un in subs})
        if not nums or max(nums) <= 1:          # one body unit, as every symbol had so far
            for unit in subs:
                read(unit, s)
        else:                                   # several body units: kept, one Sym per unit
            s.common = Sym(name, s.ref, name, **style)
            for unit in subs:
                if unit_of(unit) == 0:
                    read(unit, s.common)
            for k in nums:
                if k == 0:
                    continue
                u = Sym(name, s.ref, name, **style)
                u.g = list(s.common.g)
                u.shapes = list(s.common.shapes)
                for unit in subs:
                    if unit_of(unit) == k:
                        read(unit, u, u.own)
                s.units.append(u)
        s.desc = prop('Description') if any(q[1].strip('"') == 'Description' for q in _kids(node, 'property')) else ''
        _OFFICIAL[lib][name] = s
    return _OFFICIAL[lib][name]



# ---------------------------------------------------------------- ICs
def TP4054():
    """TOPPOWER TP4054 (the fab's C32574): same pins as every TP4054/TP4055 clone."""
    u = Sym('TP4054', 'U', 'TP4054')
    u.rect(-7.62, 7.62, 7.62, -7.62)
    u.pins_side([('4', 'VCC', 'power_in'), ('2', 'GND', 'power_in')], -10.16, 5.08, -10.16, 0)
    u.pins_side([('1', 'CHRG', 'open_collector'), ('3', 'BAT', PW), ('5', 'PROG', 'input')], 10.16, 5.08, -5.08, 180)
    _std_fields(u, 0, 10.16, 0, -10.16)
    u.desc = 'Single cell Li-ion linear charger: 1 CHRG, 2 GND, 3 BAT, 4 VCC, 5 PROG'
    return u


def SX1308():
    u = Sym('SX1308', 'U', 'SX1308')
    u.rect(-7.62, 7.62, 7.62, -5.08)
    u.pins_side([('5', 'IN', 'power_in'), ('4', 'EN', 'input'), ('6', 'NC', 'no_connect')], -10.16, 5.08, -5.08, 0)
    u.pins_side([('1', 'SW', PW), ('3', 'FB', 'input')], 10.16, 5.08, -10.16, 180)
    u.pin('power_in', '2', 'GND', 0, -7.62, 90)
    _std_fields(u, 0, 10.16, 0, -12.7)
    u.desc = '1.2 MHz 2 A step-up converter: 1 SW, 2 GND, 3 FB, 4 EN, 5 IN, 6 NC'
    return u


def RT9013():
    """MSKSEMI RT9013-33GB-MS (the fab's C7434207): 1 VIN, 2 GND, 3 CE, 4 NC, 5 VOUT, the same
    order as Richtek's SOT-23-5 (DS9013-10 pin table)."""
    u = Sym('RT9013', 'U', 'RT9013')
    u.rect(-7.62, 7.62, 7.62, -7.62)
    u.pins_side([('1', 'VIN', 'power_in'), ('3', 'EN', 'input'), ('4', 'NC', 'no_connect')], -10.16, 5.08, -5.08, 0)
    u.pins_side([('5', 'VOUT', 'power_out')], 10.16, 5.08, -5.08, 180)
    u.pin('power_in', '2', 'GND', 0, -10.16, 90)
    _std_fields(u, 0, 10.16, 0, -12.7)
    u.desc = '500 mA LDO, 3.3 V fixed: 1 VIN, 2 GND, 3 EN (CE), 4 NC, 5 VOUT'
    return u


def RCLAMP0522P():
    u = Sym('RCLAMP0522P', 'U', 'RCLAMP0522P')
    u.rect(-6.35, 5.08, 6.35, -8.89)
    u.pins_side([('1', 'I/O1', PW), ('2', 'I/O2', PW)], -8.89, 2.54, -5.08, 0)
    u.pins_side([('6', 'I/O1', PW), ('5', 'I/O2', PW)], 8.89, 2.54, -5.08, 180)
    u.pin('power_in', '3', 'GND', -2.54, -11.43, 90).pin('power_in', '4', 'GND', 2.54, -11.43, 90)
    _std_fields(u, 0, 7.62, 0, -13.97)
    u.desc = 'Two-line USB ESD array, flow-through: 1+6 I/O1, 2+5 I/O2, 3+4 GND'
    return u


def ESPC5():
    u = Sym('ESPC5-32-H4', 'U', 'ESPC5-32-H4', offset=1.27)
    u.rect(-20.32, 33.02, 20.32, -33.02)
    u.pin('power_in', '2', '3V3', 0, 35.56, 270)
    u.pins_side([('13', 'IO13', BI), ('14', 'IO14', BI), ('25', 'TX0', BI), ('24', 'RX0', BI),
                 ('16', 'IO5', BI), ('10', 'IO8', BI), ('11', 'IO9', BI), ('15', 'IO28', BI),
                 ('6', 'IO0', BI), ('7', 'IO1', BI), ('3', 'EN', 'input')], -22.86, 27.94, -5.08, 0)
    u.pins_side([('18', 'IO27', BI), ('17', 'IO4', BI), ('23', 'IO24', BI), ('12', 'IO10', BI),
                 ('9', 'IO7', BI), ('8', 'IO6', BI), ('21', 'IO23', BI), ('27', 'IO26', BI),
                 ('4', 'IO2', BI), ('5', 'IO3', BI), ('19', 'IO15', BI), ('26', 'IO25', BI)],
                22.86, 27.94, -5.08, 180)
    for x, num in ((-12.7, '1'), (-7.62, '28'), (-2.54, '29')):
        u.pin('power_in', num, 'GND', x, -35.56, 90)
    for x, num in ((7.62, '20'), (12.7, '22')):
        u.pin('no_connect', num, 'NC', x, -35.56, 90)
    u.text('Wi-Fi 6  BLE  802.15.4', 0, -4.445)
    u.text('RISC-V  4 MB flash', 0, -6.985)
    _std_fields(u, 0, 38.1, 0, -43.18)
    u.desc = 'DOIT ESP32-C5 module, pinout of ESP32-C5-WROOM-1'
    return u


# ---------------------------------------------------------------- connectors
def USB_C():
    u = Sym('USB_C_16P', 'J', 'USB-C 16P', offset=0.762)
    u.rect(-10.16, 33.02, 10.16, -22.86)
    rows = [('A4', 'VBUS', 30.48), ('A9', 'VBUS', 27.94), ('B4', 'VBUS', 25.4), ('B9', 'VBUS', 22.86),
            (None, None, None),
            ('A1', 'GND', 17.78), ('A12', 'GND', 15.24), ('B1', 'GND', 12.7), ('B12', 'GND', 10.16),
            (None, None, None),
            ('A6', 'DP1', 5.08), ('B6', 'DP2', 2.54),
            (None, None, None),
            ('A7', 'DN1', -2.54), ('B7', 'DN2', -5.08),
            (None, None, None),
            ('A8', 'SBU1', -10.16), ('B8', 'SBU2', -12.7),
            (None, None, None),
            ('A5', 'CC1', -17.78), ('B5', 'CC2', -20.32)]
    for num, name, y in rows:
        if num is None:
            continue
        et = 'power_in' if name in ('VBUS', 'GND') else PW
        u.pin(et, num, name, 12.7, y, 180)
    for x in (-7.62, -2.54, 2.54, 7.62):
        u.pin(PW, str(1 + int((x + 7.62) / 5.08)), '~', x, -25.4, 90)
    u.text('SHIELD', -9.144, -20.32, justify='left bottom')
    _std_fields(u, 0, 38.1, 0, -40.64)
    u.desc = 'USB 2.0 Type-C receptacle: 16 contacts + 4 shell pads'
    return u


def LCD_FPC():
    """OK-14F024-04, 24 contacts + 4 shell pads, wired as in the customer's reference drawing:
    1 GND; 2..12 touch electrodes (to the CST816S on this board); 13 backlight return;
    14 GND; 15 GND; 16 GND; 17 MOSI; 18 RESET; 19 DC; 20 SCLK; 21 GND; 22+23 supply; 24 GND."""
    u = Sym('LCD_FPC_24P', 'J', 'LCD OK-14F024-04', offset=0.762)
    u.rect(-7.62, 30.48, 7.62, -45.72)
    u.pins_side([('1', 'GND', 'power_in'), ('2', 'S1L', PW), ('3', 'S2L', PW), ('4', 'S3L', PW),
                 ('5', 'S4L', PW), ('6', 'S5L', PW), ('7', 'S6L', PW), ('8', 'S7R', PW), ('9', 'S8R', PW),
                 ('10', 'S9R', PW), ('11', 'S10R', PW), ('12', 'S11R', PW)], -10.16, 27.94, -5.08, 0)
    # right side in the order of the reference drawing's wiring: supply, signals, backlight, grounds
    u.pins_side([('22', 'VCC', 'power_in'), ('23', 'VCC', 'power_in'), (None, None, None),
                 ('20', 'SCLK', PW), ('19', 'DC', PW), ('18', 'RESET', PW), ('17', 'MOSI', PW),
                 (None, None, None), ('13', 'LEDK', PW), (None, None, None),
                 ('24', 'GND', 'power_in'), ('21', 'GND', 'power_in'), ('16', 'GND', 'power_in'),
                 ('15', 'GND', 'power_in'), ('14', 'GND', 'power_in')], 10.16, 27.94, -5.08, 180)
    for x, num in ((-5.08, '26'), (5.08, '25')):
        u.pin('power_in', num, '~', x, 35.56, 270, 5.08)
    for x, num in ((-5.08, '28'), (5.08, '27')):
        u.pin('power_in', num, '~', x, -50.8, 90, 5.08)
    _std_fields(u, 0, 41.91, 0, -57.15)
    u.desc = ('LCD flex connector OK-14F024-04: 1+14..16+21+24 GND, 2..12 touch electrodes, 13 LEDK,'
              ' 17 MOSI, 18 RESET, 19 DC, 20 SCLK, 22+23 VCC, 25..28 shell')
    return u


def CST816S():
    """Hynitron CST816S, QFN-20 + exposed pad (pad 21), pin numbers of its datasheet."""
    u = Sym('CST816S', 'U', 'CST816S')
    u.rect(-7.62, 30.48, 7.62, -43.18)
    u.pins_side([('20', 'IRQ', 'output'), ('19', 'SDA', BI), ('18', 'SCL', BI), ('17', 'RST', 'input'),
                 ('16', 'VDDA', 'power_in'), ('15', 'CMOD1', PW), ('1', 'CMOD0', PW)], -10.16, 15.24, -5.08, 0)
    u.pins_side([('2', 'S1L', PW), ('3', 'S2L', PW), ('4', 'S3L', PW), ('5', 'S4L', PW), ('6', 'S5L', PW),
                 ('7', 'S6L', PW), ('8', 'S7R', PW), ('9', 'S8R', PW), ('10', 'S9R', PW),
                 ('11', 'S10R', PW), ('12', 'S11R', PW)], 10.16, 25.4, -5.08, 180)
    # unused channels are drawn longer so their numbers clear the no-connect crosses
    u.pin('no_connect', '13', 'S12R', 15.24, -33.02, 180, 7.62)
    u.pin('no_connect', '14', 'S13R', 15.24, -38.1, 180, 7.62)
    u.pin('power_in', '21', 'EP', 0, -45.72, 90)
    _std_fields(u, 0, 26.67, 0, -49.53)
    u.desc = ('Capacitive touch controller: 1 CMOD0, 2..11 S1L..S10R, 12 S11R, 13 S12R, 14 S13R, 15 CMOD1/S14,'
              ' 16 VDDA, 17 RST, 18 SCL, 19 SDA, 20 IRQ, 21 exposed pad')
    return u


def MICROSD():
    u = Sym('MicroSD_TF', 'J', 'TF-123', offset=0.762)
    u.rect(-12.7, 15.24, 12.7, -15.24)
    u.pins_side([('1', 'DAT2', PW), ('2', 'DAT3/CS', PW), ('3', 'CMD', PW), ('5', 'CLK', PW),
                 ('7', 'DAT0', PW), ('8', 'DAT1', PW)], -15.24, 12.7, -5.08, 0)
    u.pins_side([('6', 'VSS', 'power_in'), ('9', 'CD', 'no_connect'), (None, None, None),
                 ('10', 'SHELL', 'power_in'), ('11', 'SHELL', 'power_in'), ('12', 'SHELL', 'power_in'),
                 ('13', 'SHELL', 'power_in')], 15.24, 10.16, -2.54, 180)
    u.pin('power_in', '4', 'VDD', 0, 17.78, 270)
    _std_fields(u, 0, 20.32, 0, -17.78)
    u.desc = 'microSD push-pull card socket (XUNPU TF-123), used in SPI mode'
    return u


def PH2_4P():
    u = Sym('PH2.0-4P', 'J', 'UART / 3V3', offset=0.762)
    u.rect(-7.62, 12.7, 7.62, -17.78)
    # 3V3 sits 10.16 above TX and RX 12.7 below it: each signal row has room for its series resistor
    # and for the clamp on the official BAT54S symbol (a horizontal pair with its common pin outside)
    u.pins_side([('1', '3V3', 'power_in'), ('3', 'TX', PW)], 10.16, 10.16, -10.16, 180)
    u.pin(PW, '4', 'RX', 10.16, -12.7, 180)
    for x, num in ((-5.08, '2'), (0, '5'), (5.08, '6')):
        u.pin('power_in', num, 'GND' if num == '2' else 'MP', x, -20.32, 90)
    _std_fields(u, 0, 17.78, 0, -22.86)
    u.desc = '2.0 mm 4-pin header: 1 3V3_EXT, 2 GND, 3 TX, 4 RX, 5+6 shell'
    return u


# ---------------------------------------------------------------- power symbols
def power_symbols():
    S = []
    for name in ('+3V3', 'VBUS', '5V_CHG', 'VSYS', 'VBAT', '3V3_EXT', '3V3_IN'):
        s = Sym(name, '#PWR', name, hide_names=True, hide_numbers=True, power=True, fill='none')
        s.poly([(0, 0), (0, 1.27)], width=0.2032)
        s.poly([(-0.762, 1.27), (0, 2.54), (0.762, 1.27), (-0.762, 1.27)], width=0.2032)
        s.pin('power_in', '1', name, 0, 0, 270, 0)
        _std_fields(s, 0, 1.905, 0, 3.81)
        s.fields[0] = s.fields[0][:4] + (True, '')     # reference hidden
        s.desc = 'Power symbol: net %s' % name
        S.append(s)

    g = Sym('GND', '#PWR', 'GND', hide_names=True, hide_numbers=True, power=True, fill='none')
    g.poly([(0, 0), (0, -1.27)], width=0.2032)
    g.poly([(-1.27, -1.27), (1.27, -1.27)], width=0.2032)
    g.poly([(-0.762, -1.905), (0.762, -1.905)], width=0.2032)
    g.poly([(-0.254, -2.54), (0.254, -2.54)], width=0.2032)
    g.pin('power_in', '1', 'GND', 0, 0, 90, 0)
    _std_fields(g, 0, -3.81, 0, -6.35)
    g.fields[0] = g.fields[0][:4] + (True, '')
    g.desc = 'Power symbol: net GND'
    S.append(g)

    f = Sym('PWR_FLAG', '#FLG', 'PWR_FLAG', hide_names=True, hide_numbers=True, power=True, fill='none')
    f.poly([(0, 0), (0, 1.27), (-1.016, 1.905), (0, 2.54), (1.016, 1.905), (0, 1.27)], width=0.2032)
    f.pin('power_out', '1', 'pwr', 0, 0, 90, 0)
    _std_fields(f, 0, 1.905, 0, 3.81)
    f.fields[0] = f.fields[0][:4] + (True, '')
    f.desc = 'Special symbol for telling ERC where power comes from'
    S.append(f)
    return S


def parts():
    """The project's symbols: those the official KiCad library has come from there, the rest is drawn
    here from the datasheet of the part (they are not in the official library)."""
    return [official('Device', 'R_Small_US'), official('Device', 'C_Small'), official('Device', 'L_Small'),
            official('Device', 'D_Schottky'), official('Device', 'LED'), official('Device', 'Fuse'),
            official('Switch', 'SW_Push'), official('Connector', 'TestPoint'), official('Diode', 'BAT54SDW'),
            official('Transistor_FET', 'Q_NMOS_GSD'), official('Transistor_FET', 'Q_PMOS_GSD'),
            TP4054(), SX1308(), RT9013(), RCLAMP0522P(), ESPC5(),
            USB_C(), LCD_FPC(), CST816S(), MICROSD(), PH2_4P(), official('Device', 'Battery_Cell')]


HEADER = ('(kicad_symbol_lib\n  (version 20241209)\n  (generator "gen_symbols.py")\n'
          '  (generator_version "9.0")\n\n')


def write(outdir):
    os.makedirs(outdir, exist_ok=True)
    a = outdir + '/wifi-uart.kicad_sym'
    b = outdir + '/wifi-uart-power.kicad_sym'
    open(a, 'w', encoding='utf-8').write(HEADER + '\n'.join(s.sexpr() for s in parts()) + '\n)\n')
    open(b, 'w', encoding='utf-8').write(HEADER + '\n'.join(s.sexpr() for s in power_symbols()) + '\n)\n')
    print('wrote', a, len(parts()), 'symbols;', b, len(power_symbols()), 'symbols')


if __name__ == '__main__':
    write(sys.argv[1])
