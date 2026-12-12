# -*- coding: utf-8 -*-
"""Build wifi-uart.kicad_sch from build_data.py."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import schlib as L
import build_data as D

BASE = r'E:/PCB/ESP32C5-uart/boards/wifi-uart'
OUT = BASE + '/wifi-uart.kicad_sch'
LIBS = {
    'wifi-uart': BASE + '/libs/wifi-uart.kicad_sym',
    'wifi-uart-common': BASE + '/libs/wifi-uart-common.kicad_sym',
}

SYMS = {}
BLOCKS = {}
CONN_HIDE = {'HTT-BM0924-0408-G01', 'AFC07-S06ECA-00', 'PH2.0-4PWT', 'PH2.0-2P-LT'}
for nick, path in LIBS.items():
    parsed = L.parse_lib(path)
    for name, (blk, pins) in parsed.items():
        key = nick + ':' + name
        SYMS[key] = pins
        if name in CONN_HIDE:
            blk = blk.replace('(symbol "%s"' % name,
                              '(symbol "%s"\n      (pin_names (offset 0) hide)' % name, 1)
        BLOCKS[key] = L.prefix_block(blk, name, key)
# power nick
for name, (blk, pins) in L.parse_lib(LIBS['wifi-uart-common']).items():
    key = 'power:' + name
    SYMS[key] = pins
    BLOCKS[key] = L.prefix_block(blk, name, key)

SHIFT = {
    'usb': (0, -8), 'chg': (0, -35), 'buck': (0, -95), 'boost': (0, -138),
    'mcu': (-112, -80), 'disp': (-190, 0), 'sd': (-190, -65),
    'btn': (-150, -95), 'led': (-120, -115),
}
for _p in D.P:
    _dx, _dy = SHIFT[_p['mod']]
    _p['x'] = round(_p['x'] + _dx, 2)
    _p['y'] = round(_p['y'] + _dy, 2)
PLACES = {p['ref']: p for p in D.P}
TUNE = {
    'J1': (55.88, 42.88),
    'U2': (60, 95), 'D3': (60, 80), 'R3': (20, 88), 'D4': (30, 88, 90),
    'C7': (20, 105), 'C5': (88, 95), 'C6': (98, 95), 'R2': (80, 100),
    'Q2': (120, 90), 'R1': (110, 100), 'BT1': (145, 90),
    'R4': (175, 80), 'R5': (175, 100), 'C4': (188, 90), 'C2': (160, 108),
    'U3': (60, 152), 'C8': (25, 124), 'C9': (45, 124), 'C10': (65, 124),
    'C11': (25, 183), 'C12': (45, 183), 'C13': (65, 183), 'C15': (85, 183),
    'R6': (20, 152), 'R7': (20, 162), 'C14': (38, 152, 270), 'R33': (326.19, 74.93), 'R27': (285, 79.51),
    'R8': (85, 140), 'L1': (85, 160), 'R12': (77.47, 27.64), 'R13': (77.47, 37.8), 'R15': (121.92, 52.96),
    'U4': (55, 218), 'Q3': (22, 232), 'L2': (30, 212.92, 90), 'D2': (38, 220, 270),
    'C18': (110, 208), 'C19': (125, 208), 'C16': (110, 228), 'C17': (125, 228),
    'R9': (50, 230), 'R10': (50, 240), 'R11': (90, 228), 'R30': (250, 214), 'D7': (250, 224), 'D5': (270, 224), 'R31': (270, 234), 'D6': (290, 224), 'R32': (290, 234), 'J5': (220, 240), 'R29': (320, 160, 90), 'R18': (320, 172.49, 90), 'R28': (320, 186, 90), 'C25': (315, 198, 90), 'C26': (315, 208, 90), 'R22': (330, 130, 270), 'R20': (345, 130, 270), 'R21': (360, 130, 270), 'SW1': (350.09, 230), 'SW2': (316.09, 230), 'SW3': (380.09, 230), 'SW4': (333.09, 250), 'SW5': (363.09, 250), 'R23': (350.19, 220), 'R24': (316.19, 220), 'R25': (380.19, 220), 'R26': (333.19, 240),
}
for _r, _v in TUNE.items():
    PLACES[_r]['x'], PLACES[_r]['y'] = _v[0], _v[1]
    if len(_v) > 2:
        PLACES[_r]['rot'] = _v[2]


def pin_xy(ref, num):
    p = PLACES[ref]
    px, py, rot = SYMS[p['lib']][num]
    if p['rot'] == 0:
        return (round(p['x'] + px, 2), round(p['y'] - py, 2), rot)
    if p['rot'] == 90:
        return (round(p['x'] - py, 2), round(p['y'] - px, 2), (rot + 90) % 360)
    if p['rot'] == 180:
        return (round(p['x'] - px, 2), round(p['y'] + py, 2), (rot + 180) % 360)
    if p['rot'] == 270:
        return (round(p['x'] + py, 2), round(p['y'] + px, 2), (rot + 270) % 360)
    raise ValueError('rot')

def mod_of(ref):
    return PLACES[ref]['mod']

def outdir(rot):
    return {0: (-2.54, 0), 180: (2.54, 0), 90: (0, 2.54), 270: (0, -2.54)}[rot % 360]

body = []
power_syms = []
wire_segs = []
junctions = set()
labels = []
ncs = []
pwr_count = [0]
flag_count = [0]
power_placed = set()
labeled_nets = set()
GND_GROUP = {'U1': {'1','28','29'}}
LABEL_NETS = {'CST_INT', 'I2C_SDA', 'I2C_SCL', 'SD_CS', 'UART_TX', 'UART_RX'}

def add_wire(x1, y1, x2, y2):
    if (x1, y1) == (x2, y2):
        return
    wire_segs.append((x1, y1, x2, y2))

def add_power(net, x, y, pinrot):
    dx, dy = outdir(pinrot)
    sx, sy = round(x + dx, 2), round(y + dy, 2)
    if net == 'GND':
        prot = 180 if dy < 0 else 0
    else:
        prot = 180 if dy > 0 else 0
    if (net, sx, sy) in power_placed:
        return
    power_placed.add((net, sx, sy))
    pr = pinrot % 360
    if pr == 0:
        vo = (-7.62, 0)
    elif pr == 180:
        vo = (7.62, 0)
    elif pr == 90:
        vo = (0, 7.62)
    else:
        vo = (0, -7.62)
    pwr_count[0] += 1
    ref = '#PWR%03d' % pwr_count[0]
    power_syms.append((ref, net, sx, sy, prot, vo))
    add_wire(x, y, sx, sy)

def add_label(text, x, y, pinrot):
    dx, dy = outdir(pinrot)
    lx, ly = round(x + dx, 2), round(y + dy, 2)
    add_wire(x, y, lx, ly)
    j = 'right' if pinrot % 360 == 0 else 'left'
    labels.append((text, lx, ly, j))

def route(points):
    pts = []
    for p in points:
        if p not in pts:
            pts.append(p)
    if len(pts) < 2:
        return
    if len(pts) == 2:
        (x1, y1), (x2, y2) = pts
        if x1 == x2 or y1 == y2:
            add_wire(x1, y1, x2, y2)
        else:
            xm = round((x1 + x2) / 2, 2)
            add_wire(x1, y1, xm, y1)
            add_wire(xm, y1, xm, y2)
            add_wire(xm, y2, x2, y2)
        return
    ys = sorted(p[1] for p in pts)
    ty = ys[len(ys) // 2]
    xs = [p[0] for p in pts]
    minx, maxx = min(xs), max(xs)
    add_wire(minx, ty, maxx, ty)
    for (x, y) in pts:
        if y != ty:
            add_wire(x, y, x, ty)
        # junction if the branch meets the bus away from its ends
        if x not in (minx, maxx):
            junctions.add((x, ty))
        elif y != ty:
            junctions.add((x, ty))

# symbol instances
for p in D.P:
    pins = SYMS[p['lib']]
    ys = []
    for n, (px, py, rot) in pins.items():
        if p['rot'] == 0:
            ys.append(p['y'] - py)
        else:
            ys.append(p['y'] + px)
    ref_y = round(min(ys) - 3.0, 2)
    val_y = round(max(ys) + 3.0, 2)
    fields = {'Footprint': p['fp'], 'Datasheet': '', 'MPN': p['mpn'],
              'LCSC Part': p['lcsc'], 'Manufacturer': p['mfr']}
    is_passive = p['lib'].split(':')[1] in ('R_Small','C_Small','L_Small','LED_Small','Fuse_Small','SW_Push','TestPoint')
    if is_passive:
        if p['lib'].endswith('SW_Push'):
            ro, vo = (0, -4.0), (0, 4.0)
        elif p['lib'].endswith('LED_Small'):
            ro, vo = (2.5, -2.5), (2.5, 2.5)
        elif p['rot'] in (90, 270):
            ro, vo = (0, -3.6), (0, 3.6)
        else:
            ro, vo = (2.0, -1.0), (2.0, 1.0)
    else:
        ro, vo = (0, ref_y - p['y']), (0, val_y - p['y'])
    body.append(L.inst(p['lib'], p['ref'], p['val'], p['x'], p['y'], p['rot'],
                       fields, list(pins.keys()),
                       in_bom=not (p['ref'] in ('TP1','TP2')), on_board=True,
                       dnp=(p['ref'] in ('R14','R15')),
                       ref_off=ro, val_off=vo, ref_size=1.0, val_size=1.0,
                       hide_val=(p['ref'] in ('TP1','TP2','J1','J3','J5'))))

# nets
for net, pins in D.NETS.items():
    if not pins:
        continue
    resolved = []
    for ref, num in pins:
        if ref not in PLACES:
            print('MISSING ref', ref, 'in net', net)
            continue
        if num not in SYMS[PLACES[ref]['lib']]:
            print('MISSING pin', ref, num, 'in net', net)
            continue
        x, y, rot = pin_xy(ref, num)
        resolved.append((mod_of(ref), ref, num, x, y, rot))
    if not resolved:
        continue
    if net in LABEL_NETS:
        for mod, ref, num, x, y, rot in resolved:
            add_label(net, x, y, rot)
        continue
    if net in D.POWER_NETS:
        grouped = []
        for mod, ref, num, x, y, rot in resolved:
            if net == 'GND' and ref in GND_GROUP and num in GND_GROUP[ref]:
                grouped.append((x, y))
                continue
            add_power(net, x, y, rot)
        if grouped:
            pts = sorted(set(grouped), key=lambda p: p[1])
            for a, b in zip(pts, pts[1:]):
                add_wire(a[0], a[1], b[0], b[1])
            x, y = pts[-1]
            pwr_count[0] += 1
            pref = '#PWR%03d' % pwr_count[0]
            power_syms.append((pref, 'GND', x, y + 2.54, 0, (0, 0)))
            add_wire(x, y, x, y + 2.54)
            power_placed.add(('GND', x, y + 2.54))
        continue
    mods = set(r[0] for r in resolved)
    for mod in mods:
        grp = [r for r in resolved if r[0] == mod]
        if len(grp) >= 2:
            route([(r[3], r[4]) for r in grp])
        if len(mods) > 1:
            r = grp[0]
            add_label(net, r[3], r[4], r[5])
        elif len(grp) == 1:
            r = grp[0]
            add_label(net, r[3], r[4], r[5])

# no-connects
for ref, num in D.NC_PINS:
    if ref in PLACES and num in SYMS[PLACES[ref]['lib']]:
        x, y, rot = pin_xy(ref, num)
        ncs.append((x, y))

# power flags
FLAGS = ['VBUS', '5V_CHG', 'VSYS', 'VBAT', '+3V3', '3V3_EXT', '3V3_IN', 'GND']
for i, net in enumerate(FLAGS):
    x, y = 20 + i * 20, 270
    pwr_count[0] += 1
    pref = '#PWR%03d' % pwr_count[0]
    power_syms.append((pref, net, x, y, 0, (0, -7.62)))
    flag_count[0] += 1
    fref = '#FLG%03d' % flag_count[0]
    power_syms.append((fref, 'PWR_FLAG', x, y - 3.81, 0, (0, 0)))
    add_wire(x, y, x, y - 3.81)

# build file
lib_used = sorted(set(p['lib'] for p in D.P) | {'power:GND', 'power:+3V3', 'power:5V_CHG',
                                                 'power:VSYS', 'power:VBAT', 'power:VBUS',
                                                 'power:3V3_EXT', 'power:3V3_IN',
                                                 'power:PWR_FLAG'})
libsec = '(lib_symbols\n' + '\n'.join(BLOCKS[k] for k in lib_used if k in BLOCKS) + '\n)\n'

for ref, net, x, y, rot, vo in power_syms:
    if net == 'PWR_FLAG':
        lib = 'power:PWR_FLAG'
        val = 'PWR_FLAG'
        inb = False
    else:
        lib = 'power:' + net
        val = net
        inb = False
    if net in ('GND', 'PWR_FLAG'):
        hv = True
    elif net in labeled_nets:
        hv = True
    else:
        hv = False
        labeled_nets.add(net)
    vj = 'right' if vo[0] < 0 else 'left'
    body.append(L.inst(lib, ref, val, x, y, rot, {}, ['1'], in_bom=inb, on_board=False,
                       ref_off=(0, 3.81), val_off=vo, hide_ref=True, hide_val=hv, val_size=1.0,
                       val_justify=vj))

items = ''.join(body)
for (x1, y1, x2, y2) in wire_segs:
    items += L.wire(x1, y1, x2, y2)
for (x, y) in sorted(junctions):
    items += L.junction(x, y)
for (t, x, y, j) in labels:
    items += L.label(t, x, y, justify=j)
for (x, y) in ncs:
    items += L.no_connect(x, y)

boxes = [
    ('USB input & diode OR', 15, 15, 195, 70, (200, 60, 60)),
    ('Li-ion charger & battery', 15, 74, 195, 115, (210, 120, 40)),
    ('3V3 buck (TPS63070)', 15, 118, 110, 195, (60, 100, 200)),
    ('External 3V3 boost (SX1308)', 15, 198, 160, 260, (0, 140, 140)),
    ('ESP32-C5 module', 196, 8, 300, 135, (40, 140, 60)),
    ('LEDs & UART', 196, 205, 300, 265, (150, 130, 0)),
    ('Display & touch', 305, 15, 390, 148, (140, 80, 160)),
    ('microSD', 305, 152, 390, 214, (150, 100, 50)),
    ('Buttons', 300, 216, 395, 258, (180, 60, 120)),
]
for title, x0, y0, x1, y1, col in boxes:
    items += L.rect(x0, y0, x1, y1, col)
    items += L.text(title, x0 + 2, y0 - 2, 2.0)

notes = [
    'AP2004 is a boost (2.5-5.5V in); it cannot buck VSYS to 3.3V.',
    '3V3 rail uses the in-stock TPS63070 buck-boost (2A); AP2004 is a spare.',
    'LCD 24P FPC and CST816S 6P pinouts are assumed; verify on the panel.',
    'UART0 goes direct to PH2.0-4P; keys follow the EC11 pad arrangement.',
]
items += L.rect(196, 140, 298, 200, (100, 100, 100))
items += L.text('Notes', 198, 138, 2.0)
for i, line in enumerate(notes):
    items += L.text(line, 198, 147 + i * 8, 1.6, bold=False)

sch = ('(kicad_sch\n\t(version 20250114)\n\t(generator "eeschema")\n'
       '\t(generator_version "10.0")\n\t(uuid "%s")\n\t(paper "A3")\n'
       '\t(title_block\n\t\t(title "ESP32-C5 WiFi-UART Bridge (Watch)")\n'
       '\t\t(date "2026-11-19")\n\t\t(rev "A")\n\t\t(comment 1 "Built from .backplane/intent.md")\n\t)\n'
       '%s%s\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'
       % (L.ROOT, libsec, items))
open(OUT, 'w', encoding='utf-8').write(sch)
print('wrote', OUT, 'symbols', len(D.P) + len(power_syms), 'wires', len(wire_segs),
      'labels', len(labels), 'junctions', len(junctions), 'nc', len(ncs))
