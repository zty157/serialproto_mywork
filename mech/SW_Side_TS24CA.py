"""SHOU HAN TS24CA C393942, page 1, mm. Run with FreeCAD's bin/python.exe -I.
Optional argument is an output STEP path. Default writes mech/SW_Side_TS24CA.step.
KiCad mounting plane Z=0. Pin 1 at negative X. STEP -Y is footprint +Y.
Drawing dimensions: 4.7 width, 1.9 above seat, 2.3 including locating pins,
2.25 case depth, 3.5 overall, 2.15 from peg axis to tip, 2 x .9 key.
Cosmetic radii, sheet gauge, reliefs and contact folds are approximations.
"""
import FreeCAD as App
from pathlib import Path
import sys
import Part
import Import

V = App.Vector
TIP = -2.15
REAR = TIP + 3.50
FACE = REAR - 2.25
METAL = (.73, .77, .81)
RESIN = (.18, .19, .22)
KEY = (.94, .92, .84)


def block(x, y, z, dx, dy, dz, radius=0):
    b = Part.makeBox(dx, dy, dz, V(x, y, z))
    return b.makeFillet(radius, b.Edges) if radius else b


def make(path):
    doc = App.newDocument('TS24CA')
    items = []

    def add(name, shape, color):
        assert shape.isValid() and len(shape.Solids) == 1
        obj = doc.addObject('Part::Feature', name)
        obj.Shape = shape
        items.append((obj, color))

    # The cover wraps onto the two unnumbered mounting pads.
    cover = block(-2.35, FACE, 0, 4.70, .15, 1.90)
    aperture = block(-1.07, FACE-.1, .48, 2.14, .42, 1.04, .06)
    cover = cover.cut(aperture)
    case = block(-2.20, FACE+.15, .15, 4.4, 2.10, 1.75, .065)
    case = case.cut(aperture)
    for sign, side in [(-1, 'Left'), (1, 'Right')]:
        wing = block(sign*2.275-.075, FACE, 0, .15, .98, 1.9)
        window = block(sign*2.275-.18, -.65, .56, .36, .39, .86, .045)
        foot = block(sign*2.125-.225, FACE, 0, .45, .22, .15)
        cover = cover.fuse(wing.cut(window)).fuse(foot)
        # Bent terminals sit under the rear corners, centred over pads 1 and 2.
        x = sign*1.7-.2
        lead = block(x, .60, 0, .40, .75, .15)
        lead = lead.fuse(block(x, 1.20, 0, .40, .15, .48)).removeSplitter()
        case = case.cut(lead)
        add('Contact'+side, lead, METAL)
        peg = Part.makeCylinder(.25, .49, V(sign*.85, 0, -.34))
        peg = peg.fuse(Part.makeCone(.19, .25, .06, V(sign*.85, 0, -.4)))
        case = case.fuse(peg)
        rivet = Part.makeCylinder(.17, .15, V(sign*1.72, FACE+.15, 1.05), V(0,-1,0))
        cover = cover.cut(rivet)
        case = case.fuse(rivet)
    add('Housing', case, RESIN)
    add('Retainer', cover.removeSplitter(), METAL)
    add('Plunger', block(-1, TIP, .55, 2, FACE+.32-TIP, .90, .065), KEY)
    doc.recompute()
    Import.export(items, str(path.resolve()))
    solids = Part.read(str(path.resolve())).Solids
    assert len(solids) == len(items) and all(s.isValid() for s in solids)
    for i, s in enumerate(solids):
        for other in solids[:i]:
            assert s.common(other).Volume < 1e-7
    body = Part.makeCompound([s for s in solids if s.BoundBox.YMin > TIP+.01]).BoundBox
    key = min(solids, key=lambda s: s.BoundBox.YMin).BoundBox
    for actual, target in [(body.YMin-key.YMin, 1.25), (key.YMin, TIP),
                           (body.ZMax, 1.9), (body.ZMin, -.4), (key.ZLength, .9),
                           (key.XLength, 2)]:
        assert abs(actual-target) < 1e-5, (actual, target)
    print('Body including contacts', body, 'Plunger', key)
    App.closeDocument(doc.Name)


if __name__ == '__main__':
    make(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_suffix('.step'))
