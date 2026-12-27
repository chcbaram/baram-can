import json,math,collections
from scipy.spatial import cKDTree
d=json.load(open('net.json'));names=d['names'];pads=d['pads'];inv={v:k for k,v in d['idx'].items()}
T=[];V=[];L=collections.Counter()
for l in open('out.txt'):
    a=list(map(int,l.split()));n=a[0];k=a[3];t=[tuple(a[4+3*i:7+3*i]) for i in range(k)];o=4+3*k;vs=[(a[o+1+2*i],a[o+2+2*i]) for i in range(a[o])]
    if a[1] or a[2]: print('미해결',names[n],[inv[i] for i,p in enumerate(pads) if p[4]==names[n]],t[len(t)//2] if t else '')
    T+=[(z*1000+x*.1,y*.1,n) for z,x,y in t];V+=[(x*.1,y*.1,n) for x,y in vs];L[n]=len(t)*.1
# 독립 간격 검사: 선-선 .2, 비아-선 .375, 비아-비아 .55, 패드-선 .15, 패드-비아 .325
e=1e-3;bad=collections.Counter();tt=cKDTree([(a,b) for a,b,_ in T])
for i,j in tt.query_pairs(.2-e): bad['선-선']+=T[i][2]!=T[j][2]
vt=cKDTree([(a,b) for a,b,_ in V])
for i,j in vt.query_pairs(.55-e): bad['비아-비아']+=V[i][2]!=V[j][2]
for z in(0,1000):
    for (a,b,n),r in zip(V,tt.query_ball_point([(a+z,b) for a,b,_ in V],.375-e)): bad['비아-선']+=any(T[k][2]!=n for k in r)
ni={n:i for i,n in enumerate(names)}
for p in pads:
    q=ni.get(p[4],-1);R=math.hypot(p[2],p[3])/2+.4
    for z in((0,1000) if p[5] else (0,)):
        for k in tt.query_ball_point((p[0]+z,p[1]),R):
            a,b,n=T[k]
            if n!=q and math.hypot(max(0,abs(a-z-p[0])-p[2]/2),max(0,abs(b-p[1])-p[3]/2))<.15-e: bad['패드-선']+=1
    for k in vt.query_ball_point(p[:2],R):
        a,b,n=V[k]
        if n!=q and math.hypot(max(0,abs(a-p[0])-p[2]/2),max(0,abs(b-p[1])-p[3]/2))<.325-e: bad['패드-비아']+=1
print('간격 위반',dict(bad),'비아',len(V),'신호선 총길이 %.0f mm'%sum(v for n,v in L.items() if not(names[n][0]=='P' and names[n][1:].isdigit())))
for pre in('SD_','LK_PB1','J_','F_','USB','C1_'): 
    s=[L[i] for i,n in enumerate(names) if n.startswith(pre)];print(pre,len(s),'길이 %.0f~%.0f mm'%(min(s),max(s)))
