# -*- coding: utf-8 -*-
"""Placements and netlist for the rebuilt wifi-uart schematic."""

# ref, lib, value, x, y, rot, module, fields
P = []
def add(ref, lib, val, x, y, rot, mod, fp='', mpn='', lcsc='', mfr=''):
    P.append(dict(ref=ref, lib=lib, val=val, x=x, y=y, rot=rot, mod=mod,
                  fp=fp, mpn=mpn, lcsc=lcsc, mfr=mfr))

# ---------------- USB input & OR ----------------
add('J1','wifi-uart-common:USB_C_16P','USB-C 16P',55.88,55.88,0,'usb',
    'wifi-uart:USB-C-SMD_KH-TYPE-C-16P','KH-TYPE-C-16P','C709357','kinghelm')
add('F1','wifi-uart-common:Fuse_Small','1.1A',95.25,34.29,0,'usb',
    'wifi-uart:F0603','BSMD0603C-1100T','C41380227','BHFUSE')
add('D1','wifi-uart:SS24_C7420362','SS24',114.3,34.29,0,'usb',
    'wifi-uart:SMA_L4.3-W2.6-LS5.0-FD','SS24','C7420362','R+O')
add('C1','wifi-uart-common:C_Small','22uF',134.62,34.29,0,'usb',
    'wifi-uart:C0603','CL10A226MO7JZNC','C2762594','SAMSUNG')
add('C3','wifi-uart-common:C_Small','100nF',146.05,34.29,0,'usb',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')
add('R12','wifi-uart-common:R_Small','5.1k',77.47,43.18,90,'usb',
    'wifi-uart:R0603','0603WAF5101T5E','C23186','UNI-ROYAL')
add('R13','wifi-uart-common:R_Small','5.1k',77.47,45.72,90,'usb',
    'wifi-uart:R0603','0603WAF5101T5E','C23186','UNI-ROYAL')
add('U5','wifi-uart-common:RCLAMP0522P','RCLAMP0522P',104.14,50.8,0,'usb',
    'wifi-uart:DFN-6_L1.6-W1.0-P0.50-BL','RCLAMP0522P','C2937020','TECH PUBLIC')
add('R14','wifi-uart-common:R_Small','22R DNP',121.92,48.26,90,'usb',
    'wifi-uart:R0603','0603WAF220JT5E','C23345','UNI-ROYAL')
add('R15','wifi-uart-common:R_Small','22R DNP',121.92,50.8,90,'usb',
    'wifi-uart:R0603','0603WAF220JT5E','C23345','UNI-ROYAL')

# ---------------- Charger & battery ----------------
add('U2','wifi-uart:TP4054','TP4054',60.96,127,0,'chg',
    'wifi-uart:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BL','TP4054-42-SOT25R','C32574','TOPPOWER')
add('C5','wifi-uart-common:C_Small','1uF',88.9,132.08,0,'chg',
    'wifi-uart:C0603','CL10B105KA8NNNC','C29936','SAMSUNG')
add('C6','wifi-uart-common:C_Small','100nF',85.09,132.08,0,'chg',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')
add('C7','wifi-uart-common:C_Small','1uF',41.91,134.62,0,'chg',
    'wifi-uart:C0603','CL10B105KA8NNNC','C29936','SAMSUNG')
add('C2','wifi-uart-common:C_Small','22uF',150,140,0,'chg',
    'wifi-uart:C0603','CL10A226MO7JZNC','C2762594','SAMSUNG')
add('D3','wifi-uart:SS24L','SS24L',94.61,119.38,0,'chg',
    'wifi-uart:SOD-123FL_L2.8-W1.8-LS3.7-R-RD','SS24L','C2827931','Hottech')
add('R2','wifi-uart-common:R_Small','8.2k',80.01,127,0,'chg',
    'wifi-uart:R0603','0603WAF8201T5E','C25981','UNI-ROYAL')
add('R3','wifi-uart-common:R_Small','2k',33.02,124.46,0,'chg',
    'wifi-uart:R0603','0603WAF2001T5E','C22975','UNI-ROYAL')
add('D4','wifi-uart-common:LED_Small','RED',41.91,124.46,90,'chg',
    'wifi-uart:LED0603-FD','19-213/R6C-AP1Q2B/5T','C2984264','EVERLIGHT')
add('Q2','wifi-uart:SI2305','SI2305',110.49,127,0,'chg',
    'wifi-uart:SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR','SI2305','C181088','HKT')
add('R1','wifi-uart-common:R_Small','100k',101.6,132.08,0,'chg',
    'wifi-uart:R0603','0603WAF1003T5E','C25803','UNI-ROYAL')
add('BT1','wifi-uart:Battery_Cell','BAT 3.7V',135.89,127,0,'chg',               # the cell itself: its leads are
    'wifi-uart:BatteryPads_SolderWire-0.25sqmm_1x02_P4.2mm_D0.85mm')   # soldered to two through-hole pads, nothing to order
add('R4','wifi-uart-common:R_Small','1M',154.94,119.38,0,'chg',
    'wifi-uart:R0603','0603WAF1004T5E','C22935','UNI-ROYAL')
add('R5','wifi-uart-common:R_Small','1M',154.94,134.62,0,'chg',
    'wifi-uart:R0603','0603WAF1004T5E','C22935','UNI-ROYAL')
add('C4','wifi-uart-common:C_Small','100nF',165.1,127,0,'chg',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')

# ---------------- 3V3 LDO (Rev D: RT9013 replaced the TPS63070 buck-boost) ----------------
add('U3','wifi-uart:RT9013','RT9013-33GB-MS',60.96,240.03,0,'ldo',
    'wifi-uart:SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BR','RT9013-33GB-MS','C7434207','MSKSEMI')
add('C8','wifi-uart-common:C_Small','10uF',33.02,232.41,0,'ldo',
    'wifi-uart:C0603','CL10A106MA8NRNC','C96446','SAMSUNG')
add('C10','wifi-uart-common:C_Small','100nF',33.02,261.62,0,'ldo',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')
add('C11','wifi-uart-common:C_Small','10uF',26.67,254,0,'ldo',
    'wifi-uart:C0603','CL10A106MA8NRNC','C96446','SAMSUNG')
add('C15','wifi-uart-common:C_Small','100nF',57.15,254,0,'ldo',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')

# ---------------- External 3V3 boost ----------------
add('Q3','wifi-uart:AO3401A_C347476','AO3401A',38.1,330.2,0,'boost',
    'wifi-uart:SOT-23_L2.9-W1.3-P1.90-LS2.4-BR','AO3401A','C347476','UMW')
add('U4','wifi-uart-common:SX1308_CUSTOM','SX1308',60.96,347.98,0,'boost',
    'wifi-uart:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL','SX1308','C78162','SX')
add('L2','wifi-uart-common:L_Small','4.7uH',58.42,345.44,90,'boost',
    'wifi-uart:IND-SMD_L4.5-W4.0','CY43-4.7UH','C2879693','')
add('D2','wifi-uart:SS24_C7420362','SS24',71.12,345.44,0,'boost',
    'wifi-uart:SMA_L4.3-W2.6-LS5.0-FD','SS24','C7420362','R+O')
add('R9','wifi-uart-common:R_Small','73.2k',45.72,350.52,0,'boost',
    'wifi-uart:R0603','0603WAF7322T5E','C14890','UNI-ROYAL')
add('R10','wifi-uart-common:R_Small','10k',45.72,358.14,0,'boost',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('R11','wifi-uart-common:R_Small','100k',78.74,353.06,0,'boost',
    'wifi-uart:R0603','0603WAF1003T5E','C25803','UNI-ROYAL')
add('C16','wifi-uart-common:C_Small','10uF',85.09,350.52,0,'boost',
    'wifi-uart:C0603','CL10A106MA8NRNC','C96446','SAMSUNG')
add('C17','wifi-uart-common:C_Small','100nF',92.71,350.52,0,'boost',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')
add('C18','wifi-uart-common:C_Small','22uF',75,340.36,0,'boost',
    'wifi-uart:C0603','CL10A226MO7JZNC','C2762594','SAMSUNG')
add('C19','wifi-uart-common:C_Small','100nF',82.55,340.36,0,'boost',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')

# ---------------- ESP32-C5 module ----------------
add('U1','wifi-uart:ESPC5-32-H4_C52139914','ESPC5-32-H4',360,150,0,'mcu',
    'wifi-uart:COMM-SMD_ESPC5-32-H4','ESPC5-32-H4','C52139914','DOIT')
add('C20','wifi-uart-common:C_Small','22uF',322,138,90,'mcu',
    'wifi-uart:C0603','CL10A226MO7JZNC','C2762594','SAMSUNG')
add('C21','wifi-uart-common:C_Small','100nF',338,138,90,'mcu',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')
add('R16','wifi-uart-common:R_Small','10k',342.9,148.59,0,'mcu',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('C22','wifi-uart-common:C_Small','1uF',335,160,0,'mcu',
    'wifi-uart:C0603','CL10B105KA8NNNC','C29936','SAMSUNG')
add('R19','wifi-uart-common:R_Small','10k',385,137.3,90,'mcu',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('R27','wifi-uart-common:R_Small','10k',378.46,159.51,0,'mcu',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('TP1','wifi-uart-common:TestPoint','GPIO0',378.46,119.52,0,'mcu',
    'wifi-uart:TestPoint_1P','','','')
add('TP2','wifi-uart-common:TestPoint','GPIO27',386.08,165.24,0,'mcu',
    'wifi-uart:TestPoint_1P','','','')

# ---------------- Display & touch ----------------
add('J2','wifi-uart:HTT-BM0924-0408-G01','LCD OK-14F024-04',546.1,76.2,0,'disp',
    'wifi-uart:CONN-SMD_24P-P0.40_OK-14F024-04','HTT-BM0924-0408-G01','C9900026750','')
add('Q1','wifi-uart:AO3400A_C347475','AO3400A',520,64.77,0,'disp',
    'wifi-uart:SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR','AO3400A','C347475','UMW')
add('R33','wifi-uart-common:R_Small','10k',516.19,69.85,0,'disp',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('C23','wifi-uart-common:C_Small','100nF',530,74.93,0,'disp',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')
add('C24','wifi-uart-common:C_Small','100nF',530,110,0,'disp',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')
add('R20','wifi-uart-common:R_Small','4.7k',505,111.27,90,'disp',
    'wifi-uart:R0603','0603WAF4701T5E','C23162','UNI-ROYAL')
add('R21','wifi-uart-common:R_Small','4.7k',505,113.81,90,'disp',
    'wifi-uart:R0603','0603WAF4701T5E','C23162','UNI-ROYAL')
add('R22','wifi-uart-common:R_Small','10k',505,108.73,90,'disp',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')

# ---------------- microSD ----------------
add('J4','wifi-uart:TF-123-ARP9H17','TF-123',546.1,240.03,0,'sd',
    'wifi-uart:TF-SMD_TF-123-ARP9H15','TF-123-ARP9H17','C2982548','XUNPU')
add('R28','wifi-uart-common:R_Small','10k',520,247.65,90,'sd',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('R29','wifi-uart-common:R_Small','10k',520,229.87,90,'sd',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('R18','wifi-uart-common:R_Small','10k',520,232.41,90,'sd',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('C25','wifi-uart-common:C_Small','100nF',520,237.49,90,'sd',
    'wifi-uart:C0603','CC0603KRX7R9BB104','C14663','')
add('C26','wifi-uart-common:C_Small','10uF',520,242.57,90,'sd',
    'wifi-uart:C0603','CL10A106MA8NRNC','C96446','SAMSUNG')

# ---------------- Buttons ----------------
add('SW1','wifi-uart-common:SW_Push','OK',470,330,0,'btn',
    'wifi-uart:SW_Side_TS24CA','TS24CA','C393942','SHOU HAN')
add('SW2','wifi-uart-common:SW_Push','UP',500,330,0,'btn',
    'wifi-uart:SW_Side_TS24CA','TS24CA','C393942','SHOU HAN')
add('SW3','wifi-uart-common:SW_Push','DN',530,330,0,'btn',
    'wifi-uart:SW_Side_TS24CA','TS24CA','C393942','SHOU HAN')
add('SW4','wifi-uart-common:SW_Push','BOOT',470,355,0,'btn',
    'wifi-uart:SW_Side_TS24CA','TS24CA','C393942','SHOU HAN')
add('SW5','wifi-uart-common:SW_Push','RST',500,355,0,'btn',
    'wifi-uart:SW_Side_TS24CA','TS24CA','C393942','SHOU HAN')
add('R23','wifi-uart-common:R_Small','10k',466.19,320,0,'btn',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('R24','wifi-uart-common:R_Small','10k',496.19,320,0,'btn',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('R25','wifi-uart-common:R_Small','10k',526.19,320,0,'btn',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')
add('R26','wifi-uart-common:R_Small','10k',466.19,345,0,'btn',
    'wifi-uart:R0603','0603WAF1002T5E','C25804','UNI-ROYAL')

# ---------------- LEDs & UART ----------------
add('J5','wifi-uart:PH2.0-4PWT','UART/3V3',340,350,0,'led',
    'wifi-uart:CONN-SMD_4P-P2.00_PH2.0-4PWT','PH2.0-4PWT','C52037424','XUNPU')
add('R30','wifi-uart-common:R_Small','1k',370,320,0,'led',
    'wifi-uart:R0603','0603WAF1001T5E','C21190','UNI-ROYAL')
add('D7','wifi-uart-common:LED_Small','RED',370,330,0,'led',
    'wifi-uart:LED0603-FD','19-213/R6C-AP1Q2B/5T','C2984264','EVERLIGHT')
add('R31','wifi-uart-common:R_Small','1k',390,340,0,'led',
    'wifi-uart:R0603','0603WAF1001T5E','C21190','UNI-ROYAL')
add('D5','wifi-uart-common:LED_Small','RED',390,330,0,'led',
    'wifi-uart:LED0603-FD','19-213/R6C-AP1Q2B/5T','C2984264','EVERLIGHT')
add('R32','wifi-uart-common:R_Small','1k',410,345.44,0,'led',
    'wifi-uart:R0603','0603WAF1001T5E','C21190','UNI-ROYAL')
add('D6','wifi-uart-common:LED_Small','RED',410,330,0,'led',
    'wifi-uart:LED0603-FD','19-213/R6C-AP1Q2B/5T','C2984264','EVERLIGHT')

# ---------------- Rev C additions (2026-11-25); R35 and C30 left with the LDO change of Rev D ----------------
add('Q4','wifi-uart:SI2305','SI2305',0,0,0,'mcu',
    'wifi-uart:SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR','SI2305','C181088','HKT')
add('R36','wifi-uart-common:R_Small','1M',0,0,0,'mcu',
    'wifi-uart:R0603','0603WAF1004T5E','C22935','UNI-ROYAL')
add('U6','wifi-uart:CST816S','CST816S',0,0,0,'disp',
    'wifi-uart:QFN-20_L3.0-W3.0-P0.40-BL-EP1.7','CST816S','C9900000128','Hynitron')
add('C27','wifi-uart-common:C_Small','1nF',0,0,0,'disp',
    'wifi-uart:C0603','CC0603JRNPO9BN102','C106246','YAGEO')
add('C28','wifi-uart-common:C_Small','1nF',0,0,0,'disp',
    'wifi-uart:C0603','CC0603JRNPO9BN102','C106246','YAGEO')
add('C29','wifi-uart-common:C_Small','10uF',0,0,0,'disp',
    'wifi-uart:C0603','CL10A106MA8NRNC','C96446','SAMSUNG')
add('R37','wifi-uart-common:R_Small','1k',0,0,0,'uart',
    'wifi-uart:R0603','0603WAF1001T5E','C21190','UNI-ROYAL')
add('R38','wifi-uart-common:R_Small','1k',0,0,0,'uart',
    'wifi-uart:R0603','0603WAF1001T5E','C21190','UNI-ROYAL')
# ---------------- Rev F (2026-12-04): one package for both UART clamps ----------------
# The user asked for the two BAT54S in one chip: BAT54SDW is two series pairs of BAT54 in a SOT-363.
# Its symbol of the official KiCad library has four body units (one diode each), so D8 is placed four times.
# Pins: 1 -> 6 -> 2 is the TX pair (6 common), 4 -> 3 -> 5 the RX pair (3 common); anode, common, cathode.
add('D8','wifi-uart:BAT54SDW','BAT54SDW',0,0,0,'uart',
    'wifi-uart:SOT-363_SC-70-6','BAT54SDW','C77323','Jiangsu Changjing')


# ---------------- Rev E (2026-11-28): official KiCad library ----------------
# Packages the official KiCad library has are taken from there (gen_footprints.OFFICIAL copies them);
# the footprint names on the left were the fab's or self-drawn ones.
OFFICIAL_FP = {
    'R0603': 'R_0603_1608Metric', 'C0603': 'C_0603_1608Metric', 'F0603': 'Fuse_0603_1608Metric',
    'LED0603-FD': 'LED_0603_1608Metric', 'SMA_L4.3-W2.6-LS5.0-FD': 'D_SMA',
    'SOD-123FL_L2.8-W1.8-LS3.7-R-RD': 'D_SOD-123F',
    'SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR': 'SOT-23', 'SOT-23_L2.9-W1.3-P1.90-LS2.4-BR': 'SOT-23',
    'SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BR': 'SOT-23-5', 'SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BL': 'SOT-23-5',
    'SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL': 'SOT-23-6', 'TestPoint_1P': 'TestPoint_Pad_D1.5mm',
    'QFN-20_L3.0-W3.0-P0.40-BL-EP1.7': 'QFN-20-1EP_3x3mm_P0.4mm_EP1.65x1.65mm',
}
for _p in P:
    _p['fp'] = 'wifi-uart:' + OFFICIAL_FP.get(_p['fp'].split(':')[1], _p['fp'].split(':')[1])
# The net list lives in build_nets.py since Rev C.
from build_nets import NETS, POWER_NETS, NC_PINS    # noqa: E402,F401
