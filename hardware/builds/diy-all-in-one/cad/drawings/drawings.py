"""Dimensioned A3 drawings from OpenSCAD projections (proj/*.svg) + parametric dims.
Outputs: vessel.svg, malt-pipe.svg, enclosure.svg (+ PDF/PNG via rsvg-convert)."""
import re, math, os, html
HERE=os.path.dirname(os.path.abspath(__file__))
P=dict(kD=350,kH=350,tapZ=40,elZ=50,elAng=-120,elHole=32,twR=95,lidRise=22,wall=1.2,
       pOD=322,pH=240,pZ=90,fbD=320,topD=316,legL=110,legD=8,topZ=170,
       eL=240,eW=160,eH=90)
FONT="IBM Plex Sans, Inter, sans-serif"
INK='#1d2733'; DIM='#1f5fae'; HATCH='#8a96a3'; THIN=0.18; MED=0.35; THICK=0.6

def load(name):
    t=open(os.path.join(HERE,'proj',name+'.svg')).read()
    d=re.search(r'd="([^"]+)"',t,re.S).group(1)
    polys=[]; cur=None
    for cmd,x,y in re.findall(r'([MLz])?\s*(-?[\d.]+),(-?[\d.]+)',d):
        if cmd=='M' or cur is None: cur=[]; polys.append(cur)
        cur.append((float(x),float(y)))
    return polys
class Sheet:
    def __init__(s,title,number,scale_txt,notes):
        s.el=[]; s.defs=[]; s.title=title; s.num=number; s.scale_txt=scale_txt; s.notes=notes
    def add(s,x): s.el.append(x)
    def path(s,polys,ox,oy,k,stroke=INK,w=MED,fill='none',hatch=False,dash=None):
        d=' '.join('M '+' L '.join(f'{ox+x*k:.2f},{oy+y*k:.2f}' for x,y in p)+' Z' for p in polys)
        f='url(#hatch)' if hatch else fill
        s.add(f'<path d="{d}" fill="{f}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"{(" stroke-dasharray=%s"%chr(34)+dash+chr(34)) if dash else ""}/>')
    def line(s,x1,y1,x2,y2,w=THIN,c=INK,dash=None):
        s.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}"{(" stroke-dasharray=%s"%chr(34)+dash+chr(34)) if dash else ""}/>')
    def rect(s,x,y,w,h,sw=MED,c=INK,fill='none',dash=None,rx=0):
        s.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" stroke="{c}" stroke-width="{sw}"{(" stroke-dasharray=%s"%chr(34)+dash+chr(34)) if dash else ""}/>')
    def circle(s,cx,cy,r,sw=MED,c=INK,fill='none',dash=None):
        s.add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" stroke="{c}" stroke-width="{sw}"{(" stroke-dasharray=%s"%chr(34)+dash+chr(34)) if dash else ""}/>')
    def text(s,x,y,t,size=3.0,anchor='start',weight=400,c=INK,rot=0,family=FONT,ls=None):
        tr=f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ''
        lines=t.split('\n'); lh=ls or size*1.35
        for i,l in enumerate(lines):
            s.add(f'<text x="{x:.2f}" y="{y+i*lh:.2f}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{c}" text-anchor="{anchor}"{tr}>{html.escape(l)}</text>')
    def arrow(s,x,y,ang,c=DIM,L=2.6,W=0.9):
        a=math.radians(ang); bx,by=x-L*math.cos(a),y-L*math.sin(a); px,py=-math.sin(a)*W,math.cos(a)*W
        s.add(f'<path d="M {x:.2f},{y:.2f} L {bx+px:.2f},{by+py:.2f} L {bx-px:.2f},{by-py:.2f} Z" fill="{c}"/>')
    def dim_h(s,x1,x2,y,yref1,yref2,txt,gap=1.2,above=True):
        for x,yr in ((x1,yref1),(x2,yref2)):
            s.line(x,yr+(gap if y>yr else -gap),x,y+(1.5 if y>yr else -1.5),THIN,DIM)
        s.line(x1,y,x2,y,THIN,DIM); s.arrow(x1,y,180); s.arrow(x2,y,0)
        s.text((x1+x2)/2,y-1.2 if above else y+4.0,txt,3.0,'middle',500,DIM)
    def dim_v(s,y1,y2,x,xref1,xref2,txt,gap=1.2,left=True):
        for y,xr in ((y1,xref1),(y2,xref2)):
            s.line(xr+(gap if x>xr else -gap),y,x+(1.5 if x>xr else -1.5),y,THIN,DIM)
        s.line(x,y1,x,y2,THIN,DIM); s.arrow(x,y1,-90 if y1<y2 else 90); s.arrow(x,y2,90 if y1<y2 else -90)
        tx=x-1.2 if left else x+3.4
        s.text(tx,(y1+y2)/2,txt,3.0,'middle',500,DIM,rot=-90)
    def leader(s,x,y,tx,ty,txt,anchor=None,size=2.8):
        s.line(x,y,tx,ty,THIN,DIM); s.circle(x,y,0.5,0.1,DIM,DIM)
        an=anchor or ('start' if tx>=x else 'end'); ex=tx+(6 if an=='start' else -6)
        s.line(tx,ty,ex,ty,THIN,DIM); s.text(ex+(1 if an=='start' else -1),ty+1.0,txt,size,an,400,INK)
    def centre(s,x1,y1,x2,y2): s.line(x1,y1,x2,y2,0.18,'#7d8794','6 1.2 1 1.2')
    def view_label(s,x,y,t,sub=''):
        s.text(x,y,t,4.2,'middle',600,INK)
        if sub: s.text(x,y+4.6,sub,2.6,'middle',400,'#5b6673')
    def save(s,path):
        W,H=420,297
        o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
           '<defs><pattern id="hatch" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.2" height="2.2" fill="#eef1f4"/><line x1="0" y1="0" x2="0" y2="2.2" stroke="%s" stroke-width="0.35"/></pattern></defs>'%HATCH,
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="{INK}" stroke-width="0.7"/>']
        # zone ticks
        for i in range(1,8):
            x=10+i*(W-20)/8; o.append(f'<line x1="{x:.1f}" y1="10" x2="{x:.1f}" y2="14" stroke="{INK}" stroke-width="0.3"/><line x1="{x:.1f}" y1="{H-14}" x2="{x:.1f}" y2="{H-10}" stroke="{INK}" stroke-width="0.3"/>')
        o+=s.el
        # title block 180 x 42 bottom-right
        tx,ty,tw,th=W-10-180,H-10-42,180,42
        o.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" fill="#ffffff" stroke="{INK}" stroke-width="0.6"/>')
        rows=[(ty+12,),(ty+24,),(ty+33,)]
        o.append(f'<line x1="{tx}" y1="{ty+14}" x2="{tx+tw}" y2="{ty+14}" stroke="{INK}" stroke-width="0.35"/>')
        o.append(f'<line x1="{tx}" y1="{ty+28}" x2="{tx+tw}" y2="{ty+28}" stroke="{INK}" stroke-width="0.35"/>')
        for xx in (tx+60,tx+105,tx+140): o.append(f'<line x1="{xx}" y1="{ty+14}" x2="{xx}" y2="{ty+th}" stroke="{INK}" stroke-width="0.35"/>')
        def T(x,y,t,sz=3,w=400,c=INK,a='start'): o.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{sz}" font-weight="{w}" fill="{c}" text-anchor="{a}">{html.escape(t)}</text>')
        T(tx+4,ty+6.5,'DevilEars / beer-brewers  ·  DIY all-in-one',2.6,500,'#5b6673'); T(tx+4,ty+12,s.title,4.4,600)
        cells=[('PROJECT','diy-all-in-one'),('SCALE',s.scale_txt),('SHEET',s.num),('REV','0.1 review')]
        xs=[tx+4,tx+64,tx+109,tx+144]
        for (k,v),x in zip(cells,xs): T(x,ty+18.5,k,2.0,600,'#5b6673'); T(x,ty+24.5,v,3.2,500)
        cells2=[('UNITS','mm  ·  3rd-angle'),('DATE','2026-11-24'),('DRAWN','Grok Bot'),('STATUS','DESIGN FOR REVIEW')]
        for (k,v),x in zip(cells2,xs): T(x,ty+32.5,k,2.0,600,'#5b6673'); T(x,ty+38.5,v,3.0,600 if k=='STATUS' else 500,'#b3261e' if k=='STATUS' else INK)
        # notes block left of title
        nx,ny=W-10-180-128, H-10-42
        o.append(f'<rect x="{nx}" y="{ny}" width="124" height="42" fill="#ffffff" stroke="{INK}" stroke-width="0.35"/>')
        T(nx+3,ny+5.5,'NOTES',2.4,600,'#5b6673')
        for i,l in enumerate(s.notes): T(nx+3,ny+10+i*3.6,l,2.35,400)
        o.append('</svg>'); open(path,'w').write('\n'.join(o))

def bbox(polys):
    xs=[x for p in polys for x,y in p]; ys=[y for p in polys for x,y in p]; return min(xs),min(ys),max(xs),max(ys)

# =============================================================== 1. VESSEL
def vessel():
    S=Sheet('35 L kettle — vessel & ports','1 / 3','1 : 5',[
      '1. Kettle: Beyond Brewing 35 L, listed Ø35 × 35 cm. Verify on delivery.',
      '2. Port positions are design targets. Measure before drilling.',
      '3. Element hole Ø32 (KegLand KL03506). Deburr; lock-nut + silicone seal.',
      '4. Tap: supplied ½" weldless ball valve. Thermowell 8 × 600 via lid.',
      '5. Bond the kettle body and element boss to PE (SANS 10142-1).',
      '6. Wall, base and lid-rise figures are approximations (marked ≈).',
      '7. Drawn from cad/scad/rig.scad (OpenSCAD projection).'])
    k=0.2
    # FRONT ELEVATION
    ox,oy=88,160
    for n,w in (('kettle_front',THICK),('kettle_handles_front',MED),('kettle_tap_front',MED),('kettle_el_front',MED)):
        S.path(load(n),ox,oy,k,w=w,fill='#f6f8fa' if n=='kettle_front' else '#ffffff')
    S.centre(ox,oy-P['kH']*k-10,ox,oy+6)
    hw=P['kD']/2*k
    S.dim_h(ox-hw,ox+hw,oy+11,oy+1,oy+1,'Ø350',above=False)
    S.dim_v(oy,oy-P['kH']*k,ox-hw-15,ox-hw,ox-hw,'350')
    ex=ox+hw*math.cos(math.radians(P['elAng']))
    S.dim_v(oy,oy-P['elZ']*k,ox-hw-7,ex-4,ex-4,'50')
    tx=ox+hw+18
    S.dim_v(oy,oy-P['tapZ']*k,tx+6,tx,tx,'40',left=False)
    S.leader(ex,oy-P['elZ']*k,ox-hw-4,oy+24,'Element Ø32 hole, ℄ 50')
    S.leader(ox-8,oy-(P['kH']-55)*k,ox-20,oy-P['kH']*k-10,'Riveted handles (90° / 270°)')
    S.leader(ox+hw+10,oy-P['tapZ']*k-2,ox+hw+20,oy-P['tapZ']*k-22,'½" ball valve, ℄ 40')
    S.view_label(ox,oy+38,'FRONT ELEVATION','viewed from the element side')
    # SECTION A-A
    ox2,oy2=205,160
    S.path(load('kettle_section'),ox2,oy2,k,w=MED,hatch=True)
    S.path(load('kettle_lid_section'),ox2,oy2,k,w=MED,hatch=True)
    S.centre(ox2,oy2-P['kH']*k-14,ox2,oy2+6)
    S.dim_h(ox2-(hw-P['wall']*k),ox2+(hw-P['wall']*k),oy2-P['kH']*k+14,oy2-P['kH']*k+14,oy2-P['kH']*k+14,'Ø347.6 inside')
    S.leader(ox2+hw,oy2-P['tapZ']*k,ox2+hw+14,oy2-4,'Tap hole Ø21 @ 0°')
    S.leader(ox2+hw,oy2-200*k,ox2+hw+14,oy2-36,'Wall ≈1.2, AISI 304')
    S.leader(ox2-(hw-8),oy2+0.8,ox2-hw-12,oy2+14,'Capsule base ≈6')
    S.leader(ox2-30*k,oy2-(P['kH']+P['lidRise'])*k,ox2-hw-12,oy2-P['kH']*k-12,'Domed lid, rise ≈22')
    S.view_label(ox2,oy2+38,'SECTION A–A','through tap ℄ (XZ plane)')
    # PLAN
    ox3,oy3=340,128
    R=hw
    S.circle(ox3,oy3,R,THICK,INK,'#f6f8fa'); S.circle(ox3,oy3,R-P['wall']*k,THIN)
    S.centre(ox3-R-8,oy3,ox3+R+8,oy3); S.centre(ox3,oy3-R-8,ox3,oy3+R+8)
    def pol(r,a): return ox3+r*math.cos(math.radians(a)), oy3-r*math.sin(math.radians(a))
    tx_,ty_=pol(R,0); S.rect(tx_,ty_-1.2,11,2.4,MED,INK,'#ffffff')
    exx,eyy=pol(R,P['elAng']); S.circle(exx,eyy,P['elHole']/2*k,MED,INK,'#ffffff')
    twx,twy=pol(P['twR']*k,90); S.circle(twx,twy,1.0,MED)
    S.line(ox3,oy3,*pol(R+10,P['elAng']),THIN,'#7d8794','3 1')
    S.leader(tx_+11,ty_,ox3+R+4,oy3-R-6,'Tap @ 0°',anchor='end')
    S.leader(exx-2,eyy+2,ox3-R-6,oy3+R+6,'Element Ø32 @ 240°')
    S.leader(twx,twy,ox3-R-6,oy3-R-6,'Thermowell, r 95 (lid)')
    a0,a1=0,-120; rr=R*0.45
    pts=[pol(rr,a) for a in range(a1,a0+1,4)]
    S.add('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s"/>'%(' '.join(f'{x:.2f},{y:.2f}' for x,y in pts),DIM,THIN))
    S.text(*pol(rr+6,-60),'120°',2.8,'middle',500,DIM)
    S.view_label(ox3,oy3+R+20,'PLAN — PORT LAYOUT','angles anticlockwise from the tap, seen from above')
    S.save(os.path.join(HERE,'vessel.svg'))

# =============================================================== 2. MALT PIPE
def malt_pipe():
    S=Sheet('Malt pipe, false bottom & top plate','2 / 3','1 : 4 · 1 : 5 · 1 : 8',[
      '1. Perforated 304 sheet 1.0 mm, Ø2 holes (pitch to suit supplier, ≈4).',
      '2. Roll blank to Ø322 OD; 25 mm lap seam, 2 rows of rivets / M4 A2.',
      '3. Leave 12–15 mm unperforated bands top and bottom for stiffness.',
      '4. False bottom: bought 320 mm, carried 90 mm above kettle floor.',
      '5. Legs: 3 × M8 A2 rod, 110 long, at 120°, clear of element loop.',
      '6. Top plate Ø316 with Ø22 centre hole for the return hose.',
      '7. Handle: Ø6 A2 rod, bent; drilled bosses at 90° / 270°.'])
    k=0.25
    ox,oy=85,180   # kettle floor reference at oy
    S.line(ox-P['kD']/2*k-6,oy,ox+P['kD']/2*k+6,oy,MED,'#7d8794','5 1.5')
    S.text(ox+P['kD']/2*k+8,oy+1,'kettle floor',2.4,'start',400,'#5b6673')
    S.path(load('pipe_section'),ox,oy,k,w=MED,hatch=True)
    S.path(load('fb_section'),ox,oy,k,w=MED,hatch=True)
    S.path(load('top_section'),ox,oy,k,w=MED,hatch=True)
    S.path(load('legs_front'),ox,oy,k,w=MED,fill='#ffffff')
    S.path(load('pipe_handle_front'),ox,oy,k,w=MED,fill='#ffffff')
    S.centre(ox,oy-(P['pZ']+P['pH'])*k-22,ox,oy+6)
    L,Rr=ox-P['pOD']/2*k, ox+P['pOD']/2*k
    S.dim_h(L,Rr,oy+14,oy,oy,'Ø322 OD',above=False)
    S.dim_v(oy-P['pZ']*k,oy-(P['pZ']+P['pH'])*k,L-12,L,L,'240')
    S.dim_v(oy,oy-P['pZ']*k,L-24,L,L,'90')
    S.dim_v(oy,oy-P['legL']*k,Rr+10,Rr-1.5,Rr-1.5,'110 legs',left=False)
    S.dim_h(ox-P['topD']/2*k,ox+P['topD']/2*k,oy-(P['pZ']+P['topZ'])*k-6,oy-(P['pZ']+P['topZ'])*k,oy-(P['pZ']+P['topZ'])*k,'Ø316 top plate')
    S.leader(ox+70*k,oy-P['pZ']*k-0.6,Rr+22,oy-P['pZ']*k-14,'False bottom Ø320')
    S.leader(ox+0.3,oy-(P['pZ']+P['pH']+60)*k,ox+40,oy-(P['pZ']+P['pH'])*k-30,'Bail handle Ø6 rod (edge-on)')
    S.leader(Rr-0.3,oy-(P['pZ']+120)*k,Rr+22,oy-(P['pZ']+150)*k,'1.0 perf. wall')
    S.view_label(ox,oy+30,'SECTION — IN KETTLE','pipe shown at working height')
    # FLAT BLANK
    bx,by,kb=180,60,0.125
    BL,BH=1035,240
    S.rect(bx,by,BL*kb,BH*kb,THICK,INK,'#f6f8fa')
    # perforated field (unperforated bands 14 mm, seam lap 25 mm at right end)
    fx,fy,fw,fh=bx+3*kb,by+14*kb,(BL-25-6)*kb,(BH-28)*kb
    S.rect(fx,fy,fw,fh,THIN,'#7d8794','#e7ecf1','2 1')
    # sample holes in one corner (illustrative)
    for i in range(14):
        for j in range(8):
            cx=fx+2+i*1.6+(0.8 if j%2 else 0); cy=fy+2+j*1.4
            S.circle(cx,cy,0.35,0.12,'#5b6673')
    S.text(fx+fw/2,fy+fh/2+1,'perforated field  Ø2 holes',3.0,'middle',500,'#5b6673')
    S.rect(bx+(BL-25)*kb,by,25*kb,BH*kb,THIN,INK,'#ffffff')
    S.dim_h(bx,bx+BL*kb,by-8,by,by,'1035  (π × 321 + 25 lap)')
    S.dim_v(by,by+BH*kb,bx-6,bx,bx,'240')
    S.dim_h(bx+(BL-25)*kb,bx+BL*kb,by+BH*kb+7,by+BH*kb,by+BH*kb,'25 lap',above=False)
    S.leader(fx+fw*0.6,by+7*kb,fx+fw*0.6+10,by-16,'14 plain band, top + bottom')
    S.view_label(bx+BL*kb/2,by+BH*kb+24,'FLAT BLANK','1 : 8   ·   rolls to Ø322 OD')
    # FALSE BOTTOM / TOP PLATE plans
    for (cx,cy,D,inner,lab,sub) in ((228,170,P['fbD'],0,'FALSE BOTTOM','bought, Ø320'),(330,170,P['topD'],22,'TOP PLATE','Ø316, Ø22 centre hole')):
        r=D/2*0.2
        S.circle(cx,cy,r,THICK,INK,'#f6f8fa'); S.circle(cx,cy,r-10*0.2,THIN,'#7d8794',dash='2 1')
        if inner: S.circle(cx,cy,inner/2*0.2,MED,INK,'#ffffff')
        S.centre(cx-r-6,cy,cx+r+6,cy); S.centre(cx,cy-r-6,cx,cy+r+6)
        S.dim_h(cx-r,cx+r,cy-r-8,cy,cy,f'Ø{D}')
        S.view_label(cx,cy+r+14,lab,sub+'  ·  1 : 5')
    S.save(os.path.join(HERE,'malt-pipe.svg'))

# =============================================================== 3. ENCLOSURE
def enclosure():
    S=Sheet('IP65 controller enclosure — layout','3 / 3','1 : 1.6',[
      '1. Enclosure: Communica ENL241610P, 240 × 160 × 90, IP65 ABS.',
      '2. Mains glands G1–G3 (M20) bottom face, left; sensor gland G4 right.',
      '3. SSR on left wall; KHS-1B heatsink outside over the 60 × 46 cut-out.',
      '4. 100 mm DIN rail: 2P 16 A MCB + PE bar. All metal parts to PE.',
      '5. Keep ≥ 6 mm between mains copper/wiring and the low-voltage zone.',
      '6. Positions are layout targets; confirm against parts on the bench.',
      '7. Every gland / cut-out reduces IP: use rated glands and seal.'])
    k=0.62
    ox,oy=62,40
    E=P
    def X(x): return ox+x*k
    def Y(y): return oy+(E['eW']-y)*k
    polys=load('enc_top'); S.path(polys,ox,oy+E['eW']*k,k,w=THICK,fill='#f3f5f7')
    parts=[ # (num, name, x, y, w, h, fill, balloon xy)
      (1,'DIN rail 100 mm',10,110,100,35,'#e2e6ea',(81,139)),
      (2,'2P MCB 16 A C (isolator)',16,110,36,45,'#ffffff',None),
      (3,'PE bar (brass)',56,118,50,12,'#f1e2b8',None),
      (4,'SSR 40 A (on left wall)',4,46,25,58,'#2b2f33',None),
      (5,'Controller PCB 100 × 80',125,28,100,80,'#d7eadf',(150,98)),
      (6,'LH05-10B05 5 V PSU',135,70,38,23,'#2b2f33',None),
      (7,'CLZ5S pump relay',180,73,19,15.5,'#3d6fb6',None),
      (8,'D1 Mini ESP32',175,33,39,31,'#33478f',None),
      (9,'Terminals J1 / J2',130,33,30,8,'#57a773',(145,37)),
      (10,'Fuses F1 / F2 (5×20)',205,75,8,22,'#2b2f33',None)]
    for n,name,x,y,w,h,f,bxy in parts:
        S.rect(X(x),Y(y+h),w*k,h*k,MED,INK,f)
    for n,name,x,y,w,h,f,bxy in parts:
        cx,cy=bxy if bxy else (x+w/2,y+h/2)
        S.circle(X(cx),Y(cy),2.6,0.3,DIM,'#ffffff'); S.text(X(cx),Y(cy)+1.0,str(n),2.7,'middle',600,DIM)
    # heatsink outside left wall
    S.rect(X(-42),Y(130),42*k,100*k,MED,INK,'#3a3f44')
    for i in range(10): S.line(X(-42),Y(34+i*10),X(-8),Y(34+i*10),THIN,'#9aa3ac')
    S.text(X(-25),Y(132)-1.5,'KHS-1B heatsink',2.4,'middle',400,INK); S.text(X(-25),Y(132)+2.0-1.5+0.5,'',2.0)
    # glands on bottom (front) face y=0
    for i,x in enumerate((40,90,140,205)):
        S.rect(X(x)-12*k,Y(0),24*k,6*k,MED,INK,'#3a3f44'); S.rect(X(x)-11*k,Y(0)+6*k,22*k,12*k,MED,INK,'#55595e'); S.rect(X(x)-7*k,Y(0)+18*k,14*k,8*k,MED,INK,'#55595e')
        S.centre(X(x),Y(0)-6,X(x),Y(0)+20*k+3)
        S.text(X(x),Y(0)+26*k+4,f'G{i+1}',2.8,'middle',600,INK)
    # dims
    S.dim_h(X(0),X(E['eL']),Y(E['eW'])-16,Y(E['eW']),Y(E['eW']),'240')
    S.dim_v(Y(E['eW']),Y(0),ox+E['eL']*k+14,X(E['eL']),X(E['eL']),'160',left=False)
    yb=Y(0)+26
    S.dim_h(X(0),X(40),yb,Y(0)+7,Y(0)+7,'40',above=False)
    S.dim_h(X(40),X(90),yb,Y(0)+7,Y(0)+7,'50',above=False)
    S.dim_h(X(90),X(140),yb,Y(0)+7,Y(0)+7,'50',above=False)
    S.dim_h(X(140),X(205),yb,Y(0)+7,Y(0)+7,'65',above=False)
    S.view_label(X(E['eL']/2),yb+16,'PLAN — INTERNAL LAYOUT','lid removed  ·  bottom face (glands) at front  ·  M20 glands, ℄ 22 above base')
    # mains / LV zone divider
    S.line(X(118),Y(E['eW']-4),X(118),Y(20),0.3,'#b3261e','3 1.5')
    S.text(X(116),Y(E['eW']-9),'MAINS WIRING',2.4,'end',600,'#b3261e'); S.text(X(120),Y(E['eW']-9),'CONTROL PCB (own mains / LV zones)',2.4,'start',600,'#1f7a4d')
    # parts list table
    tx,ty=300,24
    S.text(tx,ty,'PARTS IN ENCLOSURE',3.2,'start',600)
    for i,(n,name,*_) in enumerate(sorted(parts,key=lambda p:p[0])):
        yy=ty+6+i*5.2
        S.circle(tx+2.5,yy-1.1,2.4,0.25,DIM,'#ffffff'); S.text(tx+2.5,yy-0.1,str(n),2.5,'middle',600,DIM)
        S.text(tx+7,yy,name,2.8)
    # LEFT WALL VIEW (SSR cut-out)
    lx,ly=300,130; kl=0.5
    S.rect(lx,ly,E['eW']*kl,E['eH']*kl,THICK,INK,'#f3f5f7')
    S.line(lx,ly+18*kl,lx+E['eW']*kl,ly+18*kl,THIN,'#7d8794','3 1')
    S.rect(lx+45*kl,ly+(E['eH']-56)*kl,60*kl,46*kl,MED,INK,'#ffffff')
    S.text(lx+75*kl,ly+(E['eH']-33)*kl+1,'SSR cut-out',2.4,'middle',500)
    S.dim_h(lx+45*kl,lx+105*kl,ly-6,ly+(E['eH']-56)*kl,ly+(E['eH']-56)*kl,'60')
    S.dim_v(ly+(E['eH']-56)*kl,ly+(E['eH']-10)*kl,lx+E['eW']*kl+8,lx+105*kl,lx+105*kl,'46',left=False)
    S.dim_h(lx,lx+45*kl,ly+E['eH']*kl+7,ly+E['eH']*kl,ly+E['eH']*kl,'45',above=False)
    S.dim_v(ly,ly+E['eH']*kl,lx-6,lx,lx,'90')
    S.view_label(lx+E['eW']*kl/2,ly+E['eH']*kl+22,'LEFT WALL','SSR + heatsink  ·  1 : 2')
    S.save(os.path.join(HERE,'enclosure.svg'))

vessel(); malt_pipe(); enclosure()
print('ok')
