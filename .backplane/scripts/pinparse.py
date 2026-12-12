import re, sys
fn=sys.argv[1]
txt=open(fn,encoding='utf-8').read()
# find symbol blocks at 2-space indent
idx=[m.start() for m in re.finditer(r'\n  \(symbol "', txt)]
for k,i in enumerate(idx):
    end=idx[k+1] if k+1<len(idx) else len(txt)
    block=txt[i:end]
    name=re.match(r'\n  \(symbol "([^"]+)"',block).group(1)
    pins=[]
    for m in re.finditer(r'\(pin\s', block):
        j=m.start(); depth=0; q=j
        while q<len(block):
            if block[q]=='(': depth+=1
            elif block[q]==')':
                depth-=1
                if depth==0: q+=1; break
            q+=1
        pb=block[j:q]
        at=re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\)',pb)
        ln=re.search(r'\(length\s+([-\d.]+)\)',pb)
        nm=re.search(r'\(name "(.*?)"',pb,re.S)
        nu=re.search(r'\(number "(.*?)"',pb,re.S)
        if at and nu:
            pins.append((nu.group(1), nm.group(1) if nm else '', float(at.group(1)), float(at.group(2)), int(at.group(3)), float(ln.group(1)) if ln else 0))
    if pins and '_0_1' not in name and '_1_1' not in name:
        print(f'\n## {name}')
        for p in pins: print(f'  {p[0]:>4} {p[1]:14} at ({p[2]},{p[3]}) rot {p[4]} len {p[5]}')
