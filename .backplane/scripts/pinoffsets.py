import re, sys
fn=sys.argv[1]
s=open(fn,encoding='utf-8').read()
# crude: find top-level symbols and their pin lines
lines=s.splitlines()
cur=None; in_sym=False
pins=[]
def flush():
    if cur and pins:
        print(f'\n## {cur}')
        for num,name,x,y,rot,length in pins:
            print(f'  {num:>4} {name:12} at ({x},{y}) rot {rot} len {length}')
for line in lines:
    m=re.match(r'\s*\(symbol "([^"]+)"',line)
    if m and line.startswith('  (symbol "'):
        flush(); cur=m.group(1); pins=[]
        continue
    if cur:
        mm=re.search(r'\(pin\s+\w+\s+\w+\s+\(at\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\)\s+\(length\s+([-\d.]+)\)',line)
        if mm:
            # name/number may be on following lines
            pins.append([None,None,float(mm.group(1)),float(mm.group(2)),int(mm.group(3)),float(mm.group(4))])
        else:
            mn=re.search(r'\(name "([^"]*)"',line)
            if mn and pins and pins[-1][1] is None: pins[-1][1]=mn.group(1)
            mn=re.search(r'\(number "([^"]*)"',line)
            if mn and pins and pins[-1][0] is None: pins[-1][0]=mn.group(1)
flush()
