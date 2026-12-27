# -*- coding: utf-8 -*-
from blocks import *
pg=Page('MCU',IDS['pages']['MCU'])
# ---- HPM5361. 핀과 신호는 docs/pinmap/hpm5361.csv
pg.text(770,1115,'HPM5361ICB1  LQFP100 14x14')
cx,cy=830,650; u=pg.comp('C49374595','U6',cx,cy).tags(N=(70,-340)); T=[n for n,v in u.pins.items() if v[1]==cy+330]; B_=[n for n,v in u.pins.items() if v[1]==cy-330]
pins(pg,u,30,T+B_)
g=cy-350; xs=sorted(u(n)[0] for n in B_)
for n in B_: pg.wire(u(n),(u(n)[0],g))
pg.rail(g,xs); pg.wire((xs[0],g),(xs[0],g-20)); pg.gnd(xs[0],g-20)
y=cy+350; S=[n for n in T if D.NET['U6',n]=='VDD_SOC']; xs=sorted(u(n)[0] for n in S)
for n in S: pg.wire(u(n),(u(n)[0],y))
pg.rail(y,xs); pg.wire((xs[-1],y),(xs[-1]+30,y)); pg.port('VDD_SOC',xs[-1]+30,y,'R')
pg.wire(u('23'),(u('23')[0],y+20),(u('23')[0]-30,y+20)); pg.port('VDD_OTPCAP',u('23')[0]-30,y+20,'L'); pg.wire(u('33'),(u('33')[0],y+40),(u('33')[0]-40,y+40)); pg.port('VDD_PMCCAP',u('33')[0]-40,y+40,'L')
# ---- 전원
def D_(net,x,Y,parts,title,port=False):
    pg.text(x-20,Y+50,title,10)
    if port: pg.wire((x,Y),(x,Y+20)); pg.port(net,x,Y+20,'R'); pg.dec(None,x,Y,parts)
    else: pg.dec(net,x,Y,parts)
pg.text(60,1115,'Power')
D_('VDD_SOC',80,1050,[(C100N,f'C{k}') for k in range(201,209)],'VDD_SOC  pins 7 17 20 44 57 69 83 94',True)
D_('+3V3',80,900,[(C100N,f'C{k}') for k in range(209,215)],'VIO  pins 9 15 42 55 85 96')
D_('+3V3',80,750,[(C10U,'C215'),(C100N,'C216')],'DCDC_IN  pin 30'); D_('+3V3',230,750,[(C4U7,'C217'),(C100N,'C218')],'VPMC  pin 31'); D_('+3V3',380,750,[(C4U7,'C229'),(C100N,'C230')],'VPLL  pin 71')
D_('+3V3',80,600,[(C100N,'C227'),(C100N,'C228')],'VREFH, VANA'); D_('VDD_OTPCAP',230,600,[(C4U7,'C222'),(C100N,'C223')],'OTPCAP  pin 23',True); D_('VDD_PMCCAP',420,600,[(C4U7,'C224'),(C100N,'C225')],'PMCCAP  pin 33',True)
Y=450; pg.text(60,Y+50,'Core DC/DC  4.7 uH, 2x22 uF',10); pg.port('DCDC_LP',120,Y,'L'); q=pg.H('C167874','L3',150,Y); pg.wire((120,Y),q('1')); pg.wire(q.o,(250,Y)); pg.dec(None,250,Y,[(C22U,'C219'),(C22U,'C220')]); pg.wire((300,Y),(330,Y)); pg.port('VDD_SOC',330,Y,'R')
# ---- 크리스털 24 MHz (CL 10 pF)
Y=300; pg.text(60,Y+60,'24 MHz  CL 10 pF',10); x=190; q=pg.comp('C70583','X1',x,Y); gy=Y-80
pg.wire(q('1'),(115,Y-10)); pg.cg(C12P,'C233',115,Y-10,gy); pg.wire((115,Y-10),(115,Y+30),(240,Y+30)); pg.port('XTAL_I',240,Y+30,'R')
pg.wire(q('3'),(260,Y+10)); pg.wire((260,Y+10),(260,Y-10)); pg.cg(C12P,'C234',260,Y-10,gy); pg.stub((260,Y+10),'XTAL_O','R',20)
pg.wire(q('2'),(230,Y-10),(230,gy)); pg.gnd(230,gy); pg.wire(q('4'),(85,Y+10),(85,gy)); pg.gnd(85,gy)
# ---- VBUS 감지, WAKEUP
Y=300; pg.text(420,Y+60,'USB VBUS sense, WAKEUP',10); r=pg.H(R1K,'R201',450,Y); pg.wire((430,Y),r('1')); pg.port('VBUS',430,Y,'L'); pg.wire(r.o,(510,Y)); pg.cg(C100N,'C231',510,Y,Y-80); pg.stub((510,Y),'USBVBUS','R',20)
pg.node(R10K,'R202',440,160,'WAKEUP')
# ---- 리셋, 부트 버튼
X=1130; pg.text(X,1115,'Reset / boot'); Y=1010; nx=X+120
pg.up(R10K,'R203',nx,Y,'RESET_N','+3V3',l=40); pg.wire((nx,Y),(nx,Y-10)); pg.cg(C100N,'C232',nx,Y-10,Y-80)
sw=pg.comp(SWS,'SW3',nx-80,Y-5); pg.wire(sw('2'),(nx,Y)); pg.wire(sw('4'),(nx-40,Y-20),(nx-40,Y-80)); pg.gnd(nx-40,Y-80); pg.nc(sw,'1','3')
nx=X+360; sw=pg.comp(SWS,'SW4',nx-70,Y+15); pg.wire(sw('2'),(nx,Y+20),(nx,Y+60)); pg.pwr('+3V3',nx,Y+60); pg.nc(sw,'1','3')
pg.wire(sw('4'),(nx,Y)); pg.cg(R10K,'R204',nx,Y,Y-80); pg.stub((nx,Y),'BOOT_MODE0','R',10)
pg.text(X,878,'BOOT[1:0]  00 = flash,  01 = USB/UART ISP: hold BOOT, tap RESET',10)
pg.node(R10K,'R205',X+20,810,'BOOT_MODE1')
# ---- 상태 LED
x=X+250; pg.text(X+230,842,'Status LED, driven by the MCU',10); pg.stub((x,810),'LED_STAT','R',20); led(pg,'R206','LED5',x,810)
# ---- JTAG. baram-hpm-jtag CN1 과 같은 순서
pg.text(X,662,'JTAG + UART  same pinout as BARAM-HPM-JTAG'); c=pg.comp('C564042','CN6',X+50,570).tags(D=(-8,63),N=(-8,-75)); gy=480
for n in range(1,11): pg.stub(c(n),D.NET['CN6',str(n)],'R',30)
pg.wire(c('11'),(X+35,gy)); pg.gnd(X+35,gy); pg.wire(c('12'),(X+35,645),(X+10,645),(X+10,gy)); pg.gnd(X+10,gy)
arr(pg,RA10K,'RN1',X+350,570)
# ---- 비트스트림 플래시
pg.text(X,420,'16 MB flash  ECP5 bitstream'); f=pg.comp('C97521','U11',X+150,350)
for n in range(1,9): pg.stub(f(n),D.NET['U11',str(n)],'L' if n<5 else 'R',10)
pg.dec('+3V3',X+320,380,[(C100N,'C235')],gy=300); pg.up(R10K,'R210',X+375,325,'FLASH_CS_N','+3V3',l=10)
