# Electronics engineer review pack

This folder is a one-pass review pack for the DIY all-in-one **brewing** rig in [DevilEars/beer-brewers](https://github.com/DevilEars/beer-brewers). Please review the mains and low-voltage design of the brewing controller and wiring, then answer the questions below.

This is a rev-0 design for review. It is not validated hardware. Nothing here has been built, measured, safety-tested or certified. The from-scratch control PCB is a concept only: no board has been laid out, fabricated or powered. Finding and contacting the reviewing engineer is outside this pack.

The pack covers two related designs:

- **Comfortable plan:** a 35 L DigiBoil kettle, 2400 W element switched by a 40 A SSR, 25 W pump on a 5 V opto relay board, and Brautomat32 on a D1 Mini ESP32.
- **From-scratch plan:** a fabricated 35 L vessel, 2200 W weldless element, and a custom ESP32 control PCB that is intended to run Brautomat32 with the same pin use as the official Brautomat board.

## Files in this pack

| File | What it is |
|---|---|
| [comfortable-wiring.pdf](comfortable-wiring.pdf) | KiCad 9 wiring schematic for the comfortable plan (PDF export of `../cad/kicad/comfortable-wiring/`) |
| [brewrig-controller.pdf](brewrig-controller.pdf) | KiCad 9 schematic for the from-scratch brewing controller (PDF export of `../cad/kicad/brewrig-controller/`) |
| [kicad-bom-comfortable-wiring.csv](kicad-bom-comfortable-wiring.csv) | Component list extracted from the comfortable-wiring schematic |
| [kicad-bom-brewrig-controller.csv](kicad-bom-brewrig-controller.csv) | Component list extracted from the brewrig-controller schematic |
| [mains-safety.md](mains-safety.md) | One-page restatement of the SSR, heatsink, RCD, earthing, fusing, cable, SANS 10142-1 and sign-off points from the plan specs |
| [Controller pinouts](../from-scratch/spec.md#43-pin-map-brautomat32-compatible) | From-scratch `spec.md` pin map and netlist, updated so J5/J6 match the schematic (3V3/CLK/SDO/SDI/CS/GND and 5V/TX/RX/GND) |

Plan bills of materials, with South African supplier links and prices observed on 24 Nov 2026 (Africa/Johannesburg, SAST):

- [Lean BOM](../lean/bom.csv) and [lean spec](../lean/spec.md)
- [Comfortable BOM](../comfortable/bom.csv) and [comfortable spec](../comfortable/spec.md)
- [From-scratch BOM](../from-scratch/bom.csv) and [from-scratch spec](../from-scratch/spec.md)

KiCad 9 source projects live in [`../cad/kicad/`](../cad/kicad/). The PDFs in this folder are the exports already produced from those schematics with `kicad-cli sch export pdf`. The controller pinouts in the from-scratch spec were a documentation-only fix; the schematics were not changed.

## Questions

Please answer these specifically. A short yes/no with a correction is enough where the design is wrong.

1. **SSR sizing and derating.** Is a 40 A SSR (from-scratch: KSI240D40-L) appropriately derated for 2400 W ≈ 10.4 A, or 2200 W ≈ 9.6 A, at 230 V inside this enclosure? The specs estimate roughly 12 W of heat at about 10 A. Should the rating, mounting or derating change?

2. **Heatsinking and temperature.** The from-scratch layout puts the SSR inside the box and the heatsink outside through a gasketed cut-out of about 46 × 60 mm. The comfortable kit heatsink is about 81 mm tall in a 90 mm-deep box, described as tight. The from-scratch test plan aims for the heatsink to stay below about 70 °C after a 30-minute boil. Is that limit and thermal arrangement acceptable against the KSI datasheet?

3. **RCD choice.** Is an in-line 16 A / 30 mA RCD (RS PRO, 2-pole, 30 ms trip, IP66, for 7.5–10 mm cable), terminated with a SANS 164-1 plug and lead, a sound extra layer on top of the distribution-board ≤ 30 mA earth-leakage device? Any change to type, rating or installation?

4. **Pump supply and switching.** The comfortable plan switches a 25 W pump (about 1.1 A if the pump page is accurate) with a 5 V opto relay board driven from a 3.3 V ESP32 GPIO, which has not been confirmed to trigger that board. The from-scratch plan uses a CLZ5S 5 V relay (coil about 89 mA) with a T1A fuse on the pump live, and keeps protective earth off the PCB. Is either arrangement unsound?

5. **ESP32 pin choices and boot-strap pins.** Proposed assignments are D5 for the SSR, D0 for the pump and D8 for the buzzer, set in the Brautomat32 web UI. The specs ask to confirm which ESP32 GPIOs sit behind those D-labels on the D1 Mini, and that none is a strapping pin (GPIO 0, 2, 5, 12 or 15) that could switch an output or block boot. The 10 kΩ pull-downs are meant to hold outputs off during reset. Does this need to change?

6. **Sensor wiring.** The DS18B20 is on J4 as 3V3 / DATA / GND, with a 4.7 kΩ pull-up to 3.3 V on D3, as on the official Brautomat board. The optional MAX31865 breakout is on J5 as 3V3 / CLK / SDO / SDI / CS / GND, powered from the module's 3.3 V rail. Any issue with supply, pin choice, cable or grounding?

7. **Enclosure IP rating.** The chosen box is IP65 polycarbonate, 240 × 160 × 90 mm (ENL241610P). The from-scratch SSR heatsink cut-out is called out as changing that IP rating. An optional fan would also need a vent. Is the resulting arrangement acceptable for a wet brew area, or should the cut-out, glands or cooling change?

8. **Creepage and clearance.** The from-scratch PCB targets a routed slot at least 2 mm wide between mains and low-voltage copper, and ≥ 8 mm creepage and clearance for reinforced insulation at 230 V, to be checked against a standard such as IEC 60335-1 or IEC 62368-1. PE stays off the board. Is 8 mm enough, and is the zone split correct?

9. **Fusing.** From-scratch uses F1 (T1A) on the LH05-10B05 5 V 1 A mains input, F2 (T1A) on the pump live, a 430 V MOV (ZOV10D431K) across L–N after F1, and an in-box 16 A 2-pole MCB. Are the fuse type and ratings, the MOV, and the MCB choice appropriate?

10. **Cable ratings.** The specs expect at least 1.5 mm² for the element circuit, leave flex, ferrules, glands and terminations to the electrician, and note that the chosen RCD is for 7.5–10 mm cable. What minimum conductor size and cable rating would you require for the 2400 W or 2200 W element circuit and the 25 W pump?
