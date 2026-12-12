# -*- coding: utf-8 -*-
"""Land the staged build in the canonical project and refresh the exports.

    python sch_push.py ["what changed"]

The caller holds the schematic's document lock.  KiCad must not have the project open (a direct
write is only allowed then); every file that gets replaced is copied to .backplane/backup first.
After landing, mfg/ is re-exported from the landed schematic: PDF, PNG, netlist, ERC report, BOM.
"""
import csv
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import sch_build as B      # noqa: E402

FILES = ('wifi-uart.kicad_sch', 'sym-lib-table', 'libs/wifi-uart.kicad_sym', 'libs/wifi-uart-power.kicad_sym',
         'libs/wifi-uart.pretty/QFN-20_L3.0-W3.0-P0.40-BL-EP1.7.kicad_mod',
         'libs/wifi-uart.pretty/SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BR.kicad_mod',
         'libs/wifi-uart.pretty/SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BL.kicad_mod')
import gen_footprints as GF    # noqa: E402  (the official footprints and 3D models the build copies into the stage)
FILES += tuple(GF.written())
MFG = os.path.join(ROOT, 'mfg')
SCH = os.path.join(B.CANON, 'wifi-uart.kicad_sch')


def bom(path):
    """BOM of the landed schematic, grouped like the first build: DNP parts and test points left out."""
    import sch_core as C
    import sch_layout as LAY
    sheet = C.Sheet()
    LAY.build(sheet)
    groups = {}
    counted = set()            # the units of a multi-unit symbol are one part (D8 is placed four times)
    for p in sheet.parts:
        if p.is_power or not p.in_bom or p.dnp or p.ref in counted:
            continue
        counted.add(p.ref)
        f = p.fields
        key = (p.value, p.footprint, f.get('MPN', ''), f.get('LCSC Part', ''), f.get('Manufacturer', ''))
        m = re.match(r'([A-Za-z]+)(\d+)', p.ref)
        groups.setdefault(key, []).append((m.group(1), int(m.group(2)), p.ref))

    def refs(items):
        items.sort()
        out, run = [], []
        for it in items:
            if run and it[0] == run[-1][0] and it[1] == run[-1][1] + 1:
                run.append(it)
            else:
                out += end(run)
                run = [it]
        return ','.join(out + end(run))

    def end(run):
        if len(run) >= 3:
            return ['%s%d-%s%d' % (run[0][0], run[0][1], run[-1][0], run[-1][1])]
        return [r[2] for r in run]

    rows = sorted(((refs(v),) + k + (str(len(v)), '') for k, v in groups.items()),
                  key=lambda r: re.match(r'([A-Za-z]+)(\d+)', r[0]).groups()[0] + '%09d' % int(re.match(r'([A-Za-z]+)(\d+)', r[0]).group(2)))
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writerow(['Refs', 'Value', 'Footprint', 'MPN', 'LCSC', 'Mfr', 'Qty', 'DNP'])
        w.writerows(rows)
    return len(rows), sum(int(r[6]) for r in rows)


def export():
    os.makedirs(MFG, exist_ok=True)
    pdf = os.path.join(MFG, 'wifi-uart-schematic.pdf')
    for args in (('sch', 'export', 'pdf', '-o', pdf, SCH),
                 ('sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', os.path.join(MFG, 'wifi-uart.net'), SCH),
                 ('sch', 'erc', '--format', 'report', '--severity-all', '-o', os.path.join(MFG, 'wifi-uart-erc.rpt'), SCH)):
        rc, out = B.run(*args)
        if rc:
            sys.exit('export failed: %s: %s' % (args[1:4], out[:300]))
    import pymupdf as m
    page = m.open(pdf)[0]
    page.get_pixmap(matrix=m.Matrix(150 / 72, 150 / 72), alpha=False).save(os.path.join(MFG, 'wifi-uart-schematic.png'))
    n, qty = bom(os.path.join(MFG, 'wifi-uart-bom.csv'))
    rep = open(os.path.join(MFG, 'wifi-uart-erc.rpt'), encoding='utf-8', errors='replace').read()
    mm = re.search(r'\*\* ERC messages: (\d+) +Errors (\d+) +Warnings (\d+)', rep)
    print('mfg: pdf, png, netlist, erc (%s), bom (%d lines, %d parts)' % (mm.group(0)[16:] if mm else '?', n, qty))


def main():
    note = ' '.join(a for a in sys.argv[1:] if not a.startswith('--'))
    # A direct write is only wrong while KiCad has THIS project open; another project in KiCad is fine.
    # Every window of the KiCad process counts (kicad_open.ps1): the PCB editor or the 3D viewer may be
    # the process's main window while the project is open.  kicad_edit is no way round here: this user's
    # KiCad is the stock 10.0, which cannot read what Backplane's KiCad saves.
    state = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                            os.path.join(HERE, 'kicad_open.ps1')],
                           capture_output=True, text=True, errors='replace')
    if state.returncode:
        sys.exit('KiCad has this project open: not writing the project directly.\n' + state.stdout.strip())
    stamp = time.strftime('%Y%m%d-%H%M%S')
    bak = os.path.join(ROOT, '.backplane', 'backup', 'sch-redraw', stamp)
    os.makedirs(bak, exist_ok=True)
    mfg_bak = os.path.join(bak, 'mfg')
    if os.path.isdir(MFG) and not os.path.isdir(mfg_bak):
        shutil.copytree(MFG, mfg_bak)
    for rel in FILES:
        src, dst = os.path.join(B.STAGE, rel), os.path.join(B.CANON, rel)
        if not os.path.exists(src):
            continue
        if os.path.exists(dst):
            old = os.path.join(bak, rel)
            os.makedirs(os.path.dirname(old), exist_ok=True)
            shutil.copyfile(dst, old)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        tmp = dst + '.tmp'
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
    open(os.path.join(bak, 'NOTE.txt'), 'w', encoding='utf-8').write(note + '\n')
    # the landed schematic must load where it lies and keep the staged netlist
    rc, out = B.run('sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', os.path.join(B.STAGE, 'canon.net'), SCH)
    if rc:
        sys.exit('netlist export of the landed schematic failed: ' + out[:400])
    a = B.parse_netlist(os.path.join(B.STAGE, 'wifi-uart.net'))
    b = B.parse_netlist(os.path.join(B.STAGE, 'canon.net'))
    same = {k: frozenset(v) for k, v in a.items()} == {k: frozenset(v) for k, v in b.items()}
    print('pushed %s: %d nets, %d pins; netlist identical to the staged build: %s; backup %s'
          % (note or '(milestone)', len(b), sum(len(v) for v in b.values()), same, os.path.relpath(bak, ROOT)))
    if not same:
        sys.exit(1)
    export()


if __name__ == '__main__':
    main()
