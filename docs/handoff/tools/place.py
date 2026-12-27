"""배치 검사. 원점 왼쪽 위, mm. T: 종류 -> (차지하는 폭,높이,몸체 폭,높이,두께) rot 0 기준"""
import json
T={'KF':(7.16,11.71,7.1,11.6,8.8),'TVS':(3.1,3.0,1.3,2.9,1.0),'TRX':(7.1,4.95,3.9,4.9,1.6),'DIP':(9.0,2.9,5.4,2.8,2.6),
'R6':(2.4,.95,1.6,.8,.5),'C4':(1.4,.6,1,.5,.5),'C6':(2.3,.95,1.6,.8,.8),'C8':(3.5,1.45,2,1.25,1.25),'ARR':(3.3,2.5,3.2,1.6,.5),
'BGA':(14.2,14.2,14,14,1.7),'QFP':(16.6,16.6,14,14,1.5),'SDR':(22.4,12.4,22.2,10.16,1.1),'T20':(6.7,7.3,6.5,4.4,1.1),'T14':(5.2,7.3,5,4.4,1.1),
'FL':(5.3,9.4,5.24,5.28,2.0),'USB':(8.5,10,7.35,8.94,3.2),'FUS':(5.2,3.6,4.5,3.2,1.0),'L25':(2.8,2.2,2.5,2,1.2),'L40':(4.7,4.3,4,4,3),
'BK':(1.9,1.9,1.5,1.5,.9),'S5':(3.8,3.1,1.6,2.9,1.1),'BTN':(5.4,3.3,4.2,3.2,2.5),'LED':(3.3,1.4,2,1.25,.8),'OSC':(3.8,3.0,3.2,2.5,1.0),
'Q14':(3.9,3.4,3,2.5,1.0),'AR2':(2.2,1.8,2,1,.4),'JT':(18.5,6.4,17.3,4.3,3.5),'HD':(17.9,4.9,17.8,4.9,8.5),'HOLE':(6,6,0,0,0)}
def build(W,H,s):
    P=[]
    def p(r,t,x,y,rot=0,n=''): P.append(dict(r=r,t=t,x=round(x,2),y=round(y,2),rot=rot,n=n))
    for i in range(s.get('nc',4)):                                   # CAN 4채널
        y=H/2+(i-(s.get('nc',4)-1)/2)*s['pitch']; k=i+1
        p(f'CN{k}','KF',3.6,y,n=f'CAN{k}'); p(f'D{k}','TVS',9.0,y); p(f'U{k}','TRX',14.4,y+2.6); p(f'SW{k}','DIP',15.4,y-1.75)
        p(f'R{k}','R6',12.1,y-3.9); p(f'C{k}','C4',18.5,y+4.0,90); p(f'C{k}b','C4',18.5,y+1.6,90)
    for j,(x,y) in enumerate(s['holes']): p(f'H{j}','HOLE',x,y)
    def ring(pre,cx,cy,d,n,pitch,sides='TBLR',t='C4'):   # 칩 둘레 커패시터
        k=0
        for sd in sides:
            for i in range(n):
                o=(i-(n-1)/2)*pitch; k+=1
                x,y,r={'T':(cx+o,cy-d,90),'B':(cx+o,cy+d,90),'L':(cx-d,cy+o,0),'R':(cx+d,cy+o,0)}[sd]; p(f'{pre}{k}',t,x,y,r)
    fx,fy=s['fpga']; p('U5','BGA',fx,fy,n='ECP5'); ring('CF',fx,fy,8.0,s.get('nf',5),2.4)
    mx,my=s['mcu']; p('U6','QFP',mx,my,n='HPM5361'); ring('CM',mx,my,9.25,s.get('nm',3),s.get('pm',4.4),s.get('ms','TB'))
    dx,dy=s['sdr']; dv=s.get('dv',0); p('U7','SDR',dx,dy,dv,n='SDRAM')
    for i in range(6):
        if dv: p(f'CS{i}','C4',dx+6.8,dy-9+3.6*i,90); continue
        p(f'CS{i}','C4',dx-9+3.6*i,dy+s.get('cs',6.9))
    hx=s['hd']; p('CN5','HD',hx,2.55,n='EXT IO')
    if 'q4' in s:
        for i in range(4): p(f'RN{i}','AR2',hx+(i-1.5)*4.1,s['q4'][0]); p(f'UQ{i}','Q14',hx+(i-1.5)*4.1,s['q4'][1])
    else:
        for i in range(3): p(f'RN{i}','ARR',hx+(-5.45,.75,6.2)[i],6.5)
        p('U8','T20',hx-5.45,11.6,n='245'); p('U9','T14',hx+.75,11.6,n='125'); p('U10','T14',hx+6.2,11.6,n='125')
    p('CN6','JT',s['jt'],3.3,n='JTAG')
    x,y,r=s['fl']; p('U11','FL',x,y,r,n='FLASH')
    x,y,r=s['xt']; p('X1','OSC',x,y,r,n='24M')
    x,y,r=s['osc']; p('X2','OSC',x,y,r,n='25M')
    p('USB','USB',W-4.25,s['usby'],n='USB-C')
    for k in('esd','fus'):
        x,y,r=s[k]; p(k.upper(),{'esd':'S5','fus':'FUS'}[k],x,y,r)
    for i,(x,y) in enumerate(s['bk']):                   # 벅 2개
        p(f'UB{i}','BK',x,y,n=('1.1V','3.3V')[i]); p(f'LB{i}','L25',x+2.6,y,0); p(f'CI{i}','C6',x-.2,y+2.0); p(f'CO{i}','C8',x+3.6,y+2.2)
    x,y,r=s['ldo']; p('UL','S5',x,y,r,n='2.5V'); x,y,r=s['ldc']; p('CL','C6',x,y,r)
    x,y,r=s['l40']; p('LM','L40',x,y,r)
    for n,(x,y,r) in zip(('RESET','USER'),s['btn']): p('B_'+n,'BTN',x,y,r,n=n)
    for i,(x,y,r) in enumerate(s['led']): p(f'LED{i}','LED',x,y,r)
    for e in s.get('ex',[]): p(*e)
    for q in P:                                          # USB 왼쪽, CAN 오른쪽(사용자 선호), 커넥터 위쪽(HPM 핀 방향에 맞춤)
        q['x']=round(W-q['x'],2)
        if q['t'] in('KF','TVS','USB'): q['rot']=180
    if s.get('final'):                                   # 45 mm 확정판: 빠졌던 부품(최종 좌표, USB 왼쪽 기준)
        q=[a for a in P if a['r']=='X1'][0]; q['x'],q['y']=25.6,10.2      # 크리스털을 XTAL 핀(74,75) 가까이로
        for a in P:
            if a['r']=='B_USER': a['n']='BOOT'
        ry=[a for a in P if a['r']=='RN0'][0]['y']
        for e in [('CX1','C4',28.7,9.3,0),('CX2','C4',28.7,10.5,0),('CD0','C8',22.9,34.2,0),('CD1','C8',22.9,36.0,0),('CDI','C6',13.6,33.6,0),('COT','C6',13.6,34.8,0),('CPM','C6',13.6,36.0,0),
          ('RRS','C4',10.6,33.6,0),('CRS','C4',10.6,34.8,0),('RB0','C4',10.6,32.4,0),('RB1','C4',10.6,36.0,0),('CVA','C4',26.95,20,90),('CVR','C4',21.5,10.4,0),
          ('CB0','C4',46.7,ry,90),('CB1','C4',50.8,ry,90),('CB2','C4',54.9,ry,90),('CB3','C4',59.0,ry,90),('CFL','C4',34.8,9.5,0),('CXO','C4',54.2,33.1,90),('CVB','C6',6.9,9.8,0),
          ('CE0','C6',46.2,33.1,0),('CE1','C6',56.6,33.1,0),('CSB','C6',34.8,37.6,0)]: p(*e)
    return P
def bb(q,i=0):
    w,h=T[q['t']][i:i+2]
    if q['rot']%180: w,h=h,w
    return q['x']-w/2,q['y']-h/2,q['x']+w/2,q['y']+h/2
def check(P,W,H,gap=.2):
    bad=[];mn=9
    for i,a in enumerate(P):
        A=bb(a)
        if min(A[0],A[1],W-A[2],H-A[3])<-.01: bad.append(('edge',a['r'],[round(v,1) for v in A]))
        for b in P[:i]:
            B=bb(b); g=max(B[0]-A[2],A[0]-B[2],B[1]-A[3],A[1]-B[3]); mn=min(mn,g)
            if g<gap-1e-6: bad.append((a['r'],b['r'],round(g,2)))
    use=sum((lambda c:(c[2]-c[0])*(c[3]-c[1]))(bb(q)) for q in P)/(W*H)
    return bad,round(mn,2),round(use*100)
def two(H,pitch=11.9):                                              # 2채널: 주요 칩 중심을 모두 y=H/2 에
    c=H/2; g=(c-8.7-5-5.2)/3; e=c-20; bk=c+15.8+e*.46; m=62
    return (80,H,dict(nc=2,pitch=pitch,holes=[(3.05,3.05),(3.05,H-3.05),(76.95,3.05),(76.95,H-3.05)],fpga=(29.2,c),mcu=(m,c),nm=4,pm=3.6,sdr=(45.2,c),dv=90,hd=29.2,jt=m,
      q4=(5+g+.9,5+2*g+3.5),fl=(45.2,(c-11.2)/2,90),xt=(m,(6.5+c-9.95)/2,0),osc=(29.2,c+10.6,0),usby=c,esd=(73,c+7.6,90),fus=(73,c-8.1,90),
      bk=[(56.45,bk),(63.5,bk)],ldo=(71.4,bk-.6,0),ldc=(71.4,bk+2.0,0),l40=(m,c+12.35+e*.25,0),btn=[(78.3,c-9.4,90),(78.3,c+9.4,90)],
      led=[(9+3*i,3.0,90) for i in range(4)],ex=[(f'RL{i}','C4',9+3*i,6.2,90) for i in range(4)]+[(f'RJ{i}','C4',29.2+(i-3)*1.6,c+13.3,90) for i in range(7)]
      +[(f'RS{i}','C4',45.2+(i-1)*1.6,c+13.3,90) for i in range(3)]+[('RC0','C4',73,c+10.3,0),('RC1','C4',73,c+11.3,0)]))
B={
'A':(100,60,dict(pitch=11.9,holes=[(3.05,3.05),(3.05,56.95),(96.95,3.05),(96.95,56.95)],fpga=(35,27.5),mcu=(66,27.5),ms='TBL',sdr=(38,46.5),hd=35,jt=66,
  fl=(63,13,90),xt=(75,13.5,90),osc=(48.5,27.5,90),usby=30,esd=(87.5,30,0),fus=(86.5,38.5,90),bk=[(62,44),(74,44)],ldo=(63,51.5,0),ldc=(68,51.5,0),l40=(80,24,0),
  btn=[(94,14.5,90),(94,45.5,90)],led=[(73.5,56,90),(76.5,56,90),(79.5,56,90),(82.5,56,90)])),
'B':(80,50,dict(pitch=11.95,holes=[(23.4,3.05),(23.4,46.95),(76.95,3.05),(76.95,46.95)],fpga=(29.6,24.5),mcu=(54.5,25.5),sdr=(38.3,40.8),hd=35.6,jt=55,cs=7.0,
  fl=(51.5,10.2,90),xt=(59.5,10.2,0),osc=(41.8,24.5,90),usby=25,esd=(69,25,0),fus=(66.3,33,90),bk=[(54,38.2),(54,43.6)],ldo=(62.6,39.4,90),ldc=(62.5,44,0),l40=(66.8,16.5,90),
  btn=[(77.5,13.5,90),(77.5,36.5,90)],led=[(57.4,48.4,0),(61.4,48.4,0),(65.4,48.4,0),(69.4,48.4,0)])),
'D':(lambda t:(t[0],t[1],dict(t[2],final=1)))(two(45,13.97)),'E':two(40,13.97),'F':two(50,13.97),
'C':(70,50,dict(pitch=11.95,holes=[(23.4,3.05),(23.4,46.95),(66.95,3.05),(66.95,46.95)],fpga=(29,24.5),mcu=(48.4,25.4),sdr=(38.6,41.75),hd=35.6,jt=54.3,cs=6.9,
  fl=(51.5,10.2,90),xt=(59.2,10.2,0),osc=(63.3,10.2,0),usby=25,esd=(59.2,25,0),fus=(59.2,32,90),bk=[(52,38.0),(52,43.4)],ldo=(60.9,37.7,90),ldc=(60.6,43,0),l40=(60,16.5,0),
  btn=[(67.5,13.5,90),(67.5,36.5,90)],led=[(52.5,48,0),(56.3,48,0),(60.1,48,0)])),
}
if __name__=='__main__':
    import cairocffi as c
    out={}
    for k,(W,H,s) in B.items():
        P=build(W,H,s); bad,mn,use=check(P,W,H); print(k,W,H,'parts',sum(q['t']!='HOLE' for q in P),'min gap',mn,'use%',use); [print('  ',b) for b in bad]
        out[k]=dict(W=W,H=H,R=3 if k in 'DEF' else 0,P=P,use=use,gap=mn)
        Z=12; S=c.ImageSurface(c.FORMAT_RGB24,int(W*Z),int(H*Z)); g=c.Context(S); g.scale(Z,Z); g.set_source_rgb(.35,.2,.5); g.paint(); g.set_font_size(1.5)
        for q in P:
            a=bb(q); g.set_source_rgb(.85,.8,.6); g.rectangle(a[0],a[1],a[2]-a[0],a[3]-a[1]); g.fill()
            a=bb(q,2); g.set_source_rgb(.2,.2,.2); g.rectangle(a[0],a[1],a[2]-a[0],a[3]-a[1]); g.fill()
            g.set_source_rgb(1,.3,.3); g.move_to(bb(q)[0],q['y']+.5); g.show_text(q['n'] or (q['r'] if T[q['t']][0]>2.5 else ''))
        S.write_to_png(f'{k}.png')
    out['T']=T; json.dump(out,open('place.json','w'))
