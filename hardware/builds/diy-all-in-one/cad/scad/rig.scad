// Parametric parts for the DIY all-in-one plans. Export one part:
//   openscad -D 'part="kettle_body"' -o kettle_body.stl rig.scad
include <params.scad>
part = "kettle_body";

module tube(od, id, h) difference(){ cylinder(d=od,h=h); translate([0,0,-0.1]) cylinder(d=id,h=h+0.2); }
module hex(af, h) cylinder(d=af/cos(30), h=h, $fn=6);

// ---------- from-scratch kettle ----------
module kettle_body(D=kettle_D,H=kettle_H){
  difference(){
    union(){
      tube(D, D-2*kettle_wall, H);
      cylinder(d=D-2*kettle_wall+0.2, h=kettle_wall);
      translate([0,0,-kettle_base_t]) cylinder(d1=D-60,d2=D-40,h=kettle_base_t); // capsule base
      translate([0,0,H]) rotate_extrude() translate([D/2,0]) circle(r=3,$fn=32);  // rolled rim
    }
    // element port, tap port
    rotate([0,0,element_angle]) translate([D/2,0,element_z]) rotate([0,90,0]) cylinder(d=element_hole,h=20,center=true);
    rotate([0,0,tap_angle]) translate([D/2,0,tap_z]) rotate([0,90,0]) cylinder(d=21,h=20,center=true);
  }
}
module kettle_handles(D=kettle_D,z=kettle_H-55){
  for(a=[90,270]) rotate([0,0,a]) translate([D/2,0,z]) {
    for(s=[-1,1]) translate([0,s*45,0]) rotate([0,90,0]) cylinder(d=14,h=10,$fn=32); // rivet plates
    hull(){ for(s=[-1,1]) translate([30,s*45,0]) sphere(d=10,$fn=24); }
    for(s=[-1,1]) hull(){ translate([5,s*45,0]) sphere(d=10,$fn=24); translate([30,s*45,0]) sphere(d=10,$fn=24);}
  }
}
module kettle_lid(D=kettle_D){
  difference(){
    union(){
      translate([0,0,0]) cylinder(d=D+6,h=4);
      translate([0,0,4]) scale([1,1,lid_rise/(D/2)]) difference(){ sphere(d=D); translate([0,0,-D]) cube(2*D,center=true);}  
    }
    translate([thermowell_r,0,-1]) cylinder(d=thermowell_D+0.5,h=80,$fn=32);
  }
  translate([0,0,4+lid_rise-2]) { cylinder(d=36,h=6); translate([0,0,6]) hull(){ for(s=[-1,1]) translate([s*28,0,8]) sphere(d=14,$fn=32); } translate([0,0,6]) for(s=[-1,1]) translate([s*14,0,0]) cylinder(d=10,h=10,$fn=24); }
}
module ball_valve(){ // 1/2 in weldless tap + 13 mm barb, along +X
  rotate([0,90,0]) {
    cylinder(d=30,h=6,$fn=6);                    // lock nut
    translate([0,0,6]) cylinder(d=28,h=14,$fn=48);
    translate([0,0,20]) hex(30,8);
    translate([0,0,28]) sphere(d=34,$fn=48);
    translate([0,0,40]) hex(30,8);
    translate([0,0,48]) cylinder(d=16,h=10,$fn=32);
    translate([0,0,58]) for(i=[0:3]) translate([0,0,i*7]) cylinder(d1=15,d2=11,h=7,$fn=32); // barb
  }
  translate([28,0,17]) cylinder(d=10,h=10,$fn=24);
  translate([28,0,27]) rotate([0,0,0]) hull(){ translate([0,0,0]) sphere(d=10,$fn=20); translate([0,80,4]) sphere(d=10,$fn=20);} // lever
}
module element(){ // weldless 2.2 kW, along -X from wall (inside) and nut outside
  // outside nut + boot
  rotate([0,90,0]) { hex(46,14); translate([0,0,14]) cylinder(d=42,h=55,$fn=64); translate([0,0,69]) cylinder(d1=42,d2=20,h=12,$fn=64); translate([0,0,81]) cylinder(d=9,h=40,$fn=24);}
}
module element_loop(){ // inside, pointing -X
  for(s=[-1,1]) translate([0,s*14,0]) rotate([0,-90,0]) cylinder(d=9.5,h=element_len-14,$fn=32);
  translate([-(element_len-14),0,0]) rotate([90,0,0]) rotate_extrude(angle=180,$fn=48) translate([14,0]) circle(d=9.5,$fn=24);
  rotate([0,-90,0]) cylinder(d=40,h=4,$fn=64); // inner washer
}
module thermowell(){ cylinder(d=thermowell_D,h=thermowell_L,$fn=32); translate([0,0,thermowell_L-30]) hex(16,10); translate([0,0,thermowell_L-20]) cylinder(d=12,h=18,$fn=32); }

// ---------- malt pipe ----------
module malt_pipe_wall(OD=pipe_OD,H=pipe_H){
  tube(OD, OD-2*pipe_t, H);
  // seam overlap strip
  rotate([0,0,30]) translate([OD/2-0.2,-12.5,0]) cube([1.2,25,H]);
  // rivet heads
  rotate([0,0,30]) for(z=[20:40:H-10]) for(y=[-6,6]) translate([OD/2+1,y,z]) sphere(d=8,$fn=16);
  // handle
  for(a=[90,270]) rotate([0,0,a]) translate([OD/2-14,0,H-12]) rotate([0,90,0]) cylinder(d=10,h=3,$fn=24);
}
module malt_handle(OD=pipe_OD,H=pipe_H){
  r=OD/2-12;
  translate([0,0,H-12]) rotate([90,0,90]) rotate_extrude(angle=180,$fn=96) translate([r,0]) circle(d=6,$fn=16);
}
module disc(D,t=1.2) cylinder(d=D,h=t);
module false_bottom(){ disc(fb_D,1.5); translate([0,0,-25]) for(a=[0:120:240]) rotate([0,0,a]) translate([fb_D/2-30,0,0]) cylinder(d=10,h=25,$fn=24); }
module legs(){ for(a=[0:120:240]) rotate([0,0,a+60]) translate([pipe_OD/2-6,0,0]) { cylinder(d=leg_D,h=leg_L,$fn=24); translate([0,0,leg_L-14]) hex(13,6.5); sphere(d=13,$fn=24);} }

// ---------- DigiBoil (lean + comfortable), APPROX ----------
module digiboil(){
  tube(digi_D, digi_D-2.4, digi_H); cylinder(d=digi_D-1,h=2);
  translate([0,0,digi_H]) rotate_extrude() translate([digi_D/2,0]) circle(r=3,$fn=32);
  translate([0,0,-40]) cylinder(d=digi_D-6,h=40);                         // base housing
  translate([digi_D/2-34,-70,-34]) cube([40,140,58]);                       // control panel bezel
}
module digi_panel(){ translate([digi_D/2+5.5,-62,-28]) cube([1,124,46]); }    // dark display face
module digi_feet(){ for(a=[45:90:315]) rotate([0,0,a]) translate([digi_D/2-40,0,-48]) cylinder(d=30,h=8); }

// ---------- pump (magnetic drive, APPROX from 24x14x14 cm box) ----------
module pump_motor(){ rotate([0,90,0]) { cylinder(d=92,h=120,$fn=96); translate([0,0,-8]) cylinder(d=80,h=8,$fn=96);} translate([10,-55,-56]) cube([100,110,8]); for(x=[25,95]) translate([x,0,-48]) cube([16,70,10],center=true); }
module pump_head(){ rotate([0,90,0]) translate([0,0,120]) { cylinder(d=84,h=34,$fn=96); translate([0,0,34]) cylinder(d=24,h=12,$fn=48); translate([0,0,46]) for(i=[0:3]) translate([0,0,i*7]) cylinder(d1=15,d2=11,h=7,$fn=32);} translate([137,0,38]) { cylinder(d=24,h=12,$fn=48); translate([0,0,12]) for(i=[0:3]) translate([0,0,i*7]) cylinder(d1=15,d2=11,h=7,$fn=32);} }

// ---------- IP65 enclosure 240x160x90 ----------
module rbox(L,W,H,r) hull(){ for(x=[r,L-r]) for(y=[r,W-r]) translate([x,y,0]) cylinder(r=r,h=H,$fn=48); }
module enc_base(){ difference(){ rbox(enc_L,enc_W,enc_H-18,enc_r); translate([enc_t,enc_t,enc_t]) rbox(enc_L-2*enc_t,enc_W-2*enc_t,enc_H,enc_r-enc_t);
    for(x=[40,90,140,205]) translate([x,-1,22]) rotate([-90,0,0]) cylinder(d=20.5,h=10,$fn=48);   // M20 glands on the bottom face (front)
    translate([-1,45,10]) cube([10,60,46]); } }                                                       // SSR cut-out, left wall
module enc_lid(){ difference(){ rbox(enc_L,enc_W,18,enc_r); translate([enc_t,enc_t,-1]) rbox(enc_L-2*enc_t,enc_W-2*enc_t,16,enc_r-enc_t);} }
module gland(){ rotate([90,0,0]) { hex(24,6); translate([0,0,6]) cylinder(d=22,h=12,$fn=48); translate([0,0,18]) cylinder(d1=22,d2=14,h=8,$fn=48);} }
module din_rail(){ cube([100,35,1.2]); cube([100,5,7.5]); translate([0,30,0]) cube([100,5,7.5]); }
module mcb(){ cube([36,45,70]); translate([10,10,70]) cube([16,14,10]); }
module pe_bar(){ cube([50,12,10]); for(i=[0:4]) translate([5+i*10,6,10]) cylinder(d=5,h=4,$fn=16); }
module ssr(){ cube([45,58,25]); for(p=[[8,8],[37,8],[8,50],[37,50]]) translate([p[0],p[1],25]) cylinder(d=7,h=3,$fn=16); }
module heatsink(){ cube([8,100,80]); for(i=[0:9]) translate([-34,4+i*10,0]) cube([34,3,80]); }
module pcb(){ cube([100,80,1.6]); }
module psu_lh05(){ cube([38,23,18]); }
module esp32_d1(){ cube([39,31,1.6]); translate([6,5,1.6]) cube([25,18,3.2]); }
module relay(){ cube([19,15.5,15.5]); }
module tblock(n){ cube([5.08*n,8,10]); }
module fuse_holder(){ cube([8,22,10]); }

// ---------- dispatcher ----------
if(part=="kettle_body") kettle_body();
if(part=="kettle_handles") kettle_handles();
if(part=="kettle_lid") kettle_lid();
if(part=="ball_valve") ball_valve();
if(part=="element_nut") element();
if(part=="element_loop") element_loop();
if(part=="thermowell") thermowell();
if(part=="malt_pipe_wall") malt_pipe_wall();
if(part=="malt_handle") malt_handle();
if(part=="top_plate") disc(top_plate_D,1.2);
if(part=="false_bottom") false_bottom();
if(part=="legs") legs();
if(part=="digiboil") digiboil();
if(part=="digi_panel") digi_panel();
if(part=="digi_feet") digi_feet();
if(part=="digi_handles") kettle_handles(D=digi_D,z=digi_H-60);
if(part=="digi_lid") kettle_lid(D=digi_D);
if(part=="digi_pipe") malt_pipe_wall(OD=digi_pipe_OD,H=digi_pipe_H);
if(part=="digi_pipe_handle") malt_handle(OD=digi_pipe_OD,H=digi_pipe_H);
if(part=="pump_motor") pump_motor();
if(part=="pump_head") pump_head();
if(part=="enc_base") enc_base();
if(part=="enc_lid") enc_lid();
if(part=="gland") gland();
if(part=="din_rail") din_rail();
if(part=="mcb") mcb();
if(part=="pe_bar") pe_bar();
if(part=="ssr") ssr();
if(part=="heatsink") heatsink();
if(part=="pcb") pcb();
if(part=="psu") psu_lh05();
if(part=="esp32") esp32_d1();
if(part=="relay") relay();
if(part=="tblock3") tblock(3);
if(part=="fuse_holder") fuse_holder();
