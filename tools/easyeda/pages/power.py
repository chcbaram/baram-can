# -*- coding: utf-8 -*-
from blocks import *
pg=Page('POWER',IDS['pages']['POWER'])
# ---- USB-C 입력. A/B 면 데이터는 커넥터 옆에서 묶고 ESD 를 지나간다(BARAM-DAC 와 같은 그림)
pg.text(60,1110,'USB-C  2.0 High-Speed, bus powered')
G=880; cn=pg.comp('C165948','CN3',150,965,0,True)
pg.busv([cn(str(n)) for n in(4,3,2,1)],95,G); pg.gnd(95,G)
pg.stub(cn('A5'),'CC1','R',20); pg.stub(cn('B5'),'CC2','R',20); pg.nc(cn,'B8','A8')
pg.wire(cn('B7'),(230,980),(230,960)); pg.wire(cn('A7'),(230,960)); pg.wire((230,960),(330,960),(330,970),(390,970),net='USB_DM',at=(332,970))
pg.wire(cn('A6'),(245,970),(245,950)); pg.wire(cn('B6'),(245,950)); pg.wire((245,950),(390,950),net='USB_DP',at=(315,950))
pg.wire(cn('A4B9'),(270,1010)); pg.wire(cn('B4A9'),(270,920)); pg.wire((270,920),(270,1010)); pg.wire((270,1010),(270,1050)); pg.pwr('VBUS',270,1070); pg.wire((270,1050),(270,1070))
f=pg.H('C2803344','F1',330,1050); pg.wire((270,1050),f('1')); pg.wire(f.o,(400,1050)); pg.wire((400,1050),(400,1070)); pg.pwr('+5V',400,1070)
pg.wire(cn('A1B12'),(300,1020),(300,G)); pg.gnd(300,G); pg.wire(cn('B1A12'),(200,910),(200,G)); pg.gnd(200,G)
e=pg.comp('C2827654','D3',430,960); pg.stub(e('6'),'USB_DM','R'); pg.stub(e('4'),'USB_DP','R'); pg.stub(e('5'),'VBUS','R')
pg.wire(e('2'),(360,960),(360,G)); pg.gnd(360,G)
pg.node(R5K1,'R101',80,820,'CC1'); pg.node(R5K1,'R102',220,820,'CC2')
pg.text(60,710,'VBUS bulk is only the two 10 uF buck inputs (USB limit: 10 uF effective)',10)
# ---- 벅 두 개. 같은 그림
def buck(bx,Y,u,ci,l,co,cf,rt,rb,vo,fb,en,vt,vb,vc,title):
    gy=Y-150; yo=Y-40; pg.text(bx-20,Y+50,title)
    pg.pwr('+5V',bx,Y+20); pg.wire((bx,Y+20),(bx,Y)); pg.cg(C10U,ci,bx,Y,gy); ix=bx+190; c=pg.comp('C2073319',u,ix,yo); pg.nc(c,'2')
    pg.wire((bx,Y),(ix+50,Y),(ix+50,yo+10),c('6')) if en!='+5V' else (pg.wire((bx,Y),(ix-70,Y)),pg.wire((ix-70,Y),(ix+50,Y),(ix+50,yo+10),c('6')),pg.wire((ix-70,Y),(ix-70,yo+10),c('1')))
    if en!='+5V': pg.stub(c('1'),en,'L',10)
    pg.stub(c('3'),fb,'L',10); pg.wire(c('4'),(ix+50,yo-10),(ix+50,gy)); pg.gnd(ix+50,gy)
    q=pg.H('C5832368',l,ix+100,yo); pg.wire(c('5'),q('1'),net='SW_'+vo[1:],at=(c('5')[0]+8,yo)); x=ix+180
    r=pg.V(vt,rt,x,yo); k=pg.V(vc,cf,x+50,yo-5); pg.wire(q.o,(x,yo)); pg.wire((x,yo),(x+50,yo)); pg.wire((x+50,yo),k('1')); m=(x,yo-40); pg.wire(k.o,(x+50,yo-40)); pg.wire((x+50,yo-40),m)
    b=pg.V(vb,rb,x,yo-50); pg.wire(m,b('1')); pg.wire(b.o,(x,gy)); pg.gnd(x,gy); pg.wire((x+50,yo-40),(x+80,yo-40)); pg.port(fb,x+80,yo-40,'R')
    X=x+190; pg.wire((x+50,yo),(X,yo)); pg.cg(C22U,co,X,yo,gy); pg.pwr(vo,X,yo+20); pg.wire((X,yo),(X,yo+20))
buck(640,1060,'U4','C101','L2','C102','C103','R103','R104','+3V3','FB_3V3','+5V',R100K,R22K,C560P,'3.3 V 3 A  TPS62826  VOUT = 0.6 x (1 + 100k/22k) = 3.33 V')
buck(640,790,'U3','C105','L1','C106','C107','R105','R106','+1V1','FB_1V1','FPGA_PWR_EN',R10K,R12K,C1N,'1.1 V 3 A  TPS62826  ECP5 core  VOUT = 0.6 x (1 + 10k/12k) = 1.10 V')
pg.node(R4K7,'R107',1340,760,'FPGA_PWR_EN'); pg.text(1290,810,'Core stays off until the MCU turns it on',10)
# ---- 2.5 V LDO
Y=520; gy=440; u=pg.comp('C194395','U8',830,Y-10); pg.text(620,Y+50,'2.5 V  ECP5 VCCAUX, from +3V3 so it rises after VCCIO')
pg.pwr('+3V3',640,Y+20); pg.wire((640,Y+20),(640,Y)); pg.cg(C1U,'C108',640,Y,gy); pg.wire((640,Y),(740,Y)); pg.wire((740,Y),u('1')); pg.wire(u('3'),(740,Y-20),(740,Y)); pg.wire(u('2'),(760,Y-10),(760,gy)); pg.gnd(760,gy); pg.nc(u,'4')
pg.wire(u('5'),(960,Y)); pg.cg(C10U,'C109',960,Y,gy); pg.wire((960,Y),(960,Y+20)); pg.pwr('+2V5',960,Y+20)
pg.text(60,600,'Power order',12)
for i,t in enumerate(('1. VBUS -> F1 (1.1 A PTC) -> +5V','2. +3V3 starts with +5V: MCU, SDRAM, flash, ECP5 VCCIO','3. +2V5 follows +3V3: ECP5 VCCAUX','4. MCU sets FPGA_PWR_EN after USB is configured -> +1V1: ECP5 core')): pg.text(60,575-20*i,t,10)
# ---- 전원 LED. +3V3 에 달아 USB 전원, 퓨즈, 3.3 V 벅이 모두 살아 있을 때 켜진다
x=1340; pg.text(1290,1110,'Power LED  on when +3V3 is up',10); pg.pwr('+3V3',x,1070); pg.wire((x,1070),(x,1050)); led(pg,'R108','LED6',x,1050,'2',LEDR,'2',910)
