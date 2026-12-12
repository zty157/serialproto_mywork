import re,sys
fn=sys.argv[1]; targets=set(sys.argv[2:])
s=open(fn,encoding='utf-8').read().splitlines()
cur=None; want=False; pins=[]; inpin=False
def flush():
    global pins
    if want and cur is not None:
        print(f"\n## {cur}: {len(pins)} pins")
        for num,name in pins: print(f"   {num:>3} {name}")
    pins=[]
for line in s:
    m=re.match(r'\s*\(symbol "([^"]+)"',line)
    if m:
        # top-level only (2 spaces)
        if line.startswith('  (symbol "'):
            flush(); cur=m.group(1); want=(not targets) or (cur in targets)
            inpin=False
        continue
    if want and re.search(r'\(pin\s+\w+\s+\w+',line):
        inpin=True; name=num=''
        continue
    if inpin:
        mm=re.search(r'\(name "([^"]*)"',line)
        if mm: name=mm.group(1)
        mm=re.search(r'\(number "([^"]*)"',line)
        if mm:
            num=mm.group(1); pins.append((num,name)); inpin=False
flush()
