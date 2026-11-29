"""Typographic overlays for renders (PIL). Callout columns never overlap: labels are
stacked per side with a minimum pitch, leaders are straight + one elbow.
  python3 overlay.py callouts in.png labels.json out.png "Title" "Subtitle"
  python3 overlay.py hero in.png out.png"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
FV='/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf'
def font(size, weight='Regular'):
    f=ImageFont.truetype(FV, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f
INK=(24,32,42); MUTED=(92,102,115); ACCENT=(200,80,30)
def text_w(d,t,f): b=d.textbbox((0,0),t,font=f); return b[2]-b[0]
def header(d,W,title,sub,s):
    d.text((int(64*s),int(52*s)),title,font=font(int(46*s),'SemiBold'),fill=INK)
    if sub: d.text((int(66*s),int(112*s)),sub,font=font(int(24*s)),fill=MUTED)
def callouts(inp, lj, out, title='', sub='', foot=''):
    im=Image.open(inp).convert('RGB'); W,H=im.size; s=W/2000
    d=ImageDraw.Draw(im); L=json.load(open(lj))
    f=font(int(25*s),'Medium'); pitch=int(46*s); top=int(190*s); bot=H-int(90*s)
    items=sorted(L.values(), key=lambda v:v['y'])
    sides={'l':[], 'r':[]}
    for v in items: sides['l' if v['x']<W*0.5 else 'r'].append(v)
    for side,arr in sides.items():
        # target y = anchor y, then push apart
        ys=[min(max(v['y'],top),bot) for v in arr]
        for i in range(1,len(ys)): ys[i]=max(ys[i], ys[i-1]+pitch)
        over=ys[-1]-bot if ys else 0
        if over>0:
            ys=[y-over for y in ys]
            for i in range(len(ys)-2,-1,-1): ys[i]=min(ys[i], ys[i+1]-pitch)
        colx=int(70*s) if side=='l' else W-int(70*s)
        for v,y in zip(arr,ys):
            tw=text_w(d,v['text'],f)
            ax,ay=v['x'],v['y']
            ex=colx+tw+int(18*s) if side=='l' else colx-tw-int(18*s)
            d.line([(ax,ay),(ex+(int(26*s) if side=='l' else -int(26*s)),y),(ex,y)],fill=(70,80,92),width=max(2,int(2*s)))
            r=int(5*s); d.ellipse([ax-r,ay-r,ax+r,ay+r],fill=ACCENT)
            tx=colx if side=='l' else colx-tw
            d.text((tx,y-int(16*s)),v['text'],font=f,fill=INK)
    if title: header(d,W,title,sub,s)
    if foot: d.text((int(64*s),H-int(54*s)),foot,font=font(int(20*s)),fill=MUTED)
    im.save(out)
def hero(inp,out,cols):
    im=Image.open(inp).convert('RGB'); W,H=im.size; s=W/3200
    d=ImageDraw.Draw(im)
    d.text((int(110*s),int(90*s)),'DIY all-in-one brewing rigs',font=font(int(84*s),'SemiBold'),fill=INK)
    d.text((int(114*s),int(196*s)),'Three ways to build a 10–20 L single-vessel system for South African 230 V / 16 A',font=font(int(36*s)),fill=MUTED)
    for (x,name,line1,line2) in cols:
        cx=int(x*W); fT=font(int(46*s),'SemiBold'); f1=font(int(29*s)); 
        y0=H-int(250*s)
        w=max(text_w(d,name,fT),text_w(d,line1,f1),text_w(d,line2,f1))
        d.line([(cx-w//2,y0-int(22*s)),(cx-w//2+int(60*s),y0-int(22*s))],fill=ACCENT,width=int(5*s))
        d.text((cx-w//2,y0),name,font=fT,fill=INK)
        d.text((cx-w//2,y0+int(64*s)),line1,font=f1,fill=MUTED)
        d.text((cx-w//2,y0+int(106*s)),line2,font=f1,fill=MUTED)
    d.text((W-int(110*s)-text_w(d,'Design for review · electrician sign-off required (SANS 10142-1)',font(int(24*s))),int(110*s)),'Design for review · electrician sign-off required (SANS 10142-1)',font=font(int(24*s)),fill=ACCENT)
    im.save(out)
if __name__=='__main__':
    if sys.argv[1]=='callouts': callouts(*sys.argv[2:])
    elif sys.argv[1]=='hero':
        hero(sys.argv[2],sys.argv[3],[(0.20,'Lean','DigiBoil 35 L + DigiMash','copper immersion chiller'),
                                      (0.50,'Comfortable','DigiBoil + Brautomat32 + pump','40 A SSR · counterflow chiller'),
                                      (0.80,'From scratch','35 L kettle, fabricated malt pipe','custom ESP32 controller PCB')])
