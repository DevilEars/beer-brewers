// DIY all-in-one brewing rig — shared parameters (mm)
// Shop figures where known (Beyond Brewing, read 24 Nov 2026); others marked APPROX.
$fn = 128;

// From-scratch kettle: Beyond Brewing 35 L brew kettle, "35cm diameter, 35cm height"
kettle_D      = 350;   // outside diameter (shop figure)
kettle_H      = 350;   // height (shop figure)
kettle_wall   = 1.2;   // APPROX, measure
kettle_base_t = 6;     // capsule base, APPROX
lid_rise      = 22;    // APPROX
tap_z         = 40;    // centre of supplied 1/2 in tap, APPROX (measure)
tap_angle     = 0;     // degrees around Z
element_z     = 50;    // design target, element centre above floor
element_angle = -120;
element_len   = 300;   // KegLand KL03506: protrudes 300 mm
element_hole  = 32;    // KL03506: 32 mm hole
thermowell_L  = 600;   // Beyond Brewing 60 cm thermowell
thermowell_D  = 8;
thermowell_r  = 95;    // radial position of lid hole

// Fabricated malt pipe (from-scratch)
pipe_OD       = 322;
pipe_H        = 240;
pipe_t        = 1.0;
pipe_floor_z  = 90;    // false bottom height above kettle floor
fb_D          = 320;   // bought 320 mm false bottom
top_plate_D   = 316;
leg_D         = 8;     // M8 A2 threaded rod
leg_L         = 110;
perf_hole     = 2;     // 2 mm holes
perf_pitch    = 4;     // APPROX, supplier to confirm

// DigiBoil 35 L (lean + comfortable) — APPROX proportions; shop gives only packed size 38x38x65 cm
digi_D        = 330;
digi_H        = 520;
digi_pipe_OD  = 298;   // DigiMash "internal 11.75 in W", APPROX
digi_pipe_H   = 380;   // APPROX

// IP65 enclosure — Communica ENL241610P 240 x 160 x 90
enc_L = 240; enc_W = 160; enc_H = 90; enc_t = 3; enc_r = 8;
