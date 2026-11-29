"""Blender 4.3 headless scene builder for the DIY all-in-one rigs.
Usage: blender -b -P rigscene.py -- --plan from-scratch --view iso --out x.png [--res 2000x1500] [--samples 96]
plans: lean | comfortable | from-scratch | hero | enclosure ; views: iso | exploded | section
All geometry comes from ../stl (OpenSCAD). Units: STL mm -> scene metres."""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
HERE=os.path.dirname(os.path.abspath(__file__)); STL=os.path.join(HERE,'..','stl')
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
A={'plan':'from-scratch','view':'iso','out':'/tmp/r.png','res':'2000x1500','samples':'96','labels':''}
for i in range(0,len(argv),2): A[argv[i].lstrip('-')]=argv[i+1]
RX,RY=map(int,A['res'].split('x'))
MM=0.001
# ---------------------------------------------------------------- parameters (mirror params.scad)
K_D,K_H=350,350; EL_Z,EL_ANG,TAP_Z=50,-120,40; TW_R,TW_L=95,600
PIPE_OD,PIPE_H,PIPE_Z=322,240,90; FB_D=320; TOP_D=316
DG_D,DG_H,DG_POD,DG_PH=330,520,298,380
# ---------------------------------------------------------------- reset
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
# ---------------------------------------------------------------- materials
def mat(name, base, metal=0.0, rough=0.5, aniso=0.0, alpha=None, trans=0.0, ior=1.45, coat=0.0, emis=None, sss=0.0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough; b.inputs['Anisotropic'].default_value=aniso
    b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=ior
    b.inputs['Coat Weight'].default_value=coat
    if sss: b.inputs['Subsurface Weight'].default_value=sss
    if emis: b.inputs['Emission Color'].default_value=(*emis,1); b.inputs['Emission Strength'].default_value=2.0
    return m
def brushed(name='steel', base=(0.60,0.61,0.62), rough=0.22):
    m=bpy.data.materials.get(name)
    if m: return m
    m=mat(name, base, 1.0, rough, 0.3)
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,0.03)
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=0.35; nz.inputs['Detail'].default_value=4
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough-0.07; mr.inputs['To Max'].default_value=rough+0.07
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'],mr.inputs['Value']); nt.links.new(mr.outputs['Result'],b.inputs['Roughness'])
    return m
def perforated(name, kind, od=322, h=240, pitch=7.0, hole=3.6, border=14, seam_deg=30, inner_r=0):
    """Alpha-mask perforation. kind='wall' (cylindrical) or 'disc'. Drawn ~1.75x real 2 mm/4 mm pitch for legibility."""
    m=brushed(name, (0.80,0.81,0.82), 0.28); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes; L=nt.links.new
    tc=N.new('ShaderNodeTexCoord'); sep=N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sep.inputs[0])
    def op(o,a,bb=None,val=None):
        n=N.new('ShaderNodeMath'); n.operation=o
        if isinstance(a,(int,float)): n.inputs[0].default_value=a
        else: L(a,n.inputs[0])
        if bb is not None:
            if isinstance(bb,(int,float)): n.inputs[1].default_value=bb
            else: L(bb,n.inputs[1])
        return n.outputs[0]
    x,y,z=sep.outputs['X'],sep.outputs['Y'],sep.outputs['Z']
    r=op('SQRT', op('ADD', op('MULTIPLY',x,x), op('MULTIPLY',y,y)))
    if kind=='wall':
        ang=op('ARCTAN2', y, x)
        u=op('MULTIPLY', ang, od/2.0); v=z
        # staggered grid
        row=op('FLOOR', op('DIVIDE', v, pitch*0.866))
        uoff=op('ADD', u, op('MULTIPLY', op('MODULO', row, 2.0), pitch*0.5))
        fu=op('SUBTRACT', op('FRACT', op('DIVIDE', uoff, pitch)), 0.5)
        fv=op('SUBTRACT', op('FRACT', op('DIVIDE', v, pitch*0.866)), 0.5)
        d=op('SQRT', op('ADD', op('MULTIPLY', op('MULTIPLY',fu,pitch), op('MULTIPLY',fu,pitch)), op('MULTIPLY', op('MULTIPLY',fv,pitch*0.866), op('MULTIPLY',fv,pitch*0.866))))
        ishole=op('LESS_THAN', d, hole/2)
        inband=op('MULTIPLY', op('GREATER_THAN', z, border), op('LESS_THAN', z, h-border))
        inwall=op('MULTIPLY', op('GREATER_THAN', r, od/2-1.6), op('LESS_THAN', r, od/2+0.05))
        seam=op('GREATER_THAN', op('ABSOLUTE', op('MULTIPLY', op('SUBTRACT', ang, math.radians(seam_deg)), od/2)), 20.0)
        handle=op('GREATER_THAN', op('ABSOLUTE', op('MULTIPLY', op('SUBTRACT', op('ABSOLUTE', ang), math.pi/2), od/2)), 12.0)
        mask=op('MULTIPLY', op('MULTIPLY', ishole, inband), op('MULTIPLY', op('MULTIPLY', inwall, seam), handle))
    else:
        row=op('FLOOR', op('DIVIDE', y, pitch*0.866))
        xo=op('ADD', x, op('MULTIPLY', op('MODULO', op('ADD',row,1000.0), 2.0), pitch*0.5))
        fu=op('SUBTRACT', op('FRACT', op('DIVIDE', xo, pitch)), 0.5)
        fv=op('SUBTRACT', op('FRACT', op('DIVIDE', y, pitch*0.866)), 0.5)
        d=op('SQRT', op('ADD', op('MULTIPLY', op('MULTIPLY',fu,pitch), op('MULTIPLY',fu,pitch)), op('MULTIPLY', op('MULTIPLY',fv,pitch*0.866), op('MULTIPLY',fv,pitch*0.866))))
        ishole=op('LESS_THAN', d, hole/2)
        inr=op('MULTIPLY', op('LESS_THAN', r, od/2-border), op('GREATER_THAN', r, max(inner_r+6, 1.0)))
        indisc=op('GREATER_THAN', z, -0.2)
        centre=op('LESS_THAN', r, inner_r) if inner_r else None
        mask=op('MULTIPLY', op('MULTIPLY', ishole, inr), indisc)
        if centre is not None: mask=op('MAXIMUM', mask, centre)
    L(op('SUBTRACT', 1.0, mask), b.inputs['Alpha'])
    return m
M=dict(
 steel=lambda: brushed(),
 steel_dark=lambda: brushed('steel_dark',(0.55,0.56,0.58),0.3),
 copper=lambda: mat('copper',(0.93,0.52,0.36),1.0,0.28,0.2),
 brass=lambda: mat('brass',(0.88,0.72,0.38),1.0,0.3),
 black=lambda: mat('black_plastic',(0.025,0.025,0.03),0.0,0.38,coat=0.2),
 graphite=lambda: mat('graphite',(0.09,0.09,0.1),0.0,0.45),
 enclosure=lambda: mat('enclosure_grey',(0.30,0.32,0.34),0.0,0.45),
 lid_clear=lambda: mat('lid_smoke',(0.6,0.62,0.66),0.0,0.08,trans=0.92,ior=1.49),
 white=lambda: mat('white_plastic',(0.85,0.86,0.86),0.0,0.45),
 pcb=lambda: mat('pcb_green',(0.03,0.22,0.10),0.0,0.35,coat=0.4),
 esp=lambda: mat('esp_blue',(0.05,0.10,0.35),0.0,0.35,coat=0.4),
 relay=lambda: mat('relay_blue',(0.07,0.25,0.65),0.0,0.35),
 alu=lambda: mat('alu_black',(0.06,0.06,0.07),1.0,0.42),
 zinc=lambda: mat('zinc',(0.75,0.77,0.78),1.0,0.35),
 hose=lambda: mat('silicone',(0.92,0.90,0.85),0.0,0.25,trans=0.55,sss=0.2),
 red_hose=lambda: mat('red_hose',(0.36,0.025,0.02),0.0,0.45,coat=0.15),
 cable=lambda: mat('cable_black',(0.03,0.03,0.03),0.0,0.5),
 cable_grey=lambda: mat('cable_grey',(0.35,0.36,0.38),0.0,0.5),
 panel=lambda: mat('digi_panel',(0.01,0.01,0.012),0.0,0.15,coat=0.6),
 terminal=lambda: mat('terminal_green',(0.05,0.45,0.2),0.0,0.4),
 wire_brown=lambda: mat('wire_brown',(0.25,0.12,0.05),0.0,0.4),
 wire_blue=lambda: mat('wire_blue',(0.05,0.15,0.55),0.0,0.4),
 wire_pe=lambda: mat('wire_pe',(0.15,0.5,0.1),0.0,0.4),
 wire_red=lambda: mat('wire_red',(0.6,0.05,0.04),0.0,0.4),
 wire_grey=lambda: mat('wire_grey',(0.4,0.4,0.42),0.0,0.4),
 floor=lambda: mat('floor',(0.42,0.43,0.44),0.0,0.55),
 wort=lambda: mat('wort',(0.55,0.25,0.05),0.0,0.05,trans=0.85,ior=1.34),
 grain=lambda: mat('grain',(0.55,0.40,0.20),0.0,0.85),
)
def gm(k): return M[k]()
# ---------------------------------------------------------------- objects
_cache={}
def stl(part, material, loc=(0,0,0), rot=(0,0,0), name=None, smooth=True, parent=None, scale=1.0):
    path=os.path.join(STL, part+'.stl')
    bpy.ops.wm.stl_import(filepath=path)
    o=bpy.context.selected_objects[0]; o.name=name or part
    o.scale=(MM*scale,)*3; o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]
    if isinstance(material,str): material=gm(material)
    o.data.materials.clear(); o.data.materials.append(material)
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
        mod=o.modifiers.new('ws','WEIGHTED_NORMAL'); mod.keep_sharp=True
        try: o.data.set_sharp_from_angle(angle=math.radians(35))
        except Exception: pass
    if parent: o.parent=parent
    return o
def empty(name, loc=(0,0,0), rot=(0,0,0)):
    e=bpy.data.objects.new(name,None); sc.collection.objects.link(e); e.location=loc; e.rotation_euler=[math.radians(a) for a in rot]; return e
def tube_curve(name, pts, radius, material, handles=None, res=24):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=radius; cu.bevel_resolution=6; cu.resolution_u=res
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for i,p in enumerate(pts):
        bp=sp.bezier_points[i]; bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
    cu.use_fill_caps=True
    o=bpy.data.objects.new(name,cu); sc.collection.objects.link(o); o.data.materials.append(gm(material) if isinstance(material,str) else material)
    return o
def helix(name, r, pitch, turns, z0, radius, material, lead_in=None, lead_out=None, center=(0,0)):
    pts=[]
    n=int(turns*24)
    for i in range(n+1):
        t=i/24*2*math.pi
        pts.append(Vector((center[0]+r*math.cos(t), center[1]+r*math.sin(t), z0+pitch*i/24)))
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=radius; cu.bevel_resolution=6; cu.use_fill_caps=True
    allp=(lead_in or [])+pts+(lead_out or [])
    sp=cu.splines.new('POLY'); sp.points.add(len(allp)-1)
    for i,p in enumerate(allp): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new(name,cu); sc.collection.objects.link(o); o.data.materials.append(gm(material)); return o
def smooth_poly(pts, steps=10):
    # Catmull-Rom through pts for lead lines
    out=[]
    P=[Vector(p) for p in pts]
    for i in range(len(P)-1):
        p0=P[i-1] if i>0 else P[i]; p1=P[i]; p2=P[i+1]; p3=P[i+2] if i+2<len(P) else P[i+1]
        for s in range(steps):
            t=s/steps; t2=t*t; t3=t2*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-1]); return out
LABELS={}
def tag(key, obj_or_pt, text):
    LABELS[key]=(obj_or_pt, text)

# ---------------------------------------------------------------- builders
def kettle_fromscratch(ox=0, oy=0, view='iso'):
    E=dict(lid=0,top=0,pipe=0,fb=0,legs=0,el=0,tap=0)
    if view=='exploded': E=dict(lid=0.50,top=0.36,pipe=0.24,fb=0.13,legs=0.05,el=0.36,tap=0.12)
    root=empty('fs_root',(ox,oy,0.006))
    body=stl('kettle_body','steel',parent=root); stl('kettle_handles','steel',parent=root)
    lid=stl('kettle_lid','steel',loc=(0,0,(K_H+2+E['lid']*1000)*MM),parent=root)
    tw=stl('thermowell','steel',loc=(TW_R*MM,0,(K_H-TW_L+330+E['lid']*1000)*MM),parent=root)
    pz=PIPE_Z*MM
    pipe_mat=perforated('perf_wall','wall',PIPE_OD,PIPE_H)
    pipe=stl('malt_pipe_wall',pipe_mat,loc=(0,0,pz+E['pipe']),parent=root)
    stl('malt_handle','steel',loc=(0,0,pz+E['pipe']),parent=root)
    top=stl('top_plate',perforated('perf_top','disc',TOP_D,inner_r=11),loc=(0,0,pz+0.170+E['top']),parent=root)
    fb=stl('false_bottom',perforated('perf_fb','disc',FB_D),loc=(0,0,pz+E['fb']),parent=root)
    legs=stl('legs','steel_dark',loc=(0,0,0.0+E['legs']),parent=root)
    elr=empty('el_rot',(0,0,EL_Z*MM),(0,0,EL_ANG)); elr.parent=root
    eo=E['el']
    eln=stl('element_nut','graphite',loc=(K_D/2*MM+eo,0,0),parent=elr)
    ell=stl('element_loop','steel_dark',loc=((K_D/2-1)*MM+eo*(1.0 if view!='exploded' else 1.0),0,0),parent=elr)
    tap=stl('ball_valve','steel',loc=((K_D/2)*MM+E['tap'],0,TAP_Z*MM),parent=root)
    tag('lid',lid,'Lid + 600 mm thermowell'); tag('pipe',pipe,'Malt pipe Ø322 × 240, 1.0 mm perf.')
    tag('top',top,'Top plate Ø316'); tag('fb',fb,'False bottom 320 mm'); tag('legs',legs,'3 × M8 legs, 110 mm')
    tag('element',eln,'Weldless 2.2 kW element'); tag('tap',tap,'½" ball valve'); tag('kettle',body,'35 L kettle Ø350 × 350')
    return root, dict(body=body,lid=lid,pipe=pipe,top=top,fb=fb,tap=tap,tw=tw,eln=eln)
def kettle_digiboil(ox=0, oy=0, view='iso'):
    E=dict(lid=0,pipe=0)
    if view=='exploded': E=dict(lid=0.62,pipe=0.32)
    root=empty('dg_root',(ox,oy,0.048),(0,0,-130))
    body=stl('digiboil','steel',parent=root); stl('digi_handles','steel',parent=root)
    stl('digi_feet','black',parent=root); stl('digi_panel','panel',parent=root)
    lid=stl('digi_lid','steel',loc=(0,0,(DG_H+2)*MM+E['lid']),parent=root)
    pipe=stl('digi_pipe',perforated('perf_dg','wall',DG_POD,DG_PH),loc=(0,0,0.06+E['pipe']),parent=root)
    stl('digi_pipe_handle','steel',loc=(0,0,0.06+E['pipe']),parent=root)
    tag('kettle',body,'DigiBoil 35 L (proportions approx.)'); tag('lid',lid,'Lid'); tag('pipe',pipe,'DigiMash malt pipe')
    return root, dict(body=body,lid=lid,pipe=pipe)
def pump(loc, rotz=0, name='pump'):
    r=empty(name,loc,(0,0,rotz))
    stl('pump_motor','black',parent=r); stl('pump_head','graphite',parent=r)
    tag('pump',r,'Magnetic-drive pump 25 W')
    return r
def world(r, local):
    return r.matrix_world @ Vector(local)
def enclosure(loc, rotz=0, lid_open=False, internals=True, name='enc', lid_on=True):
    r=empty(name,loc,(0,0,rotz))
    stl('enc_base','enclosure',parent=r,smooth=False)
    if lid_on:
        if lid_open: stl('enc_lid','lid_clear',loc=(0,0.0,0.30),rot=(0,0,0),parent=r,smooth=False)
        else: stl('enc_lid','enclosure',loc=(0,0,0.072),parent=r,smooth=False)
    for x in (40,90,140,205): stl('gland','black',loc=(x*MM,0.0,0.022),parent=r)
    hs=stl('heatsink','alu',loc=(-0.008,0.030,0.004),parent=r,smooth=False)
    if internals:
        stl('din_rail','zinc',loc=(0.010,0.110,0.003),parent=r,smooth=False)
        stl('mcb','white',loc=(0.016,0.110,0.010),parent=r,smooth=False)
        stl('pe_bar','brass',loc=(0.056,0.118,0.010),parent=r,smooth=False)
        ssr=stl('ssr','black',loc=(0.004,0.046,0.070),rot=(0,90,0),parent=r,smooth=False)
        stl('pcb','pcb',loc=(0.125,0.028,0.012),parent=r,smooth=False)
        stl('psu','black',loc=(0.135,0.070,0.0136),parent=r,smooth=False)
        stl('relay','relay',loc=(0.180,0.073,0.0136),parent=r,smooth=False)
        stl('esp32','esp',loc=(0.175,0.033,0.0136),parent=r,smooth=False)
        stl('tblock3','terminal',loc=(0.130,0.033,0.0136),parent=r,smooth=False)
        stl('tblock3','terminal',loc=(0.145,0.033,0.0136),parent=r,smooth=False)
        stl('fuse_holder','black',loc=(0.205,0.075,0.0136),parent=r,smooth=False)
        # internal wiring (L brown, N blue, PE green/yellow) — endpoints on real terminals
        W=[('w_L','wire_brown',[(0.040,0.006,0.024),(0.040,0.04,0.03),(0.028,0.09,0.05),(0.025,0.110,0.060)]),
           ('w_N','wire_blue',[(0.044,0.006,0.020),(0.048,0.04,0.026),(0.045,0.09,0.05),(0.043,0.110,0.060)]),
           ('w_PE','wire_pe',[(0.036,0.006,0.018),(0.05,0.05,0.016),(0.058,0.10,0.02),(0.061,0.124,0.022)]),
           ('w_SSR','wire_brown',[(0.025,0.155,0.060),(0.022,0.150,0.075),(0.034,0.120,0.074),(0.031,0.096,0.062)]),
           ('w_EL','wire_brown',[(0.031,0.096,0.033),(0.05,0.07,0.026),(0.08,0.03,0.024),(0.090,0.006,0.022)]),
           ('w_ELN','wire_blue',[(0.043,0.155,0.060),(0.06,0.150,0.07),(0.075,0.10,0.03),(0.088,0.03,0.02),(0.094,0.006,0.020)]),
           ('w_CTL','wire_red',[(0.131,0.037,0.024),(0.10,0.05,0.04),(0.06,0.06,0.07),(0.031,0.054,0.062)]),
           ('w_CTLN','wire_grey',[(0.136,0.037,0.024),(0.10,0.045,0.035),(0.06,0.052,0.05),(0.031,0.054,0.033)]),
           ('w_P','wire_brown',[(0.140,0.006,0.024),(0.142,0.02,0.026),(0.148,0.037,0.024)]),
           ('w_DS','wire_grey',[(0.205,0.006,0.022),(0.19,0.02,0.02),(0.160,0.037,0.024)])]
        for nm,col,pts in W:
            tube_curve(nm,[(r.matrix_world @ Vector(p)) for p in pts],0.0013,col)
    tag('enclosure',r,'IP65 enclosure 240 × 160 × 90')
    return r
def floor_and_lights(center=(0,0,0), size=6, strength=1.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(center[0],center[1],0))
    fl=bpy.context.object; fl.data.materials.append(gm('floor'))
    # backdrop sweep
    bm=bmesh.new(); W=max(size,14); R=1.5; segs=24
    verts=[]
    for i in range(segs+1):
        a=i/segs*math.pi/2; y=center[1]+2.0 + R*math.sin(a); z=R-R*math.cos(a)
        verts.append((y,z))
    verts=[(center[1]-size/2,0)]+verts+[(verts[-1][0], 4.0)]
    vs=[]
    for (y,z) in verts:
        vs.append((bm.verts.new((center[0]-W/2,y,z)), bm.verts.new((center[0]+W/2,y,z))))
    for i in range(len(vs)-1): bm.faces.new((vs[i][0],vs[i][1],vs[i+1][1],vs[i+1][0]))
    me=bpy.data.meshes.new('backdrop'); bm.to_mesh(me); bo=bpy.data.objects.new('backdrop',me); sc.collection.objects.link(bo)
    for p in me.polygons: p.use_smooth=True
    bo.data.materials.append(gm('floor')); bpy.data.objects.remove(fl)
    def area(name, loc, rot, size, energy, color=(1,1,1)):
        l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=energy*strength; l.color=color
        o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc
        d=Vector(center)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    c=Vector(center)
    area('key', c+Vector((-2.0,-2.4,3.0)), None, 2.2, 260, (1.0,0.97,0.93))
    area('fill', c+Vector((2.6,-1.6,1.6)), None, 3.0, 90, (0.92,0.96,1.0))
    area('rim', c+Vector((0.6,2.0,2.6)), None, 1.6, 160)
    area('top', c+Vector((0,0,3.5)), None, 3.0, 60)
    for nm,off in (('flagL',(-2.2,0.4,1.0)),('flagR',(2.4,0.8,1.0)),('flagB',(0.0,-3.2,0.9))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=c+Vector(off)); f=bpy.context.object; f.name=nm
        f.scale=(1.6,1.6,1); d=c+Vector((0,0,0.4))-f.location; f.rotation_euler=d.to_track_quat('Z','Y').to_euler()
        f.data.materials.append(mat('flag_black',(0.01,0.01,0.01),0.0,0.9)); f.visible_camera=False; f.visible_shadow=False
    sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(0.62,0.63,0.65,1); bg.inputs['Strength'].default_value=0.25
def camera(target, dist=4.0, elev=28, azim=-38, ortho=None, lens=85, shift=(0,0)):
    cd=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co
    t=Vector(target); e,a=math.radians(elev),math.radians(azim)
    co.location=t+Vector((dist*math.cos(e)*math.sin(a), -dist*math.cos(e)*math.cos(a), dist*math.sin(e)))
    co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
    if ortho: cd.type='ORTHO'; cd.ortho_scale=ortho
    else: cd.lens=lens
    cd.shift_x,cd.shift_y=shift; cd.clip_end=100
    return co
def autoframe(cam, margin=0.06, skip=('backdrop','cutter','flagL','flagR','flagB')):
    cd=cam.data; bpy.context.view_layer.update()
    pts=[]
    for o in sc.objects:
        if o.type not in ('MESH','CURVE') or o.name.split('.')[0] in skip or o.hide_render: continue
        dg=bpy.context.evaluated_depsgraph_get(); oe=o.evaluated_get(dg)
        try:
            me=oe.to_mesh(); vs=me.vertices; step=max(1,len(vs)//400)
            pts+=[o.matrix_world @ vs[i].co for i in range(0,len(vs),step)]; oe.to_mesh_clear()
        except Exception: pts+= [o.matrix_world @ Vector(c) for c in o.bound_box]
    for _ in range(6):
        bpy.context.view_layer.update()
        V=[world_to_camera_view(sc,cam,p) for p in pts]
        x0=min(v.x for v in V); x1=max(v.x for v in V); y0=min(v.y for v in V); y1=max(v.y for v in V)
        asp=RY/RX
        cd.shift_x += ((x0+x1)/2-0.5)
        cd.shift_y += ((y0+y1)/2-0.5)*asp
        f=max((x1-x0)/(1-2*margin), (y1-y0)/(1-2*margin*RX/RY if RX>RY else 1-2*margin))
        if cd.type=='ORTHO': cd.ortho_scale*=f
        else: cd.lens/=f
        cd.shift_x/=f; cd.shift_y/=f
        print('AF',round(x0,3),round(x1,3),round(y0,3),round(y1,3),round(f,3),cd.lens)
def section_cut(objs, center, rotz=0):
    """Quarter cutaway: remove the 0..90 deg wedge facing the camera (x>0,y<0 in local frame)."""
    bpy.ops.mesh.primitive_cube_add(size=2, location=(center[0]-1.0, center[1]-1.0, 1.0))
    cutter=bpy.context.object; cutter.name='cutter'; cutter.rotation_euler=(0,0,math.radians(rotz))
    cutter.hide_render=True; cutter.display_type='WIRE'
    for o in objs:
        m=o.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.object=cutter; m.solver='EXACT'
        o.modifiers.move(len(o.modifiers)-1,0)
    return cutter

# ---------------------------------------------------------------- plan assemblies
def hose_between(name, a, b, sag=0.08, up=0.0, mid=None):
    a=Vector(a); b=Vector(b)
    m=mid or (a+b)/2+Vector((0,0,-sag+up))
    pts=[a, a+(m-a)*0.35+Vector((0,0,0)), m, b+(m-b)*0.35, b]
    return tube_curve(name, pts, 0.0075, 'hose')
def plan_fromscratch(ox=0, view='iso', with_floorstuff=True):
    root,P=kettle_fromscratch(ox,0,view)
    bpy.context.view_layer.update()
    if view!='exploded':
        pr=pump((ox+0.50, -0.22, 0.056), rotz=150)
        bpy.context.view_layer.update()
        tap_barb=world(root,((K_D/2+86)*MM,0,TAP_Z*MM))
        inlet=world(pr,(0.181,0,0)); outlet=world(pr,(0.137,0,0.110))
        hose_between('h_in', tap_barb, inlet, sag=0.02)
        ret=world(root,(0.0,-0.06,(K_H+60)*MM))
        tube_curve('h_ret',[outlet, outlet+Vector((0,0,0.12)), Vector((ox+0.08,-0.30,0.46)), Vector((ox+0.02,-0.10,0.46)), ret+Vector((0,0,0.04))],0.0075,'hose')
        enc=enclosure((ox-0.62,-0.30,0.0), rotz=0, name='enc_fs')
        bpy.context.view_layer.update()
        # cables: element + pump from glands
        G=[world(enc,(x*MM,-0.02,0.022)) for x in (40,90,140,205)]
        el_out=world(root,((K_D/2+125)*MM*math.cos(math.radians(EL_ANG)), (K_D/2+125)*MM*math.sin(math.radians(EL_ANG)), EL_Z*MM))
        el_nut=world(root,((K_D/2+60)*MM*math.cos(math.radians(EL_ANG)), (K_D/2+60)*MM*math.sin(math.radians(EL_ANG)), EL_Z*MM))
        fy=0.006
        # mains (G1) leaves to the left
        tube_curve('c_mains',[G[0], G[0]+Vector((0,-0.05,-0.01)), Vector((G[0].x-0.03,G[0].y-0.12,fy)), Vector((G[0].x-0.5,G[0].y-0.16,fy))],0.0050,'cable')
        # pump (G2) runs in front, element (G3) behind it — no crossings
        py=-0.56; ey=-0.47
        pb=world(pr,(-0.005,0,0.0))
        tube_curve('c_pump',[G[1], G[1]+Vector((0,-0.05,-0.012)), Vector((G[1].x+0.01,py+0.06,fy)), Vector((G[1].x+0.12,py,fy)), Vector((pb.x-0.08,py,fy)), Vector((pb.x,pb.y-0.06,0.03)), pb],0.0045,'cable')
        tube_curve('c_el',[G[2], G[2]+Vector((0,-0.05,-0.012)), Vector((G[2].x+0.01,ey+0.06,fy)), Vector((G[2].x+0.12,ey,fy)), Vector((el_out.x-0.16,ey,fy)), Vector((el_out.x,el_out.y-0.06,0.02)), el_out],0.0055,'cable')
        tube_curve('c_el2',[el_out, el_nut],0.0055,'cable')
        # sensor lead (G4): from the thermowell head, over the rim, down the wall, along the floor
        tw=world(root,(TW_R*MM,0,(K_H+330)*MM-0.01))
        a=math.radians(-165); Rk=(K_D/2+8)*MM
        W=lambda r,z: world(root,(r*math.cos(a),r*math.sin(a),z))
        tube_curve('c_ds',[tw, tw+Vector((-0.04,-0.02,0.03)), W(Rk-0.02,(K_H+60)*MM), W(Rk,(K_H-10)*MM), W(Rk,0.15), W(Rk,0.015),
                           W(Rk+0.05,-0.006+0.006), Vector((G[3].x+0.06,G[3].y-0.10,fy)), G[3]+Vector((0.0,-0.04,-0.016)), G[3]],0.0025,'cable_grey')
    return root,P
def plan_digiboil(ox=0, view='iso', comfortable=False):
    root,P=kettle_digiboil(ox,0,view)
    bpy.context.view_layer.update()
    if view=='exploded': return root,P
    if comfortable:
        pr=pump((ox+0.34,-0.42,0.056), rotz=200); bpy.context.view_layer.update()
        ta=math.radians(38); tap=world(root,((DG_D/2+86)*MM*math.cos(ta),(DG_D/2+86)*MM*math.sin(ta),0.02))
        inlet=world(pr,(0.181,0,0)); outlet=world(pr,(0.137,0,0.110))
        hose_between('h_in', tap+Vector((0.01,0,0)), inlet, sag=0.03)
        # CFC beside pump
        cx,cy=ox+0.62,-0.10
        helix('cfc', 0.105, 0.026, 8, 0.03, 0.0105, 'red_hose', center=(cx,cy))
        cfc_in=Vector((cx+0.105,cy,0.03)); cfc_out=Vector((cx+0.105,cy,0.03+0.026*8))
        tube_curve('h_cfc_in',[outlet, outlet+Vector((0,0,0.10)), cfc_out+Vector((-0.05,0,0.12)), cfc_out+Vector((0,0,0.02)), cfc_out],0.0075,'hose')
        tube_curve('h_cfc_ret',[cfc_in, cfc_in+Vector((0.06,0,0)), Vector((cx+0.22,cy+0.2,0.30)), world(root,(0.0,-0.05,(DG_H+100)*MM)), world(root,(0.0,-0.02,(DG_H+30)*MM))],0.0075,'hose')
        # water lines (garden hose, green-grey)
        tube_curve('w_in',[Vector((cx+0.06,cy-0.09,0.25)), Vector((cx+0.12,cy-0.25,0.20)), Vector((cx+0.20,cy-0.45,0.01))],0.007,'cable_grey')
        tag('cfc', Vector((cx,cy,0.15)), 'Red Reaper counterflow chiller')
        enc=enclosure((ox-0.66,-0.32,0.0), name='enc_cf')
        bpy.context.view_layer.update()
        G=[world(enc,(x*MM,-0.02,0.022)) for x in (40,90,140,205)]; fy=0.006
        tube_curve('c_mains',[G[0], G[0]+Vector((0,-0.05,-0.01)), Vector((G[0].x-0.03,G[0].y-0.12,fy)), Vector((G[0].x-0.5,G[0].y-0.16,fy))],0.0050,'cable')
        pb=world(pr,(-0.005,0,0.0)); py=-0.56; ey=-0.46
        tube_curve('c_pump',[G[1], G[1]+Vector((0,-0.05,-0.012)), Vector((G[1].x+0.01,py+0.06,fy)), Vector((G[1].x+0.12,py,fy)), Vector((pb.x-0.08,py,fy)), Vector((pb.x,pb.y-0.06,0.03)), pb],0.0045,'cable')
        # element feed: DigiBoil base (rear of control panel side), routed under the pot edge
        eb=world(root,((DG_D/2-60)*MM*math.cos(math.radians(-40)),(DG_D/2-60)*MM*math.sin(math.radians(-40)),-0.040))
        tube_curve('c_el',[G[2], G[2]+Vector((0,-0.05,-0.012)), Vector((G[2].x+0.01,ey+0.06,fy)), Vector((G[2].x+0.12,ey,fy)), Vector((eb.x-0.10,ey,fy)), Vector((eb.x,eb.y-0.08,fy)), eb],0.0055,'cable')
        tw=world(root,(0.09,0.0,(DG_H+20)*MM))
        tube_curve('c_ds',[G[3], G[3]+Vector((0.02,-0.03,0.05)), Vector((G[3].x+0.10,-0.25,0.62)), Vector((tw.x-0.12,tw.y-0.06,tw.z+0.12)), tw+Vector((0,0,0.05)), tw],0.0025,'cable_grey')
    else:
        # lean: copper immersion coil standing beside the kettle, garden-hose fittings
        cx,cy=ox+0.42,-0.22; r=0.13; p=0.022; n=12; z0=0.02; ztop=0.66
        helix('coil', r, p, n, z0, 0.0048, 'copper', center=(cx,cy))
        # inlet riser from bottom turn, straight up inside the coil; outlet from top turn
        tube_curve('riser_in',[Vector((cx+r,cy,z0)),Vector((cx+r*0.55,cy,z0+0.01)),Vector((cx+0.03,cy,z0+0.05)),Vector((cx+0.03,cy,0.35)),Vector((cx+0.03,cy,ztop-0.03)),Vector((cx+0.05,cy,ztop)),Vector((cx+0.12,cy,ztop))],0.0048,'copper',res=32)
        zt=z0+p*n
        tube_curve('riser_out',[Vector((cx+r,cy,zt)),Vector((cx+r*0.7,cy-0.02,zt+0.03)),Vector((cx-0.03,cy,zt+0.06)),Vector((cx-0.03,cy,0.45)),Vector((cx-0.03,cy,ztop-0.03)),Vector((cx-0.05,cy,ztop)),Vector((cx-0.12,cy,ztop))],0.0048,'copper',res=32)
        for x in (cx+0.12, cx-0.12):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.0095,depth=0.03,location=(x+(0.015 if x>cx else -0.015),cy,ztop),rotation=(0,math.pi/2,0)); o=bpy.context.object; o.data.materials.append(gm('brass'))
        tag('coil', Vector((cx,cy,0.15)), 'Copper immersion chiller ~10 m')
    return root,P

def setup_render(samples, transparent=False):
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=samples
    sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.02; sc.cycles.blur_glossy=1.0; sc.cycles.sample_clamp_indirect=6.0; sc.cycles.transparent_max_bounces=24; sc.cycles.max_bounces=8
    sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=-0.3; sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.film_transparent=transparent; sc.render.threads_mode='FIXED'; sc.render.threads=8
    sc.render.image_settings.file_format='PNG'

def export_labels(path, cam):
    out={}
    bpy.context.view_layer.update()
    for k,(o,txt) in LABELS.items():
        if isinstance(o,Vector): p=o
        elif o.type=='EMPTY': p=o.matrix_world.translation
        else:
            bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
            p=sum(bb,Vector())/8
        v=world_to_camera_view(sc,cam,p)
        out[k]=dict(text=txt, x=v.x*RX, y=(1-v.y)*RY)
    json.dump(out,open(path,'w'),indent=1)

# ---------------------------------------------------------------- main
plan, view = A['plan'], A['view']
if plan=='from-scratch':
    if view=='section': root,P=kettle_fromscratch(0,0,'iso')
    else: root,P=plan_fromscratch(0,view)
    if view=='section':
        objs=[P['body'],P['lid'],P['pipe'],P['top'],P['fb']]
        section_cut(objs,(0,0,0))
        # wort + grain bed
        bpy.ops.mesh.primitive_cylinder_add(radius=0.172, depth=0.27, location=(0,0,0.006+0.135+0.002)); w=bpy.context.object; w.data.materials.append(gm('wort'))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.159, depth=0.165, location=(0,0,0.006+0.092+0.0825)); g=bpy.context.object; g.data.materials.append(gm('grain'))
        section_cut([w,g],(0,0,0))
    floor_and_lights((0,0,0))
    tgt=(-0.12,-0.05,0.32) if view!='exploded' else (0,0,0.42)
    cam=camera(tgt, dist=6.0, elev=24 if view!='section' else 26, azim=-40 if view!='section' else -45, ortho=None, lens=105 if view=='iso' else (85 if view=='exploded' else 120))
elif plan in ('lean','comfortable'):
    root,P=plan_digiboil(0,view,comfortable=(plan=='comfortable'))
    floor_and_lights((0,0,0))
    if view=='section':
        section_cut([P['body'],P['lid'],P['pipe']],(0,0,0))
    tgt=(-0.10,-0.08,0.36) if plan=='comfortable' else (0.10,-0.05,0.36)
    if view=='exploded': tgt=(0,0,0.55)
    cam=camera(tgt, dist=6.0, elev=24, azim=-38, lens=100 if view=='iso' else 80)
elif plan=='hero':
    plan_digiboil(-1.25,'iso',comfortable=False)
    plan_digiboil(0.15,'iso',comfortable=True)
    plan_fromscratch(1.65,'iso')
    floor_and_lights((0.2,0,0), size=10, strength=1.6)
    cam=camera((0.25,-0.1,0.36), dist=9.0, elev=20, azim=-14, lens=62)
elif plan=='enclosure':
    enc=enclosure((0,0,0), lid_open=False, lid_on=False, name='enc_open')
    floor_and_lights((0.12,0.08,0), size=3, strength=0.35)
    cam=camera((0.12,0.08,0.03), dist=1.6, elev=52, azim=-28, lens=70)
    tag('ssr',Vector((0.006,0.07,0.06)),'40 A SSR (wall-mounted)'); tag('hs',Vector((-0.03,0.08,0.04)),'KHS-1B heatsink, outside')
    tag('mcb',Vector((0.034,0.133,0.08)),'2P 16 A MCB on DIN'); tag('pe',Vector((0.105,0.124,0.02)),'PE bar')
    tag('pcb',Vector((0.175,0.08,0.014)),'Controller PCB 100 × 80'); tag('esp',Vector((0.195,0.06,0.024)),'D1 Mini ESP32')
    tag('psu',Vector((0.154,0.096,0.03)),'LH05 5 V PSU'); tag('relay',Vector((0.19,0.096,0.03)),'Pump relay')
    tag('glands',Vector((0.09,0.0,0.022)),'M20 glands (G1-G4)')
    LABELS.pop('enclosure',None)
setup_render(int(A['samples']))
autoframe(sc.camera, margin=float(A.get('margin','0.06')))
sc.render.filepath=A['out']
if A['labels']: export_labels(A['labels'], sc.camera)
bpy.ops.render.render(write_still=True)
print('WROTE', A['out'])
