# -*- coding: utf-8 -*-
"""Every placed part must have a usable footprint: its Footprint field names a library of the
project and a file in that library, and the file's pads cover the symbol's pins (a pin without a
pad never reaches the PCB).  Runs on every build.

    python sch_fpcheck.py        audit of the landed project: also asks KiCad to load every footprint
"""
import contextlib
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                # python -I: the script folder is not on the path by itself
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CANON = os.path.join(ROOT, 'boards', 'wifi-uart')
PAD = re.compile(r'\(pad\s+"?([^"\s)]+)"?\s')


def lib_table(project):
    """nicknames of a project's fp-lib-table -> footprint folder"""
    import sch_build as B
    out = {}
    for lib in B.walk(B.sexpr(open(os.path.join(project, 'fp-lib-table'), encoding='utf-8').read()), 'lib'):
        d = {k[0]: k[1].strip('"') for k in lib[1:] if isinstance(k, list)}
        out[d['name']] = d['uri'].replace('${KIPRJMOD}', project)
    return out


def pads_of(path):
    """pad numbers of a footprint file, in file order"""
    return PAD.findall(open(path, encoding='utf-8', errors='replace').read())


def path_of(fp, libs):
    """file of a "<library>:<name>" footprint, or '' when it cannot be named"""
    if fp.count(':') != 1 or fp.split(':')[0] not in libs:
        return ''
    return os.path.join(libs[fp.split(':')[0]], fp.split(':')[1] + '.kicad_mod')


def problems(p, libs):
    """What is wrong with the footprint of one part (an empty list when it is fine)."""
    fp = p.footprint
    if not fp:
        return ['no footprint']
    if fp.count(':') != 1:
        return ['footprint "%s" is not <library>:<name>' % fp]
    if fp.split(':')[0] not in libs:
        return ['library "%s" is not in fp-lib-table' % fp.split(':')[0]]
    path = path_of(fp, libs)
    if not os.path.exists(path):
        return ['no file %s.kicad_mod in library "%s"' % tuple(fp.split(':')[::-1])]
    nums = pads_of(path)
    out = []
    gone = sorted(set(p.pins) - set(nums), key=lambda v: (len(v), v))
    more = sorted(set(nums) - set(p.pins), key=lambda v: (len(v), v))
    if gone:
        out.append('pins without a pad: ' + ','.join(gone))
    if more:
        out.append('pads the symbol has no pin for: ' + ','.join(more))
    return out


class _Group:
    """What check() needs of one part whose symbol is placed in several body units."""

    def __init__(self, ref, parts):
        self.is_power, self.ref = False, ref
        self.footprint = parts[0].footprint
        self.pins = set()
        for p in parts:
            self.pins |= set(p.pins)
        self.same = len({p.footprint for p in parts}) == 1     # units of one part name one footprint


def check(parts, libs, verbose=True):
    """Number of parts (power symbols excluded) whose footprint is missing or does not fit its pins.
    The units of a multi-unit symbol count as one part: its pads must cover all their pins."""
    groups = {}
    for p in parts:
        if not p.is_power:
            groups.setdefault(p.ref, []).append(p)
    bad = 0
    for ref, ps in groups.items():
        g = _Group(ref, ps)
        why = ['units name different footprints'] if not g.same else problems(g, libs)
        if why:
            bad += 1
            if verbose:
                print('  %s: %s' % (ref, '; '.join(why)))
    return bad


class Placed:
    """What check() needs to know about a symbol of the landed schematic."""

    def __init__(self, ref, fp, numbers):
        self.is_power, self.ref, self.footprint = False, ref, fp
        self.pins = dict.fromkeys(numbers)


def audit():
    """The landed project, symbol by symbol; kicad-cli must load every footprint that is used."""
    import sch_build as B
    out_dir = os.path.join(ROOT, '.backplane', 'build', 'fpcheck')
    os.makedirs(out_dir, exist_ok=True)
    libs = lib_table(CANON)
    root = B.sexpr(open(os.path.join(CANON, 'wifi-uart.kicad_sch'), encoding='utf-8').read())
    root = root[0] if len(root) == 1 and isinstance(root[0], list) else root
    pins = {}
    for s in B.kids(B.kids(root, 'lib_symbols')[0], 'symbol'):
        pins[s[1].strip('"')] = [B.kids(p, 'number')[0][1].strip('"')
                                 for u in B.kids(s, 'symbol') for p in B.walk(u, 'pin')]
    parts = []
    for s in B.kids(root, 'symbol'):
        props = {q[1].strip('"'): q[2].strip('"') for q in B.kids(s, 'property') if len(q) > 2 and isinstance(q[2], str)}
        ref = props.get('Reference', '')
        if not ref.startswith('#'):
            parts.append(Placed(ref, props.get('Footprint', ''), pins[B.kids(s, 'lib_id')[0][1].strip('"')]))

    def order(p):
        m = re.match(r'([A-Za-z]+)(\d+)', p.ref)
        return m.group(1), int(m.group(2))

    load = {}
    for p in parts:
        path = path_of(p.footprint, libs)
        if path and os.path.exists(path) and path not in load:
            svg = os.path.join(out_dir, p.footprint.split(':')[1] + '.svg')
            if os.path.exists(svg):
                os.remove(svg)
            rc, msg = B.run('fp', 'export', 'svg', '--footprint', p.footprint.split(':')[1], '-o', out_dir, os.path.dirname(path))
            load[path] = '' if rc == 0 and os.path.exists(svg) else 'kicad-cli cannot load it: ' + ' '.join(msg.split())[:120]
    bad = 0
    for p in sorted(parts, key=order):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            bad += check([p], libs)
        note = buf.getvalue().strip()
        path = path_of(p.footprint, libs)
        if not note and load.get(path):                   # fits its pins, but KiCad cannot load the file
            bad, note = bad + 1, load[path]
        nums = pads_of(path) if path in load else []
        shared = sorted({x for x in nums if nums.count(x) > 1})
        print('%-5s %-62s %s%s' % (p.ref, p.footprint, note,
                                   ('  (pads sharing a number: %s)' % ','.join(shared)) if shared else ''))
    folder = os.path.join(CANON, 'libs', 'wifi-uart.pretty')
    used = {os.path.normcase(os.path.normpath(k)) for k in load}
    idle = sorted(n[:-10] for n in os.listdir(folder)
                  if os.path.normcase(os.path.normpath(os.path.join(folder, n))) not in used)
    print('%d placed parts; %d footprints in the library, %d of them used and loaded by kicad-cli; used by no part: %s'
          % (len(parts), len(os.listdir(folder)), len(load), ', '.join(idle) or 'none'))
    print('problems: %d' % bad)
    return bad


if __name__ == '__main__':
    sys.exit(1 if audit() else 0)
