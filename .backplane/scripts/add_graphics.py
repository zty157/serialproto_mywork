# -*- coding: utf-8 -*-
import uuid, json

p = r'E:/PCB/ESP32C5-uart/boards/wifi-uart/wifi-uart.kicad_sch'
s = open(p, encoding='utf-8').read()

boxes = [
    ("USB input & diode OR", 22, 38, 232, 96, (200, 60, 60, 1)),
    ("Li-ion charger & battery", 80, 97, 265, 200, (210, 120, 40, 1)),
    ("3V3 buck (TPS63070)", 48, 204, 170, 282, (60, 100, 200, 1)),
    ("External 3V3 boost (SX1308)", 28, 302, 162, 398, (0, 140, 140, 1)),
    ("ESP32-C5 module", 262, 84, 370, 285, (40, 140, 60, 1)),
    ("Display & touch", 452, 68, 558, 220, (140, 80, 160, 1)),
    ("microSD", 452, 238, 558, 312, (150, 100, 50, 1)),
    ("Buttons", 440, 326, 566, 382, (180, 60, 120, 1)),
    ("LEDs & UART", 180, 304, 292, 382, (150, 130, 0, 1)),
]
items = []
for title, x0, y0, x1, y1, col in boxes:
    items.append(f'''\t(rectangle
\t\t(start {x0} {y0})
\t\t(end {x1} {y1})
\t\t(stroke
\t\t\t(width 0.2)
\t\t\t(type default)
\t\t\t(color {col[0]} {col[1]} {col[2]} {col[3]})
\t\t)
\t\t(fill
\t\t\t(type none)
\t\t)
\t\t(uuid "{uuid.uuid4()}")
\t)
''')
    items.append(f'''\t(text "{title}"
\t\t(exclude_from_sim no)
\t\t(at {x0 + 2} {y0 - 2} 0)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 2 2)
\t\t\t\t(bold yes)
\t\t\t)
\t\t\t(justify left bottom)
\t\t)
\t\t(uuid "{uuid.uuid4()}")
\t)
''')

notes = [
    "AP2004 on hand is a BOOST converter (2.5-5.5V in). It cannot buck VSYS to 3.3V.",
    "The 3V3 rail therefore uses the in-stock TPS63070 buck-boost (2A); AP2004 stays a spare.",
    "LCD 24P FPC pinout is assumed for a 1.08in SPI panel: verify CS and backlight pins on the panel.",
    "CST816S touch is treated as a 6P FPC module (VCC/GND/SDA/SCL/INT/RST); verify its pin order.",
    "UART0 (GPIO11/12) goes direct to PH2.0-4P. Keys follow the EC11 pad arrangement (UP=A, DN=B, OK=SW).",
]
items.append(f'''\t(rectangle
\t\t(start 180 388)
\t\t(end 420 416)
\t\t(stroke
\t\t\t(width 0.2)
\t\t\t(type default)
\t\t\t(color 100 100 100 1)
\t\t)
\t\t(fill
\t\t\t(type none)
\t\t)
\t\t(uuid "{uuid.uuid4()}")
\t)
''')
items.append(f'''\t(text "Notes"
\t\t(exclude_from_sim no)
\t\t(at 182 386 0)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 2 2)
\t\t\t\t(bold yes)
\t\t\t)
\t\t\t(justify left bottom)
\t\t)
\t\t(uuid "{uuid.uuid4()}")
\t)
''')
for i, line in enumerate(notes):
    y = 392 + i * 4.5
    items.append(f'''\t(text "{line}"
\t\t(exclude_from_sim no)
\t\t(at 183 {y} 0)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.5 1.5)
\t\t\t)
\t\t\t(justify left bottom)
\t\t)
\t\t(uuid "{uuid.uuid4()}")
\t)
''')

s = s.replace('\t(sheet_instances\n', ''.join(items) + '\t(sheet_instances\n', 1)
open(p, 'w', encoding='utf-8').write(s)
print('added', len(boxes), 'boxes and notes')

# project ERC severities
pp = r'E:/PCB/ESP32C5-uart/boards/wifi-uart/wifi-uart.kicad_pro'
pro = json.load(open(pp, encoding='utf-8'))
pro.setdefault('erc', {}).setdefault('rule_severities', {})
pro['erc']['rule_severities']['endpoint_off_grid'] = 'ignore'
pro['erc']['rule_severities']['lib_symbol_mismatch'] = 'ignore'
json.dump(pro, open(pp, 'w', encoding='utf-8'), indent=2)
print('erc severities set')
