# -*- coding: utf-8 -*-
"""Print parameters and pins from a saved catalog symbol JSON.  usage: eda_pins.py file.json [file.json ...]"""
import sys, json

for fn in sys.argv[1:]:
    try:
        j = json.load(open(fn, encoding='utf-8'))
    except Exception as e:
        print('## %s: unreadable (%s)' % (fn, e))
        continue
    res = j.get('result', {})
    ds = res.get('dataStr') or {}
    head = ds.get('head') if isinstance(ds, dict) else {}
    cp = (head or {}).get('c_para', {})
    print('## %s  title=%s' % (fn.split('/')[-1].split('\\')[-1], res.get('title')))
    for k in ('package', 'name', 'supplier', 'supplierPart', 'manufacturer', 'mpn', 'pre', 'display', 'description',
              'bam_bom_source', 'suppliersId'):
        if cp.get(k):
            print('   %-14s %s' % (k + ':', str(cp[k])[:120]))
    shapes = ds.get('shape') if isinstance(ds, dict) else None
    if shapes is None and isinstance(ds, str):
        try:
            shapes = json.loads(ds).get('shape')
        except Exception:
            shapes = []
    pins = []
    for s in shapes or []:
        if s.startswith('P~'):
            f = s.split('^^')
            headf = f[0].split('~')
            # P~show~num... : fields: [0]P [1]show [2]? [3]number [4]x [5]y [6]rotation ...
            num = headf[3]
            x, y, rot = headf[4], headf[5], headf[6]
            name = '?'
            num_txt = '?'
            for seg in f[2:]:
                if '~' in seg:
                    parts = seg.split('~')
                    if parts[0] == '0' and len(parts) > 5:
                        if parts[5] == 'start':
                            name = parts[4]
                        elif parts[5] == 'end':
                            num_txt = parts[4]
            pins.append((num, name, x, y, rot))
    def key(n):
        try:
            return (0, int(n))
        except Exception:
            return (1, n)
    for num, name, x, y, rot in sorted(pins, key=lambda p: key(p[0])):
        print('   pin %-4s %-26s at (%s, %s) rot %s' % (num, name, x, y, rot))
