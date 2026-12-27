"""80x45 2채널 배치에서 패드와 넷을 만들고 route.txt 로 내보낸다. 단위 mm, 왼쪽 위 원점."""
import json,re,numpy as np
from scipy.optimize import linear_sum_assignment as lsa
from place import B,build
import sys
import os
HR=int(os.environ.get('HR','0')); FL=int(os.environ.get('FLIP','0'))
W,H,s=B[os.environ.get('BD','D')]; Q={q['r']:q for q in build(W,H,s)}
if FL:
    for q in Q.values():
        q['y']=round(H-q['y'],2)
        if q['t'] in('JT','AR2','Q14','OSC','HD'): q['rot']+=180
ball=json.load(open('ball.json')); io=set(ball['io']); bm=ball['m']
ROT_E=int(sys.argv[1]) if len(sys.argv)>1 else 0; ROT_S=int(sys.argv[2]) if len(sys.argv)>2 else 90
pads=[]; idx={}      # [x,y,w,h,net,through]
def rot(x,y,r):
    for _ in range(r//90%4): x,y=y,-x      # 화면에서 반시계 90도
    return x,y
def add(ref,n,cx,cy,x,y,w,h,r=0,th=0):
    X,Y=rot(x,y,r); 
    if r%180: w,h=h,w
    idx[ref,str(n)]=len(pads); pads.append([cx+X,cy+Y,w,h,None,th])
def two(ref,dx,w,h):
    q=Q[ref]; r=q['rot']
    for n,sg in((1,-1),(2,1)): add(ref,n,q['x'],q['y'],sg*dx,0,w,h,r)
for r,q in Q.items():
    t=q['t']; x,y,ro=q['x'],q['y'],q['rot']
    if t=='C4': two(r,.48,.5,.54)
    elif t=='C6': two(r,.75,.7,.9)
    elif t=='C8': two(r,1.0,1.1,1.36)
    elif t=='R6': two(r,.8,.7,.86)
    elif t=='LED': two(r,1.05,1.0,1.4)
    elif t=='FUS': two(r,2.05,1.0,3.5)
    elif t=='L25': two(r,1.0,.8,2)
    elif t=='L40': two(r,1.6,1.4,3.9)
    elif t=='DIP': two(r,3.81,.9,1.37) if 0 else two(r,3.81,1.37,.9)
    elif t=='BTN':
        for i,(a,b) in enumerate(((-2.1,-1.1),(2.1,-1.1),(-2.1,1.1),(2.1,1.1))): add(r,i+1,x,y,a,b,1.05,.65,ro)
    elif t=='OSC':
        for i,(a,b) in enumerate(((-1.1,.85),(1.1,.85),(1.1,-.85),(-1.1,-.85))): add(r,i+1,x,y,a,b,1.4,1.15,ro)
    elif t=='KF':
        for i in range(3): add(r,i+1,x,y,0,(1-i)*3.5,2,2,0,1.2)          # 1 H 아래, 3 G 위 (H6E 와 같은 방향)
    elif t=='TVS':
        add(r,1,x,y,-1,-.95,1,.65); add(r,2,x,y,-1,.95,1,.65); add(r,3,x,y,1,0,1,.65)
    elif t in('TRX','FL'):
        d=2.7 if t=='TRX' else 3.6
        for i in range(4): add(r,i+1,x,y,-d,(i-1.5)*1.27,1.6 if t=='TRX' else 1.9,.6,0 if t=='TRX' else s.get('fr',0)); add(r,8-i,x,y,d,(i-1.5)*1.27,1.6 if t=='TRX' else 1.9,.6,0 if t=='TRX' else s.get('fr',0))
    elif t=='S5':
        for i,(a,b) in enumerate(((-1.2,-.95),(-1.2,0),(-1.2,.95),(1.2,.95),(1.2,0),(1.2,-.95))): add(r,i+1,x,y,a,b,1,.6,ro)
    elif t=='BK':
        for i in range(6): add(r,i+1,x,y,(-.65 if i<3 else .65),(i%3-1)*.5*(1 if i<3 else -1),.5,.28)
    elif t=='AR2':
        for i in range(4): add(r,i+1,x,y,(i-1.5)*.5,.55,.28,.65,ro); add(r,8-i,x,y,(i-1.5)*.5,-.55,.28,.65,ro)
    elif t=='Q14':   # DHVQFN14: 1,14 짧은 변, 2-6 / 9-13 긴 변. 긴 변이 위아래가 되게 놓음
        add(r,1,x,y,-1.45,.25,.7,.28,ro); add(r,14,x,y,-1.45,-.25,.7,.28,ro); add(r,7,x,y,1.45,.25,.7,.28,ro); add(r,8,x,y,1.45,-.25,.7,.28,ro)
        for i in range(5): add(r,2+i,x,y,(i-2)*.5,1.2,.28,.7,ro); add(r,13-i,x,y,(i-2)*.5,-1.2,.28,.7,ro)
        add(r,15,x,y,0,0,1.5,.9)
    elif t=='HD':
        for i in range(14): add(r,i+1,x,y,(i//2-3)*2.54,(1.27 if i%2==0 else -1.27),1.6,1.6,ro,1.0)
    elif t=='JT':
        for i in range(10): add(r,i+1,x,y,5.62-1.25*i,1.65,.8,1.7,ro)
        for k,sg in((11,-1),(12,1)): add(r,k,x,y,sg*8.12,-1.2,2.2,3.1,ro)
    elif t=='USB':
        for n,v in dict(B8=-1.75,A5=-1.25,B7=-.75,A6=-.25,A7=.25,B6=.75,A8=1.25,B5=1.75).items(): add(r,n,5.1,y,2.47,v,1.3,.3)
        for n,v in dict(G1=-3.2,V1=-2.4,V2=2.4,G2=3.2).items(): add(r,n,5.1,y,2.47,v,1.3,.6)
        for n,(a,b) in dict(S1=(1.71,4.33),S2=(1.71,-4.33),S3=(-2.47,4.33),S4=(-2.47,-4.33)).items(): add(r,n,5.1,y,a,b,1.9,1.2,0,.6)
    elif t=='QFP':
        for n in range(1,101):
            sd,i=divmod(n-1,25); o=(i-12)*.5
            a,b,w,h=[(-7.7,o,1.5,.28),(o,7.7,.28,1.5),(7.7,-o,1.5,.28),(-o,-7.7,.28,1.5)][sd]; add(r,n,x,y,a,b,w,h,HR)
    elif t=='SDR':
        for n in range(1,55):
            a,b=(((n-1)-13)*.8,5.4) if n<=27 else (((54-n)-13)*.8,-5.4)   # 1번 왼쪽 아래
            add(r,n,x,y,a,b,.45,1.5,ROT_S)
    elif t=='BGA':
        R='ABCDEFGHJKLMNPRT'
        for b in bm: add(r,b,x,y,(int(b[1:])-8.5)*.8,(R.index(b[0])-7.5)*.8,.36,.36,ROT_E)
P=lambda r,n:pads[idx[r,str(n)]]
nets={}
def net(name,*pp):
    for r,n in pp:
        p=P(r,n); assert p[4] in(None,name),(r,n,p[4],name); p[4]=name
    nets.setdefault(name,[]).extend(idx[r,str(n)] for r,n in pp)
hp={'PA04':2,'PA05':1,'PA06':100,'PA07':99,'PA08':3,'PA24':87,'PA25':86,'PA26':82,'PA27':81,'PA28':80,'PA29':79,'PA30':78,'PA31':77,'PB00':63,'PB01':62,'PB02':61,'PB03':60,'PB04':59,'PB05':58,'PB06':54,'PB07':53,'PB08':52,'PB09':51,'PB10':50,'PB11':49,'PB12':48,'PB13':47,'PB14':46,'PB15':45,'PA00':25,'PA01':24,'PA10':5,'PA11':6,'PA12':11,'PA09':4}
M=lambda n:('U6',hp[n])
want=[]   # ECP5 의 자유 IO 가 필요한 넷: (넷, 목표점)
def f(name,tgt,*others): net(name,tgt,*others); want.append((name,tgt))
sd={2:'DQ0',4:'DQ1',5:'DQ2',7:'DQ3',8:'DQ4',10:'DQ5',11:'DQ6',13:'DQ7',15:'DQML',16:'WE',17:'CAS',18:'RAS',19:'CS',20:'BA0',21:'BA1',22:'A10',23:'A0',24:'A1',25:'A2',26:'A3',29:'A4',30:'A5',31:'A6',32:'A7',33:'A8',34:'A9',35:'A11',36:'A12',37:'CKE',38:'CLK',39:'DQMH',42:'DQ8',44:'DQ9',45:'DQ10',47:'DQ11',48:'DQ12',50:'DQ13',51:'DQ14',53:'DQ15'}
for n,k in sd.items(): f('SD_'+k,('U7',n))
for b,m,j in(('T11','PB04',0),('T10','PB05',1),('M10','PB06',2),('R11','PB07',3)): net('J_'+b,('U5',b),M(m),(f'RJ{j}',1))
for b,m,j in(('R9','PA10',4),('T9','PA11',5),('P9','PA12',6)): net('CFG_'+b,('U5',b),M(m),(f'RJ{j}',1))
for m in('PB10','PB11','PB12','PB13','PB14','PB15','PB02','PB03'): f('LK_'+m,M(m))
for c,(tx,rx) in((1,('PB00','PB01')),(2,('PB08','PB09'))):
    f(f'C{c}_TXM',M(tx)); f(f'C{c}_TX',(f'U{c}',1)); f(f'C{c}_RX',(f'U{c}',4),M(rx))
    net(f'C{c}_H',(f'U{c}',7),(f'D{c}',2),(f'CN{c}',1),(f'SW{c}',1)); net(f'C{c}_L',(f'U{c}',6),(f'D{c}',1),(f'CN{c}',2),(f'R{c}',2)); net(f'C{c}_T',(f'SW{c}',2),(f'R{c}',1))
# IO 헤더: 1 3V3, 2 GND, 3-12 신호, 13 14 GND. 버퍼 UQ0..3
hd=list(range(3,13)); ch=[]
for q in range(4):
    for a,y,oe in((2,3,1),(5,6,4),(9,8,10),(12,11,13)): ch.append((f'UQ{q}',a,y,oe))
ra=[(f'RN{q}',i) for q in range(4) for i in range(4)]
use=[(0,'i'),(1,'i'),(2,'i'),(3,'i'),(4,'g'),(5,'g'),(6,'g'),(7,'g'),(8,'o'),(9,'o')]
inn=[ch[k] for k in(0,1,2,3,4,5,8,9)]; out=[ch[k] for k in(6,7,10,11)]; trg=[ch[12],ch[13]]; gi=0
slot=[0,1,2,3,4,5,8,9,12,13]
for k,typ in use:
    a,i=ra[slot[k]]; net(f'X{k}',('CN5',hd[k]),(a,8-i)); nn=f'Y{k}'; net(nn,(a,i+1))
    if typ in'ig': b=inn[k]; net(nn,(b[0],b[1])); f(f'IN{k}',(b[0],b[2]))
    if typ=='g': b=out[gi]; gi+=1; net(nn,(b[0],b[2])); f(f'GO{k}',(b[0],b[1])); f(f'OE{k}',(b[0],b[3]))
    if typ=='o': b=trg[k-8]; net(nn,(b[0],b[2])); f(f'TR{k}',(b[0],b[1]))
f('CLK25',('X2',3))
for i in range(4): f(f'LED{i}',(f'RL{i}',2)); net(f'LK{i}',(f'RL{i}',1),(f'LED{i}',1))
for n,p in dict(PA26=1,PA28=2,PA30=3,PA29=5,PA27=6,PA31=7).items(): net('F_'+n,M(n),('U11',p))
for n,p in dict(PA04=2,PA05=3,PA06=4,PA07=5,PA08=6,PA01=7,PA00=8).items(): net('T_'+n,M(n),('CN6',p))
net('USB_P',('U6',72),('ESD',1),('USB','A6'),('USB','B6')); net('USB_N',('U6',73),('ESD',3),('USB','A7'),('USB','B7'))
net('CC1',('USB','A5'),('RC0',1)); net('CC2',('USB','B5'),('RC1',1)); net('BOOT0',('U6',19),('B_USER',1),('RB0',1)); net('BOOT1',('U6',18),('RB1',1)); net('RSTN',('U6',26),('B_RESET',1),('RRS',1),('CRS',1)); net('XI',('U6',74),('X1',1),('CX1',1)); net('XO',('U6',75),('X1',3),('CX2',1)); net('DC_LP',('U6',29),('LM',1)); net('VDD_SOC_OUT',('LM',2),('CD0',1),('CD1',1),('U6',21)); net('OTPCAP',('U6',23),('COT',1)); net('PMCCAP',('U6',33),('CPM',1))
# ECP5 핀 선택: 직선거리 합이 가장 작은 짝(서로 교차하지 않음)
free=sorted(b for b in io if P('U5',b)[4] is None); ec=Q['U5']
C=np.array([[np.hypot(P('U5',b)[0]-P(*t)[0],P('U5',b)[1]-P(*t)[1]) + .15*np.hypot(P('U5',b)[0]-ec['x'],P('U5',b)[1]-ec['y'])*-1 for b in free] for _,t in want])
clk=[i for i,b in enumerate(free) if 'PCLKT' in bm[b]]
for k,(n,_) in enumerate(want):
    if n=='CLK25': C[k,[i for i in range(len(free)) if i not in clk]]+=1e3
i,j=lsa(C)
asg={want[a][0]:free[b] for a,b in zip(i,j)}
if ROT_E==0 and ROT_S==90: asg['LK_PB11'],asg['C2_TXM']=asg['C2_TXM'],asg['LK_PB11']      # SCLK 를 클럭 전용 입력(PCLKT)으로
for a,b in asg.items(): net(a,('U5',b))
print('SCLK',asg['LK_PB11'],bm[asg['LK_PB11']],'CAN2_TX_MCU',asg['C2_TXM'])
# 나머지 패드는 전원/GND 로 보고 비아로 내층에 내린다. 안 쓰는 ECP5 IO 와 부품 자체의 빈 핀은 제외
PW={7,17,20,44,57,69,83,94,8,10,16,22,32,43,56,66,70,76,84,95,9,15,85,96,42,55,31,33,23,67,65,64,71,30,28,21,68,27}
skip={('U7','40')}; sink=0
for (r,n),k in idx.items():
    p=pads[k]
    if p[4] or p[5]: continue
    if r=='U5' and n in io: continue
    if r=='U6' and int(n) not in PW: continue
    if (r,n) in skip or r in('ESD',) and n in'46' or r in('B_USER','B_RESET') and n!='3' or r=='USB' and n in('A8','B8') : continue
    if r in('UB0','UB1','LB0','LB1','LM'): continue                      # 벅 주변은 짧은 동박 면으로 잇는 곳
    p[4]=f'P{k}'; nets[p[4]]=[k]; sink+=1
holes=[(q['x'],q['y'],3.05) for q in Q.values() if q['t']=='HOLE']
names=list(nets); ni={n:i for i,n in enumerate(names)}
with open('route.txt','w') as o:
    print(W,H,len(pads),len(names),len(holes),file=o)
    for p in pads: print(*[round(v,3) for v in p[:4]],ni.get(p[4],-1),p[5],file=o)
    for n in names: print(len(nets[n]),*nets[n],int(n[0]=='P' and n[1:].isdigit()),file=o)
    for h in holes: print(*h,file=o)
json.dump(dict(names=names,pads=pads,idx={f'{a}.{b}':k for (a,b),k in idx.items()}),open('net.json','w'))
if not os.environ.get('Q'): print('패드',len(pads),'신호 넷',len(names)-sink,'전원/GND 비아 넷',sink,'ECP5 사용 IO',len(want))
