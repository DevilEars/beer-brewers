"""From-scratch custom controller PCB — schematic generator (netlist matches from-scratch/spec.md)."""
import ksch, brewrig_symbols
G=2.54
def g(v): return round(v/G)*G
S=ksch.Sheet('brewrig-controller','Brewrig custom controller PCB (from-scratch plan)', comments=(
 'DESIGN FOR REVIEW - registered electrician sign-off (SANS 10142-1)',
 'PE not on PCB: bond enclosure/kettle/element/pump at DIN PE bar',
 'Mains area: >= 6 mm creepage + routed slot to LV copper',
 'Brautomat32 (MIT): D5 SSR, D0 pump, D3 DS18B20, D8 buzzer'))
brewrig_symbols.add_all(S)
S.text('MAINS 230 V AC — input, fusing, 5 V supply', 22, 31, 2.2, True)
S.rect(18, 26, 205, 112)
S.text('PUMP SWITCHING (mains contact)', 214, 31, 2.2, True)
S.rect(210, 26, 310, 112)
# J1 mains in
S.place('J1','Connector:Screw_Terminal_01x03', g(45), g(66), value='MAINS IN L/N/(PE)', fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal')
S.conn('J1','1','AC_L_IN'); S.conn('J1','2','AC_N'); S.nc('J1','3')
S.text('J1.3 PE: unused on PCB —\nPE goes to DIN PE bar', 24, 82, 1.4)
S.place('F1','Device:Fuse', g(80), g(66), value='T1A 5x20 (PF9 holder)', fp='Fuse:Fuseholder_Clip-5x20mm_Littelfuse_111_Inline_P20.00x5.00mm_D1.05mm_Horizontal')
S.conn('F1','1','AC_L_IN'); S.conn('F1','2','AC_L_F1')
S.place('F2','Device:Fuse', g(108), g(66), value='T1A pump', fp='Fuse:Fuseholder_Clip-5x20mm_Littelfuse_111_Inline_P20.00x5.00mm_D1.05mm_Horizontal')
S.conn('F2','1','AC_L_IN'); S.conn('F2','2','PUMP_L_F2')
S.place('RV1','Device:Varistor', g(135), g(66), value='ZOV10D431K', fp='Varistor:RV_Disc_D12mm_W3.9mm_P7.5mm')
S.conn('RV1','1','AC_L_F1'); S.conn('RV1','2','AC_N')
S.place('U1','brewrig:LH05-10B05', g(178), g(66), fp='Converter_ACDC:Converter_ACDC_Hi-Link_HLK-PMxx')
S.conn('U1','1','AC_L_F1',stub=7.62); S.conn('U1','2','AC_N',stub=7.62); S.conn('U1','3','+5V'); S.conn('U1','4','GND')
# pump relay
S.place('K1','Relay:SANYOU_SRD_Form_A', g(240), g(70), value='CLZ5S 5 V', fp='Relay_THT:Relay_SPST_SANYOU_SRD_Series_Form_A')
S.conn('K1','5','+5V'); S.conn('K1','2','K1_COIL_LO'); S.conn('K1','1','PUMP_L_F2'); S.conn('K1','3','PUMP_L_SW')
S.text('K1: verify CLZ5S pinout\nagainst SRD footprint', 214, 104, 1.4)
S.place('D1','Diode:1N4007', g(266), g(98), fp='Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal')
S.conn('D1','1','+5V'); S.conn('D1','2','K1_COIL_LO')
S.place('J2','Connector:Screw_Terminal_01x02', g(290), g(70), value='PUMP OUT L/N', fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal')
S.conn('J2','1','PUMP_L_SW'); S.conn('J2','2','AC_N')

# low-voltage drivers
S.text('LOW VOLTAGE 5 V / 3.3 V — drivers', 22, 124, 2.2, True)
S.rect(18, 119, 250, 207)
def driver(x, gpio, rb, rbv, rp, q, b, coll, load_cb):
    S.place(rb,'Device:R', g(x), g(160), value=rbv, fp='Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
    S.conn(rb,'1',gpio); S.conn(rb,'2',b)
    S.place(rp,'Device:R', g(x+15), g(188), value='10k', fp='Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
    S.conn(rp,'1',b); S.conn(rp,'2','GND')
    S.place(q,'Transistor_BJT:BC337', g(x+38), g(172), fp='Package_TO_SOT_THT:TO-92_Inline')
    S.conn(q,'2',b); S.conn(q,'1',coll); S.conn(q,'3','GND')
    load_cb(g(x+58))
S.text('SSR drive (5 V to SSR input)', 26, 131, 1.6, True)
def ssr_load(x):
    S.place('J3','Connector:Screw_Terminal_01x02', x+5.08, g(160), value='TO SSR +/-', fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal')
    S.conn('J3','1','+5V'); S.conn('J3','2','SSR_NEG',stub=7.62)
driver(28,'SSR_GPIO','R2','1k','R6','Q1','Q1_B','SSR_NEG',ssr_load)
S.text('Pump relay coil drive', 104, 131, 1.6, True)
driver(104,'PUMP_GPIO','R3','470','R7','Q2','Q2_B','K1_COIL_LO',lambda x: None)
S.text('Buzzer drive', 172, 131, 1.6, True)
def buz(x):
    S.place('BZ1','Device:Buzzer', x+2.54, g(170), value='DBX05 5 V', fp='Buzzer_Beeper:Buzzer_12x9.5RM7.6')
    S.conn('BZ1','1','+5V'); S.conn('BZ1','2','BUZ_LO')
    S.place('D2','Diode:1N4007', x-2.54, g(194), fp='Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal')
    S.conn('D2','1','+5V'); S.conn('D2','2','BUZ_LO')
driver(160,'BUZ_GPIO','R4','1k','R8','Q3','Q3_B','BUZ_LO',buz)

# MCU
S.text('CONTROLLER — D1 Mini ESP32', 264, 124, 2.2, True)
S.rect(258, 119, 405, 207)
S.place('A1','brewrig:D1_Mini_ESP32', g(305), g(162), fp='')
S.conn('A1','1','+5V'); S.conn('A1','2','+3V3', bend=10.16, rise=7.62); S.conn('A1','3','GND')
for n,net in [('10','PUMP_GPIO'),('11','NX_RX'),('12','NX_TX'),('13','OW_DATA'),('14','SSR_GPIO'),('15','BUZ_GPIO'),('16','SPI_SCLK'),('17','SPI_MISO'),('18','SPI_MOSI'),('19','SPI_CS0')]:
    S.conn('A1',n,net)
S.place('R9','Device:R', g(370), g(150), value='1k', fp='Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
S.conn('R9','1','+5V'); S.conn('R9','2','LED_A')
S.place('LED1','Device:LED', g(380), g(180), value='Power LED', valpos=(g(380), g(180)+4.5), fp='LED_THT:LED_D3.0mm')
S.conn('LED1','1','GND'); S.conn('LED1','2','LED_A')

# sensors / UI
S.text('SENSORS & DISPLAY (3.3 V logic)', 22, 218, 2.2, True)
S.rect(18, 213, 232, 277)
S.place('J4','Connector:Screw_Terminal_01x03', g(48), g(244), value='DS18B20 probe (VDD/DQ/GND)', fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal')
S.conn('J4','1','+3V3'); S.conn('J4','2','OW_DATA',stub=10.16); S.conn('J4','3','GND')
S.place('R1','Device:R', g(80), g(244), value='4k7 pull-up', fp='Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
S.conn('R1','1','+3V3'); S.conn('R1','2','OW_DATA')
S.place('J5','Connector_Generic:Conn_01x06', g(150), g(244), value='MAX31865 PT100 (optional) 3V3/CLK/SDO/SDI/CS/GND', fp='Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical')
S.conn('J5','1','+3V3'); S.conn('J5','6','GND')
for n,net in zip('2345',['SPI_SCLK','SPI_MISO','SPI_MOSI','SPI_CS0']): S.conn('J5',n,net,stub=7.62)
S.place('J6','Connector_Generic:Conn_01x04', g(210), g(244), value='Nextion 5V/TX/RX/GND (optional)', fp='Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical')
S.conn('J6','1','+5V'); S.conn('J6','2','NX_TX',stub=7.62); S.conn('J6','3','NX_RX',stub=7.62); S.conn('J6','4','GND')
S.text('Notes:\n- D1 Mini symbol shows only the pins this design uses.\n- Nextion TX/RX direction: verify against Brautomat32 wiring page.\n- J5/J6 pin order follows module headers (power on the ends).', 24, 263, 1.4)
S.save('brewrig-controller/brewrig-controller.kicad_sch'); S.save_lib('brewrig-controller/brewrig.kicad_sym')
