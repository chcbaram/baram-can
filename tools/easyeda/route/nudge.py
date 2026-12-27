"""패드·선·비아와 조금 가까운 비아를 최대 LIM 만큼 옮겨 간격을 지킨다. 선은 그대로 둔다(선 끝은 비아 안에 남는다). 비아 지름을 키운 뒤에 쓴다.
python3 route/nudge.py → build/routes.json 을 고친다. 그다음 pour.py 4 keep"""
import sys,os,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan
LIM=.05; M=.0025; PV,TH,VV,HH=.152+M,.2035,.152+M,.45+M
def sd(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; k=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)) if L else 0; return math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy)
def pad(p,x,y):   # 패드 테두리까지
    dx,dy=abs(p.x-x),abs(p.y-y); w=min(p.hw,p.hh)
    if p.kind in('oval','ellipse','round') or p.ref in plan.BGA or p.hole and p.num!='1': return math.hypot(max(0,dx-p.hw+w),max(0,dy-p.hh+w))-w
    return math.hypot(max(0,dx-p.hw),max(0,dy-p.hh))
def slack(v,x,y,S,V,P):   # 기준에서 남는 양의 최솟값
    r=v[4]/2; m=[sd((x,y),s[2:4],s[4:6])-s[6]/2-r-plan.TV-M for s in S]
    for w in V: d=math.hypot(x-w[1],y-w[2]); m.append(d-(v[3]+w[3])/2-HH); w[0]!=v[0] and m.append(d-r-w[4]/2-VV)
    for p in P: p.net!=v[0] and m.append(pad(p,x,y)-r-(TH if p.hole else PV))
    return min(m,default=9)
if __name__=='__main__':
    R=json.load(open(rt.B+'routes.json')); n=0; far=0; bad=[]
    for v in R['vias']:
        x,y=v[1],v[2]; near=lambda a,b:abs(a-x)<1.2 and abs(b-y)<1.2
        S=[s for s in R['segs'] if s[0]!=v[0] and min(s[2],s[4])-.6<x<max(s[2],s[4])+.6 and min(s[3],s[5])-.6<y<max(s[3],s[5])+.6]; V=[w for w in R['vias'] if w is not v and near(w[1],w[2])]; P=[p for p in plan.P if abs(p.x-x)<p.hw+.6 and abs(p.y-y)<p.hh+.6]
        if slack(v,x,y,S,V,P)>=-M: continue
        q=[(d,a) for d in(.005*k for k in range(1,int(LIM/.005)+1)) for a in range(0,360,15)]
        t=next(((x+d*math.cos(math.radians(a)),y+d*math.sin(math.radians(a)),d) for d,a in q if slack(v,x+d*math.cos(math.radians(a)),y+d*math.sin(math.radians(a)),S,V,P)>=0),None)
        if not t: bad.append((v[0],round(x,2),round(y,2),round(slack(v,x,y,S,V,P),3))); continue
        v[1],v[2]=round(t[0],4),round(t[1],4); n+=1; far=max(far,t[2])
    json.dump(R,open(rt.B+'routes.json','w')); print('옮긴 비아',n,'가장 멀리',round(far,3),'못 옮긴 것',len(bad)); [print('  ',*b) for b in bad]
