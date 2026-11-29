"""Tiny KiCad 9 schematic writer: embeds library symbols, places parts, connects pins via
short wire stubs + net labels (or power symbols). No crossing wires by construction."""
import re, uuid, math
SYMDIR = '/usr/share/kicad/symbols/'
def U(): return str(uuid.uuid4())

# ---------- s-expression ----------
def parse(s):
    toks = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
    st=[[]]
    for t in toks:
        if t=='(': st.append([])
        elif t==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(t)
    return st[0][0]
def dump(x, ind=0):
    if not isinstance(x, list): return x
    if all(not isinstance(e,list) for e in x): return '('+' '.join(x)+')'
    out='('+' '.join(e for e in x if not isinstance(e,list))
    # keep original order
    out='('; first=True
    for e in x:
        if isinstance(e,list): out+='\n'+'  '*(ind+1)+dump(e,ind+1)
        else: out+=('' if first else ' ')+e
        first=False
    return out+')'
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def uq(s): return s[1:-1] if s.startswith('"') else s

_libs={}
def lib(name):
    if name not in _libs:
        root=parse(open(SYMDIR+name+'.kicad_sym').read())
        _libs[name]={uq(e[1]):e for e in root if isinstance(e,list) and e[0]=='symbol'}
    return _libs[name]

def flatten(libname, sym):
    syms=lib(libname); s=syms[sym]
    ext=[e for e in s if isinstance(e,list) and e[0]=='extends']
    if not ext: return [x if not isinstance(x,list) else x for x in s]
    parent=flatten(libname, uq(ext[0][1]))
    pname=uq(parent[1])
    props={uq(e[1]):e for e in s if isinstance(e,list) and e[0]=='property'}
    out=['symbol', q(sym)]
    for e in parent[2:]:
        if isinstance(e,list) and e[0]=='property' and uq(e[1]) in props: out.append(props.pop(uq(e[1])))
        elif isinstance(e,list) and e[0]=='symbol':
            sub=list(e); sub[1]=q(uq(e[1]).replace(pname, sym,1)); out.append(sub)
        else: out.append(e)
    for p in props.values(): out.insert(len(out)-1, p)
    return out

def pins_of(symtree):
    pins={}
    for sub in symtree:
        if isinstance(sub,list) and sub[0]=='symbol':
            m=re.match(r'.*_(\d+)_(\d+)$', uq(sub[1])); unit,style=int(m.group(1)),int(m.group(2))
            if style not in (0,1) or unit not in (0,1): continue
            for p in sub:
                if isinstance(p,list) and p[0]=='pin':
                    at=[e for e in p if isinstance(e,list) and e[0]=='at'][0]
                    num=[e for e in p if isinstance(e,list) and e[0]=='number'][0]
                    nm=[e for e in p if isinstance(e,list) and e[0]=='name'][0]
                    pins[uq(num[1])]=dict(x=float(at[1]),y=float(at[2]),a=float(at[3]),name=uq(nm[1]),type=p[1])
    return pins

# ---------- custom box symbols ----------
def box_symbol(name, ref, value, left=(), right=(), top=(), bottom=(), w=15.24, hgt=None, fp='', desc=''):
    n=max(len(left),len(right),1)
    h=hgt or (n+1)*2.54
    h=math.ceil(h/2.54)*2.54
    hw=w/2
    pins=[]
    def pin(num,nm,typ,x,y,a):
        hide=' (hide yes)' if False else ''
        pins.append(f'(pin {typ} line (at {x:.2f} {y:.2f} {a}) (length 2.54) (name {q(nm)} (effects (font (size 1.27 1.27)))) (number {q(num)} (effects (font (size 1.27 1.27)))))')
    for i,(num,nm,typ) in enumerate(left):
        if num: pin(num,nm,typ,-hw-2.54, h/2-2.54*(i+1), 0)
    for i,(num,nm,typ) in enumerate(right):
        if num: pin(num,nm,typ, hw+2.54, h/2-2.54*(i+1), 180)
    for i,(num,nm,typ) in enumerate(top):
        if num: pin(num,nm,typ, 2.54*i-(len(top)-1)*1.27, h/2+2.54, 270)
    for i,(num,nm,typ) in enumerate(bottom):
        if num: pin(num,nm,typ, 2.54*i-(len(bottom)-1)*1.27, -h/2-2.54, 90)
    s=f'''(symbol {q(name)} (exclude_from_sim no) (in_bom yes) (on_board yes)
 (property "Reference" {q(ref)} (at 0 {h/2+1.27:.2f} 0) (effects (font (size 1.27 1.27)) (justify bottom)))
 (property "Value" {q(value)} (at 0 {-h/2-1.27:.2f} 0) (effects (font (size 1.27 1.27)) (justify top)))
 (property "Footprint" {q(fp)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
 (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
 (property "Description" {q(desc)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
 (symbol {q(name.split(':')[-1]+'_0_1')} (rectangle (start {-hw:.2f} {h/2:.2f}) (end {hw:.2f} {-h/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))
 (symbol {q(name.split(':')[-1]+'_1_1')} {' '.join(pins)})
 (embedded_fonts no))'''
    return s

class Sheet:
    def __init__(self, project, title, paper='A3', rev='0.1-review', date='2026-11-24', comments=()):
        self.project=project; self.uuid=U(); self.items=[]; self.libsyms={}; self.parts={}
        self.title=title; self.paper=paper; self.rev=rev; self.date=date; self.comments=comments
        self.custom={}
    def add_custom(self, libid, sexpr):
        self.custom[libid]=sexpr
        t=parse(sexpr); t[1]=q(libid); self.libsyms[libid]=t
    def _sym(self, libid):
        if libid not in self.libsyms:
            l,s=libid.split(':'); t=flatten(l,s); t=list(t); t[1]=q(libid); self.libsyms[libid]=t
        return self.libsyms[libid]
    def place(self, ref, libid, x, y, value=None, fp=None, rot=0, extra=None, hide_val=False, refpos=None, valpos=None):
        t=self._sym(libid); pins=pins_of(t)
        props={uq(e[1]):e for e in t if isinstance(e,list) and e[0]=='property'}
        val=value or uq(props['Value'][2]); f=fp if fp is not None else uq(props.get('Footprint',['','','""'])[2])
        is_pwr=any(isinstance(e,list) and e[0]=='power' for e in t)
        self.parts[ref]=dict(libid=libid,x=x,y=y,rot=rot,pins=pins)
        def peff(name):
            if name in props:
                e=[e for e in props[name] if isinstance(e,list) and e[0]=='effects']
                a=[e for e in props[name] if isinstance(e,list) and e[0]=='at'][0]
                eff=dump(e[0]) if e else '(effects (font (size 1.27 1.27)))'
                eff=eff.replace('(hide yes)','')
                return float(a[1]), float(a[2]), (a[3] if len(a)>3 else '0'), ' '.join(eff.split())
            return 0,2.54,'0','(effects (font (size 1.27 1.27)))'
        vertical = all(abs(p['x'])<0.01 for p in pins.values()) and len(pins)==2 and rot==0
        rp=peff('Reference'); vpp=peff('Value')
        if vertical:
            ref_at=(x+2.54, y-1.27, '0'); val_at=(x+2.54, y+1.27, '0'); reff=veff='(effects (font (size 1.27 1.27)) (justify left))'
        else:
            ref_at=(x+rp[0], y-rp[1], rp[2]); val_at=(x+vpp[0], y-vpp[1], vpp[2]); reff, veff = rp[3], vpp[3]
        if refpos: ref_at=(refpos[0],refpos[1],'0'); reff='(effects (font (size 1.27 1.27)))'
        if valpos: val_at=(valpos[0],valpos[1],'0'); veff='(effects (font (size 1.27 1.27)))'
        if hide_val: veff=veff[:-1]+' (hide yes))'
        hide_ref = ref.startswith('#')
        s=f'''(symbol (lib_id {q(libid)}) (at {x:.2f} {y:.2f} {rot}) (unit 1) (exclude_from_sim no) (in_bom {'no' if is_pwr else 'yes'}) (on_board {'no' if is_pwr else 'yes'}) (dnp no) (uuid {q(U())})
 (property "Reference" {q(ref)} (at {ref_at[0]:.2f} {ref_at[1]:.2f} {ref_at[2]}) {reff[:-1]+' (hide yes))' if hide_ref else reff})
 (property "Value" {q(val)} (at {val_at[0]:.2f} {val_at[1]:.2f} {val_at[2]}) {veff})
 (property "Footprint" {q(f)} (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
 (property "Datasheet" "~" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
 {' '.join(f'(pin {q(n)} (uuid {q(U())}))' for n in pins)}
 (instances (project {q(self.project)} (path {q('/'+self.uuid)} (reference {q(ref)}) (unit 1)))))'''
        self.items.append(s); return pins
    def pin_xy(self, ref, num):
        p=self.parts[ref]; pin=p['pins'][num]
        r=p['rot']; c,s=round(math.cos(math.radians(r))),round(math.sin(math.radians(r)))
        px,py=pin['x']*c - pin['y']*s, pin['x']*s + pin['y']*c
        a=(pin['a']+r)%360
        # outward direction (away from body) in schematic coords (y down)
        d={0:(-1,0),180:(1,0),90:(0,1),270:(0,-1)}[a]
        return p['x']+px, p['y']-py, d
    def wire(self,x1,y1,x2,y2):
        self.items.append(f'(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) (stroke (width 0) (type default)) (uuid {q(U())}))')
    def label(self, net, x, y, d):
        ang={(-1,0):180,(1,0):0,(0,1):270,(0,-1):90}[d]
        just='right' if ang in (180,270) else 'left'
        self.items.append(f'(label {q(net)} (at {x:.2f} {y:.2f} {ang}) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {q(U())}))')
    _pc=0
    def power(self, net, x, y, d, rotate=False):
        Sheet._pc+=1
        lid={'GND':'power:GND','+5V':'power:+5V','+3V3':'power:+3V3','PE':'power:Earth_Protective'}[net]
        down = net in ('GND','PE')
        rot=0; vp=(x, y+(5.0 if down else -5.0))
        if rotate:
            A={(-1,0):0,(1,0):180,(0,1):90,(0,-1):270}
            back=(-d[0],-d[1]); base=270 if down else 90
            rot=(A[back]-base)%360
            vp=(x+d[0]*7.0, y+d[1]*7.0)
        self.place(f'#PWR{Sheet._pc:03d}', lid, x, y, rot=rot, hide_val=False, valpos=vp, value=('PE' if net=='PE' else None))
    def flag(self, x, y):
        Sheet._pc+=1; self.place(f'#FLG{Sheet._pc:03d}','power:PWR_FLAG',x,y, valpos=(x,y-5.0))
    def conn(self, ref, num, net, stub=5.08, power_sym=True, rotate_pwr=False, bend=2.54, rise=5.08):
        x,y,d=self.pin_xy(ref,num); ex,ey=x+d[0]*stub, y+d[1]*stub
        self.wire(x,y,ex,ey)
        want={'GND':(0,1),'PE':(0,1),'+5V':(0,-1),'+3V3':(0,-1)}.get(net)
        if power_sym and want:
            if d==want: self.power(net, ex, ey, d)
            elif rotate_pwr: self.power(net, ex, ey, d, rotate=True)
            elif d[1]==0:   # horizontal pin: short stub then bend toward the symbol
                bx=x+d[0]*bend; self.items.pop(); self.wire(x,y,bx,y); ny=y+want[1]*rise
                self.wire(bx,y,bx,ny); self.power(net,bx,ny,want)
            else: self.label(net, ex, ey, d)
        else: self.label(net, ex, ey, d)
    def nc(self, ref, num):
        x,y,_=self.pin_xy(ref,num); self.items.append(f'(no_connect (at {x:.2f} {y:.2f}) (uuid {q(U())}))')
    def text(self, s, x, y, size=1.8, bold=False, just='left'):
        self.items.append(f'(text {q(s)} (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify {just})) (uuid {q(U())}))')
    def rect(self, x1,y1,x2,y2, dash=True):
        self.items.append(f'(rectangle (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) (stroke (width 0.25) (type {"dash" if dash else "default"}) (color 120 120 120 1)) (fill (type none)) (uuid {q(U())}))')
    def save(self, path):
        libs='\n'.join(dump(t,1) for t in self.libsyms.values())
        cm=' '.join(f'(comment {i+1} {q(c)})' for i,c in enumerate(self.comments))
        s=f'''(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid {q(self.uuid)}) (paper {q(self.paper)})
 (title_block (title {q(self.title)}) (date {q(self.date)}) (rev {q(self.rev)}) (company "DevilEars / beer-brewers — DESIGN FOR REVIEW, NOT BUILD-APPROVED") {cm})
 (lib_symbols
{libs})
{chr(10).join(self.items)}
 (sheet_instances (path "/" (page "1")))
 (embedded_fonts no))
'''
        open(path,'w').write(s)
    def save_lib(self, path):
        body='\n'.join(re.sub(r'^\(symbol "[^"]*:', '(symbol "', s) for s in self.custom.values())
        open(path,'w').write(f'(kicad_symbol_lib (version 20241209) (generator "brewrig-gen") (generator_version "9.0")\n{body}\n)\n')
