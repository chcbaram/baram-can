# -*- coding: utf-8 -*-
"""이 보드의 핵심 연결. 데이터시트의 핀 번호를 보고 손으로 적는다. pages/*.py 와 design.py 에서 베끼지 않는다.
NETS: 이 핀들만 있어야 한다. POWER: 이 핀들은 꼭 있어야 한다. PINMAP: 부품 하나의 핀 배정표 전체
PINMAP 의 표(docs/pinmap)는 HPM SDK hpm_iomux.h, Lattice CABGA256 핀 표, W9825G6KH 데이터시트와 대조한 것이다"""
import csv,os
_D=os.path.dirname(os.path.abspath(__file__))+'/../../docs/pinmap/'
def _t(f,k): return {r[k]:r['넷'] for r in csv.DictReader(open(_D+f,encoding='utf-8-sig')) if r['넷']}
PINMAP={'U6':('HPM5361',_t('hpm5361.csv','핀')),'U5':('ECP5',_t('ecp5.csv','볼')),'U7':('SDRAM',_t('sdram.csv','핀')),'CN6':('JTAG',_t('jtag.csv','핀')),
 # TCAN1044V: 1 TXD 2 GND 3 VCC 4 RXD 5 VIO 6 CANL 7 CANH 8 STB(Low = 동작)
 **{f'U{n}':(f'CAN{n} TCAN1044V',{'1':f'CAN{n}_TX','2':'GND','3':'+5V','4':f'CAN{n}_RX','5':'+3V3','6':f'CAN{n}_L','7':f'CAN{n}_H','8':'GND'}) for n in(1,2)},
 **{f'CN{n}':(f'CAN{n} 단자',{'1':f'CAN{n}_H','2':f'CAN{n}_L','3':'GND'}) for n in(1,2)},
 # W25Q128JV SOIC-8: 1 CS 2 IO1 3 IO2 4 GND 5 IO0 6 CLK 7 IO3 8 VCC
 'U11':('플래시',{'1':'FLASH_CS_N','2':'FLASH_D1','3':'FLASH_D2','4':'GND','5':'FLASH_D0','6':'FLASH_SCLK','7':'FLASH_D3','8':'+3V3'}),
 # TPS62826 DMQ: 1 EN 2 PG 3 FB 4 GND 5 SW 6 VIN
 'U4':('3.3 V 벅',{'1':'+5V','3':'FB_3V3','4':'GND','6':'+5V'}),'U3':('1.1 V 벅',{'1':'FPGA_PWR_EN','3':'FB_1V1','4':'GND','6':'+5V'}),
 'U8':('2.5 V LDO',{'1':'+3V3','2':'GND','3':'+3V3','5':'+2V5'}),
 'D3':('USB ESD',{'1':'USB_DM','6':'USB_DM','3':'USB_DP','4':'USB_DP','2':'GND','5':'VBUS'}),
 'CN3':('USB-C',{'A6':'USB_DP','B6':'USB_DP','A7':'USB_DM','B7':'USB_DM','A5':'CC1','B5':'CC2','A4B9':'VBUS','B4A9':'VBUS','A1B12':'GND','B1A12':'GND'}),
 # 74LVC125: OE 1,4,10,13  A 2,5,9,12  Y 3,6,8,11
 'U12':('EXT_IN 버퍼',{'1':'GND','4':'GND','10':'GND','13':'GND','2':'BUF0','5':'BUF1','9':'BUF2','12':'BUF3','3':'EXT_IN1','6':'EXT_IN2','8':'EXT_IN3','11':'EXT_IN4','7':'GND','14':'+3V3'}),
 'U13':('GPIO1,2 버퍼',{'1':'GND','2':'BUF4','3':'GPIO1_I','4':'GND','5':'BUF5','6':'GPIO2_I','10':'GPIO1_OE_N','9':'GPIO1_O','8':'BUF4','13':'GPIO2_OE_N','12':'GPIO2_O','11':'BUF5'}),
 'U14':('GPIO3,4 버퍼',{'1':'GND','2':'BUF6','3':'GPIO3_I','4':'GND','5':'BUF7','6':'GPIO4_I','10':'GPIO3_OE_N','9':'GPIO3_O','8':'BUF6','13':'GPIO4_OE_N','12':'GPIO4_O','11':'BUF7'}),
 'U15':('TRIG 버퍼',{'1':'GND','2':'TRIG_OUT1','3':'BUF8','4':'GND','5':'TRIG_OUT2','6':'BUF9','10':'+3V3','13':'+3V3'}),
 'CN5':('EXT IO',{'1':'+3V3','2':'GND','13':'GND','14':'GND',**{str(k+3):f'EXT{k}' for k in range(10)}}),
 # NCD0805R1(빨강): 2번이 애노드. KT-0805G(초록): 1번이 애노드
 'LED6':('전원 LED',{'1':'GND'}),'LED5':('상태 LED',{'2':'GND'}),
 'CN7':('ECP5 JTAG',{'1':'+3V3','2':'GND','3':'FPGA_TCK','4':'FPGA_TMS','5':'FPGA_TDI','6':'FPGA_TDO'})}
NETS={'SW_3V3':'U4.5 L2.1','SW_1V1':'U3.5 L1.1','OSC_25M':'X2.3 R301.1','LED_PWR_A':'R108.1 LED6.2','LED_STAT_A':'R206.2 LED5.1','CLK_25M':'R301.2 U5.M16','USBVBUS':'R201.2 C231.1 U6.68','XTAL_I':'U6.74 X1.1 C233.1','XTAL_O':'U6.75 X1.3 C234.1','DCDC_LP':'U6.29 L3.1','FPGA_PWR_EN':'U6.12 U3.1 R107.1',
 'LED_STAT':'U6.4 R206.1','CAN1_TX':'U5.D16 U1.1 R412.2','CAN2_TX':'U5.R16 U2.1 R422.2','WAKEUP':'U6.27 R202.1','BOOT_MODE1':'U6.18 R205.1','BOOT_MODE0':'U6.19 R204.1 SW4.4','RESET_N':'U6.26 R203.2 C232.1 SW3.2',
 'TRIG_OUT1':'U5.A14 U15.2 R505.1','TRIG_OUT2':'U5.A15 U15.5 R506.1',
 'FPGA_CFG0':'U5.N10 RN3.4','CAN1_H':'U1.7 D1.1 R411.1 CN1.1','CAN1_L':'U1.6 D1.2 SW1.2 CN1.2','CAN2_H':'U2.7 D2.1 R421.1 CN2.1','CAN2_L':'U2.6 D2.2 SW2.2 CN2.2'}
POWER={'VDD_SOC':'U6.7 U6.17 U6.20 U6.21 U6.44 U6.57 U6.69 U6.83 U6.94 L3.2','+1V1':'U5.G6 U5.G7 U5.L8 U5.L9 U5.G9 U5.L10 L1.2','+2V5':'U5.L7 U5.G11 U8.5'}
