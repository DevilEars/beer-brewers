import ksch
P='passive'
def add_all(S):
    S.add_custom('brewrig:D1_Mini_ESP32', ksch.box_symbol('brewrig:D1_Mini_ESP32','A','D1 Mini ESP32 (Brautomat32 D-labels)',
        left=[('1','5V','power_in'),('2','3V3','power_out'),('',None,None),('3','GND','power_in')],
        right=[('10','D0','bidirectional'),('11','D1','bidirectional'),('12','D2','bidirectional'),('13','D3','bidirectional'),
               ('14','D5','bidirectional'),('15','D8','bidirectional'),('16','D9/SCK','bidirectional'),('17','D10/MISO','bidirectional'),
               ('18','D11/MOSI','bidirectional'),('19','D13/CS0','bidirectional')], w=30.48,
        fp='', desc='Wemos/LOLIN-style D1 Mini ESP32 module; only pins used by this design are drawn'))
    S.add_custom('brewrig:LH05-10B05', ksch.box_symbol('brewrig:LH05-10B05','U','LH05-10B05 (5 V 1 A)',
        left=[('1','AC/L',P),('2','AC/N',P)], right=[('3','+Vo','power_out'),('4','-Vo','power_out')], w=17.78,
        desc='Mornsun LH05-10B05 encapsulated AC/DC module, 85-305 VAC in, 5 V 1 A out'))
    S.add_custom('brewrig:SSR_DC_AC', ksch.box_symbol('brewrig:SSR_DC_AC','SSR','KSI240D40-L 40 A',
        left=[('3','+IN',P),('4','-IN',P)], right=[('1','1/L1',P),('2','2/T1',P)], w=20.32,
        desc='Panel SSR, zero-cross, 24-280 VAC 40 A, DC control 4-32 V. Mount on KHS-1B heatsink.'))
    S.add_custom('brewrig:RCD_2P', ksch.box_symbol('brewrig:RCD_2P','RCD','In-line RCD 16 A 30 mA',
        left=[('1','L_IN',P),('3','N_IN',P),('5','PE_IN',P)], right=[('2','L_OUT',P),('4','N_OUT',P),('6','PE_OUT',P)], w=22.86,
        desc='Portable in-line RCD adaptor (plug/socket), 30 mA trip, PE passed straight through'))
    S.add_custom('brewrig:MCB_2P', ksch.box_symbol('brewrig:MCB_2P','Q','2P MCB 16 A C-curve',
        left=[('1','L',P),('3','N',P)], right=[('2','L',P),('4','N',P)], w=15.24, desc='DIN-rail double-pole miniature circuit breaker (isolator + overcurrent)'))
    S.add_custom('brewrig:PSU_5V3A', ksch.box_symbol('brewrig:PSU_5V3A','U','5 V 3 A DIN/enclosed PSU',
        left=[('1','L',P),('2','N',P),('5','PE',P)], right=[('3','+V','power_out'),('4','-V','power_out')], w=17.78,
        desc='Enclosed 230 VAC to 5 VDC 3 A supply (e.g. Mean Well class)'))
    S.add_custom('brewrig:Relay_Module_1ch', ksch.box_symbol('brewrig:Relay_Module_1ch','K','1-ch 5 V relay module (10 A)',
        left=[('1','VCC',P),('2','IN',P),('3','GND',P)], right=[('4','COM',P),('5','NO',P),('6','NC',P)], w=20.32,
        desc='Opto-isolated single-channel relay board, 5 V coil, contacts rated 10 A 250 VAC'))
    S.add_custom('brewrig:Plug_SANS164', ksch.box_symbol('brewrig:Plug_SANS164','P','SANS 164-1 plug 16 A',
        right=[('1','L',P),('2','N',P),('3','E',P)], w=12.7, desc='SA 16 A three-pin plug to wall DB socket circuit'))
