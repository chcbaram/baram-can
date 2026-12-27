"""CAN / CAN-FD 프레임을 규격대로 만들어 파형과 정답을 낸다. 시간은 ns, 파형 파일은 5 ns 단위
속도마다 (느린 비트 길이, 읽는 자리, 빠른 비트 길이, 읽는 자리), 5 ns 단위"""
import random
NAMES=['500k','500k/2M','1M/5M','1M/8M','125k/2M']
RATES=[(400,320,400,320),(400,320,100,75),(200,160,40,30),(200,160,25,18),(1600,1280,100,75)]
def crc(bits,w,poly,init):
    c=init
    for b in bits: c=((c<<1)&((1<<w)-1))^(poly if b^(c>>(w-1)) else 0)
    return c
bits=lambda v,w:[(v>>(w-1-i))&1 for i in range(w)]
L=[0,1,2,3,4,5,6,7,8,12,16,20,24,32,48,64]
def frame(ide,cid,fd,brs,rtr,dlc,data,flip=None):   # [(값, 빠른가: 0 느림 1 빠름 2 BRS 3 CRC 구분)]
    n=L[dlc] if fd else min(dlc,8); n=0 if rtr else n
    h=[0]+(bits(cid>>18,11)+[1,1]+bits(cid&0x3ffff,18) if ide else bits(cid,11))+([rtr] if not ide else [rtr]) 
    if not ide: h+=[0]
    h+=[1,0,brs,0] if fd else ([0,0] if ide else [0]); ih=len(h)-2 if fd else None; h+=bits(dlc,4); d=[b for x in data[:n] for b in bits(x,8)]; raw=h+d
    if fd: seq=raw
    else: c=crc(raw,15,0x4599,0); 
    if flip is not None and d: raw=raw[:]; k=len(h)+flip%len(d); raw[k]^=1
    if not fd: seq=raw+bits(c,15)
    o=[]; run=0; last=None; sc=0; sp=[]; f=0
    for i,b in enumerate(seq):
        o.append((b,2 if fd and brs and i==ih else f)); f=1 if fd and brs and i>=ih else f; sp.append(b)
        run=run+1 if b==last else 1; last=b
        if run==5 and not(fd and i==len(seq)-1): o.append((1-b,f)); sp.append(1-b); run=1; last=1-b; sc+=1
    if fd:
        g=(sc%8)^((sc%8)>>1); s=bits(g,3); s.append(sum(s)%2); w,p=(21,0x102899) if n>16 else (17,0x1685B); c=crc(sp+s,w,p,1<<(w-1)); q=s+bits(c,w); last=o[-1][0]
        for i,b in enumerate(q):
            if i%4==0: o.append((1-last,f))
            o.append((b,f)); last=b
    return o+[(1,3 if f else 0)],n   # 여기까지가 CRC 구분 비트. ACK 부터는 부르는 쪽이 붙인다
for w,p,v in((15,0x4599,0x059E),(17,0x1685B,0x4F03),(21,0x102899,0xED841)): assert crc([b for ch in b'123456789' for b in bits(ch,8)],w,p,0)==v   # 공개된 검사값과 비교
def write(path,rate,W,R=None,asym=0,err=1.0,exp=None):   # W: [(값, ns)]. 1->0 은 ±5, 0->1 은 0~asym 늦게
    nl,ns,dl,ds=RATES[rate]; t=0; o=[]; pv=1
    for v,d in W:
        if v!=pv: o.append((t+((R.uniform(0,asym) if v else R.uniform(-5,5)) if R else 0),v)); pv=v
        t+=d*err
    with open(path,'w') as f: f.write(f'{nl} {ns} {dl} {ds} {len(o)} {int(t/5)+5000}\n'); f.writelines(f'{int(round(a/5))+100} {v}\n' for a,v in o)
    if exp is not None: open(path+'.exp','w').write(''.join(' '.join(map(str,e))+'\n' for e in exp))
def times(o,rate):   # 비트마다 길이(ns)
    nl,ns,dl,ds=RATES[rate]; L={0:nl*5,1:dl*5,2:ns*5+(dl-ds)*5,3:ds*5+(nl-ns)*5}; return [(b,L[f]) for b,f in o]
def traffic(path,seed,rate,N):   # 여러 형식을 섞고 12 % 쯤은 깨뜨린다. 정답: E 또는 F ide id fdf brs rtr dlc 데이터 ack
    R=random.Random(seed); W=[]; E=[]; dl=RATES[rate][2]; emit=lambda o: W.extend(times(o,rate))
    mid,_=frame(0,0x2a5,0,0,0,8,[0x5a]*8); emit(mid[40:]); emit([(0,0)]+[(1,0)]*11)   # 프레임 중간부터 듣기 시작
    for _ in range(N):
        fd=int(R.random()<.6) if rate else 0; ide=int(R.random()<.4); brs=int(fd and R.random()<.8); rtr=int(not fd and R.random()<.1); dlc=R.randrange(16) if fd else R.randrange(9); cid=R.getrandbits(29 if ide else 11); data=[R.choice([0,255,R.getrandbits(8),R.getrandbits(8)]) for _ in range(64)]; k=R.random()
        if k<.06 and not rtr and dlc and not fd: o,n=frame(ide,cid,fd,brs,rtr,dlc,data,R.randrange(999)); emit(o); emit([(1,0),(1,0)]+[(0,0)]*6+[(1,0)]*11); E.append(('E',))   # 데이터 한 비트가 뒤집힘
        elif k<.06 and fd and dlc>=8:   # CAN-FD 는 데이터, 끼운 비트, CRC 가운데 한 비트를 뒤집는다
            o,n=frame(ide,cid,fd,brs,rtr,dlc,data)
            while 1:   # 뒤집어서 1 이 11번 이어지면 쉬는 것과 구별되지 않으므로 다른 자리를 고른다
                p=R.randrange(50,len(o)-1); q=o[:]; q[p]=(1-o[p][0],o[p][1])
                if '1'*11 not in ''.join(str(b) for b,_ in q): break
            emit(q); emit([(1,0),(1,0)]+[(0,0)]*6+[(1,0)]*11); E.append(('E',))
        elif k<.12: o,n=frame(ide,cid,fd,brs,rtr,dlc,data); emit(o[:R.randrange(14,len(o)-12)]); emit([(0,0)]*R.randrange(6,13)+[(1,0)]*11); E.append(('E',))   # 중간에 오류 표시
        else: ack=int(R.random()<.9); o,n=frame(ide,cid,fd,brs,rtr,dlc,data); emit(o); emit([(1-ack,0)]+[(1,0)]*(11+(R.randrange(20) if R.random()<.3 else 0))); E.append(('F',ide,cid,fd,brs,rtr,dlc,bytes(data[:n]).hex() or '-',ack))
    write(path,rate,W,R,min(50,dl),1+R.uniform(-.003,.003),E)   # 보내는 쪽 시계 오차 ±0.3 %
