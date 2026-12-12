# -*- coding: utf-8 -*-
"""Build the schematic: symbols, sheet, then checks.

    python sch_build.py [erc] [net] [pdf] [lint] [crops] [all]

Everything is written into the staging project .backplane/build/stage first; sch_push.py moves a
verified build into the canonical project.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
CLI = r'C:/Users/14985/AppData/Local/Backplane/kicad/10.99.0-bp.10/bin/kicad-cli.exe'
STAGE = os.path.join(ROOT, '.backplane', 'build', 'stage')
CANON = os.path.join(ROOT, 'boards', 'wifi-uart')


def run(*args):
    r = subprocess.run([CLI] + list(args), capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, (r.stdout + r.stderr).replace('Fontconfig error: Cannot load default config file: No such file: (null)\n', '')


# ---------------------------------------------------------------- expected netlist
def expected_nets():
    """Partition of (ref, pin) the sheet must have: the verified net list of the previous build,
    with the renames and pin corrections of this redraw applied."""
    import build_data as D
    RENAME = {'LCD_SCLK': 'SPI_SCLK', 'LCD_MOSI': 'SPI_MOSI'}
    nets = {}
    for name, pins in D.NETS.items():
        nets.setdefault(RENAME.get(name, name), set()).update(set(pins))
    return nets


def sexpr(txt):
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


def kids(node, tag):
    return [x for x in node if isinstance(x, list) and x and x[0] == tag]


def text(n):
    return n[1].strip('"') if len(n) > 1 and isinstance(n[1], str) else ''


def walk(node, tag):
    out = list(kids(node, tag))
    for x in node:
        if isinstance(x, list):
            out += walk(x, tag)
    return out


def parse_netlist(path):
    """{net name: {(ref, pin)}}; root-sheet labels come out of KiCad as /NAME."""
    tree = sexpr(open(path, encoding='utf-8').read())
    nets = {}
    for net in walk(tree, 'net'):
        nm = kids(net, 'name')
        if not nm:
            continue
        nodes = {(text(kids(nd, 'ref')[0]), text(kids(nd, 'pin')[0])) for nd in kids(net, 'node')}
        nets[text(nm[0]).lstrip('/')] = nodes
    return nets


def compare(exp, got, tag_a, tag_b):
    """Compare two net partitions.  Only pins that exist in  are considered, so a partly drawn
    sheet can be checked; names must agree when the groups do."""
    placed = set().union(*got.values()) if got else set()
    pa = {}
    for name, pins in exp.items():
        p = frozenset(pins & placed)
        if p:
            pa.setdefault(p, []).append(name)
    covered = set().union(*pa) if pa else set()
    for pin in placed - covered:
        pa[frozenset([pin])] = ['(nc)']
    missing = sorted(set().union(*exp.values()) - placed)
    bad = len(missing)
    for pin in missing:
        print('  %s pin %s.%s is not in %s' % (tag_a, pin[0], pin[1], tag_b))
    pb = {}
    for name, pins in got.items():
        pb.setdefault(frozenset(pins), []).append(name)
    for key, names in sorted(pa.items(), key=lambda kv: sorted(kv[1])):
        if key not in pb:
            bad += 1
            print('  %s %s: not found in %s: %s' % (tag_a, names, tag_b, sorted(key)))
    for key, names in sorted(pb.items(), key=lambda kv: sorted(kv[1])):
        if key not in pa:
            bad += 1
            print('  %s %s: unexpected: %s' % (tag_b, names, sorted(key)))
    for key, names in pa.items():
        other = pb.get(key, [])
        if key in pb and not (set(other) & set(names)) and names != ['(nc)'] and                 not all(n.startswith('unconnected') or n.startswith('Net-(') for n in other):
            bad += 1
            print('  NAME %s is %s in %s' % (names, other, tag_b))
    return bad


def main():
    want = [a for a in sys.argv[1:] if not a.startswith('--')]
    if 'all' in want:
        want = ['erc', 'net', 'pdf', 'lint', 'crops']
    import gen_symbols as GS
    import sch_core as C
    import sch_layout as LAY
    os.makedirs(STAGE, exist_ok=True)
    GS.write(os.path.join(STAGE, 'libs'))
    import sch_symcheck
    off = sch_symcheck.check()
    print('symbols: %d pins off their outline' % off)
    if off:
        sys.exit('fix the symbols first')
    # project files for the staging copy
    pro = os.path.join(CANON, 'wifi-uart.kicad_pro')
    if os.path.exists(pro):
        shutil.copyfile(pro, os.path.join(STAGE, 'wifi-uart.kicad_pro'))
    open(os.path.join(STAGE, 'sym-lib-table'), 'w', encoding='utf-8').write(
        '(sym_lib_table\n  (lib (name "wifi-uart")(type "KiCad")(uri "${KIPRJMOD}/libs/wifi-uart.kicad_sym")(options "")(descr ""))\n'
        '  (lib (name "wifi-uart-power")(type "KiCad")(uri "${KIPRJMOD}/libs/wifi-uart-power.kicad_sym")(options "")(descr ""))\n'
        '  (lib (name "power")(type "KiCad")(uri "${KIPRJMOD}/libs/wifi-uart-power.kicad_sym")(options "")(descr "power symbols"))\n)\n')
    if not os.path.exists(os.path.join(STAGE, 'fp-lib-table')):
        shutil.copyfile(os.path.join(CANON, 'fp-lib-table'), os.path.join(STAGE, 'fp-lib-table'))
    fpl = os.path.join(STAGE, 'libs', 'wifi-uart.pretty')
    if not os.path.exists(fpl):
        shutil.copytree(os.path.join(CANON, 'libs', 'wifi-uart.pretty'), fpl)
    import gen_footprints as GF
    GF.write([fpl])                        # the footprints and 3D models taken from the official KiCad library
    kept = C.load_uuids(os.path.join(CANON, 'wifi-uart.kicad_sch'))     # the landed sheet's symbol uuids
    print('uuids: %d symbols keep those of the landed schematic' % kept)
    sheet = C.Sheet()
    LAY.build(sheet)
    sch = os.path.join(STAGE, 'wifi-uart.kicad_sch')
    # the sheet carries no notes, no revision record and no title block comment: README.md has them
    n = sheet.write(sch, title='ESP32-C5 WiFi-UART Bridge (Watch)', rev='I', date=time.strftime('%Y-%m-%d'))
    print('sheet: %d symbols, %d wire segments, %d labels, %d junctions, %d blocks' % (n[0], n[1], n[2], n[3], len(sheet.blocks)))
    import sch_fpcheck
    fpb = sch_fpcheck.check(sheet.parts, sch_fpcheck.lib_table(STAGE))
    print('footprints: %d problems' % fpb)
    if fpb:
        sys.exit('fix the footprints first')
    fresh = time.time()
    rc, out = run('sch', 'erc', '--format', 'report', '--severity-all', '-o', os.path.join(STAGE, 'erc.rpt'), sch)
    rep = open(os.path.join(STAGE, 'erc.rpt'), encoding='utf-8', errors='replace').read()
    m = re.search(r'\*\* ERC messages: (\d+) +Errors (\d+) +Warnings', rep)
    print('erc: rc=%s %s' % (rc, m.group(0) if m else out.strip()[:200]))
    if rc or not m or os.path.getmtime(os.path.join(STAGE, 'erc.rpt')) < fresh:
        sys.exit('ERC did not run on the new sheet: ' + out.strip()[:300])
    open(os.path.join(STAGE, 'erc_summary.txt'), 'w', encoding='utf-8').write(rep)
    if m and (int(m.group(1)) or int(m.group(2))):
        for mm in re.finditer(r'\[(\w+)\]:\n(.*?)(?=\n\n|\Z)', rep, re.S):
            t = ' '.join(mm.group(2).split())
            print('   ', mm.group(1), t[:230])
    rc, out = run('sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', os.path.join(STAGE, 'wifi-uart.net'), sch)
    if rc or os.path.getmtime(os.path.join(STAGE, 'wifi-uart.net')) < fresh:
        sys.exit('netlist export failed, the old netlist is still there: ' + out.strip()[:300])
    kn = parse_netlist(os.path.join(STAGE, 'wifi-uart.net'))
    en = expected_nets()
    print('netlist: %d nets (expected %d)' % (len(kn), len(en)))
    b1 = compare(en, kn, 'expected', 'kicad')
    mn, _, _ = sheet.nets()
    b2 = compare(mn, kn, 'model', 'kicad')
    print('net check: %d + %d mismatches' % (b1, b2))
    rc, out = run('sch', 'export', 'pdf', '-o', os.path.join(STAGE, 'wifi-uart.pdf'), sch)
    print('pdf: rc=%s %s' % (rc, out.strip().splitlines()[0] if out.strip() else ''))
    if rc or os.path.getmtime(os.path.join(STAGE, 'wifi-uart.pdf')) < fresh:
        sys.exit('PDF plot failed, the old plot is still there: ' + out.strip()[:300])
    if 'lint' in want:
        import sch_lint
        sch_lint.lint(sheet, os.path.join(STAGE, 'wifi-uart.pdf'))
    if 'crops' in want:
        import sch_crops
        sch_crops.crops(sheet, os.path.join(STAGE, 'wifi-uart.pdf'), os.path.join(STAGE, 'crops'))


if __name__ == '__main__':
    main()
