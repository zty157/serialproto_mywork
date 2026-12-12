# -*- coding: utf-8 -*-
"""Probe: does this KiCad hide a single pin's number text?  Writes a tiny lib and an SVG sheet."""
import os, subprocess, sys
CLI = r'C:/Users/14985/AppData/Local/Backplane/kicad/10.99.0-bp.10/bin/kicad-cli.exe'
out = sys.argv[1]
os.makedirs(out, exist_ok=True)


def pin(num, name, x, y, rot, length, hide_num=False, etype='passive'):
    h = ' (hide yes)' if hide_num else ''
    return ('(pin %s line (at %s %s %s) (length %s) (name "%s" (effects (font (size 1.27 1.27))))'
            ' (number "%s" (effects (font (size 1.27 1.27))%s)))' % (etype, x, y, rot, length, name, num, h))


lib = ('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") (generator_version "9.0")\n'
       '(symbol "T1" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
       ' (property "Reference" "U" (at 0 15.24 0) (effects (font (size 1.27 1.27))))\n'
       ' (property "Value" "T1" (at 0 -15.24 0) (effects (font (size 1.27 1.27))))\n'
       ' (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
       ' (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
       ' (symbol "T1_0_1" (rectangle (start -10.16 12.7) (end 10.16 -12.7) (stroke (width 0.254) (type default)) (fill (type background))))\n'
       ' (symbol "T1_1_1"\n'
       + pin('A4', 'VBUS', 12.7, 7.62, 180, 2.54) + '\n'
       + pin('A9', 'VBUS', 12.7, 7.62, 180, 2.54, True) + '\n'
       + pin('B4', 'VBUS', 12.7, 7.62, 180, 2.54, True) + '\n'
       + pin('B9', 'VBUS', 12.7, 7.62, 180, 2.54, True) + '\n'
       + pin('1', 'SHIELD', 0, -15.24, 90, 2.54) + '\n'
       + pin('2', 'SHIELD', 0, -15.24, 90, 2.54, True) + '\n'
       + pin('3', 'SHIELD', 0, -15.24, 90, 2.54, True) + '\n'
       ')))\n')
open(out + '/probe.kicad_sym', 'w', encoding='utf-8').write(lib)
r = subprocess.run([CLI, 'sym', 'export', 'svg', '-o', out, out + '/probe.kicad_sym'],
                   capture_output=True, text=True)
print('rc', r.returncode, r.stdout, r.stderr)
print(os.listdir(out))
