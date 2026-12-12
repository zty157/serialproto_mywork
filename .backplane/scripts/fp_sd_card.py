# -*- coding: utf-8 -*-
"""The card envelope of the microSD socket footprint (J4, XUNPU TF-123-ARP9H17).

    python -I -X utf8 fp_sd_card.py lib <footprint.kicad_mod>          write the library footprint
    python -I -X utf8 fp_sd_card.py board <board.kicad_pcb> <out.kicad_pcb> [--force]

The socket is 6 mm deep and takes the card from the side its terminals come out.  Seated, the card's
leading end is flush with the far wall and 8.7 mm of it stick out over the terminal pads, about
0.3 mm above the board (XUNPU drawing TF-123-ARP9HXX Rev.A5, top view: card 15.15 mm from the far
wall, base plate 0.43 mm beyond the body, terminal tails 1.0 mm long; the height is scaled off the
side view, the drawing does not dimension it).
Everything below is in the frame of the footprint of the fab, TF-SMD_TF-123-ARP9H15: origin as that
footprint has it, terminals towards +y.

  courtyard    the socket, the seated card and the path it is pushed along.  Another footprint there
               fails DRC (courtyard overlap), so nothing can end up where the card has to go.
  silkscreen   outline of the seated card (0.2 mm lines), and an arrow showing which way it goes in.
  fab layer    the whole card, the insertion path, and their names.

Pads and the socket's own drawing do not change.
`lib` writes the library footprint from the untouched original kept in fab_orig/ (so the result is
always the original plus this envelope, whatever an earlier run left); it refuses a file that holds
anything else.  `board` puts the same items on the J4 of a board in the stock KiCad 10.0 format.
"""
import hashlib
import math
import os
import re
import sys
import uuid

Y_FAR = -3.69              # closed end of the socket: far edge of its 11.25 x 6.00 mm body
Y_BODY = 2.31              # terminal-side edge of the body
Y_BASE = Y_BODY + 0.43     # 2.74: edge of the base plate, the mouth of the card slot
CARD_L, CARD_W = 15.15, 11.0
X = CARD_W / 2             # 5.5: the card's long edges; the card is centred on the row of terminals
Y_END = round(Y_FAR + CARD_L, 2)       # 11.46: trailing end of the seated card
Y_OUT = round(Y_BASE + CARD_L, 2)      # 17.89: trailing end when the leading end first reaches the mouth
M = 0.25                   # courtyard margin around the card
Y_SILK0 = Y_BODY + 0.05    # the card's edges start here: clear of the shell pads (0.2 mm from copper)

SILK, FAB, CRT = 0.2, 0.1, 0.05        # the fab prints silkscreen lines from 0.15 mm, 0.15 mm from a pad
SMALL = (0.6, 0.09)        # size and stroke of the names on the fab layer
NAMES = ('CARD SEATED', 'INSERTION PATH')
LIB = 'TF-SMD_TF-123-ARP9H15'
ORIG_SHA = '995ff3a388ccb8ff86b4feec67b3b9b12020d7af3f840edfa73ff1f37d777eb2'    # the footprint as the fab's data gave it
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, 'fab_orig', LIB + '.kicad_mod')
TOOLS = os.path.join(HERE, '..', 'build', 'pcb-tidy-tools')


def n(v):
    """A number as KiCad files have it: 2 decimals at most, no trailing zeros."""
    return ('%.2f' % v).rstrip('0').rstrip('.')


def items():
    """The envelope: [('line', layer, width, x1, y1, x2, y2), ('text', layer, size, stroke, string, x, y)]."""
    out = []

    def line(layer, width, ax, ay, bx, by):
        out.append(('line', layer, width, ax, ay, bx, by))

    for (ax, ay), (bx, by) in (((-X - M, Y_FAR - M), (X + M, Y_FAR - M)), ((X + M, Y_FAR - M), (X + M, Y_OUT + M)),
                               ((X + M, Y_OUT + M), (-X - M, Y_OUT + M)), ((-X - M, Y_OUT + M), (-X - M, Y_FAR - M))):
        line('F.CrtYd', CRT, ax, ay, bx, by)
    line('F.SilkS', SILK, -X, Y_SILK0, -X, Y_END)
    line('F.SilkS', SILK, -X, Y_END, X, Y_END)
    line('F.SilkS', SILK, X, Y_END, X, Y_SILK0)
    tip = Y_END - 3.86                                   # the arrow points at the socket: that is where the card goes
    line('F.SilkS', SILK, 0, tip + 1.8, 0, tip)
    line('F.SilkS', SILK, -0.8, tip + 0.8, 0, tip)
    line('F.SilkS', SILK, 0.8, tip + 0.8, 0, tip)
    line('F.Fab', FAB, -X, Y_FAR, -X, Y_END)
    line('F.Fab', FAB, -X, Y_FAR, X, Y_FAR)
    line('F.Fab', FAB, X, Y_FAR, X, Y_END)
    line('F.Fab', FAB, -X, Y_END, -X, Y_OUT)
    line('F.Fab', FAB, X, Y_END, X, Y_OUT)
    line('F.Fab', FAB, -X, Y_OUT, X, Y_OUT)
    out.append(('text', 'F.Fab', SMALL[0], SMALL[1], NAMES[0], 0, Y_END - 1.0))
    out.append(('text', 'F.Fab', SMALL[0], SMALL[1], NAMES[1], 0, (Y_END + Y_OUT) / 2))
    return out


def zone(x, y, angle):
    """Corners of the courtyard in board coordinates for a footprint at (x, y, angle in degrees)."""
    a = math.radians(float(angle))
    return [(float(x) + lx * math.cos(a) + ly * math.sin(a), float(y) - lx * math.sin(a) + ly * math.cos(a))
            for lx, ly in ((-X - M, Y_FAR - M), (X + M, Y_FAR - M), (X + M, Y_OUT + M), (-X - M, Y_OUT + M))]


# ---------------------------------------------------------------- library footprint (the old file format)
def _legacy(item):
    if item[0] == 'line':
        return '\t(fp_line (start %s %s) (end %s %s) (layer %s) (width %s))' % (
            n(item[3]), n(item[4]), n(item[5]), n(item[6]), item[1], n(item[2]))
    return '\t(fp_text user "%s" (at %s %s) (layer %s) (effects (font (size %s %s) (thickness %s))))' % (
        item[4], n(item[5]), n(item[6]), item[1], n(item[2]), n(item[2]), n(item[3]))


def _is_env_line(line):
    """A line of the library file that is the envelope's (or the courtyard the original had): whatever
    is on the courtyard, a silkscreen line of another width than the socket's own 0.25, a fab line,
    or one of the two names."""
    if '(layer F.CrtYd)' in line or '(layer F.Fab) (width' in line:
        return True
    if '(layer F.SilkS) (width 0.25)' in line or '(layer F.SilkS) (width 0.06)' in line:
        return False
    return line.startswith('\t(fp_line ') and '(layer F.SilkS)' in line or any('"%s"' % s in line for s in NAMES)


def lib_text():
    """The library footprint: the original plus the envelope, in the original's line endings."""
    raw = open(ORIG, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == ORIG_SHA, 'the original footprint in fab_orig/ was changed'
    nl = '\r\n' if b'\r\n' in raw else '\n'
    lines = raw.decode('utf-8').replace('\r\n', '\n').split('\n')
    assert lines[0].startswith('(module ') and LIB in lines[0], lines[0]
    court_at, keep = None, []
    for line in lines:
        if '(layer F.CrtYd)' in line:
            if court_at is None:
                court_at = len(keep)
            continue
        keep.append(line)
    assert court_at is not None and sum(1 for l in lines if '(layer F.CrtYd)' in l) == 4
    silk0 = sum(1 for l in lines if '(layer F.SilkS)' in l)
    fab0 = sum(1 for l in lines if '(layer F.Fab)' in l)
    court = [_legacy(i) for i in items() if i[1] == 'F.CrtYd']
    rest = [_legacy(i) for i in items() if i[1] != 'F.CrtYd']
    model = next(k for k, line in enumerate(keep) if line.startswith('\t(model '))
    text = '\n'.join(keep[:court_at] + court + keep[court_at:model] + rest + keep[model:])
    assert text.count('(layer F.CrtYd)') == 4 and text.count('(pad ') == 13
    assert text.count('(layer F.SilkS)') == silk0 + 6 and text.count('(layer F.Fab)') == fab0 + 8
    return (text.replace('\n', nl)).encode('utf-8'), len(court), len(rest)


def write_lib(path):
    """Write the library footprint at `path`; the file there must be the original or an earlier
    envelope of it (anything else is somebody's edit, and is left alone)."""
    new, nc, nr = lib_text()
    if os.path.exists(path):
        old = open(path, 'rb').read()
        if old == new:
            return '%s already carries the card envelope: unchanged' % os.path.basename(path)
        rest = [l for l in old.decode('utf-8').replace('\r\n', '\n').split('\n') if l and not _is_env_line(l)]
        base = [l for l in open(ORIG, 'rb').read().decode('utf-8').replace('\r\n', '\n').split('\n')
                if l and '(layer F.CrtYd)' not in l]
        if rest != base:
            raise SystemExit('%s differs from the original footprint in more than the card envelope: not overwritten' % path)
    open(path, 'wb').write(new)
    return '%s written: original footprint + card envelope (courtyard to y = %s, %d silkscreen lines, %d fab items)' % (
        os.path.basename(path), n(Y_OUT + M), sum(1 for i in items() if i[1] == 'F.SilkS'),
        sum(1 for i in items() if i[1] == 'F.Fab'))


# ---------------------------------------------------------------- board footprint (KiCad 10.0 format)
def _parens(line):
    q, k = False, 0
    for c in line:
        if c == '"':
            q = not q
        else:
            k += (c == '(' and not q) - (c == ')' and not q)
    return k


def _indented(lines):
    """The stripped lines of a node with KiCad's indentation back."""
    out, depth = [], 0
    for line in lines:
        out.append('\t' * max(0, depth - (1 if line.startswith(')') else 0)) + line)   # a closing line sits with its opener
        depth += _parens(line)
    assert depth == 0, lines
    return out


def _blocks(angle, uid):
    """The envelope as items of a board footprint, their lines still unindented: [(layer, node text)]."""
    out = []
    for it in items():
        if it[0] == 'line':
            node = ['(fp_line', '(start %s %s)' % (n(it[3]), n(it[4])), '(end %s %s)' % (n(it[5]), n(it[6])),
                    '(stroke', '(width %s)' % n(it[2]), '(type solid)', ')', '(layer "%s")' % it[1],
                    '(uuid "%s")' % uid(), ')']
        else:
            node = ['(fp_text user "%s"' % it[4], '(at %s %s %s)' % (n(it[5]), n(it[6]), angle), '(layer "%s")' % it[1],
                    '(uuid "%s")' % uid(), '(effects', '(font', '(size %s %s)' % (n(it[2]), n(it[2])),
                    '(thickness %s)' % n(it[3]), ')', ')', ')']
        out.append((it[1], '\n'.join(node)))
    return out


def _kind(tag, lines):
    """'court' for a courtyard line, 'env' for another item of the envelope, '' for the socket's own."""
    joined = '\n'.join(lines)
    if tag == 'fp_line' and '(layer "F.CrtYd")' in lines:
        return 'court'
    if tag == 'fp_line' and any('(layer "%s")' % lay in lines for lay in ('F.SilkS', 'F.Fab')) and \
            not any('(width 0.25)' in l or '(width 0.06)' in l for l in lines):
        return 'env'
    if tag == 'fp_text' and any('"%s"' % s in lines[0] for s in NAMES):
        return 'env'
    return ''


def in_board(board, ref='J4'):
    """Whether the footprint of `ref` on this board text (LF) carries the courtyard of the envelope."""
    sys.path.insert(0, TOOLS)
    import pcb_swap_d8 as S
    for r, a, b in S.blocks(board):
        if r == ref:
            return ('(start %s %s)' % (n(-X - M), n(Y_FAR - M))) in board[a:b] and \
                   ('(start %s %s)' % (n(X + M), n(Y_OUT + M))) in board[a:b]
    raise SystemExit('footprint %s not found on the board' % ref)


def board(text, ref='J4'):
    """The board text (LF) with the envelope on `ref`, replacing what an earlier run left; (report lines)."""
    sys.path.insert(0, TOOLS)
    import pcb_swap_d8 as S
    bl = S.blocks(text)
    a, b = next((a, b) for r, a, b in bl if r == ref)
    old = text[a:b]
    assert old.startswith('\t(footprint "wifi-uart:%s"' % LIB), old[:80]
    assert '(version 20260206)' in text[:200], 'not the stock KiCad 10.0 format'
    at = re.search(r'\n\t\t\(at (-?[\d.]+) (-?[\d.]+)(?: (-?[\d.]+))?\)', old)
    angle = at.group(3) or '0'
    kids = S.items(old)
    first = next(k for k, (t, _) in enumerate(kids) if t.startswith('fp_') or t == 'pad')
    head, body = kids[:first], kids[first:]
    uid = lambda: str(uuid.uuid4())                      # noqa: E731
    new = _blocks(angle, uid)
    court = [blk for lay, blk in new if lay == 'F.CrtYd']
    rest = [blk for lay, blk in new if lay != 'F.CrtYd']
    out, put_court, put_rest, old_court = [], False, False, 0
    old_env = {'F.SilkS': 0, 'F.Fab': 0}
    for t, lines in body:
        kind = _kind(t, lines)
        if kind == 'court':                                     # the courtyard of the body alone, or an earlier envelope
            old_court += 1
            if not put_court:
                out += court
                put_court = True
            continue
        if kind == 'env':                                       # what an earlier run added
            old_env['F.SilkS' if '(layer "F.SilkS")' in lines else 'F.Fab'] += 1
            continue
        if t == 'pad' and not put_rest:
            out += rest
            put_rest = True
        out.append('\n'.join(lines))                            # the board's own item, unchanged
    assert put_court and old_court == 4, 'the courtyard of %s is not 4 lines (%d)' % (ref, old_court)
    if not put_rest:
        out += rest
    new_text = old.split('\n')[0] + '\n' + \
        '\n'.join('\t\t' + l for _, lines in head for l in _indented(lines)) + '\n' + \
        '\n'.join('\t\t' + l for blk in out for l in _indented(blk.split('\n'))) + '\n\t)\n'
    assert new_text.count('(pad "') == 13 and new_text.count('(layer "F.CrtYd")') == 4
    assert new_text.count('(layer "F.SilkS")') == old.count('(layer "F.SilkS")') - old_env['F.SilkS'] + 6
    assert new_text.count('(layer "F.Fab")') == old.count('(layer "F.Fab")') - old_env['F.Fab'] + 8
    assert new_text.count('(hide yes)') == old.count('(hide yes)'), 'a hidden field became visible'
    assert at.group(0) in new_text, 'the position line changed'
    assert re.search(r'\n\t\t\(uuid "([^"]+)"\)', old).group(0) in new_text
    assert re.search(r'\(path "([^"]+)"', old).group(0) in new_text
    result = text[:a] + new_text + text[b:]
    left = S.blocks(result)
    assert len(left) == len(bl) and [r for r, _, _ in left if r == ref] == [ref]
    return result, ['%s at (%s, %s, %s): courtyard of the body alone -> envelope to y = %s in the footprint frame '
                    '(board x %.2f..%.2f, y %.2f..%.2f); card outline and arrow on F.SilkS; %d lines and 2 names on F.Fab'
                    % ((ref, at.group(1), at.group(2), angle, n(Y_OUT + M)) + _box(zone(at.group(1), at.group(2), angle))
                       + (len(rest) - 8,))]


def _box(pts):
    return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def main(argv):
    force = '--force' in argv
    argv = [a for a in argv if a != '--force']
    if len(argv) == 3 and argv[1] == 'lib':
        print(write_lib(argv[2]))
        return 0
    if len(argv) == 4 and argv[1] == 'board':
        src, dst = argv[2:]
        boards = os.path.normpath(os.path.join(HERE, '..', '..', 'boards'))
        if not force and os.path.normpath(os.path.dirname(os.path.abspath(dst))).lower().startswith(boards.lower()):
            return SystemExit('refusing to write under boards/ (land with backup and lock instead)')
        raw = open(src, 'rb').read()
        text = raw.decode('utf-8').replace('\r\n', '\n')
        if in_board(text):
            print('the board already carries the card envelope on J4: nothing done')
            return 0
        result, report = board(text)
        if b'\r\n' in raw:
            result = result.replace('\n', '\r\n')
        tmp = dst + '.tmp'
        open(tmp, 'wb').write(result.encode('utf-8'))
        os.replace(tmp, dst)
        print('\n'.join(report))
        print('wrote %s (%d -> %d bytes)' % (dst, len(raw), os.path.getsize(dst)))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
