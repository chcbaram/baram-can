# -*- coding: utf-8 -*-
from blocks import *
pg=Page('CAN',IDS['pages']['CAN'])
def can(bx,cy,n):   # baram-ecat-h6e 와 같은 회로. STB 는 GND, TXD 에 풀업을 더했다
    g=cy-115; Y=lambda d:cy+d; N=f'CAN{n}_'; o=20
    pg.text(bx,cy+95,f'CAN{n}',20)
    pg.dec('+5V',bx,Y(15),[(C1U,f'C4{n}1'),(C100N,f'C4{n}2')],gy=g); pg.dec('+3V3',bx+100,Y(15),[(C100N,f'C4{n}3')],gy=g)
    u=pg.comp('C1852061',f'U{n}',bx+305+o,cy); p,q=bx+260+o,bx+350+o
    pg.stub(u('TXD'),N+'TX','L',55); pg.stub(u('RXD'),N+'RX','L',55)
    pg.wire(u('GND'),(p-15,Y(5)),(p-15,g)); pg.gnd(p-15,g)
    pg.wire(u('VCC'),(p-35,Y(-5)),(p-35,Y(55))); pg.pwr('+5V',p-35,Y(55))
    pg.wire(u('5'),(q+20,Y(-15)),(q+20,Y(55))); pg.pwr('+3V3',q+20,Y(55)); pg.stub(u('STB'),'GND','R',50)
    j=pg.comp('C474893',f'CN{n}',q+330,Y(-5)); a,b=(q+140,Y(5)),(q+270,Y(-5)); y=Y(-55)
    d=pg.comp('C552486',f'D{n}',q+80,Y(-65),180); d.tag={'N':(20,-26)}; h,l=(d('1')[0],Y(5)),(d('2')[0],Y(-5))
    pg.wire(d('1'),h); pg.wire(d('2'),l); pg.wire(d('3'),(d('3')[0],g)); pg.gnd(d('3')[0],g)
    pg.wire(u('CANH'),h); pg.wire(h,a); pg.wire(a,j('1'),net=N+'H'); pg.wire(u('CANL'),l); pg.wire(l,b,net=N+'L'); pg.wire(b,j('2')); pg.wire(j('3'),(q+290,Y(-15)),(q+290,g)); pg.gnd(q+290,g)
    r=pg.H(R120,f'R4{n}1',q+150,y); s=pg.H('C3293141',f'SW{n}',q+200,y)
    pg.wire(a,(q+140,y),r('1')); pg.wire(r.o,s('1')); pg.wire(s.o,(q+270,y),b)
    pg.up(R4K7,f'R4{n}2',bx,cy-240,N+'TX','+3V3'); pg.text(bx+20,cy-190,'TXD pull-up: ECP5 pulls its pins low until configured',10)
can(60,905,1); can(860,905,2)
pg.text(60,560,'DIP switch ON = 120R termination.  Terminal order H, L, G is the same as BARAM-ECAT-H6E',10)
