"""도금 없는 구멍(커넥터 위치 고정 핀)을 저장된 PCB 파일의 풋프린트에서 찾는다: [(x, y, 반지름)] mm. EasyEDA 는 이 구멍을 패드로 내보내지 않으므로
route/export.js 에는 없다. 손으로 적으면 빠뜨리기 쉬워 plan.py 가 이것을 부른다. python3 route/pegs.py 로 확인"""
import sys,os,json,glob,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
def find():
    F=glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../hardware/*/pcb/*.epcb2')); assert len(F)==1,F
    cur=None; hole={}; comp={}; fp={}; name={}
    for l in open(F[0],encoding='utf8',errors='replace'):
        if '||' not in l: continue
        a,b=l.rstrip('\n').split('||',1); a=json.loads(a)
        if a['type']=='DOCHEAD': b=json.loads(b.rstrip('|')); cur=(b['docType'],b['uuid']); continue
        if a['type'] not in('FILL','COMPONENT','ATTR','PAD') or b.strip('|')=='': continue
        try: b=json.loads(b.rstrip('|'))
        except ValueError: continue
        if cur[0]=='FOOTPRINT':
            if a['type']=='FILL' and b['layerId']==12: hole.setdefault(cur[1],[]).extend(b['path'])
        elif cur[0]=='PCB' or a['type']=='COMPONENT':
            if a['type']=='COMPONENT': comp[a['id']]=b
            elif a['type']=='ATTR' and b.get('key')=='Footprint': fp[b['parentId']]=b['value']
            elif a['type']=='ATTR' and b.get('key')=='Designator': name[b['parentId']]=b['value']
    out=[]
    for i,c in comp.items():
        for p in hole.get(fp.get(i),[]):
            if p[0]=='CIRCLE': C=[p[1:4]]
            else:   # 긴 구멍: 네모 테두리 안에 원을 이어 놓는다
                q=[v for v in p if not isinstance(v,str)]; x0,x1,y0,y1=min(q[0::2]),max(q[0::2]),min(q[1::2]),max(q[1::2]); r=min(x1-x0,y1-y0)/2; n=max(1,math.ceil(max(x1-x0,y1-y0)/r)); C=[(x0+r+(x1-x0-2*r)*k/n,y0+r+(y1-y0-2*r)*k/n,r) for k in range(n+1)]
            t=math.radians(c['angle'])
            for x,y,r in C: out.append((rt.X(c['x']+x*math.cos(t)-y*math.sin(t)),rt.Y(c['y']+x*math.sin(t)+y*math.cos(t)),round(r*.0254,3),name.get(i)))
    return out
if __name__=='__main__': print(find())
