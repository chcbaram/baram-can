# -*- coding: utf-8 -*-
from blocks import *
pg=Page('SDRAM',IDS['pages']['SDRAM']); F='C1550762.'
pg.text(60,1115,'SDRAM  W9825G6KH-6  32 MB, 16 bit'); pins(pg,pg.comp('C62246','U7',300,900),40)
pg.text(640,1115,'ECP5 bank 7'); pins(pg,pg.comp(F+'1','U5',850,900),40)
pg.text(1080,1115,'ECP5 bank 6'); pins(pg,pg.comp(F+'2','U5',1300,900),40)
pg.text(60,665,'VDD, VDDQ  pins 1 3 9 14 27 43 49'); pg.dec('+3V3',80,600,[(C100N,f'C{k}') for k in range(331,338)]+[(C10U,'C338')])
pg.text(640,665,'Ball order follows the SDRAM pads so the bus runs without crossing. LINK_* and CANx_TX_MCU go to the MCU.',10)
