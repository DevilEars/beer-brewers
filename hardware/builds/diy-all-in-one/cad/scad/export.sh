#!/bin/bash
# Export every part to STL (run from cad/). Parallel.
cd "$(dirname "$0")"
parts="kettle_body kettle_handles kettle_lid ball_valve element_nut element_loop thermowell malt_pipe_wall malt_handle top_plate false_bottom legs digiboil digi_panel digi_feet digi_handles digi_lid digi_pipe digi_pipe_handle pump_motor pump_head enc_base enc_lid gland din_rail mcb pe_bar ssr heatsink pcb psu esp32 relay tblock3 fuse_holder"
for p in $parts; do openscad -q -D "part=\"$p\"" -o ../stl/$p.stl rig.scad > ../stl/$p.log 2>&1 & done
wait; ls ../stl/*.stl | wc -l
