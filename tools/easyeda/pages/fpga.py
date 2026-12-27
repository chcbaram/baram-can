# -*- coding: utf-8 -*-
from blocks import *
pg=Page('FPGA',IDS['pages']['FPGA']); F='C1550762.'
pg.text(60,1115,'ECP5 LFE5U-25F-7BG256I  banks 0-3, 8, JTAG, power   (banks 6, 7: SDRAM page)')
# ---- IO 뱅크. 볼과 신호는 docs/pinmap/ecp5.csv
for i,(n,t) in enumerate(((8,'Bank 0'),(7,'Bank 1'),(6,'Bank 2'),(5,'Bank 3'))):
    x=230+330*i; pg.text(x-60,1092,t,10); pins(pg,pg.comp(F+str(n),'U5',x,910),30)
pg.text(100,715,'Bank 8  config',10); pins(pg,pg.comp(F+'3','U5',300,600),30)
pg.text(1380,1080,'JTAG  from the MCU',10); pins(pg,pg.comp(F+'4','U5',1530,1040),30)
arr(pg,RA4K7,'RN2',1530,930); arr(pg,RA4K7,'RN3',1530,800)
pg.text(1370,742,'CFG[2:0] = 001 slave SPI. JTAG always works',10)
# ---- 전원
u=pg.comp(F+'9','U5',640,560); pg.text(430,712,'Power  VCC 1.1 V, VCCAUX 2.5 V, VCCIO 3.3 V',10)
L=[u(n) for n,v in u.pins.items() if v[0]<u.x]; pg.busv(L,560,420); pg.gnd(560,420)
R=lambda net:[u(n) for n,v in u.pins.items() if v[0]>u.x and D.NET['U5',n]==net]
v=R('+3V3'); pg.busv(v,720,695); pg.pwr('+3V3',720,695)
v=sorted(R('+2V5'),key=lambda p:-p[1]); pg.busv(v,720); pg.wire((720,v[0][1]),(760,v[0][1])); pg.port('+2V5',760,v[0][1],'R')
v=sorted(R('+1V1'),key=lambda p:-p[1]); pg.busv(v,720); pg.wire((720,v[0][1]),(760,v[0][1])); pg.port('+1V1',760,v[0][1],'R')
pg.busv(R('GND'),720,420); pg.gnd(720,420)
# ---- 25 MHz
x,y=1060,620; pg.text(880,715,'25 MHz  10 ppm',10); q=pg.comp('C669088','X2',x,y); gy=y-60
pg.pwr('+3V3',900,y+50); pg.wire((900,y+50),(900,y+5)); pg.cg(C100N,'C301',900,y+5,gy); pg.wire((900,y+5),q('1')); pg.wire(q('2'),(970,y-5),(970,gy)); pg.gnd(970,gy)
pg.wire(q('4'),(1150,y+5),(1150,y+50)); pg.pwr('+3V3',1150,y+50); r=pg.H(R33,'R301',1180,y-5); pg.wire(q('3'),r('1'),net='OSC_25M',at=(q('3')[0]+1,y-5)); pg.wire(r.o,(1240,y-5)); pg.port('CLK_25M',1240,y-5,'R')
# ---- JTAG 시험 패드
pg.text(1370,715,'ECP5 JTAG pads  2x3 2.54 mm, not fitted',10); c=pg.comp('C492420','CN7',1500,620); c.nobom=True
for n in range(1,7): pg.stub(c(n),D.NET['CN7',str(n)],'L' if n%2 else 'R',30)
pg.text(1370,575,'Keep the MCU pins as inputs while using it',10)
# ---- 디커플링
Y=330
pg.text(60,Y+45,'VCCIO',10); pg.dec('+3V3',80,Y,[(C100N,f'C{k}') for k in range(310,323)]+[(C10U,'C325'),(C10U,'C326')])
pg.text(850,Y+45,'VCC',10); pg.dec('+1V1',870,Y,[(C100N,f'C{k}') for k in range(302,308)]+[(C10U,'C323'),(C10U,'C324')])
pg.text(1290,Y+45,'VCCAUX',10); pg.dec('+2V5',1310,Y,[(C100N,'C308'),(C100N,'C309')])
