# -*- coding: utf-8 -*-
"""여러 페이지가 함께 쓰는 그림 조각"""
from sch import *
import design as D
R22K,R100K,R120='C25768','C25741','C22787'; C1N,C560P='C1523','C107029'; LED,LEDR='C2297','C84256'; RA33,RA4K7,RA10K,RA100K='C25501','C29586','C25725','C25724'
def pins(pg,u,l=30,skip=()):
    """IC 의 옆쪽 핀마다 짧은 선과 넷 포트. 쓰지 않는 핀은 NC. 넷은 핀 표(docs/pinmap)에서 온다"""
    for n,(x,y,nm) in u.pins.items():
        if n in skip: continue
        net=D.NET.get((u.ref,n)); side='L' if x<u.x else 'R'
        if net: pg.stub((x,y),net,side,l)
        else: pg.nc(u,n)
def arr(pg,lcsc,ref,x,y,l=30):
    """저항 배열. 왼쪽은 신호, 오른쪽은 신호이거나 전원(모아서 한 번에)"""
    u=pg.comp(lcsc,ref,x,y); N=lambda n:D.NET.get((ref,str(n))); up=[n for n in(8,7,6,5) if N(n)=='+3V3']; dn=[n for n in(8,7,6,5) if N(n)=='GND']
    for n in range(1,9):
        if N(n) is None: pg.nc(u,str(n))
        elif n<5: pg.stub(u(n),N(n),'L',l)
        elif n not in up+dn: pg.stub(u(n),N(n),'R',l)
    if up: X=x+55; pg.busv([u(n) for n in up],X,y+35); pg.pwr('+3V3',X,y+35)
    if dn: X=x+55; pg.busv([u(n) for n in dn],X,y-35); pg.gnd(X,y-35)
    return u
def led(pg,rr,rd,x,y,a='1',d=LED,da='1',gy=None):
    """저항 - LED - GND 세로. a: 저항의 위쪽 핀, da: LED 의 애노드 핀(초록 1번, 빨강 2번)"""
    r=pg.V(R1K,rr,x,y,a); q=pg.V(d,rd,x,y-50,da); pg.wire(r.o,q(da)); gy=gy or y-100; pg.wire(q.o,(x,gy)); pg.gnd(x,gy)
