# -*- coding: utf-8 -*-
"""The footprints this project takes from the official KiCad library.

    python gen_footprints.py <libs dir> [<libs dir> ...]

Copies these footprints of the official library that ships with the KiCad 10 installation of this
machine into <libs>/wifi-uart.pretty/, and their 3D models into <libs>/wifi-uart.3dshapes/.  Nothing
else in a footprint is changed; the model path is made project-relative so the project opens with its
3D models on any machine.  Packages the official library does not have (the specific connectors,
the module, the card socket, the switches, the inductor) keep the footprints of the fab.
DERIVED, below, are official footprints plus what the official library leaves out; each is written
under a name of its own, so that nobody takes it for the unchanged official footprint.
Packages the official library has no footprint of are drawn by their own scripts, which write their
footprint and 3D model through this step: fp_ts24ca.py, the side-actuated key switch SHOU HAN TS24CA
(the fab's catalog C393942), drawn from the maker's drawing.
"""
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp_ts24ca            # noqa: E402  drawn here: footprint and 3D model of the side key switch

KICAD = 'D:/Program Files/KiCad/10.0/share/kicad'
OFFICIAL = (                                           # (library, footprint) of the official library
    ('Resistor_SMD', 'R_0603_1608Metric'),
    ('Capacitor_SMD', 'C_0603_1608Metric'),
    ('Fuse', 'Fuse_0603_1608Metric'),
    ('LED_SMD', 'LED_0603_1608Metric'),
    ('Diode_SMD', 'D_SMA'),
    ('Diode_SMD', 'D_SOD-123F'),
    ('Package_TO_SOT_SMD', 'SOT-23'),
    ('Package_TO_SOT_SMD', 'SOT-23-5'),
    ('Package_TO_SOT_SMD', 'SOT-23-6'),
    ('Package_TO_SOT_SMD', 'SOT-363_SC-70-6'),
    ('TestPoint', 'TestPoint_Pad_D1.5mm'),
    ('Package_DFN_QFN', 'QFN-20-1EP_3x3mm_P0.4mm_EP1.65x1.65mm'),
)
MODEL = re.compile(r'\(model[ \t]+"?\$\{KICAD10_3DMODEL_DIR\}/([^"\s)]+)"?')
PROJECT_MODELS = '${KIPRJMOD}/libs/wifi-uart.3dshapes/'


def battery_pads(txt, name):
    """Connector_Wire:SolderWire-0.25sqmm_1x02_P4.2mm_D0.65mm_OD1.7mm with the polarity marked in
    silkscreen: a + beside pad 1, a - beside pad 2.  The cell of this board is soldered straight onto
    the two through-hole pads (BT1), so the board itself has to say which is which, and the official
    footprint carries no silkscreen at all.  Pads, courtyard and fab drawing stay as they are."""
    nl = '\r\n' if '\r\n' in txt else '\n'

    def mark(s, x):
        return ['\t(fp_text user "%s"' % s, '\t\t(at %s 0 0)' % x, '\t\t(layer "F.SilkS")', '\t\t(effects',
                '\t\t\t(font', '\t\t\t\t(size 1.2 1.2)', '\t\t\t\t(thickness 0.18)', '\t\t\t)', '\t\t)', '\t)']

    out, n = re.subn(r'\(footprint "[^"]*"', '(footprint "%s"' % name, txt, count=1)
    assert n == 1, 'the name line of the official footprint was not found'
    out, n = re.subn(r'(\(descr "[^"]*)',
                     r'\1. Project copy: + and - marked in silkscreen beside pads 1 and 2', out, count=1)
    assert n == 1, 'the descr line of the official footprint was not found'
    i = out.index(nl + '\t(pad "1"')            # graphics before the pads, as KiCad writes a footprint
    return out[:i + len(nl)] + nl.join(mark('+', '-2.05') + mark('-', '6.25')) + nl + out[i + len(nl):]


DERIVED = (                                           # (name here, official library, official footprint, change)
    ('BatteryPads_SolderWire-0.25sqmm_1x02_P4.2mm_D0.85mm', 'Connector_Wire',
     'SolderWire-0.25sqmm_1x02_P4.2mm_D0.65mm_OD1.7mm', battery_pads),
)


def _node_end(txt, i):
    """Index just past the s-expression node that starts at txt[i] == '('."""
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


def _load(lib, name):
    """Text of an official footprint, its model references made project-relative (a reference to a
    model the library does not ship is dropped), and the model files it needs: [(source, name)]."""
    txt = open(os.path.join(KICAD, 'footprints', lib + '.pretty', name + '.kicad_mod'), encoding='utf-8', newline='').read()
    out, models = txt, []
    for m in reversed(list(MODEL.finditer(txt))):        # from the end, so the earlier starts stay valid
        rel = m.group(1)
        a, b = m.start(), _node_end(txt, m.start())
        if os.path.exists(os.path.join(KICAD, '3dmodels', rel)):
            models.append((os.path.join(KICAD, '3dmodels', rel), os.path.basename(rel)))
            out = out[:a] + txt[a:b].replace('${KICAD10_3DMODEL_DIR}/' + rel, PROJECT_MODELS + os.path.basename(rel)) + out[b:]
        else:
            out = out[:a] + out[b:]
    return out, models


def _derived():
    """(name in the project library, text, model files) of each derived footprint."""
    for name, lib, off, change in DERIVED:
        txt, files = _load(lib, off)
        yield name, change(txt, name), files


def written():
    """Project-relative paths this step writes: the footprints and their 3D models."""
    out = ['libs/wifi-uart.pretty/%s.kicad_mod' % name for _, name in OFFICIAL]
    out += ['libs/wifi-uart.pretty/%s.kicad_mod' % name for name, _, _ in _derived()]
    for lib, name in OFFICIAL:
        out += ['libs/wifi-uart.3dshapes/%s' % dst for _, dst in _load(lib, name)[1]]
    for name, _, files in _derived():
        out += ['libs/wifi-uart.3dshapes/%s' % dst for _, dst in files]
    return sorted(set(out + fp_ts24ca.written()))


def write(libs_dirs):
    for d in libs_dirs:
        os.makedirs(d, exist_ok=True)
        libs = os.path.dirname(os.path.abspath(d))
        os.makedirs(os.path.join(libs, 'wifi-uart.3dshapes'), exist_ok=True)
        todo = [(name, *_load(lib, name)) for lib, name in OFFICIAL] + [(n, t, f) for n, t, f in _derived()]
        for name, txt, files in todo:
            open(os.path.join(d, name + '.kicad_mod'), 'w', encoding='utf-8', newline='').write(txt)
            for src, dst in files:
                shutil.copyfile(src, os.path.join(libs, 'wifi-uart.3dshapes', dst))
        fp_ts24ca.write(d)
        print('copied %d official footprints (%d of them changed, see DERIVED) and their 3D models into %s, '
              'and wrote the drawn %s' % (len(todo), len(DERIVED), libs, fp_ts24ca.NAME))


if __name__ == '__main__':
    write(sys.argv[1:])
