"""자동 배선: plan.py 의 단위를 nr 에 넣고 씨앗 여러 개를 동시에 돌려 가장 좋은 결과를 build/routes.json 으로.
사용: python3 route/run.py [씨앗 수] [초]"""
import sys,os,json,math,shutil,subprocess,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan
B=rt.B; P=plan.P; NM=plan.N
nets=sorted({p.net for p in P if p.net}); ID={n:i+1 for i,n in enumerate(nets)}
bits=lambda L:(1 if 1 in L else 0)|(2 if 2 in L else 0)
def lines(vals,lim,step=plan.STEP):
    v=sorted(vals); out=[]
    for a in v:
        if out and a-out[-1][-1]<.004: out[-1].append(a)
        else: out.append([a])
    c=[sum(g)/len(g) for g in out]; n=int(round(2*lim/step)); reg=[-lim+i*step for i in range(1,n)]
    import bisect
    for r in reg:
        i=bisect.bisect(c,r); near=min([abs(c[k]-r) for k in(i-1,i) if 0<=k<len(c)] or [9])
        if near>.04: out.append([r])
    return sorted(sum(g)/len(g) for g in out)
def build():
    xs=[p.x for p in P]; ys=[p.y for p in P]
    by=collections.defaultdict(list)
    for p in P: by[p.net].append(p)
    for n,q in by.items():   # 조금 어긋난 같은 넷 패드는 가운데 선을 넣는다
        if not n: continue
        for i,a in enumerate(q):
            for b in q[i+1:]:
                if abs(a.x-b.x)+abs(a.y-b.y)<8:
                    if .004<abs(a.x-b.x)<=.062: xs.append((a.x+b.x)/2)
                    if .004<abs(a.y-b.y)<=.062: ys.append((a.y+b.y)/2)
    for s in plan.segs: xs+=[s[2],s[4]]; ys+=[s[3],s[5]]
    xs+=plan.LINES[0]; ys+=plan.LINES[1]
    xs,ys=lines(xs,rt.W2),lines(ys,rt.H2); S=[]
    pad=[p for p in P if 1 in p.L or 2 in p.L]
    for p in pad:
        r=0 if p.ref!='MH' else 0; n=ID.get(p.net,-7)
        if p.ref=='MH': S.append((-8,3,2,p.x,p.y,p.x,p.y,3.2-.155)); continue
        if p.hole: r=.045   # 관통 패드는 0.2 이상 띄운다(기본 0.155 에 더한다)
        if p.kind=='oval': h=min(p.hw,p.hh); S.append((n,bits(p.L),4,p.x-p.hw+h,p.y-p.hh+h,p.x+p.hw-h,p.y+p.hh-h,h+r)); continue   # 둥근 패드를 네모로 보면 BGA 공 사이의 비아 자리가 막힌다
        S.append((n,bits(p.L),0,p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh,r))
    for x,y,r in plan.PEGS: S.append((-8,3,2,x,y,x,y,r+.15))
    for q in plan.KEEP1: S.append((ID['GND'],1,3,*q,0))
    for n,l,a,b,c,d,w in plan.segs: S.append((ID[n],1 if l==1 else 2,1,a,b,c,d,w/2))
    for n,x,y,h,d in plan.vias: S.append((ID[n],3,2,x,y,x,y,d/2))
    H=[(x,y,h/2) for n,x,y,h,d in plan.vias]+[(p.x,p.y,p.hole/2) for p in P if p.hole and p.ref!='MH']+[(x,y,r) for x,y,r in plan.PEGS]
    ix={id(p):i for i,p in enumerate(pad)}; Z=['']+plan.ZONES; zi={n:i+1 for i,(n,_) in enumerate(plan.ZONES)}
    U=[]   # (넷, 폭 등급, 평면(-1 없음, 0 GND), 묶음, 비아 등급, 간격, 비아 비용, 묶음 목록, 이름)
    t=lambda p:f'p {ix[id(p)]}'
    inside=lambda p,x,y:abs(x-p.x)<=p.hw+1e-3 and abs(y-p.y)<=p.hh+1e-3
    def groups(n,q):   # 손배선으로 이미 이어진 패드끼리 묶는다. 묶음 = (패드들, 손배선 끝점들)
        q=list(q); sg=[s for s in plan.segs if s[0]==n]; par=list(range(len(q)+len(sg)))
        def F(i):
            while par[i]!=i: i=par[i]
            return i
        vs=[v for v in plan.vias if v[0]==n]; E=lambda s:[(s[2],s[3],s[1]),(s[4],s[5],s[1])]
        def on(s,x,y): return min(s[2],s[4])-1e-3<=x<=max(s[2],s[4])+1e-3 and min(s[3],s[5])-1e-3<=y<=max(s[3],s[5])+1e-3 and abs((s[4]-s[2])*(y-s[3])-(s[5]-s[3])*(x-s[2]))<2e-3
        for i,s in enumerate(sg):
            for k,p in enumerate(q):
                if s[1] in p.L and any(inside(p,x,y) for x,y,_ in E(s)): par[F(k)]=F(len(q)+i)
            for j in range(i):
                u=sg[j]; same=u[1]==s[1] and (any(on(u,x,y) for x,y,_ in E(s)) or any(on(s,x,y) for x,y,_ in E(u)))
                if same or any(on(u,v[1],v[2]) and on(s,v[1],v[2]) for v in vs): par[F(j+len(q))]=F(len(q)+i)
        g=collections.defaultdict(list)
        for k,p in enumerate(q): g[F(k)].append(t(p))
        for i,s in enumerate(sg):
            if F(len(q)+i) in g: g[F(len(q)+i)]+=[f's {x} {y} {0 if l==1 else 1}' for x,y,l in E(s)]
            if F(len(q)+i) in g: g[F(len(q)+i)]+=[f's {v[1]} {v[2]} {k}' for v in vs if on(s,v[1],v[2]) for k in(0,1)]   # 손으로 넣은 비아에서는 두 층 모두로 나갈 수 있다
        return list(g.values())
    for n in nets:
        if n in plan.MANUAL or n=='GND' or n in dict(plan.ZONES): continue
        q=by[n]
        if len(q)<2: continue
        if n in plan.SPLIT:
            for w,gs in plan.SPLIT[n]: U.append((n,plan.W[w],-1,plan.GRP.get(n,0),0,.155,3,[[t(NM[a]) for a in v.split('/')] for v in gs.split()],n+' '+gs))
            continue
        gs=groups(n,q)
        if len(gs)>1: U.append((n,plan.CLS.get(n,0),-1,plan.GRP.get(n,0),plan.VC.get(n,0),plan.CLR.get(n,.155),3,gs,n))
    COST=plan.COST+([(g,1,-rt.W2,-rt.H2,rt.W2,rt.H2,plan.BOTTOM) for g in range(8)] if rt.K.NL==2 else [])   # 2층: 아랫면은 GND 면이라 되도록 짧게
    if rt.K.NL==2: assert not plan.ZONES and not any(k for *_,k in plan.POWER),'2층에는 전원 영역(ZONES)과 POWER 의 비아가 없다'
    for n,w,ps,k in plan.POWER:
        q=[NM[a] for a in ps.split()]; c=plan.W[w]
        gs=groups(n,q) if len(q)>1 else [0]
        if len(gs)>1: U.append((n,c,-1,2,0,.155,6,gs,n+' '+ps))
        for i in range(k): U.append((n,c,zi[n],2,1 if c>=plan.W['.4'] else 0,.155,1,[[t(p) for p in q]],n+f' 비아{i+1} '+ps))
    for n,w,ps in plan.EXTRA: U.append((n,plan.W[w],-1,2,0,.155,3,[[t(NM[a])] for a in ps.split()],n+' '+ps))
    for p in by['GND']:
        if p.name in plan.AUTOGND_SKIP or 2 in p.L: continue
        m=2*min(p.hw,p.hh); c=plan.W['.127' if p.ref in plan.BGA else '.5' if m>=.8 else '.4' if m>=.5 else '.25' if m>=.25 else '.2']
        U.append(('GND',c,0,2,2 if p.ref in plan.BGA else 1 if m>=.8 else 0,.155,1,[[t(p)]],'GND '+p.name))
    o=[f'{rt.W2} {rt.H2} {plan.TT} {plan.TV}',f'{len(plan.CW)} '+' '.join(map(str,plan.CW)),f'{len(xs)} '+' '.join(f'{v:.5f}' for v in xs),f'{len(ys)} '+' '.join(f'{v:.5f}' for v in ys),str(len(S))]
    o+=[' '.join(map(str,s)) for s in S]+[str(len(pad))]+[f'{ID.get(p.net,-7)} {bits(p.L)} {p.x} {p.y} {p.hw:.4f} {p.hh:.4f} {rt.pin_axis(p)}' for p in pad]+[str(len(H))]+[' '.join(f'{v:.4f}' for v in h) for h in H]
    o+=[str(len(Z)),'0']+[f'1 {len(z)} '+' '.join(f'{a} {b}' for a,b in z) for _,z in plan.ZONES]+[str(len(COST))]+[' '.join(map(str,c)) for c in COST]+[str(len(U))]
    for n,c,pl,g,vc,clr,vcost,gs,_ in U: o.append(f'{ID[n]} {c} {pl} {g} {vc} {clr} {vcost} {len(gs)} '+' '.join(f'{len(v)} '+' '.join(v) for v in gs))
    open(B+'nr.in','w').write('\n'.join(o)); return U,len(xs),len(ys)
def collect(U,f):
    d=json.load(open(f)); nf=f[:-5]+'.names'
    if os.path.exists(nf):
        by={n:r for n,r in zip(json.load(open(nf)),d['units'])}; miss=[u[8] for u in U if u[8] not in by]; print('이어받은 구간',len(U)-len(miss),'결과에만 있는 구간',len(by)-len(U)+len(miss),'새로 풀 구간',miss); d['units']=[by.get(u[8],dict(seg=[],via=[],ok=0,bad=0)) for u in U]
    segs,vias=list(map(list,plan.segs)),list(map(list,plan.vias)); bad=[]
    for u,r in zip(U,d['units']):
        if not r['ok'] or r['bad']: bad.append((u[8],'막힘' if not r['ok'] else f"겹침 {r['bad']}"))
        for s in r['seg']:
            l=1 if s[0]==0 else 2; pts=s[1:]; run=None
            for a,b in zip(pts,pts[1:]):
                w=b[2]; ax=0 if abs(a[1]-b[1])<1e-6 else 1
                if run and run[1]==ax and abs(run[0][6]-w)<1e-6: run[0][4:6]=[b[0],b[1]]
                else: run=[[u[0],l,a[0],a[1],b[0],b[1],w],ax]; segs.append(run[0])
        for x,y in r['via']: vias.append([u[0],x,y,*plan.VIA[u[4]]])
    return segs,vias,bad
# 자동 배선 실행. 결과는 build/routes_raw.json
#   run.py <씨앗 수> <초> [개선 차례 수] [개선 초]   처음부터 풀고(BGA 보드는 200초쯤), 풀린 것 가운데 가장 좋은 둘을 이어받아 돌아가는 선을 줄인다
#   run.py improve <차례 수> <초>                    build/cur1.sol, cur2.sol 에서 이어서 개선만
#   run.py use <결과.json>                           이미 풀린 결과를 모으기만. 구간 이름(<결과>.names)으로 맞추므로 손배선으로 바꾼 구간이 빠져도 된다
SET=[(1.3,20,.2,.6),(1.35,40,.2,.6),(1.2,40,.15,.6),(1.25,30,.2,.6),(1.3,20,.15,.6),(1.3,20,.2,.7)]   # pf 증가율, pf 상한, 이력 증가, 비아 비용
def cost(f): d=json.load(open(f)); return (d['left'],sum(sum(math.hypot(a[0]-b[0],a[1]-b[1]) for s in u['seg'] for a,b in zip(s[1:],s[2:]))+2.5*len(u['via']) for u in d['units']))
def nr(jobs):   # [(이름, 씨앗, 초, 조건, 개선 초, 이어받을 해)]
    M=max(1,(os.cpu_count() or 4)-4); R=[]
    for k in range(0,len(jobs),M):
        ps=[subprocess.Popen([B+'nr',B+'nr.in',B+n+'.json',str(sd),str(T),str(c[3]),'.4','1.4',str(c[0]),str(c[1]),str(c[2]),str(ti)]+([src] if src else []),stdout=open(B+n+'.log','w')) for n,sd,T,c,ti,src in jobs[k:k+M]]
        for p in ps: p.wait()
        for j in jobs[k:k+M]: print(j[0],open(B+j[0]+'.log').read().strip().split('\n')[-1]); R.append((*cost(B+j[0]+'.json'),j[0]))
    return sorted(R)
def keep2(R):
    G=[r for r in R if r[0]==0][:2]
    for i,r in enumerate((G*2)[:2]): shutil.copy(B+r[2]+'.json.sol',B+f'cur{i+1}.sol')
    return bool(G)
if __name__=='__main__':

    A=sys.argv[1:]; U,a,b=build(); print('단위',len(U),'격자',a,b,a*b); best=None
    if A[:1]==['use']: best=A[1]
    else:
        if A[:1]==['improve']: ok,rounds,ti=True,int(A[1]),A[2]
        else:
            n=int(A[0]) if A else 6; T=A[1] if len(A)>1 else '55'; rounds=int(A[2]) if len(A)>2 else 0; ti=A[3] if len(A)>3 else '45'
            R=nr([(f'nr_{i}',i+1,T,SET[i%len(SET)],0,None) for i in range(n)]); best=B+R[0][2]+'.json'; ok=keep2(R); print('가장 좋은 것',R[0])
            if rounds and not ok: print('다 풀린 것이 없어 개선하지 않는다. 초를 늘린다')
        for r in range(rounds if ok else 0):
            R=nr([(f'im_{i}',r*100+i+1,1,SET[0],ti,B+f'cur{i%2+1}.sol') for i in range(max(2,min(14,(os.cpu_count() or 4)-4)))]); keep2(R); best=B+R[0][2]+'.json'; print('개선 차례',r+1,R[0])
    if A[:1]!=['use']: json.dump([u[8] for u in U],open(best[:-5]+'.names','w'))
    segs,vias,bad=collect(U,best); print('고른 결과',best.split('/')[-1],'문제',len(bad)); [print('  ',*x) for x in bad[:40]]
    json.dump(dict(segs=segs,vias=vias,bad=bad),open(B+'routes_raw.json','w'))
