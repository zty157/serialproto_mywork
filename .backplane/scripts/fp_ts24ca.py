# -*- coding: utf-8 -*-
"""The side-actuated tactile switch 2x4x3.5 SHOU HAN TS24CA (the fab's catalog C393942): footprint and 3D model.

Neither the official KiCad library nor the earlier project library has this package: the official
Button_Switch_SMD holds CK KMS2 and Omron B3U side switches of other sizes.  So it is drawn here from
the maker's drawing of 2026-12-06 (the datasheet the fab's catalog lists, page 1: outline drawing and
mounting reference) and a second maker's drawing of the same package (HX TS24CA 160GF, hanxia), with
the fab's own library footprint SW-SMD_2P-TS24CA as the third witness: its four pads and two holes are
the same as the mounting drawing's.  gen_footprints.py writes both files into the project library.

What the drawings say (mm):
  * base 4.65 long, 1.85 deep, 2.3 high with its metal cover; a button 2.0 x 0.9 on top, 3.5 over all;
    a 1 mm nose sticks 0.45 out of one long side, 1.0 to 1.7 above the board; that nose is what is pressed;
  * two pegs 0.5 at 1.7 pitch, 0.48 long, in 0.7 holes;
  * two straight solder tabs 0.4 wide, 3.4 apart, lying on the board along the long side away from the
    nose; the maker numbers them (1) and (2) and draws the circuit between them: they are the two
    terminals of the switch;
  * two L-shaped tabs at the ends (5.3 apart outside), the feet of the cover's legs.
The earlier footprint of this project (SW_Side_2x4x3.5_Pegs, Rev.H) took the two tabs on one side for one
contact; the drawings of TS24CA say otherwise, so pads 1 and 2 are now one straight tab each.  The
drawings do not say what the metal cover connects to, so the two L pads get no number and no net: they
are soldered for the part to hold, and nothing can be shorted.  Measured on a part, they can be given a
number (LEG_PAD below).

Footprint frame: origin at the centre of the part on the line of the pegs; the nose towards +y; pad 1
the left straight tab, pad 2 the right one, seen from above.  To be checked on a part before the board is
ordered: the nose (how far it sticks out, how high) and the body against the model.
"""
import math
import os
import re
import sys
import uuid

NAME = 'SW_Side_TS24CA'
HEAD_FIRST = False            # 3D model: the product chain before the geometry (most CAD programs) or after it (the official KiCad files)
NS = uuid.UUID('5c2a9e7b-3f14-4b8a-9d61-0e7c4a2b8f53')     # uuid5 namespace: the same file every build

# ---- pads and pegs (mm): the line of the pegs is y = 0, the nose side +y ---------------------------------
PEG_PITCH, PEG_HOLE, PEG_D, PEG_LEN = 1.7, 0.7, 0.5, 0.48     # pegs 0.5 at 1.7 pitch, 0.48 long, in 0.7 holes (the fab's hole)
TAB_W, TAB_L, TAB_X, TAB_Y = 0.6, 1.2, 1.7, -0.975            # pads 1 and 2: 0.6 x 1.2, centred 0.975 behind the pegs, 3.4 apart
LUG = [(2.0, 0.0), (2.65, 0.0), (2.65, 1.3), (1.6, 1.3), (1.6, 0.65), (2.0, 0.65)]   # the L pad at the right end: the maker's
LUG_ANCHOR = (2.325, 0.65)                                     # mounting drawing (5.3 outside, 4 and 3.2 inside)
LEG_PAD = ''                                                  # number of the two L pads: '' = none, no net
# ---- the part (mm) ------------------------------------------------------------------------------------
BODY_L, BODY_D = 4.65, 1.85     # the base with its metal cover
BODY_Y1 = 1.075                 # its nose-side edge: the two drawings put the pegs 0.9 to 1.3 behind it, the pads 1 and 2
BODY_Y0 = BODY_Y1 - BODY_D      # centre under the 0.4 long tabs: the body is set where both agree, -0.775
FOOT_T = 0.15                   # the solder feet, under the base
BASE_TOP, COVER_TOP, CAP_TOP = 2.1, 2.3, 3.5     # base, cover, button
CAP_W, CAP_D = 2.0, 0.9                            # the button on top
CAP_Y = (BODY_Y0 + BODY_Y1) / 2                   # 0.15: the button sits on the middle of the cover
NOSE_W, NOSE_P, NOSE_Z0, NOSE_Z1 = 1.0, 0.45, 1.0, 1.7   # the nose that is pressed: 0.45 out, 0.95 under the cover top
TABP_W, TABP_L = 0.4, 0.4                         # the straight tabs themselves: 0.4 wide, 0.4 beyond the body


def _uid(key):
    return str(uuid.uuid5(NS, NAME + '/' + key))


def _line(out, layer, x0, y0, x1, y1, width, key):
    out += ['\t(fp_line', '\t\t(start %s %s)' % (x0, y0), '\t\t(end %s %s)' % (x1, y1), '\t\t(stroke',
            '\t\t\t(width %s)' % width, '\t\t\t(type solid)', '\t\t)', '\t\t(layer "%s")' % layer,
            '\t\t(uuid "%s")' % _uid(key), '\t)']


def _poly(out, pts, layer, width, key):
    out += ['\t(fp_poly', '\t\t(pts'] + ['\t\t\t(xy %s %s)' % p for p in pts] + ['\t\t)',
            '\t\t(stroke', '\t\t\t(width %s)' % width, '\t\t\t(type solid)', '\t\t)', '\t\t(fill no)',
            '\t\t(layer "%s")' % layer, '\t\t(uuid "%s")' % _uid(key), '\t)']


def _rect(out, x0, y0, x1, y1, layer, width, key):
    _poly(out, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, width, key)


def _f(v):
    return ('%.3f' % v).rstrip('0').rstrip('.') if abs(v) > 1e-9 else '0'


def footprint(name=NAME):
    """Text of the footprint."""
    u = _uid
    bx, y0, y1 = BODY_L / 2, BODY_Y0, BODY_Y1
    nose_x, tip = NOSE_W / 2, BODY_Y1 + NOSE_P
    o = ['(footprint "%s"' % name, '\t(version 20260206)', '\t(generator "pcbnew")', '\t(generator_version "10.0")',
         '\t(layer "F.Cu")',
         '\t(descr "Side-actuated tactile switch 2x4x3.5, SHOU HAN TS24CA: base 4.65 mm long, 1.85 mm deep, 2.3 mm '
         'high, button on top up to 3.5 mm, pressed at a 1 mm nose on one long side; 2 pegs 0.5 mm at 1.7 mm pitch in '
         '0.7 mm holes. Land pattern as the maker\'s mounting drawing and the fab\'s library: pads 1 and 2 are the two '
         'terminals (the straight tabs, 3.4 mm apart, on the side away from the nose); the two L pads under the '
         'cover\'s legs carry no number and no net. Drawn 2026-12-06. The nose towards +y.")',
         '\t(tags "tactile switch side actuated SMD TS24CA")',
         '\t(property "Reference" "REF**"', '\t\t(at 0 -2.6 0)', '\t\t(layer "F.SilkS")', '\t\t(uuid "%s")' % u('ref'),
         '\t\t(effects', '\t\t\t(font', '\t\t\t\t(size 1 1)', '\t\t\t\t(thickness 0.15)', '\t\t\t)', '\t\t)', '\t)',
         '\t(property "Value" "%s"' % name, '\t\t(at 0 2.3 0)', '\t\t(layer "F.Fab")', '\t\t(uuid "%s")' % u('val'),
         '\t\t(effects', '\t\t\t(font', '\t\t\t\t(size 1 1)', '\t\t\t\t(thickness 0.15)', '\t\t\t)', '\t\t)', '\t)']
    for key in ('Datasheet', 'Description'):
        o += ['\t(property "%s" ""' % key, '\t\t(at 0 0 0)', '\t\t(unlocked yes)', '\t\t(layer "F.Fab")', '\t\t(hide yes)',
              '\t\t(uuid "%s")' % u(key), '\t\t(effects', '\t\t\t(font', '\t\t\t\t(size 1.27 1.27)',
              '\t\t\t\t(thickness 0.15)', '\t\t\t)', '\t\t)', '\t)']
    o += ['\t(attr smd)', '\t(duplicate_pad_numbers_are_jumpers no)']
    # silkscreen: what is free of pads -- the side of the two tabs between them, and a tick either side of the nose
    _line(o, 'F.SilkS', -TAB_X + TAB_W / 2 + 0.2, y0 + 0.155, TAB_X - TAB_W / 2 - 0.2, y0 + 0.155, 0.12, 'silk tabs side')
    for s, tag in ((-1, 'l'), (1, 'r')):
        _line(o, 'F.SilkS', s * (nose_x + 0.12), LUG[2][1] + 0.1, s * (nose_x + 0.12), tip + 0.03, 0.12, 'silk nose ' + tag)
    # courtyard: the pads and the nose
    cx, cy0, cy1 = LUG[1][0] + 0.3, TAB_Y - TAB_L / 2 - 0.3, tip + 0.3
    for i, (p, q) in enumerate((((-cx, cy0), (cx, cy0)), ((cx, cy0), (cx, cy1)), ((cx, cy1), (-cx, cy1)), ((-cx, cy1), (-cx, cy0)))):
        _line(o, 'F.CrtYd', p[0], p[1], q[0], q[1], 0.05, 'crt %d' % i)
    # fab drawing: the base, the button on it, the nose, the tabs, the pegs, and pad 1
    _rect(o, -bx, y0, bx, y1, 'F.Fab', 0.1, 'fab base')
    _rect(o, -CAP_W / 2, CAP_Y - CAP_D / 2, CAP_W / 2, CAP_Y + CAP_D / 2, 'F.Fab', 0.1, 'fab button')
    _rect(o, -nose_x, y1, nose_x, tip, 'F.Fab', 0.1, 'fab nose')
    for s, tag in ((-1, 'l'), (1, 'r')):
        _rect(o, s * TAB_X - TABP_W / 2, y0 - TABP_L, s * TAB_X + TABP_W / 2, y0, 'F.Fab', 0.1, 'fab tab ' + tag)
        _rect(o, min(s * bx, s * LUG[1][0]), LUG[0][1] + 0.05, max(s * bx, s * LUG[1][0]), LUG[2][1] - 0.05, 'F.Fab', 0.1, 'fab leg ' + tag)
        px = s * PEG_PITCH / 2
        o += ['\t(fp_circle', '\t\t(center %s 0)' % _f(px), '\t\t(end %s %s)' % (_f(px), _f(PEG_HOLE / 2)),
              '\t\t(stroke', '\t\t\t(width 0.1)', '\t\t\t(type solid)', '\t\t)', '\t\t(fill no)', '\t\t(layer "F.Fab")',
              '\t\t(uuid "%s")' % u('fab peg ' + tag), '\t)']
    o += ['\t(fp_circle', '\t\t(center %s %s)' % (_f(-TAB_X - 0.55), _f(TAB_Y - 0.5)), '\t\t(end %s %s)' % (
        _f(-TAB_X - 0.45), _f(TAB_Y - 0.5)), '\t\t(stroke', '\t\t\t(width 0.2)', '\t\t\t(type solid)', '\t\t)',
          '\t\t(fill yes)', '\t\t(layer "F.Fab")', '\t\t(uuid "%s")' % u('fab pad 1'), '\t)']
    o += ['\t(fp_text user "${REFERENCE}"', '\t\t(at 0 %s 0)' % _f(CAP_Y + 0.57), '\t\t(layer "F.Fab")',
          '\t\t(uuid "%s")' % u('reftext'),
          '\t\t(effects', '\t\t\t(font', '\t\t\t\t(size 0.5 0.5)', '\t\t\t\t(thickness 0.075)', '\t\t\t)', '\t\t)', '\t)']
    for s, tag in ((-1, 'l'), (1, 'r')):
        px = s * PEG_PITCH / 2
        o += ['\t(pad "" np_thru_hole circle', '\t\t(at %s 0)' % _f(px),
              '\t\t(size %s %s)' % (_f(PEG_HOLE), _f(PEG_HOLE)), '\t\t(drill %s)' % _f(PEG_HOLE),
              '\t\t(layers "*.Cu" "*.Mask")', '\t\t(uuid "%s")' % u('peg ' + tag), '\t)']
        o += ['\t(pad "%s" smd rect' % ('1' if s < 0 else '2'), '\t\t(at %s %s)' % (_f(s * TAB_X), _f(TAB_Y)),
              '\t\t(size %s %s)' % (_f(TAB_W), _f(TAB_L)), '\t\t(layers "F.Cu" "F.Paste" "F.Mask")',
              '\t\t(uuid "%s")' % u('tab ' + tag), '\t)']
        o += ['\t(pad "%s" smd custom' % LEG_PAD, '\t\t(at %s %s)' % (_f(s * LUG_ANCHOR[0]), _f(LUG_ANCHOR[1])),
              '\t\t(size 0.3 0.3)', '\t\t(layers "F.Cu" "F.Paste" "F.Mask")', '\t\t(options', '\t\t\t(clearance outline)',
              '\t\t\t(anchor rect)', '\t\t)', '\t\t(primitives', '\t\t\t(gr_poly', '\t\t\t\t(pts']
        o += ['\t\t\t\t\t(xy %s %s)' % (_f(s * x - s * LUG_ANCHOR[0]), _f(y - LUG_ANCHOR[1])) for x, y in LUG]
        o += ['\t\t\t\t)', '\t\t\t\t(width 0)', '\t\t\t\t(fill yes)', '\t\t\t)', '\t\t)', '\t\t(uuid "%s")' % u('lug ' + tag), '\t)']
    o += ['\t(embedded_fonts no)',
          '\t(model "${KIPRJMOD}/libs/wifi-uart.3dshapes/%s.step"' % NAME, '\t\t(offset', '\t\t\t(xyz 0 0 0)', '\t\t)',
          '\t\t(scale', '\t\t\t(xyz 1 1 1)', '\t\t)', '\t\t(rotate', '\t\t\t(xyz 0 0 0)', '\t\t)', '\t)', ')']
    return '\n'.join(o) + '\n'


# ---- 3D model: coloured boxes written as STEP (AP214), origin and axes those of the footprint -------------
METAL, WHITE, BLACK = (0.72, 0.72, 0.74), (0.93, 0.93, 0.90), (0.22, 0.24, 0.27)      # the button: dark slate grey, as in the
# photos; KiCad's STEP export drops colours that are nearly black


def boxes():
    """(x0, x1, y0, y1, z0, z1, colour) of each part of the simplified model, in mm.

    The parts are written in the footprint's frame and returned with y turned over: KiCad shows a 3D model
    with its +y where the footprint has its -y (seen in a render of the earlier key, 2026-12-06)."""
    bx, y0, y1, hw, hd, nw, t = BODY_L / 2, BODY_Y0, BODY_Y1, CAP_W / 2, CAP_D / 2, NOSE_W / 2, 0.05
    out = [(-bx, bx, y0, y1, FOOT_T, BASE_TOP, WHITE),                       # base
           (-bx, bx, y0, y1, BASE_TOP, COVER_TOP, METAL),                    # cover
           (-hw, hw, CAP_Y - hd, CAP_Y + hd, COVER_TOP - 0.05, CAP_TOP, BLACK),   # button on top
           (-nw, nw, y1, y1 + NOSE_P, NOSE_Z0, NOSE_Z1, WHITE)]              # the white nose that is pressed
    # the cover wraps the nose side: a thin flange from the board to the top, with a window for the nose
    out += [(-bx, bx, y1, y1 + t, NOSE_Z1, COVER_TOP, METAL), (-bx, bx, y1, y1 + t, FOOT_T, NOSE_Z0, METAL),
            (-bx, -nw, y1, y1 + t, NOSE_Z0, NOSE_Z1, METAL), (nw, bx, y1, y1 + t, NOSE_Z0, NOSE_Z1, METAL)]
    for s in (-1, 1):
        a, b = min(s * bx, s * (bx + t)), max(s * bx, s * (bx + t))
        out += [(a, b, 0.0, y1 + t, FOOT_T, COVER_TOP, METAL),                          # the cover's leg on the end
                (min(s * LUG[0][0], s * 2.6), max(s * LUG[0][0], s * 2.6), 0.05, 1.25, 0, FOOT_T, METAL),   # its foot
                (s * TAB_X - TABP_W / 2, s * TAB_X + TABP_W / 2, y0 - t, y0, FOOT_T, 0.85, METAL),        # straight tab, up the wall
                (s * TAB_X - TABP_W / 2, s * TAB_X + TABP_W / 2, y0 - TABP_L, y0, 0, FOOT_T, METAL),      # ... and on the board
                (s * PEG_PITCH / 2 - PEG_D / 2, s * PEG_PITCH / 2 + PEG_D / 2, -PEG_D / 2, PEG_D / 2, -PEG_LEN, FOOT_T, WHITE)]  # peg
    return [(x0, x1, -y1, -y0, z0, z1, c) for x0, x1, y0, y1, z0, z1, c in out]


def unit(v):
    """The vector as a unit vector (a STEP direction is always one)."""
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _n(v):
    return ('%.6f' % v).rstrip('0').rstrip('.') if abs(v) > 1e-9 else '0'


def step(name=NAME):
    """Text of a STEP file holding the parts of boxes() as solids of their own colour.  The entities are
    numbered as the official files have them: geometry first, each entity after those it points at."""
    E = []

    def a(txt):
        E.append(txt)
        return len(E)

    def P(p):
        return a("CARTESIAN_POINT('',(%s,%s,%s))" % (_n(p[0]), _n(p[1]), _n(p[2])))

    def D(v):
        return a("DIRECTION('',(%s,%s,%s))" % (_n(v[0]), _n(v[1]), _n(v[2])))

    def box(x0, x1, y0, y1, z0, z1):
        """(the solid, its faces)."""
        verts, edges, faces = {}, {}, []
        # (outward normal, reference direction, the four corners, counter-clockwise seen from outside)
        for nrm, ref, pts in (((0, 0, 1), (1, 0, 0), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
                              ((0, 0, -1), (1, 0, 0), [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]),
                              ((1, 0, 0), (0, 1, 0), [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]),
                              ((-1, 0, 0), (0, 1, 0), [(x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (x0, y0, z0)]),
                              ((0, 1, 0), (0, 0, 1), [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)]),
                              ((0, -1, 0), (0, 0, 1), [(x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y0, z0)])):
            loop = []
            for i in range(4):
                pa, pb = pts[i], pts[(i + 1) % 4]
                for q in (pa, pb):
                    if q not in verts:
                        verts[q] = a("VERTEX_POINT('',#%d)" % P(q))
                key = tuple(sorted((pa, pb)))
                if key not in edges:                 # its first user sets the direction
                    vec = a("VECTOR('',#%d,1.)" % D(unit((pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]))))
                    line = a("LINE('',#%d,#%d)" % (P(pa), vec))
                    edges[key] = (a("EDGE_CURVE('',#%d,#%d,#%d,.T.)" % (verts[pa], verts[pb], line)), pa)
                eid, first = edges[key]
                loop.append(a("ORIENTED_EDGE('',*,*,#%d,%s)" % (eid, '.T.' if first == pa else '.F.')))
            bound = a("FACE_OUTER_BOUND('',#%d,.T.)" % a("EDGE_LOOP('',(%s))" % ','.join('#%d' % v for v in loop)))
            plane = a("PLANE('',#%d)" % a("AXIS2_PLACEMENT_3D('',#%d,#%d,#%d)" % (P(pts[0]), D(nrm), D(ref))))
            faces.append(a("ADVANCED_FACE('',(#%d),#%d,.T.)" % (bound, plane)))
        shell = a("CLOSED_SHELL('',(%s))" % ','.join('#%d' % f for f in faces))
        return a("MANIFOLD_SOLID_BREP('',#%d)" % shell), faces

    solids = [(box(*b[:6]), b[6]) for b in boxes()]
    axis = a("AXIS2_PLACEMENT_3D('',#%d,#%d,#%d)" % (P((0, 0, 0)), D((0, 0, 1)), D((1, 0, 0))))
    ctx = len(E) + 1
    a("( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#%d)) GLOBAL_UNIT_ASSIGNED_CONTEXT("
      "(#%d,#%d,#%d)) REPRESENTATION_CONTEXT('Context #1','3D Context with UNIT and UNCERTAINTY') )"
      % (ctx + 4, ctx + 1, ctx + 2, ctx + 3))
    a("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    a("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    a("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    a("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-005),#%d,'distance_accuracy_value','confusion accuracy')" % (ctx + 1))
    styles = {}
    for colour in sorted(set(c for _, c in solids)):
        rgb = a("COLOUR_RGB('',%s,%s,%s)" % colour)
        fill = a("FILL_AREA_STYLE_COLOUR('',#%d)" % rgb)
        area = a("FILL_AREA_STYLE('',(#%d))" % fill)
        filled = a("SURFACE_STYLE_FILL_AREA(#%d)" % area)     # a fill area reaches a side style only through this
        side = a("SURFACE_SIDE_STYLE('',(#%d))" % filled)
        usage = a("SURFACE_STYLE_USAGE(.BOTH.,#%d)" % side)
        styles[colour] = a("PRESENTATION_STYLE_ASSIGNMENT((#%d))" % usage)
    # one entry per solid and per face: KiCad takes the colour from the entry that names the shape
    styled = [a("STYLED_ITEM('color',(#%d),#%d)" % (styles[c], v)) for (sid, fs), c in solids for v in [sid] + fs]
    items = ','.join('#%d' % v for v in [axis] + [sid for (sid, _fs), _c in solids])
    off = len(E)                             # the product chain follows the geometry
    h = lambda k: 'H#%d' % k                 # noqa: E731  an entity of the product chain, by its place in the list below (marked)
    e = lambda v: 'E#%d' % v                 # noqa: E731  an entity of the geometry, context and colour tables (marked)
    head = [
        "APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,%s)" % h(2),
        "APPLICATION_CONTEXT('core data for automotive mechanical design processes')",
        "SHAPE_DEFINITION_REPRESENTATION(%s,%s)" % (h(4), h(10)),
        "PRODUCT_DEFINITION_SHAPE('','',%s)" % h(5),
        "PRODUCT_DEFINITION('design','',%s,%s)" % (h(6), h(9)),
        "PRODUCT_DEFINITION_FORMATION('','',%s)" % h(7),
        "PRODUCT('%s','%s','',(%s))" % (name, name, h(8)),
        "PRODUCT_CONTEXT('',%s,'mechanical')" % h(2),
        "PRODUCT_DEFINITION_CONTEXT('part definition',%s,'design')" % h(2),
        "ADVANCED_BREP_SHAPE_REPRESENTATION('',(%s),%s)" % (items, e(ctx)),
        "PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(%s))" % h(7),
        "MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(%s),%s)"     # its last argument is the context
        % (','.join('#%d' % v for v in styled), e(ctx))]
    n = len(head)

    def fix(t, h_of, e_of):
        """A line of the product chain with its two kinds of reference numbered."""
        t = re.sub(r'H#([0-9]+)', lambda m: '#%d' % h_of(int(m.group(1))), t)
        return re.sub(r'E#([0-9]+)', lambda m: '#%d' % e_of(int(m.group(1))), t)

    same = lambda v: v                       # noqa: E731
    if HEAD_FIRST:                           # the product chain first, as most CAD programs write it
        lines = ['#%d = %s' % (i + 1, fix(t, same, lambda v: n + v)) for i, t in enumerate(head)] + \
                ['#%d = %s' % (n + i + 1, re.sub(r'#([0-9]+)', lambda m: '#%d' % (n + int(m.group(1))), t)) for i, t in enumerate(E)]
    else:                                    # geometry first, as the official KiCad models are written
        lines = ['#%d = %s' % (i + 1, t) for i, t in enumerate(E)] + \
                ['#%d = %s' % (off + i + 1, fix(t, lambda k: off + k, same)) for i, t in enumerate(head)]
    nl = chr(10)
    return (nl.join(["ISO-10303-21;", "HEADER;",
                     "FILE_DESCRIPTION(('tactile switch TS24CA 2x4x3.5, side actuated'),'2;1');",
                     "FILE_NAME('%s.step','2026-12-06T15:00:00',(''),(''),'','','');" % name,
                     "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));", "ENDSEC;", "DATA;"])
            + nl + (';' + nl).join(_wrap(l.rstrip(';')) for l in lines) + ';' + nl + 'ENDSEC;' + nl + 'END-ISO-10303-21;' + nl)


def _wrap(line, width=72):
    """An entity line broken after commas (outside strings), as the official files are: some readers do not take long lines."""
    parts, quoted, cur = [], False, ''
    for c in line:
        cur += c
        if c == "'":
            quoted = not quoted
        elif c == ',' and not quoted:
            parts.append(cur)
            cur = ''
    parts.append(cur)
    out, run = [], ''
    for p in parts:
        if run and len(run) + len(p) > width:
            out.append(run)
            run = ''
        run += p
    out.append(run)
    return chr(10).join(out)


def written():
    """Project-relative paths this step writes."""
    return ['libs/wifi-uart.pretty/%s.kicad_mod' % NAME, 'libs/wifi-uart.3dshapes/%s.step' % NAME]


def write(libs_dir):
    """Write the footprint into <libs>/wifi-uart.pretty and the model into <libs>/wifi-uart.3dshapes."""
    libs = os.path.dirname(os.path.abspath(libs_dir))
    models = os.path.join(libs, 'wifi-uart.3dshapes')
    os.makedirs(models, exist_ok=True)
    open(os.path.join(libs_dir, NAME + '.kicad_mod'), 'w', encoding='utf-8', newline='').write(footprint())
    open(os.path.join(models, NAME + '.step'), 'w', encoding='utf-8', newline='').write(step())


if __name__ == '__main__':
    write(sys.argv[1])
