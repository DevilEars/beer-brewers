"""Comfortable plan — wiring schematic (DigiBoil element via SSR, pump via relay board, Brautomat32)."""
import ksch, brewrig_symbols
P='passive'
S=ksch.Sheet('comfortable-wiring','Comfortable plan - mains + control wiring (DigiBoil + Brautomat32)', comments=(
 'DESIGN FOR REVIEW - registered electrician terminates, bonds and signs off',
 'SANS 10142-1; CoC if premises wiring changes; RCD 30 mA on every heat',
 'PE bonds: enclosure, kettle body, element boss, pump. Never bypass the RCD',
 'Brautomat32 (MIT): D3 DS18B20 + 4k7; SSR + pump GPIOs set in the web UI'))
brewrig_symbols.add_all(S)
S.add_custom('brewrig:D1_Mini_ESP32_C', ksch.box_symbol('brewrig:D1_Mini_ESP32_C','A','D1 Mini ESP32 + Brautomat32',
    left=[('1','5V','power_in'),('2','3V3','power_out'),('',None,None),('3','GND','power_in')],
    right=[('10','D0','bidirectional'),('',None,None),('13','D3','bidirectional'),('',None,None),('14','D5','bidirectional')], w=22.86,
    desc='D1 Mini ESP32 running Brautomat32; only used pins drawn'))
S.add_custom('brewrig:SSR_40A', ksch.box_symbol('brewrig:SSR_40A','SSR','40 A SSR on heatsink (3-32 VDC in)',
    left=[('3','+IN',P),('4','-IN',P)], right=[('1','1/L1',P),('2','2/T1',P)], w=20.32,
    desc='Zero-cross DC-AC SSR, 40 A, on heatsink with thermal compound'))
S.add_custom('brewrig:PSU_USB_5V3A', ksch.box_symbol('brewrig:PSU_USB_5V3A','U','5 V 3 A USB-C PSU (class II)',
    left=[('1','L',P),('2','N',P)], right=[('3','+5V','power_out'),('4','0V','power_out')], w=17.78,
    desc='Plug-in 5 V 3 A supply feeding the D1 Mini; fed from the protected side'))

S.text('MAINS 230 V AC  -  supply, protection, loads', 22, 31, 2.2, True)
S.rect(18, 26, 405, 128)
y0=60.96
S.place('P1','brewrig:Plug_SANS164', 40.64, y0+2.54, value='SANS 164-1 plug 16 A')
S.text('Wall socket circuit:\nDB MCB + earth leakage\n<= 30 mA (existing)', 22, 84, 1.4)
S.place('RCD1','brewrig:RCD_2P', 83.82, y0+2.54, value='RS in-line RCD 16 A / 30 mA')
S.place('Q1','brewrig:MCB_2P', 121.92, y0+1.27, value='2P MCB 16 A (isolator)')
def link(a,pa,b,pb):
    x1,y1,_=S.pin_xy(a,pa); x2,y2,_=S.pin_xy(b,pb)
    if abs(y1-y2)<0.01: S.wire(x1,y1,x2,y2)
    else:
        mx=round(((x1+x2)/2)/1.27)*1.27; S.wire(x1,y1,mx,y1); S.wire(mx,y1,mx,y2); S.wire(mx,y2,x2,y2)
link('P1','1','RCD1','1'); link('P1','2','RCD1','3')
S.conn('P1','3','PE'); S.conn('RCD1','5','PE'); S.conn('RCD1','6','PE')
link('RCD1','2','Q1','1'); link('RCD1','4','Q1','3')
S.conn('Q1','2','L_PROT'); S.conn('Q1','4','N_PROT')
# PE flag + bus note
S.place('#FLG01','power:PWR_FLAG', 147.32, 99.06, valpos=(147.32, 94.0)); S.power('PE', 147.32, 99.06, (0,1))
S.text('PE bar in enclosure\n(all PE symbols are\none bonded conductor)', 156, 96, 1.4)
# loads row
S.place('U1','brewrig:PSU_USB_5V3A', 185.42, 63.5, valpos=(185.42-6, 63.5+7.62))
S.conn('U1','1','L_PROT'); S.conn('U1','2','N_PROT'); S.conn('U1','3','+5V'); S.conn('U1','4','GND')
S.place('SSR1','brewrig:SSR_40A', 241.3, 63.5, valpos=(241.3+10.16, 63.5+7.62))
S.conn('SSR1','3','SSR_IN'); S.conn('SSR1','4','GND'); S.conn('SSR1','1','L_PROT'); S.conn('SSR1','2','ELEMENT_L')
S.place('HTR1','Device:Heater', 236.22, 96.52, value='DigiBoil element 2400 W')
S.conn('HTR1','1','ELEMENT_L'); S.conn('HTR1','2','N_PROT')
S.place('MH1','Mechanical:MountingHole_Pad', 271.78, 96.52, value='Kettle body + element boss', fp='')
S.conn('MH1','1','PE')
S.place('K1','brewrig:Relay_Module_1ch', 327.66, 63.5, value='1-ch 5 V opto relay board')
S.conn('K1','1','+5V'); S.conn('K1','2','PUMP_IN'); S.conn('K1','3','GND'); S.conn('K1','4','L_PROT'); S.conn('K1','5','PUMP_L'); S.nc('K1','6')
S.place('M1','Motor:Motor_AC', 335.28, 96.52, value='Pump 25 W')
S.conn('M1','1','PUMP_L'); S.conn('M1','2','N_PROT')
S.place('MH2','Mechanical:MountingHole_Pad', 365.76, 96.52, value='Pump body', fp='')
S.conn('MH2','1','PE')
S.place('MH3','Mechanical:MountingHole_Pad', 391.16, 96.52, value='Enclosure / glands', fp='')
S.conn('MH3','1','PE')

S.text('LOW VOLTAGE 5 V / 3.3 V  -  Brautomat32 controller', 22, 141, 2.2, True)
S.rect(18, 136, 232, 230)
S.place('A1','brewrig:D1_Mini_ESP32_C', 91.44, 185.42, valpos=(91.44+10.16, 185.42+11))
S.conn('A1','1','+5V'); S.conn('A1','2','+3V3', bend=10.16, rise=7.62); S.conn('A1','3','GND')
S.conn('A1','10','PUMP_IN'); S.conn('A1','13','OW_DATA'); S.conn('A1','14','SSR_IN')
S.place('R1','Device:R', 160.02, 180.34, value='4k7 pull-up')
S.conn('R1','1','+3V3'); S.conn('R1','2','OW_DATA')
S.place('U2','Sensor_Temperature:DS18B20', 195.58, 185.42, value='DS18B20 in thermowell', valpos=(195.58+14, 185.42+6))
S.conn('U2','3','+3V3'); S.conn('U2','1','GND'); S.conn('U2','2','OW_DATA')
S.text('GPIO choice (Brautomat32 web UI):\n D5 -> "PIN white [Relay]" (element SSR)\n D0 -> pump actuator\n D3 -> DS18B20 (official board, 4k7 to 3V3)\nCheck the 3.3 V GPIO trips the SSR and relay\nboard before first heat.', 24, 210, 1.4)

S.text('SAFETY - read with spec.md section "Earthing, water, SSR, enclosure"', 240, 141, 2.0, True)
S.text('1. Plug into a socket circuit with an RCD / earth leakage <= 30 mA; the in-line\n   RCD is a second layer, not a substitute.\n2. Every exposed metal part (kettle, element boss, pump, box, gland plate) is\n   bonded to PE with green/yellow conductor at the PE bar.\n3. SSRs fail SHORT: the MCB/isolator must be reachable to cut heat.\n4. Fuse/MCB rating and flex size are set by the electrician for 2.4 kW (~10.4 A).\n5. Registered electrician terminates, tests (continuity, IR, RCD trip) and signs\n   off before the first powered heat (SANS 10142-1; CoC where premises wiring\n   changes).', 240, 162, 1.4)
S.save('comfortable-wiring/comfortable-wiring.kicad_sch'); S.save_lib('comfortable-wiring/brewrig.kicad_sym')
