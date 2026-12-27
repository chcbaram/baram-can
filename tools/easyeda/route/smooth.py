"""선 곧게 펴기: 패드·비아·갈림길 사이의 선을 45도 단위의 더 짧고 덜 꺾인 길로 바꾼다. 간격을 지키는 것만 받는다. 손배선과 비아는 그대로 둔다.
tidy.py 다음에 돌린다. build/routes.json -> build/routes.json"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan
R=json.load(open(rt.B+'routes.json')); P=[p for p in plan.P]; vias=R['vias']; Kp=lambda x,y:(round(x,3),round(y,3))
man={(s[0],s[1],*sorted((Kp(s[2],s[3]),Kp(s[4],s[5])))) for s in plan.segs}
isman=lambda s:s[0] in plan.MANUAL or (s[0],s[1],*sorted((Kp(s[2],s[3]),Kp(s[4],s[5])))) in man
def pd(px,py,a,b,c,d):
    dx,dy=c-a,d-b; L=dx*dx+dy*dy; k=max(0,min(1,((px-a)*dx+(py-b)*dy)/L)) if L else 0; return math.hypot(px-a-k*dx,py-b-k*dy)
def ss(a,b,c,d):
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    if o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0: return 0
    return min(pd(*a,*c,*d),pd(*b,*c,*d),pd(*c,*a,*b),pd(*d,*a,*b))
def rs(p,a,b):
    if p.kind=='oval': h=min(p.hw,p.hh); u,v=p.hw-h,p.hh-h; return ss((p.x-u,p.y-v),(p.x+u,p.y+v),a,b)-h
    x0,y0,x1,y1=p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh
    if any(x0<=q[0]<=x1 and y0<=q[1]<=y1 for q in(a,b)): return 0
    c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; return min(ss(a,b,c[i],c[(i+1)%4]) for i in range(4))
# ---- 1 mm 칸 찾아보기
G=collections.defaultdict(set); O={}
def cells(x0,y0,x1,y1,m): return [(i,j) for i in range(int(math.floor(min(x0,x1)-m)),int(math.floor(max(x0,x1)+m))+1) for j in range(int(math.floor(min(y0,y1)-m)),int(math.floor(max(y0,y1)+m))+1)]
def add(k,o):
    O[k]=o
    for c in cells(*o[1],o[2]): G[c].add(k)
def rem(k):
    for c in cells(*O[k][1],O[k][2]): G[c].discard(k)
    del O[k]
for i,p in enumerate(P): add(('p',i),('p',(p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh),0,p))
for i,v in enumerate(vias): add(('v',i),('v',(v[1],v[2],v[1],v[2]),v[4]/2,v))
for i,(x,y,r) in enumerate(plan.PEGS): add(('g',i),('g',(x,y,x,y),r,None))
B5=[p for p in P if p.ref in plan.BGA]; bx=(min(p.x for p in B5)-.8,min(p.y for p in B5)-.8,max(p.x for p in B5)+.8,max(p.y for p in B5)+.8) if B5 else (9,9,-9,-9)
def clear(n,l,a,b,w,tip=False):   # tip: 패드에서 막 나온 토막
    ina=all(bx[0]<q[0]<bx[2] and bx[1]<q[1]<bx[3] for q in(a,b)); g=.128 if ina else .155; h=w/2; seen=set()
    if max(abs(a[0]),abs(b[0]))+h>rt.W2-.3 or max(abs(a[1]),abs(b[1]))+h>rt.H2-.3: return False
    for c in cells(*a,*b,h+.25):
        for k in G.get(c,()):
            if k in seen: continue
            seen.add(k); t,q,r,o=O[k]
            if t=='s':
                if o[0]!=n and o[1]==l and ss(a,b,(o[2],o[3]),(o[4],o[5]))-h-r<g: return False
            elif t=='v':
                if o[0]!=n and pd(q[0],q[1],*a,*b)-h-r<(plan.TV if ina else .155): return False
            elif t=='g':
                if pd(q[0],q[1],*a,*b)-h-r<.305: return False
            else:
                if o.ref=='MH':
                    if pd(o.x,o.y,*a,*b)-h<3.2: return False
                elif l in o.L:
                    d=rs(o,a,b)-h
                    if o.net!=n and d<(.206 if o.hole else .154): return False
                    if o.net==n and d<.05 and not tip: return False   # 자기 패드를 새로 스치지 않는다(패드 쪽 토막은 따로 남긴다)
    for q in plan.KEEP1:
        if l==1 and n!='GND' and rs(type('K',(),dict(kind='rect',x=(q[0]+q[2])/2,y=(q[1]+q[3])/2,hw=(q[2]-q[0])/2,hh=(q[3]-q[1])/2)),a,b)-h<.16: return False
    return True
# ---- 다른 선이 중간에 붙는 자리에서 자른다
segs=[list(s) for s in R['segs']]; ends=collections.defaultdict(list)
for s in segs: ends[s[0],s[1]]+=[(s[2],s[3]),(s[4],s[5])]
for v in vias: ends[v[0],1].append((v[1],v[2])); ends[v[0],2].append((v[1],v[2]))
out=[]
for s in segs:
    L=math.hypot(s[4]-s[2],s[5]-s[3]); t=sorted({round(((x-s[2])*(s[4]-s[2])+(y-s[3])*(s[5]-s[3]))/L/L,5) for x,y in ends[s[0],s[1]] if L>1e-3 and pd(x,y,*s[2:6])<2e-3 and min(math.hypot(x-s[2],y-s[3]),math.hypot(x-s[4],y-s[5]))>2e-3}) if not isman(s) else []
    q=[(s[2],s[3])]+[(round(s[2]+k*(s[4]-s[2]),4),round(s[3]+k*(s[5]-s[3]),4)) for k in t]+[(s[4],s[5])]
    for a,b in zip(q,q[1:]):
        if math.hypot(a[0]-b[0],a[1]-b[1])>1e-3: out.append([s[0],s[1],*a,*b,s[6]])
u={}; 
for s in out: u.setdefault((s[0],s[1],*sorted((Kp(s[2],s[3]),Kp(s[4],s[5])))),s)
segs=list(u.values()); own=collections.defaultdict(list)
for p in P: own[p.net].append(p)
VK={(v[0],Kp(v[1],v[2])) for v in vias}; E=collections.defaultdict(list)
for i,s in enumerate(segs):
    add(('s',i),('s',tuple(s[2:6]),s[6]/2,s))
    for a in(2,4): E[s[0],s[1],Kp(s[a],s[a+1])].append(i)
def inpad(n,l,x,y,m=.049): return [p for p in own[n] if l in p.L and abs(x-p.x)<=p.hw+m and abs(y-p.y)<=p.hh+m]
def free(n,l,k,w):
    q=E[n,l,k]; return len(q)==2 and (n,k) not in VK and not inpad(n,l,*k) and all(abs(segs[i][6]-w)<1e-4 and not isman(segs[i]) for i in q)
used=set(); D8=[(math.cos(i*math.pi/4),math.sin(i*math.pi/4)) for i in range(8)]
def dr(a,b):
    x,y=b[0]-a[0],b[1]-a[1]; m=math.hypot(x,y)
    if m<1e-4: return None
    t=math.atan2(y,x)/(math.pi/4); k=round(t); return k%8 if abs(t-k)<.02 else -1
def ways(a,b):   # a 에서 b 까지 45도 단위의 길
    dx,dy=b[0]-a[0],b[1]-a[1]; X,Y=abs(dx),abs(dy)
    if min(X,Y)<1e-3 or abs(X-Y)<1e-3: return [[a,b]]
    sx,sy=(dx>0)*2-1,(dy>0)*2-1; m=min(X,Y); st=(X-m,Y-m); r=lambda x,y:(round(x,4),round(y,4)); o=[]
    for f in(0,1,.5): p=r(a[0]+sx*st[0]*f,a[1]+sy*st[1]*f); q=r(p[0]+sx*m,p[1]+sy*m); o.append([z for i,z in enumerate((a,p,q,b)) if i==0 or math.hypot(z[0]-(a,p,q,b)[i-1][0],z[1]-(a,p,q,b)[i-1][1])>1e-3])
    return o
chg=0; L0=L1=0; nb0=nb1=0; new=[]
for i0,s0 in enumerate(list(segs)):
    if i0 in used or isman(s0) or (getattr(plan,'ONLY',None) and s0[0] not in plan.ONLY): continue
    n,l,w=s0[0],s0[1],s0[6]; chain=[i0]; used.add(i0); pts=[(s0[2],s0[3]),(s0[4],s0[5])]
    for side in(1,0):
        while True:
            e=pts[-1] if side else pts[0]; k=Kp(*e)
            if not free(n,l,k,w): break
            j=next((j for j in E[n,l,k] if j not in used),None)
            if j is None: break
            t=segs[j]; f=(t[4],t[5]) if Kp(t[2],t[3])==k else (t[2],t[3]); used.add(j); chain.append(j); pts.append(f) if side else pts.insert(0,f)
    if len(pts)<3: continue
    # 패드에서 나오는 토막은 패드 밖 0.06 까지 그대로 둔다
    def stub(q):
        a,b=q[0],q[1]; I=inpad(n,l,*a,0)
        if not I: return q,None
        L=math.hypot(b[0]-a[0],b[1]-a[1]); d=dr(a,b); t=0
        while t<L and any(rs(p,(a[0]+(b[0]-a[0])*t/L,a[1]+(b[1]-a[1])*t/L),(a[0]+(b[0]-a[0])*t/L,a[1]+(b[1]-a[1])*t/L))-w/2<.06 for p in I): t+=.02
        if t>=L-.03: return q[1:],(a,d)
        c=(round(a[0]+(b[0]-a[0])*t/L,4),round(a[1]+(b[1]-a[1])*t/L,4)); return [c]+q[1:],(a,d)
    q,h0=stub(pts); q,h1=stub(q[::-1]) if len(q)>1 else (q,None); q=q[::-1]
    if len(q)<3 or (h0 and h0[1]==-1) or (h1 and h1[1]==-1): continue
    for j in chain: rem(('s',j))
    # 긴 토막은 중간 점을 넣어 더 다양한 길을 본다
    z=[q[0]]
    for a,b in zip(q,q[1:]):
        m=math.hypot(b[0]-a[0],b[1]-a[1]); c=min(6,int(m/.8))
        for t in range(1,c+1): z.append((round(a[0]+(b[0]-a[0])*t/(c+1),4),round(a[1]+(b[1]-a[1])*t/(c+1),4)))
        z.append(b)
    orig={(z[i],z[i+1]) for i in range(len(z)-1)}; N=len(z); best=[{} for _ in range(N)]; best[0]={(h0[1] if h0 else None):(0,None)}; memo={}
    def okk(a,b):
        if (a,b) in orig: return True
        k=(a,b)
        if k not in memo: memo[k]=clear(n,l,a,b,w,(dr(a,b) or 0)%2==1 and (a==z[0] and h0 is not None or b==z[-1] and h1 is not None))
        return memo[k]
    turn=lambda a,b:0 if a is None or b is None or a==b else (.12 if min((a-b)%8,(b-a)%8)==1 else .9 if min((a-b)%8,(b-a)%8)==2 else 50)
    for i in range(N-1):
        if not best[i]: continue
        for j in range(i+1,min(N,i+28)):
            for W in (ways(z[i],z[j]) if j>i+1 else [[z[i],z[j]]]):
                ds=[dr(a,b) for a,b in zip(W,W[1:])]
                if -1 in ds and j>i+1: continue
                ln=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(W,W[1:])); inner=sum(turn(a,b) for a,b in zip(ds,ds[1:]))
                lo=min(v[0] for v in best[i].values())+ln+inner
                if best[j] and lo>=max(v[0] for v in best[j].values()) and len(best[j])>=8: continue
                if not all(okk(a,b) for a,b in zip(W,W[1:])): continue
                for d,(c,_) in list(best[i].items()):
                    c2=c+ln+inner+turn(d,ds[0])
                    if ds[-1] not in best[j] or c2<best[j][ds[-1]][0]-1e-6: best[j][ds[-1]]=(c2,(i,d,W))
    he=(h1[1]+4)%8 if h1 else None; d=min(best[-1],key=lambda k:best[-1][k][0]+turn(k,he)); path=[]; j=N-1
    while j>0: _,(i,dd,W)=best[j][d]; path=W[:-1]+path; j,d=i,dd
    path.append(z[-1]); full=([h0[0]] if h0 else [])+path+([h1[0]] if h1 else []); o=[full[0]]
    for a in full[1:]:
        if math.hypot(a[0]-o[-1][0],a[1]-o[-1][1])<1e-3: continue
        if len(o)>1 and dr(o[-2],o[-1])==dr(o[-1],a)!=-1: o[-1]=a
        else: o.append(a)
    L0+=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(pts,pts[1:])); L1+=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(o,o[1:])); nb0+=len(pts)-2; nb1+=len(o)-2; chg+=1
    for j in chain: segs[j]=None
    for a,b in zip(o,o[1:]):
        k=('n',len(new)); t=[n,l,*a,*b,w]; new.append(t); O[k]=None; add(k,('s',tuple(t[2:6]),w/2,t))
segs=[s for s in segs if s]+new
# 관통 패드와의 간격이 0.2 에 걸치는 가로·세로 선은 0.01 떼어 놓는다(EasyEDA 는 mil 로 반올림해 0.199 로 읽는다). 양 끝은 이웃 선의 방향을 지켜 옮긴다
J=collections.defaultdict(list)
for i,s in enumerate(segs):
    for a in(2,4): J[s[0],s[1],Kp(s[a],s[a+1])].append((i,a))
for s in segs:
    ax=2 if abs(s[2]-s[4])<1e-4 else 3 if abs(s[3]-s[5])<1e-4 else 0
    q=next((p for p in P if ax and p.hole and p.ref!='MH' and p.net!=s[0] and .19<rs(p,(s[2],s[3]),(s[4],s[5]))-s[6]/2<.2035),None)
    if not q or isman(s): continue
    d=math.copysign(.01,s[ax]-(q.x if ax==2 else q.y)); mv=[]
    for a in(2,4):
        k=Kp(s[a],s[a+1]); o=[(i,b) for i,b in J[s[0],s[1],k] if segs[i] is not s]
        if len(o)!=1 or (s[0],k) in VK or inpad(s[0],s[1],*k): mv=None; break
        t=segs[o[0][0]]; b=o[0][1]; u,v=t[6-b]-t[b],t[7-b]-t[b+1]; e=[s[a],s[a+1]]; e[ax-2]+=d
        c=(u,v)[ax-2]
        if abs(c)<1e-6: mv=None; break
        e[3-ax]+=d*(v,u)[ax-2]/c; mv.append((s,a,t,b,e))
    if not mv: print('  못 옮긴 선',s); continue
    for s_,a,t,b,e in mv: s_[a],s_[a+1]=t[b],t[b+1]=round(e[0],4),round(e[1],4)
    print('  관통 패드에서 뗀 선',s[0],q.name)
json.dump(dict(segs=segs,vias=vias),open(rt.B+'routes.json','w')); print(f'편 선 {chg}, 길이 {L0:.0f} -> {L1:.0f} mm, 꺾임 {nb0} -> {nb1}, 선 {len(segs)} 비아 {len(vias)}')
