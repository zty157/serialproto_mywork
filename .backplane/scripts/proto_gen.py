import re, uuid, os

ROOT='e021d707-3854-4c38-b4c9-2ab941203894'
COMMON=r'boards/wifi-uart/libs/wifi-uart-common.kicad_sym'

def sym_blocks(path):
    txt=open(path,encoding='utf-8').read()
    out={}
    for m in re.finditer(r'\n  \(symbol "([^"]+)"',txt):
        name=m.group(1); i=m.start()+1; depth=0; j=i
        while j<len(txt):
            if txt[j]=='(': depth+=1
            elif txt[j]==')':
                depth-=1
                if depth==0: j+=1; break
            j+=1
        out[name]=txt[i:j]
    return out

def prefix(block,name,new):
    return block.replace(f'(symbol "{name}"', f'(symbol "{new}"',1)

def pins_of(block):
    nums=[]
    for m in re.finditer(r'\(pin\s',block):
        i=m.start(); depth=0; j=i
        while j<len(block):
            if block[j]=='(': depth+=1
            elif block[j]==')':
                depth-=1
                if depth==0: j+=1; break
            j+=1
        pb=block[i:j]
        nu=re.search(r'\(number "(.*?)"',pb,re.S)
        if nu: nums.append(nu.group(1))
    return nums

def inst(lib, ref, val, x, y, rot, props, pin_nums, in_bom=True):
    uid=str(uuid.uuid4())
    lines=[f'\t(symbol',f'\t\t(lib_id "{lib}")',f'\t\t(at {x} {y} {rot})','\t\t(unit 1)','\t\t(body_style 1)',
           '\t\t(exclude_from_sim no)',f'\t\t(in_bom {"yes" if in_bom else "no"})',f'\t\t(on_board {"yes" if in_bom else "no"})',
           '\t\t(in_pos_files yes)','\t\t(dnp no)',f'\t\t(uuid "{uid}")']
    for k,v in props:
        hide=' (hide yes)' if k not in ('Reference','Value') else ''
        lines += [f'\t\t(property "{k}" "{v}"', f'\t\t\t(at {x} {y} 0)', f'\t\t\t(show_name no)', f'\t\t\t(do_not_autoplace no){hide}',
                  '\t\t\t(effects','\t\t\t\t(font','\t\t\t\t\t(size 1.27 1.27)','\t\t\t\t)','\t\t\t)','\t\t)']
    for n in pin_nums:
        lines += [f'\t\t(pin "{n}"', f'\t\t\t(uuid "{uuid.uuid4()}")', '\t\t)']
    lines += ['\t\t(instances','\t\t\t(project "wifi-uart"','\t\t\t\t(path "/'+ROOT+'"', f'\t\t\t\t\t(reference "{ref}")','\t\t\t\t\t(unit 1)','\t\t\t\t)','\t\t\t)','\t\t)','\t)']
    return '\n'.join(lines)+'\n'

def wire(x1,y1,x2,y2):
    return f'\t(wire\n\t\t(pts\n\t\t\t(xy {x1} {y1}) (xy {x2} {y2})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'

def no_connect(x,y):
    return f'\t(no_connect\n\t\t(at {x} {y})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'

S=sym_blocks(COMMON)
used=['R_Small','GND','+3V3','PWR_FLAG']
lib='(lib_symbols\n'+'\n'.join(prefix(S[n],n,('power:' if n in ('GND','+3V3','PWR_FLAG') else 'wifi-uart-common:')+n) for n in used)+'\n)\n'
body=''
# R1 at 50,50 vertical: pins (50,47.46),(50,52.54)
body+=inst('wifi-uart-common:R_Small','R1','10k',50,50,0,[('Reference','R1'),('Value','10k'),('Footprint','wifi-uart:R0603'),('Datasheet',''),('MPN','0603WAF1002T5E'),('LCSC Part','C25804')],['1','2'])
# +3V3 power at 50,44; GND at 50,56
body+=inst('power:+3V3','#PWR001','+3V3',50,44,0,[('Reference','#PWR001'),('Value','+3V3')],['1'],in_bom=False)
body+=inst('power:GND','#PWR002','GND',50,56,0,[('Reference','#PWR002'),('Value','GND')],['1'],in_bom=False)
body+=wire(50,47.46,50,44)
body+=wire(50,52.54,50,56)
body+=inst('power:PWR_FLAG','#FLG001','PWR_FLAG',60,44,0,[('Reference','#FLG001'),('Value','PWR_FLAG')],['1'],in_bom=False)
body+=inst('power:PWR_FLAG','#FLG002','PWR_FLAG',60,56,0,[('Reference','#FLG002'),('Value','PWR_FLAG')],['1'],in_bom=False)
body+=wire(60,44,50,44)  # power flag tied to +3V3 wire? 
body+=wire(60,56,50,56)

sch=f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "10.0")
\t(uuid "{ROOT}")
\t(paper "A2")
\t(title_block
\t\t(title "proto")
\t)
{lib}{body}\t(sheet_instances
\t\t(path "/"
\t\t\t(page "1")
\t\t)
\t)
\t(embedded_fonts no)
)
'''
open(r'boards/wifi-uart/proto.kicad_sch','w',encoding='utf-8').write(sch)
print('wrote proto')
