// 2D projections for dimensioned drawings. openscad -D 'v="kettle_front"' -o out.svg drawing.scad
use <rig.scad>
include <params.scad>
v = "kettle_front";
module front() rotate([-90,0,0]) children();          // view from -Y, Z up
module sect()  projection(cut=true) rotate([-90,0,0]) children();   // cut on XZ plane (y=0)
// kettle
if(v=="kettle_front") projection() front() kettle_body();
if(v=="kettle_handles_front") projection() front() kettle_handles();
if(v=="kettle_tap_front") projection() front() rotate([0,0,tap_angle]) translate([kettle_D/2,0,tap_z]) ball_valve();
if(v=="kettle_el_front") projection() front() rotate([0,0,element_angle]) translate([kettle_D/2,0,element_z]) element();
if(v=="kettle_section") sect() kettle_body();
if(v=="kettle_lid_section") sect() translate([0,0,kettle_H+2]) kettle_lid();
if(v=="kettle_top") projection() kettle_body();
// malt pipe (in kettle coordinates, pipe bottom at pipe_floor_z)
if(v=="pipe_section") sect() translate([0,0,pipe_floor_z]) malt_pipe_wall();
if(v=="pipe_front") projection() front() translate([0,0,pipe_floor_z]) malt_pipe_wall();
if(v=="pipe_handle_front") projection() front() translate([0,0,pipe_floor_z]) malt_handle();
if(v=="fb_section") sect() translate([0,0,pipe_floor_z]) false_bottom();
if(v=="top_section") sect() translate([0,0,pipe_floor_z+170]) disc(top_plate_D,1.2);
if(v=="legs_front") projection() front() legs();
// enclosure (top view = plan, front = gland face)
if(v=="enc_top") projection() enc_base();
if(v=="enc_front") projection() front() enc_base();
if(v=="enc_glands_front") projection() front() for(x=[40,90,140,205]) translate([x,0,22]) gland();
