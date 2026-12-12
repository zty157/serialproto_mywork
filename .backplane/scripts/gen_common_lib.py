# -*- coding: utf-8 -*-
OUT = r'E:/PCB/ESP32C5-uart/boards/wifi-uart/libs/wifi-uart-common.kicad_sym'


def prop(name, val, x, y, rot=0, hide=False, size=1.27):
    h = ' hide' if hide else ''
    return f'      (property "{name}" "{val}" (id 0) (at {x} {y} {rot}) (effects (font (size {size} {size})){h}))'


def pin(etype, num, name, x, y, rot, length):
    return (f'      (pin {etype} line (at {x} {y} {rot}) (length {length})\n'
            f'        (name "{name}" (effects (font (size 1.27 1.27))))\n'
            f'        (number "{num}" (effects (font (size 1.27 1.27))))\n'
            f'      )')


def sym(name, ref, value, graphics, pins, power=False, refxy=(0, 0), valxy=(0, 0)):
    pn = ' (pin_names (offset 0) hide)' if power else ' (pin_names (offset 0.254))'
    flags = ' (power)' if power else ''
    s = (f'  (symbol "{name}"{flags}{pn}\n'
         f"      (in_bom {'no' if power else 'yes'})\n"
         f"      (on_board {'no' if power else 'yes'})\n"
         f'{prop("Reference", ref, *refxy, hide=power)}\n'
         f'{prop("Value", value, *valxy)}\n'
         f'{prop("Footprint", "", 0, 0, hide=True)}\n'
         f'{prop("Datasheet", "", 0, 0, hide=True)}\n'
         f'      (symbol "{name}_0_1"\n{graphics}\n      )\n'
         f'      (symbol "{name}_1_1"\n{pins}\n      )\n'
         f'  )\n')
    return s


R = sym('R_Small', 'R', 'R',
'''        (rectangle (start -0.762 1.524) (end 0.762 -1.524)
          (stroke (width 0.254) (type default)) (fill (type none))
        )''',
pin('passive', '1', '~', 0, 2.54, 270, 1.016) + '\n' + pin('passive', '2', '~', 0, -2.54, 90, 1.016),
refxy=(1.27, 0), valxy=(-1.27, 0))

C = sym('C_Small', 'C', 'C',
'''        (polyline (pts (xy -1.016 0.508) (xy 1.016 0.508))
          (stroke (width 0.3048) (type default)) (fill (type none))
        )
        (polyline (pts (xy -1.016 -0.508) (xy 1.016 -0.508))
          (stroke (width 0.3048) (type default)) (fill (type none))
        )''',
pin('passive', '1', '~', 0, 2.54, 270, 2.032) + '\n' + pin('passive', '2', '~', 0, -2.54, 90, 2.032),
refxy=(1.27, 0), valxy=(-1.27, 0))

L = sym('L_Small', 'L', 'L',
'''        (arc (start 0 -2.032) (mid 0.508 -1.524) (end 0 -1.016)
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (arc (start 0 -1.016) (mid 0.508 -0.508) (end 0 0)
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (arc (start 0 0) (mid 0.508 0.508) (end 0 1.016)
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (arc (start 0 1.016) (mid 0.508 1.524) (end 0 2.032)
          (stroke (width 0.2032) (type default)) (fill (type none))
        )''',
pin('passive', '1', '~', 0, 3.81, 270, 1.778) + '\n' + pin('passive', '2', '~', 0, -3.81, 90, 1.778),
refxy=(1.27, 0), valxy=(-1.27, 0))

LED = sym('LED_Small', 'D', 'LED',
'''        (polyline (pts (xy 0 1.016) (xy -1.016 1.016) (xy 0 -1.016) (xy 0 1.016))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (polyline (pts (xy -1.016 -1.016) (xy 1.016 -1.016))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (polyline (pts (xy 1.27 1.524) (xy 2.286 2.54))
          (stroke (width 0.1524) (type default)) (fill (type none))
        )
        (polyline (pts (xy 2.286 2.54) (xy 1.524 2.286) (xy 1.905 1.905) (xy 2.286 2.54))
          (stroke (width 0.1524) (type default)) (fill (type outline))
        )
        (polyline (pts (xy 1.905 0.762) (xy 2.921 1.778))
          (stroke (width 0.1524) (type default)) (fill (type none))
        )
        (polyline (pts (xy 2.921 1.778) (xy 2.159 1.524) (xy 2.54 1.143) (xy 2.921 1.778))
          (stroke (width 0.1524) (type default)) (fill (type outline))
        )''',
pin('passive', '1', 'A', 0, 2.54, 270, 1.524) + '\n' + pin('passive', '2', 'K', 0, -2.54, 90, 1.524),
refxy=(2.54, 2.54), valxy=(2.54, -2.54))

FUSE = sym('Fuse_Small', 'F', 'Fuse',
'''        (rectangle (start -0.508 1.524) (end 0.508 -1.524)
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (polyline (pts (xy 0 1.524) (xy 0 -1.524))
          (stroke (width 0.1524) (type default)) (fill (type none))
        )''',
pin('passive', '1', '~', 0, 2.54, 270, 1.016) + '\n' + pin('passive', '2', '~', 0, -2.54, 90, 1.016),
refxy=(1.27, 0), valxy=(-1.27, 0))

SW = sym('SW_Push', 'SW', 'SW_Push',
'''        (circle (center -1.27 0) (radius 0.381)
          (stroke (width 0.1524) (type default)) (fill (type none))
        )
        (circle (center 1.27 0) (radius 0.381)
          (stroke (width 0.1524) (type default)) (fill (type none))
        )
        (polyline (pts (xy -1.27 0.762) (xy 1.27 0.762))
          (stroke (width 0.1524) (type default)) (fill (type none))
        )
        (polyline (pts (xy 0 0.762) (xy 0 1.524))
          (stroke (width 0.1524) (type default)) (fill (type none))
        )''',
pin('passive', '1', '1', -3.81, 0, 0, 2.159) + '\n' + pin('passive', '2', '2', 3.81, 0, 180, 2.159),
refxy=(0, 2.54), valxy=(0, -2.54))

TP = sym('TestPoint', 'TP', 'TestPoint',
'''        (circle (center 0 1.27) (radius 0.762)
          (stroke (width 0.2032) (type default)) (fill (type none))
        )''',
pin('passive', '1', '1', 0, 0, 90, 0.508),
refxy=(2.54, 1.27), valxy=(2.54, -0.508))


def pwr(name, val=None, gnd=False):
    val = val or name
    if gnd:
        g = '''        (polyline (pts (xy 0 0) (xy 0 -1.27))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (polyline (pts (xy -0.762 -1.905) (xy 0.762 -1.905))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (polyline (pts (xy -0.254 -2.54) (xy 0.254 -2.54))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )'''
        p = pin('power_in', '1', val, 0, 0, 270, 0)
        rxy = (0, -3.81)
        vxy = (0, -5.08)
    else:
        g = '''        (polyline (pts (xy 0 0) (xy 0 1.27))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (polyline (pts (xy -0.762 1.27) (xy 0 2.54) (xy 0.762 1.27) (xy -0.762 1.27))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )'''
        p = pin('power_in', '1', val, 0, 0, 90, 0)
        rxy = (0, 3.81)
        vxy = (0, 5.08)
    return sym(name, '#PWR', val, g, p, power=True, refxy=rxy, valxy=vxy)


PWRFLAG = sym('PWR_FLAG', '#FLG', 'PWR_FLAG',
'''        (polyline (pts (xy 0 0) (xy 0 1.27))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )
        (polyline (pts (xy -1.016 1.27) (xy 0 2.54) (xy 1.016 1.27) (xy -1.016 1.27))
          (stroke (width 0.2032) (type default)) (fill (type none))
        )''',
pin('power_out', '1', 'pwr', 0, 0, 90, 0),
power=True, refxy=(0, 3.81), valxy=(0, -1.27))

USBC = sym('USB_C_16P', 'J', 'USB-C 16P',
'''        (rectangle (start -8.89 17.78) (end 8.89 -22.86)
          (stroke (width 0.254) (type default)) (fill (type background))
        )''',
pin('passive', 'A4', 'VBUS', -11.43, 7.62, 0, 2.54) + '\n' +
pin('passive', 'A9', 'VBUS', -11.43, 7.62, 0, 2.54) + '\n' +
pin('passive', 'B4', 'VBUS', -11.43, 7.62, 0, 2.54) + '\n' +
pin('passive', 'B9', 'VBUS', -11.43, 7.62, 0, 2.54) + '\n' +
pin('passive', 'A1', 'GND', -11.43, 0, 0, 2.54) + '\n' +
pin('passive', 'A12', 'GND', -11.43, 0, 0, 2.54) + '\n' +
pin('passive', 'B1', 'GND', -11.43, 0, 0, 2.54) + '\n' +
pin('passive', 'B12', 'GND', -11.43, 0, 0, 2.54) + '\n' +
pin('passive', 'A5', 'CC1', 11.43, 7.62, 180, 2.54) + '\n' +
pin('passive', 'B5', 'CC2', 11.43, 5.08, 180, 2.54) + '\n' +
pin('passive', 'A6', 'DP1', 11.43, 2.54, 180, 2.54) + '\n' +
pin('passive', 'B6', 'DP2', 11.43, 0, 180, 2.54) + '\n' +
pin('passive', 'A7', 'DN1', 11.43, -2.54, 180, 2.54) + '\n' +
pin('passive', 'B7', 'DN2', 11.43, -5.08, 180, 2.54) + '\n' +
pin('passive', 'A8', 'SBU1', 11.43, -7.62, 180, 2.54) + '\n' +
pin('passive', 'B8', 'SBU2', 11.43, -10.16, 180, 2.54) + '\n' +
pin('passive', '1', 'EP', 0, -16.51, 90, 3.81) + '\n' +
pin('passive', '2', 'EP', 0, -16.51, 90, 3.81) + '\n' +
pin('passive', '3', 'EP', 0, -16.51, 90, 3.81) + '\n' +
pin('passive', '4', 'EP', 0, -16.51, 90, 3.81),
refxy=(0, 11.43), valxy=(0, -18.415))

RCLAMP = sym('RCLAMP0522P', 'U', 'RCLAMP0522P',
'''        (rectangle (start -5.08 5.08) (end 5.08 -5.08)
          (stroke (width 0.254) (type default)) (fill (type background))
        )''',
pin('passive', '1', 'IN1', -7.62, 2.54, 0, 2.54) + '\n' +
pin('passive', '2', 'IN2', -7.62, 0, 0, 2.54) + '\n' +
pin('passive', '6', 'OUT1', 7.62, 2.54, 180, 2.54) + '\n' +
pin('passive', '5', 'OUT2', 7.62, 0, 180, 2.54) + '\n' +
pin('passive', '3', 'GND', 0, -7.62, 90, 2.54) + '\n' +
pin('passive', '4', 'GND', 0, -7.62, 90, 2.54),
refxy=(0, 6.35), valxy=(0, -9.525))

TC4054 = sym('TC4054', 'U', 'TC4054T',
'''        (rectangle (start -7.62 7.62) (end 7.62 -7.62)
          (stroke (width 0.254) (type default)) (fill (type background))
        )''',
pin('passive', '1', 'CHRG', -10.16, 5.08, 0, 2.54) + '\n' +
pin('passive', '2', 'GND', -10.16, 0, 0, 2.54) + '\n' +
pin('passive', '3', 'BAT', -10.16, -5.08, 0, 2.54) + '\n' +
pin('passive', '4', 'VCC', 10.16, 5.08, 180, 2.54) + '\n' +
pin('passive', '5', 'PROG', 10.16, -5.08, 180, 2.54),
refxy=(0, 8.89), valxy=(0, -8.89))

SX = sym('SX1308_CUSTOM', 'U', 'SX1308',
'''        (rectangle (start -8.89 7.62) (end 8.89 -7.62)
          (stroke (width 0.254) (type default)) (fill (type background))
        )''',
pin('passive', '1', 'SW', -11.43, 5.08, 0, 2.54) + '\n' +
pin('passive', '2', 'GND', -11.43, 0, 0, 2.54) + '\n' +
pin('passive', '3', 'FB', -11.43, -5.08, 0, 2.54) + '\n' +
pin('passive', '4', 'EN', 11.43, -5.08, 180, 2.54) + '\n' +
pin('passive', '5', 'VIN', 11.43, 0, 180, 2.54) + '\n' +
pin('passive', '6', 'NC', 11.43, 5.08, 180, 2.54),
refxy=(0, 8.89), valxy=(0, -8.89))

TPS = sym('TPS63070_CUSTOM', 'U', 'TPS63070',
'''        (rectangle (start -12.7 17.78) (end 12.7 -17.78)
          (stroke (width 0.254) (type default)) (fill (type background))
        )''',
pin('passive', '1', 'PS/SYNC', -15.24, 15.24, 0, 2.54) + '\n' +
pin('passive', '2', 'PG', -15.24, 10.16, 0, 2.54) + '\n' +
pin('passive', '3', 'Vaux', -15.24, 5.08, 0, 2.54) + '\n' +
pin('passive', '4', 'GND', -15.24, 0, 0, 2.54) + '\n' +
pin('passive', '5', 'FB', -15.24, -5.08, 0, 2.54) + '\n' +
pin('passive', '6', 'FB2', -15.24, -10.16, 0, 2.54) + '\n' +
pin('passive', '7', 'Vout', -15.24, -15.24, 0, 2.54) + '\n' +
pin('passive', '9', 'L2', 15.24, -15.24, 180, 2.54) + '\n' +
pin('passive', '10', 'PGND', 15.24, -10.16, 180, 2.54) + '\n' +
pin('passive', '11', 'L1', 15.24, -5.08, 180, 2.54) + '\n' +
pin('passive', '12', 'Vin', 15.24, 0, 180, 2.54) + '\n' +
pin('passive', '14', 'EN', 15.24, 5.08, 180, 2.54) + '\n' +
pin('passive', '15', 'Vsel', 15.24, 10.16, 180, 2.54),
refxy=(0, 19.05), valxy=(0, -19.05))

symbols = [R, C, L, LED, FUSE, SW, TP, PWRFLAG, USBC, RCLAMP, TC4054, SX, TPS,
           pwr('GND', gnd=True),
           pwr('+3V3'), pwr('+5V'), pwr('VBUS'), pwr('VSYS'), pwr('VBAT'),
           pwr('5V_CHG'), pwr('3V3_EXT'), pwr('3V3_IN'), pwr('5V_EXT')]

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('(kicad_symbol_lib\n  (version 20211014)\n  (generator "wifi-uart common")\n\n')
    f.write('\n'.join(symbols))
    f.write(')\n')
print('wrote', OUT, len(symbols), 'symbols')
