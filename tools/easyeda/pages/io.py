# -*- coding: utf-8 -*-
from blocks import *
pg=Page('IO',IDS['pages']['IO'])
pg.text(60,1115,'EXT IO  2x7 2.54 mm pads, not fitted: solder a header when needed.  ESD - 33R - 74LVC125 - ECP5.  Inputs take 5 V, outputs are 3.3 V')
c=pg.comp('C492424','CN5',230,1010); c.nobom=True
for n in range(1,15): pg.stub(c(n),D.NET['CN5',str(n)],'L' if n%2 else 'R',30)
for i,r in enumerate(('D4','D5','D6')): pins(pg,pg.comp('C907837',r,600+330*i,1010),30)
for i,(r,l) in enumerate((('RN4',RA33),('RN5',RA33),('RN6',RA33),('RN8',RA100K),('RN9',RA100K),('RN7',RA4K7))): arr(pg,l,r,190+275*i,850)
pg.text(960,905,'Pull-down: open inputs read 0',10); pg.text(1450,905,'Outputs off until configured',10)
for i,(r,t) in enumerate((('U12','EXT_IN1-4'),('U13','GPIO1, 2'),('U14','GPIO3, 4'),('U15','TRIG_OUT1, 2'))):
    x,y=230+385*i,600; pg.text(x-150,y+110,t,12); u=pg.comp('C282343',r,x,y).tags(N=(-75,-54)); N=lambda n:D.NET.get((r,str(n)))
    for n in(2,3,4,5,6): pg.stub(u(n),N(n),'L',30)
    for n in(9,10,11,12,13): pg.stub(u(n),N(n),'R',30) if N(n) else pg.nc(u,str(n))
    pg.wire(u(1),(x-10,y+65),(x-40,y+65)); pg.port(N(1),x-40,y+65,'L'); pg.wire(u(14),(x+10,y+65),(x+40,y+65)); pg.port('+3V3',x+40,y+65,'R'); pg.wire(u(15),(x,y+80),(x+40,y+80)); pg.port('GND',x+40,y+80,'R')
    pg.wire(u(7),(x,y-80)); pg.gnd(x,y-80)
    if N(8): pg.wire(u(8),(x+10,y-65),(x+40,y-65)); pg.port(N(8),x+40,y-65,'R')
    else: pg.nc(u,'8')
pg.text(60,415,'74LVC125 VCC'); pg.dec('+3V3',80,360,[(C100N,f'C{k}') for k in range(501,505)])
pg.text(400,415,'Status LEDs, driven by ECP5')
for k in(1,2,3,4):
    x=420+130*(k-1); pg.stub((x,370),f'LED{k}','R',20); led(pg,f'R50{k}',f'LED{k}',x,370,'2')
pg.text(980,415,'TRIG_OUT low until configured')
for k in(1,2): pg.node(R10K,f'R{504+k}',1000+150*(k-1),370,f'TRIG_OUT{k}')
