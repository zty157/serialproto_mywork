# -*- coding: utf-8 -*-
"""The sheet itself: every part, wire, label and block, module by module.

Coordinates are sheet millimetres (y down).  Parts keep the reference, value and ordering data
of the verified first build (build_data.py); only the drawing is new.

The sheet carries no notes and no revision records (the user wants such content in the document only,
boards/wifi-uart/README.md): the only free text on it is the title of each block.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_data as D      # noqa: E402  (part metadata: footprint, MPN, catalog number, maker)
import sch_core as C       # noqa: E402  (text width, to place fields of turned parts)

META = {p['ref']: p for p in D.P}
VALUE_FIX = {'F1': '1.1A', 'J5': 'UART / 3V3'}          # printed values that differ from the first build

# block colours (r, g, b)
C_USB = (0, 110, 170)
C_PWR = (205, 110, 0)
C_BAT = (160, 125, 0)
C_MCU = (0, 135, 60)
C_PER = (110, 60, 185)
C_UI = (170, 40, 120)

# label colours, one per group of nets (symbol fields cannot be coloured)
NET_COLOR = {}
for n in ('SPI_SCLK', 'SPI_MOSI', 'SPI_MISO', 'LCD_DC', 'SD_CS'):
    NET_COLOR[n] = (0, 100, 200)          # SPI bus and its selects
for n in ('I2C_SDA', 'I2C_SCL', 'CST_INT'):
    NET_COLOR[n] = (150, 60, 190)         # I2C
for n in ('UART_TX', 'UART_RX'):
    NET_COLOR[n] = (200, 90, 0)           # UART
for n in ('USB_DP', 'USB_DM'):
    NET_COLOR[n] = (0, 140, 120)          # USB 2.0
for n in ('KEY_OK', 'KEY_UP', 'KEY_DN', 'KEY_BOOT', 'EN'):
    NET_COLOR[n] = (190, 40, 120)         # keys
for n in ('BL_CTRL', 'LED_STATUS', 'VBAT_SW'):
    NET_COLOR[n] = (120, 90, 0)           # backlight, status LED
TP_TXT = dict(hide_val=True, ref_at=(-1.3, -1.27), ref_j='rc')      # test point: reference left of the circle
SW_TXT = dict(ref_at=(0, 6.3), val_at=(0, 3.8))                 # push button: value, then reference, below


def meta(ref):
    m = META[ref]
    return dict(footprint=m['fp'], value=VALUE_FIX.get(ref, m['val']),
                fields={'MPN': m['mpn'], 'LCSC Part': m['lcsc'], 'Manufacturer': m['mfr']})


def part(sheet, ref, name=None, x=None, y=None, rot=0, **kw):
    """Place part `ref` with its stored footprint / MPN / value on symbol `name`."""
    m = meta(ref)
    kw.setdefault('footprint', m['footprint'])
    f = kw.pop('fields', None)
    kw['fields'] = m['fields'] if f is None else dict(m['fields'], **f)
    kw.setdefault('value', m['value'])
    if ref in ('TP1', 'TP2', 'BT1'):       # nothing to order: test points, the cell soldered to its pads
        kw.setdefault('in_bom', False)
    if ref in ('R14', 'R15'):
        kw.setdefault('dnp', True)
    return sheet.part(name, ref, kw.pop('value'), x, y, rot, **kw)


# ------------------------------------------------------------------ left column, block 1
def usb_input(sheet):
    sheet.block('USB-C input & USB 2.0 data', 12.7, 12.7, 150, 86.36, C_USB)
    j1 = part(sheet, 'J1', 'USB_C_16P', 27.94, 53.34, ref_at=(0, -34.29), ref_j='rb', val_at=(1.27, -34.29), val_j='lb')
    P = j1.pin
    x = P('A4')[0]
    j = x + 2.54                        # pads are joined one grid step out, clear of their numbers

    def join(nums):
        for n in nums:
            sheet.wire(P(n)[:2], (j, P(n)[1]))
        sheet.wire((j, P(nums[0])[1]), (j, P(nums[-1])[1]))

    # VBUS: four pads joined; source symbol and ERC flag on top; power flows to the right
    join(('A4', 'A9', 'B4', 'B9'))
    yv = P('B9')[1]
    sheet.wire((j, P('A4')[1]), (j, yv - 7.62))
    sheet.flag(j, yv - 7.62)
    sheet.wire((48.26, yv), (48.26, yv - 5.08))
    sheet.power('VBUS', 48.26, yv - 5.08)
    # GND pads joined, ground symbol at the end of the lowest stub
    join(('A1', 'A12', 'B1', 'B12'))
    sheet.gnd(j, P('B12')[1])
    # D+ and D-: both pads of each pair joined, leaving 5.08 apart toward the ESD array
    join(('A6', 'B6'))
    join(('A7', 'B7'))
    xu = 86.36 - 8.89                      # left pins of the ESD array U5
    sheet.wire((j, P('B6')[1]), (xu, P('B6')[1]))
    sheet.wire((j, P('A7')[1]), (xu, P('A7')[1]))
    sheet.nc_pin(P('A8'))
    sheet.nc_pin(P('B8'))
    # CC1 / CC2: 5.1k to GND
    sheet.wire(P('A5')[:2], (55.88, P('A5')[1]))
    r12 = part(sheet, 'R12', 'R', 55.88, P('A5')[1] + 2.54)
    sheet.power_at('GND', r12.pin('2'))
    sheet.wire(P('B5')[:2], (45.72, P('B5')[1]))
    r13 = part(sheet, 'R13', 'R', 45.72, P('B5')[1] + 2.54)
    sheet.power_at('GND', r13.pin('2'))
    # shell pads
    sh = [P(str(i)) for i in (1, 2, 3, 4)]
    sheet.wire(sh[0], sh[3], (40.64, sh[3][1]))
    sheet.flag(40.64, sh[3][1])      # ground comes in on the USB shell
    sheet.wire((27.94, sh[0][1]), (27.94, sh[0][1] + 2.54))
    sheet.gnd(27.94, sh[0][1] + 2.54)

    # VBUS -> fuse -> Schottky -> 5V_CHG.  Official symbols: the fuse is drawn upright (turned 90 deg
    # here), a diode has pin 1 on the cathode and pin 2 on the anode; the current runs left to right,
    # so every diode that conducts that way is turned 180 deg (anode on the left).
    f1 = part(sheet, 'F1', 'Fuse', 55.88, yv, rot=90, ref_at=(5.08 + C.text_w('F1') / 2, -1.27), ref_j='cc',
              val_at=(5.08 + C.text_w('1.1A') / 2, 1.27), val_j='cc')
    d1 = part(sheet, 'D1', 'D_Schottky', 71.12, yv, rot=180)
    sheet.wire((j, yv), f1.pin('1')[:2])
    sheet.wire(f1.pin('2')[:2], d1.pin('2')[:2])
    c1 = part(sheet, 'C1', 'C', 86.36, yv + 2.54)
    c3 = part(sheet, 'C3', 'C', 96.52, yv + 2.54)
    sheet.wire(d1.pin('1')[:2], (c3.x, yv))
    sheet.wire((81.28, yv), (81.28, yv - 2.54))
    sheet.flag(81.28, yv - 2.54)
    sheet.wire((91.44, yv), (91.44, yv - 2.54))
    sheet.power('5V_CHG', 91.44, yv - 2.54)
    sheet.wire(c1.pin('2')[:2], c3.pin('2')[:2])
    sheet.wire((91.44, yv + 5.08), (91.44, yv + 7.62))
    sheet.gnd(91.44, yv + 7.62)

    # ESD array in the data lines, then the optional series resistors
    u5 = part(sheet, 'U5', 'RCLAMP0522P', 86.36, P('B6')[1] + 2.54, ref_at=(0, -7.62), ref_j='rb',
              val_at=(1.27, -7.62), val_j='lb')
    g1, g2 = u5.pin('3'), u5.pin('4')
    sheet.wire(g1[:2], g2[:2])
    sheet.wire((u5.x, g1[1]), (u5.x, g1[1] + 2.54))
    sheet.gnd(u5.x, g1[1] + 2.54)
    r14 = part(sheet, 'R14', 'R', 106.68, u5.pin('6')[1], rot=90)
    sheet.wire(u5.pin('6')[:2], r14.pin('1')[:2])
    sheet.net_at(r14.pin('2'), 'USB_DP', 'r')
    r15 = part(sheet, 'R15', 'R', 106.68, u5.pin('5')[1] + 5.08, rot=90)
    sheet.wire(u5.pin('5')[:2], (99.06, u5.pin('5')[1]), (99.06, r15.y), r15.pin('1')[:2])
    sheet.net_at(r15.pin('2'), 'USB_DM', 'r')


# ------------------------------------------------------------------ middle column, block 2
def mcu(sheet):
    sheet.block('ESP32-C5 module', 156.21, 12.7, 266.7, 137.16, C_MCU)
    u = part(sheet, 'U1', 'ESPC5-32-H4', 215.9, 78.74, ref_at=(3.81, -36.83), ref_j='lb',
             val_at=(0, -16.51), val_j='cb')
    P = u.pin
    # 3V3 in, decoupling on a short rail above the module
    xt, yt = P('2')[:2]
    sheet.wire((xt, yt), (xt, 33.02), (198.12, 33.02))
    sheet.wire((xt, 33.02), (xt, 30.48))
    sheet.power('+3V3', xt, 30.48)
    for ref, xx in (('C20', 198.12), ('C21', 208.28)):
        c = part(sheet, ref, 'C', xx, 35.56)
        sheet.power_at('GND', c.pin('2'))
    # grounds and the two NC pads
    for num in ('1', '28', '29'):
        sheet.power_at('GND', P(num))
    for num in ('20', '22'):
        sheet.nc_pin(P(num))
    # left side: labels straight off the pins
    for num, net in (('13', 'USB_DM'), ('14', 'USB_DP'), ('25', 'UART_TX'), ('24', 'UART_RX'), ('16', 'KEY_OK'),
                     ('10', 'KEY_UP'), ('11', 'KEY_DN'), ('15', 'KEY_BOOT'), ('7', 'VBAT_SENSE')):
        sheet.net_at(P(num), net, 'l')
    # IO0 test point
    tp1 = part(sheet, 'TP1', 'TestPoint', 185.42, P('6')[1], **TP_TXT)
    sheet.wire(P('6')[:2], (tp1.x, tp1.y))
    # EN: 10k up, 1u down, label to the keys and the panel resets
    xe = 177.8
    sheet.wire(P('3')[:2], (xe, P('3')[1]), (xe, 127.0))
    r16 = part(sheet, 'R16', 'R', 170.18, 114.3)
    sheet.wire((xe, 116.84), r16.pin('2')[:2])
    sheet.power_at('+3V3', r16.pin('1'))
    c22 = part(sheet, 'C22', 'C', 170.18, 124.46)
    sheet.wire((xe, 121.92), c22.pin('1')[:2])
    sheet.power_at('GND', c22.pin('2'))
    sheet.label('EN', xe, 127.0, 'r')
    # battery sense: divider R4 / R5 behind the PMOS Q4, so IO10 can disconnect it (VBAT_SW);
    # R36 pulls the gate up to VBAT, so the divider is off whenever IO10 is not driven low
    # The official PMOS symbol (turned 180 deg): source above, drain below, gate on the right.
    # R36 sits between the source node and the gate: it holds the gate at VBAT while IO10 floats.
    xd = 248.92                              # source / drain column
    q4 = part(sheet, 'Q4', 'Q_PMOS_GSD', xd + 2.54, 114.3, rot=180, ref_at=(-7.62, -2.54), val_at=(-8.89, 0))
    r36 = part(sheet, 'R36', 'R', 260.35, 111.76)        # pin 1 on the source node, pin 2 on the gate
    sheet.wire(q4.pin('2')[:2], r36.pin('1')[:2])        # source node
    sheet.power_at('VBAT', (256.54, 109.22, 270))
    sheet.wire(r36.pin('2')[:2], q4.pin('1')[:2], (q4.pin('1')[0], 116.84))     # gate, then the label stub
    sheet.label('VBAT_SW', q4.pin('1')[0], 116.84, 'r')
    r4 = part(sheet, 'R4', 'R', xd, 124.46, **LEFT)
    r5 = part(sheet, 'R5', 'R', xd, 129.54, **LEFT)
    sheet.wire(q4.pin('3')[:2], r4.pin('1')[:2])
    sheet.power_at('GND', r5.pin('2'))
    c4 = part(sheet, 'C4', 'C', 243.84, 129.54, **LEFT)
    sheet.wire(r4.pin('2')[:2], c4.pin('1')[:2])
    sheet.wire(r4.pin('2')[:2], (251.46, 127.0))        # label stub to the right of the divider
    sheet.label('VBAT_SENSE', 251.46, 127.0, 'r')
    sheet.power_at('GND', c4.pin('2'))
    # right side: labels straight off the pins; IO27 has its test point and pull-up
    for num, net in (('17', 'BL_CTRL'), ('23', 'LCD_DC'), ('12', 'VBAT_SW'), ('9', 'SPI_MOSI'), ('8', 'SPI_SCLK'),
                     ('21', 'SPI_MISO'), ('27', 'SD_CS'), ('4', 'I2C_SDA'), ('5', 'I2C_SCL'), ('19', 'CST_INT'),
                     ('26', 'LED_STATUS')):
        sheet.net_at(P(num), net, 'r')
    # IO7 is a strapping pin: 10k pull-down hung off the end of its label wire
    y7 = P('9')[1]
    sheet.wire((P('9')[0] + 2.54, y7), (257.54, y7))
    r19 = part(sheet, 'R19', 'R', 257.54, y7 + 2.54)
    sheet.power_at('GND', r19.pin('2'))
    p27 = P('18')
    tp2 = part(sheet, 'TP2', 'TestPoint', p27[0] + 5.08, p27[1] - 2.54, **TP_TXT)
    r27 = part(sheet, 'R27', 'R', p27[0] + 7.62, p27[1] - 2.54)
    sheet.wire(p27[:2], r27.pin('2')[:2])
    sheet.wire((tp2.x, tp2.y), (tp2.x, p27[1]))
    sheet.power_at('+3V3', r27.pin('1'))


# ------------------------------------------------------------------ left column, block 3
def ext_boost(sheet):
    sheet.block('External 3.3 V in, 5 V boost (feeds 5V_CHG)', 12.7, 88.9, 150, 137.16, C_PWR)
    Y = 111.76                                  # power row
    above = dict(ref_at=(0, -8.89), ref_j='rb', val_at=(1.27, -8.89), val_j='lb')     # ref + value on one line
    # 3V3_IN arrives from the connector block; input capacitors, EN pulled up by R11, L2 fed from the rail
    u4 = part(sheet, 'U4', 'SX1308', 86.36, Y + 5.08, **above)           # IN and SW on the power row
    U = u4.pin
    sheet.power('3V3_IN', 20.32, Y)
    sheet.wire((20.32, Y), U('5')[:2])
    c16 = part(sheet, 'C16', 'C', 45.72, Y + 2.54)
    c17 = part(sheet, 'C17', 'C', 58.42, Y + 2.54)
    for c in (c16, c17):
        sheet.power_at('GND', c.pin('2'))
    r11 = part(sheet, 'R11', 'R', 68.58, Y + 2.54)
    sheet.wire(U('4')[:2], r11.pin('2')[:2])              # EN pulled up to 3V3_IN by R11
    sheet.nc_pin(U('6'))
    sheet.power_at('GND', U('2'))
    l2 = part(sheet, 'L2', 'L', 86.36, Y - 15.24, rot=90)
    sheet.wire((73.66, Y), (73.66, l2.y), l2.pin('1')[:2])
    sheet.wire((78.74, l2.y), (78.74, l2.y - 2.54))
    sheet.flag(78.74, l2.y - 2.54)
    sheet.wire(l2.pin('2')[:2], (99.06, l2.y), (99.06, Y))

    # SW -> Schottky -> 5V_CHG, output capacitors, feedback divider
    d2 = part(sheet, 'D2', 'D_Schottky', 109.22, Y, rot=180)          # anode on the SW node
    sheet.wire(U('1')[:2], d2.pin('2')[:2])
    c18 = part(sheet, 'C18', 'C', 118.11, Y + 2.54, ref_at=(-1.6, -1.27), ref_j='rc', val_at=(-1.6, 1.27), val_j='rc')
    c19 = part(sheet, 'C19', 'C', 133.35, Y + 2.54)
    for c in (c18, c19):
        sheet.power_at('GND', c.pin('2'))
    r9 = part(sheet, 'R9', 'R', 123.19, Y + 2.54)
    r10 = part(sheet, 'R10', 'R', 123.19, Y + 12.7)
    sheet.wire(d2.pin('1')[:2], (c19.x, Y))
    sheet.wire((128.27, Y), (128.27, Y - 2.54))
    sheet.power('5V_CHG', 128.27, Y - 2.54)
    sheet.wire(U('3')[:2], (r9.x, U('3')[1]))        # FB straight across to the divider midpoint
    sheet.wire(r9.pin('2')[:2], r10.pin('1')[:2])
    sheet.power_at('GND', r10.pin('2'))


# ------------------------------------------------------------------ middle column, bottom: the connector
def uart(sheet):
    sheet.block('UART & 3.3 V connector: reverse and overvoltage protection', 156.21, 140.97,
                266.7, 187.96, C_PWR)
    Y = 163.83                                 # TX row; 3V3_EXT row is 10.16 above, RX row 10.16 below
    xj = 168.91
    j5 = part(sheet, 'J5', 'PH2.0-4P', xj, Y, ref_at=(0, -15.24), ref_j='rb', val_at=(1.27, -15.24), val_j='lb')
    P = j5.pin
    P1 = P('1')[1]
    # 3V3_EXT: pin 1 -> PMOS (pad 3 in, pad 2 out, gate to GND) -> 3V3_IN
    # its fields are centred (symbol turned sideways): shifted by half their width so they start right of
    # the ground symbol
    q3 = part(sheet, 'Q3', 'Q_PMOS_GSD', 233.68, P1 + 2.54, rot=90,
              ref_at=(2.54 + C.text_w('Q3') / 2, 7.0), val_at=(2.54 + C.text_w('AO3401A') / 2, 9.53))
    sheet.wire(P('1')[:2], q3.pin('3')[:2])
    sheet.wire((184.15, P1), (184.15, P1 - 2.54))
    sheet.power('3V3_EXT', 184.15, P1 - 2.54)
    sheet.wire((184.15, P1 - 2.54), (189.23, P1 - 2.54))
    sheet.flag(189.23, P1 - 2.54)
    sheet.power_at('GND', q3.pin('1'))
    sheet.wire(q3.pin('2')[:2], (243.84, P1), (243.84, P1 - 2.54))
    sheet.power('3V3_IN', 243.84, P1 - 2.54)
    # Both clamps are the two series pairs of one BAT54SDW (D8).  Its symbol of the official library has
    # four body units, a single diode each: 1 -> 6 and 6 -> 2 clamp TX (6 is the common pin), 4 -> 3 and
    # 3 -> 5 clamp RX (3 common); anode, common, cathode.  Each pair hangs 5.08 under its signal row as
    # two diodes in a row, conducting left to right: the first unit's anode goes to ground, the common
    # pin up to the row, the second unit's cathode to +3V3.
    xl, xr = 201.93, 212.09                 # the two units of a pair, their facing pin ends 2.54 apart
    for num, units, rref, net, tx in (('3', (1, 2), 'R37', 'UART_TX', True), ('4', (3, 4), 'R38', 'UART_RX', False)):
        row = P(num)[1]
        r = part(sheet, rref, 'R', 185.42, row, rot=90)          # pad 1 at the connector
        sheet.wire(P(num)[:2], r.pin('1')[:2])
        under = dict(ref_at=(0.0, 3.81), val_at=(0.0, 3.81))     # reference and value under the units
        d1 = part(sheet, 'D8', 'BAT54SDW', xl, row + 5.08, rot=180, unit=units[0], hide_val=True, **under)
        d2 = part(sheet, 'D8', 'BAT54SDW', xr, row + 5.08, rot=180, unit=units[1], hide_ref=True,
                  hide_val=tx, **under)                           # the value is printed once, under the RX pair
        ends = lambda d: (next(k for k, v in d.sym.table().items() if v[0] == 'A'),     # noqa: E731
                          next(k for k, v in d.sym.table().items() if v[0] == 'K'))
        a1, k1 = ends(d1)
        a2, k2 = ends(d2)
        assert k1 == a2, 'the pair must share its middle pin'
        xc = d1.pin(k1)[0] + 1.27                                # where the row comes down to the common pin
        sheet.wire(r.pin('2')[:2], (xc, row), (xc, row + 5.08))
        sheet.label(net, r.pin('2')[0], row, 'r')
        sheet.wire(d1.pin(k1)[:2], d2.pin(a2)[:2])               # the common pin joins both units
        xa, xk = d1.pin(a1)[0], d2.pin(k2)[0]
        sheet.wire(d1.pin(a1)[:2], (xa - 2.54, row + 5.08), (xa - 2.54, row + 7.62))
        sheet.gnd(xa - 2.54, row + 7.62)                         # anode of the first unit to ground
        sheet.wire(d2.pin(k2)[:2], (xk + 2.54, row + 5.08), (xk + 2.54, row))
        sheet.power('+3V3', xk + 2.54, row)                      # cathode of the second unit to the rail
    g = [P(str(i)) for i in (2, 5, 6)]
    sheet.wire(g[0], g[2])
    sheet.gnd(xj, g[0][1])


# ------------------------------------------------------------------ left column, block 4
LEFT = dict(ref_at=(-1.6, -1.27), ref_j='rc', val_at=(-1.6, 1.27), val_j='rc')      # text on the left


def charger(sheet):
    sheet.block('Li-ion charger, battery & power path', 12.7, 142.24, 150, 200.66, C_BAT)
    R, Y = 160.02, 180.34                 # charger row; battery / system row
    # 5V_CHG in, input capacitors
    sheet.power('5V_CHG', 22.86, R)
    c6 = part(sheet, 'C6', 'C', 45.72, R + 2.54)
    sheet.wire((22.86, R), c6.pin('1')[:2])
    c5 = part(sheet, 'C5', 'C', 35.56, R + 2.54)
    for c in (c5, c6):
        sheet.power_at('GND', c.pin('2'))
    # charger IC
    u2 = part(sheet, 'U2', 'TP4054', 66.04, R + 5.08, ref_at=(0, -10.16), val_at=(0, 10.16))
    U = u2.pin
    sheet.wire(c6.pin('1')[:2], U('4')[:2])
    sheet.wire(U('2')[:2], (53.34, U('2')[1]), (53.34, U('2')[1] + 2.54))
    sheet.gnd(53.34, U('2')[1] + 2.54)
    # charge LED: 5V_CHG -> R3 -> LED -> CHRG (open drain, lights while charging)
    d4 = part(sheet, 'D4', 'LED', 86.36, R, ref_at=(-1.27, -3.0), ref_j='rb', val_at=(1.27, -3.0), val_j='lb')   # current runs right to left: cathode (1) on the CHRG side
    r3 = part(sheet, 'R3', 'R', 96.52, R, rot=270)            # pad 1 on the 5V_CHG side, as on the board
    sheet.wire(U('1')[:2], d4.pin('1')[:2])
    sheet.wire(d4.pin('2')[:2], r3.pin('2')[:2])
    sheet.wire(r3.pin('1')[:2], (r3.x + 2.54, R), (r3.x + 2.54, R - 2.54))
    sheet.power('5V_CHG', r3.x + 2.54, R - 2.54)
    # program resistor
    r2 = part(sheet, 'R2', 'R', 81.28, R + 12.7, **LEFT)
    sheet.wire(U('5')[:2], r2.pin('1')[:2])
    sheet.power_at('GND', r2.pin('2'))
    # battery row: BAT -> C7, the cell on two solder pads, load-sharing PMOS -> VSYS
    q2 = part(sheet, 'Q2', 'Q_PMOS_GSD', 129.54, Y + 2.54, rot=90, ref_at=(0, -10.16), val_at=(0, -7.62))   # gate below, drain left, source right
    sheet.wire(U('3')[:2], (91.44, U('3')[1]), (91.44, Y), q2.pin('3')[:2])
    c7 = part(sheet, 'C7', 'C', 96.52, Y + 2.54)
    sheet.power_at('GND', c7.pin('2'))
    # Battery_Cell of the official library: 1 +, 2 -; the + pin sits on the VBAT row, - goes to ground below
    bt1 = part(sheet, 'BT1', 'Battery_Cell', 109.22, Y + 5.08, ref_at=(0, -7.62), ref_j='rb', val_at=(1.27, -7.62), val_j='lb')
    sheet.wire((bt1.x, bt1.pin('2')[1]), (bt1.x, bt1.pin('2')[1] + 2.54))
    sheet.gnd(bt1.x, bt1.pin('2')[1] + 2.54)
    sheet.wire((104.14, Y), (104.14, Y - 5.08))
    sheet.power('VBAT', 104.14, Y - 5.08)
    sheet.wire((104.14, Y - 2.54), (99.06, Y - 2.54))
    sheet.flag(99.06, Y - 2.54)
    # gate: 100k to GND, pulled up by 5V_CHG; the same 5V_CHG feeds VSYS through D3
    r1 = part(sheet, 'R1', 'R', q2.x, Y + 12.7, **LEFT)
    sheet.wire(q2.pin('1')[:2], r1.pin('1')[:2])
    sheet.power_at('GND', r1.pin('2'))
    d3 = part(sheet, 'D3', 'D_Schottky', 134.62, Y + 10.16, rot=180)
    sheet.wire((119.38, Y + 10.16), d3.pin('2')[:2])
    sheet.wire(d3.pin('1')[:2], (138.43, Y + 10.16), (138.43, Y), (138.43, Y - 7.62))
    sheet.power('5V_CHG', 119.38, Y + 7.62)
    sheet.wire((119.38, Y + 7.62), (119.38, Y + 10.16))
    # VSYS out
    c2 = part(sheet, 'C2', 'C', 142.24, Y + 2.54)
    sheet.power_at('GND', c2.pin('2'))
    sheet.wire(q2.pin('2')[:2], (c2.x, Y))
    sheet.power('VSYS', 138.43, Y - 7.62)
    sheet.wire((138.43, Y - 5.08), (143.51, Y - 5.08))
    sheet.flag(143.51, Y - 5.08)


# ------------------------------------------------------------------ left column, block 5
def ldo(sheet):
    sheet.block('3.3 V LDO (RT9013)', 12.7, 205.74, 150, 245.11, C_PWR)
    xv = 220.98                              # VIN / VOUT row
    u = part(sheet, 'U3', 'RT9013', 78.74, xv + 5.08, ref_at=(-7.62, -10.16), ref_j='lb',
             val_at=(-2.54, -10.16), val_j='lb')
    U = u.pin
    # VSYS in: capacitors, VIN; EN tied to VIN, the always-on connection of the datasheet
    sheet.power('VSYS', 20.32, xv)
    sheet.wire((20.32, xv), U('1')[:2])
    for ref, xx in (('C8', 45.72), ('C10', 54.61)):
        c = part(sheet, ref, 'C', xx, xv + 2.54)
        sheet.power_at('GND', c.pin('2'))
    sheet.wire((63.5, xv), (63.5, U('3')[1]), U('3')[:2])
    sheet.nc_pin(U('4'))
    sheet.power_at('GND', U('2'))
    # +3V3 out: capacitors
    sheet.wire(U('5')[:2], (144.78, xv), (144.78, xv - 2.54))
    sheet.power('+3V3', 144.78, xv - 2.54)
    for ref, xx in (('C11', 96.52), ('C15', 105.41)):
        c = part(sheet, ref, 'C', xx, xv + 2.54)
        sheet.power_at('GND', c.pin('2'))


# ------------------------------------------------------------------ middle column, below the module
def key(sheet, sw, res, net, xc, rt):
    """One key: pull-up `res` from the rail (none for the reset key), node label, switch to ground.
    The node sits 5.08 below the rail so every switch of a row is on the same line."""
    node = rt + 5.08
    r = None
    if res:
        r = part(sheet, res, 'R', xc, rt + 2.54)
        sheet.wire((xc - 1.27, node), (xc + 5.08, node))     # past the resistor's pin 2, out to the label
    else:
        sheet.wire((xc - 1.27, node), (xc + 5.08, node))
    sheet.label(net, xc - 1.27, node, 'l')               # clear of the resistor's zigzag
    s = part(sheet, sw, 'SW_Push', xc + 10.16, node, **SW_TXT)         # official SW_Push: contacts 10.16 apart
    sheet.wire(s.pin('2')[:2], (s.x + 5.08, node), (s.x + 5.08, node + 5.08))
    sheet.gnd(s.x + 5.08, node + 5.08)
    return r


def keys_leds(sheet):
    sheet.block('Keys', 272.8, 185.42, 407.3, 231.14, C_UI)
    rt = 198.12
    cols = (307.34, 337.82, 368.3)
    for xc, (sw, res, net) in zip(cols, (('SW1', 'R23', 'KEY_OK'), ('SW2', 'R24', 'KEY_UP'), ('SW3', 'R25', 'KEY_DN'))):
        key(sheet, sw, res, net, xc, rt)
    sheet.wire((cols[0] - 5.08, rt), (cols[-1], rt))
    sheet.power('+3V3', cols[0] - 5.08, rt)
    rt = 215.91
    r26 = key(sheet, 'SW4', 'R26', 'KEY_BOOT', cols[0], rt)
    sheet.power_at('+3V3', r26.pin('1'))
    key(sheet, 'SW5', None, 'EN', cols[1], rt)

    sheet.block('Status LEDs', 156.21, 193.04, 210.82, 236.22, C_UI)
    xa, xd = 163.83, 185.42
    la = 205.74
    r30 = part(sheet, 'R30', 'R', xd - 6.35, la, rot=90)
    d7 = part(sheet, 'D7', 'LED', xd, la, rot=180)
    sheet.wire((xa, la), r30.pin('1')[:2])
    sheet.wire(r30.pin('2')[:2], d7.pin('2')[:2])
    sheet.wire(d7.pin('1')[:2], (xd + 8.89, la), (xd + 8.89, la + 2.54))
    sheet.gnd(xd + 8.89, la + 2.54)
    sheet.label('LED_STATUS', xa, la, 'r')
    xs = xa + 2.54
    for ref_d, ref_r, net, row in (('D5', 'R31', 'UART_TX', la + 10.16), ('D6', 'R32', 'UART_RX', la + 20.32)):
        d = part(sheet, ref_d, 'LED', xd - 1.27, row, rot=180)      # a step left: its arrows end before R's text
        r = part(sheet, ref_r, 'R', xd + 6.35, row, rot=90)
        sheet.wire((xs, row), d.pin('2')[:2])
        sheet.wire(d.pin('1')[:2], r.pin('1')[:2])
        sheet.label(net, r.pin('2')[0], row, 'r')
    sheet.wire((xs, la + 7.62), (xs, la + 20.32))
    sheet.power('+3V3', xs, la + 7.62)
# ------------------------------------------------------------------ right column: peripherals
def lcd_touch(sheet):
    sheet.block('LCD, backlight & touch (OK-14F024-04 + CST816S)', 272.8, 12.7, 407.3, 123.19, C_PER)
    xj, xu, yu = 358.14, 325.12, 62.23       # connector, touch controller (its S1L row is the connector's)
    j2 = part(sheet, 'J2', 'LCD_FPC_24P', xj, yu - 2.54, ref_at=(-1.27, -43.18), ref_j='rb',
              val_at=(1.27, -43.18), val_j='lb')
    P = j2.pin
    u6 = part(sheet, 'U6', 'CST816S', xu, yu, ref_at=(0, -33.02), val_at=(0, 54.61))
    U = u6.pin
    # touch electrodes run on the panel flex: channel for channel, straight across
    for k in range(2, 13):
        sheet.wire(U(str(k))[:2], P(str(k))[:2])
    # left of the controller: I2C, interrupt and reset
    xl = U('20')[0] - 7.62                   # 307.34: label point, the wires go on to the pull-ups
    for num, net, ref, dx in (('20', 'CST_INT', 'R22', 15.24), ('19', 'I2C_SDA', 'R20', 20.32),
                              ('18', 'I2C_SCL', 'R21', 25.4)):
        row = U(num)[1]
        r = part(sheet, ref, 'R', xl - dx, row - 2.54)
        sheet.wire(U(num)[:2], (xl, row), r.pin('2')[:2])
        sheet.label(net, xl, row, 'l')
        sheet.power_at('+3V3', r.pin('1'))
    sheet.wire(U('17')[:2], (xl, U('17')[1]))
    sheet.label('EN', xl, U('17')[1], 'l')
    # supply: 0.1 uF and 10 uF next to VDDA, as the datasheet asks
    xv = 281.94
    sheet.wire(U('16')[:2], (xv, U('16')[1]), (xv, U('16')[1] - 2.54))
    sheet.power('+3V3', xv, U('16')[1] - 2.54)
    for ref, xx in (('C24', 297.18), ('C29', 287.02)):
        c = part(sheet, ref, 'C', xx, U('16')[1] + 2.54)
        sheet.power_at('GND', c.pin('2'))
    # CMOD0 and CMOD1: 1 nF C0G each
    sheet.wire(U('15')[:2], (304.8, U('15')[1]))
    c28 = part(sheet, 'C28', 'C', 304.8, U('15')[1] + 2.54)
    sheet.power_at('GND', c28.pin('2'))
    sheet.wire(U('1')[:2], (308.61, U('1')[1]))
    c27 = part(sheet, 'C27', 'C', 308.61, U('1')[1] + 2.54)
    sheet.power_at('GND', c27.pin('2'))
    sheet.nc_pin(U('13'))
    sheet.nc_pin(U('14'))
    sheet.power_at('GND', U('21'))
    # grounds of the connector: pin 1 with the two shell pads above it
    xg, yg = 341.63, P('1')[1] - 3.81
    sheet.wire(P('1')[:2], (xg, P('1')[1]), (xg, yg), (337.82, yg))
    sheet.gnd(337.82, yg)
    yt = P('26')[1] - 2.54                 # joined above the pads, clear of their numbers
    sheet.wire(P('26')[:2], (P('26')[0], yt), (P('25')[0], yt), P('25')[:2])
    sheet.wire((xg, yg), (xg, yt), (P('26')[0], yt))
    # supply of the panel: pins 22 + 23 with the 100 nF bypass
    xs = xj + 13.97
    sheet.wire(P('22')[:2], (xs, P('22')[1]), (xs, P('22')[1] - 2.54))
    sheet.wire(P('23')[:2], (xs, P('23')[1]), (xs, P('22')[1]))
    sheet.power('+3V3', xs, P('22')[1] - 2.54)
    c23 = part(sheet, 'C23', 'C', xs + 6.35, P('22')[1])
    sheet.wire((xs, P('22')[1] - 2.54), c23.pin('1')[:2])
    sheet.power_at('GND', c23.pin('2'))
    for num, net in (('20', 'SPI_SCLK'), ('19', 'LCD_DC'), ('18', 'EN'), ('17', 'SPI_MOSI')):
        sheet.net_at(P(num), net, 'r')
    # backlight return: pin 13 -> Q1 low side; gate from the module, 10k pull-down
    q1 = part(sheet, 'Q1', 'Q_NMOS_GSD', 391.16, P('13')[1] + 5.08, ref_at=(5.6, -1.9), ref_j='lb',
              val_at=(5.6, 0.6), val_j='lb')
    sheet.wire(P('13')[:2], q1.pin('3')[:2])
    sheet.power_at('GND', q1.pin('2'))
    sheet.wire(q1.pin('1')[:2], (381.0, q1.pin('1')[1]))
    sheet.label('BL_CTRL', 381.0, q1.pin('1')[1], 'l')
    r33 = part(sheet, 'R33', 'R', 383.54, q1.pin('1')[1] + 2.54)
    sheet.power_at('GND', r33.pin('2'))
    # grounds of the connector: pins 24, 21, 16, 15, 14 with the two shell pads below
    g = xj + 15.24
    yb = P('27')[1] + 2.54                 # joined below the pads, clear of their numbers
    sheet.wire((g, P('24')[1]), (g, yb))
    for num in ('24', '21', '16', '15', '14'):
        sheet.wire(P(num)[:2], (g, P(num)[1]))
    for num in ('28', '27'):
        sheet.wire(P(num)[:2], (P(num)[0], yb))
    sheet.wire((P('28')[0], yb), (g, yb))
    sheet.gnd(g, yb)


def microsd(sheet):
    sheet.block('microSD card (SPI mode)', 272.8, 128.27, 407.3, 180.34, C_PER)
    xj, yj = 344.17, 161.29
    j4 = part(sheet, 'J4', 'MicroSD_TF', xj, yj, ref_at=(-12.7, -24.13), ref_j='lb',
              val_at=(-8.89, -24.13), val_j='lb')
    P = j4.pin
    yt = yj - 20.32
    sheet.wire(P('4')[:2], (xj, yt), (xj + 30.48, yt))
    sheet.power('+3V3', xj + 7.62, yt)
    for ref, xx in (('C26', 20.32), ('C25', 30.48)):
        c = part(sheet, ref, 'C', xj + xx, yt + 2.54)
        sheet.power_at('GND', c.pin('2'))
    for num, net, ref, xr in (('1', 'SD_DAT2', 'R29', 33.02), ('2', 'SD_CS', 'R18', 43.18)):
        r = part(sheet, ref, 'R', xj - xr, P(num)[1] - 2.54)
        sheet.wire(P(num)[:2], (xj - 17.78, P(num)[1]), r.pin('2')[:2])
        sheet.label(net, xj - 17.78, P(num)[1], 'l')
        sheet.power_at('+3V3', r.pin('1'))
    for num, net in (('3', 'SPI_MOSI'), ('5', 'SPI_SCLK'), ('7', 'SPI_MISO')):
        sheet.net_at(P(num), net, 'l')
    r28 = part(sheet, 'R28', 'R', xj - 33.02, P('8')[1] - 2.54, **LEFT)
    sheet.wire(P('8')[:2], (xj - 17.78, P('8')[1]), r28.pin('2')[:2])
    sheet.label('SD_DAT1', xj - 17.78, P('8')[1], 'l')
    sheet.power_at('+3V3', r28.pin('1'))
    sheet.nc_pin(P('9'))
    g = xj + 17.78
    sheet.wire(P('6')[:2], (g, P('6')[1]), (g, P('13')[1] + 2.54))
    for num in ('10', '11', '12', '13'):
        sheet.wire(P(num)[:2], (g, P(num)[1]))
    sheet.gnd(g, P('13')[1] + 2.54)


def build(sheet):
    sheet.colors.update(NET_COLOR)
    usb_input(sheet)
    mcu(sheet)
    ext_boost(sheet)
    charger(sheet)
    ldo(sheet)
    uart(sheet)
    keys_leds(sheet)
    lcd_touch(sheet)
    microsd(sheet)
    assert len(sheet.texts) == len(sheet.blocks), 'free text besides the block titles: notes and records belong in README.md'
