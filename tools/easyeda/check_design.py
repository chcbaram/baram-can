# -*- coding: utf-8 -*-
"""회로도에서 계산한 넷(build/netlist.json) <-> design.py 대조. 핀 묶음이 같고, 이름을 붙인 넷은 이름도 같아야 한다. python3 run.py -q 다음에 부른다"""
import json,design as D,board as K
N={k:set(v) for k,v in json.load(open(K.B+'netlist.json')).items()}; pin={p:k for k,v in N.items() for p in v}; bad=0
for n,v in D.nets().items():
    v=set(v); k={pin.get(p) for p in v}
    if len(k)>1 or None in k: bad+=1; print('나뉘거나 없는 넷',n,{str(q):sorted(p for p in v if pin.get(p)==q)[:6] for q in k}); continue
    k=k.pop()
    if N[k]!=v: bad+=1; print('핀이 더 있음',n,sorted(N[k]-v))
    if not k.startswith('$') and k!=n: bad+=1; print('이름 다름',n,k)
have={p for v in N.values() for p in v}; want={f'{r}.{p}' for r,p in D.NET}
one=[p for k,v in N.items() if len(v)==1 for p in v if p not in want and tuple(p.split('.')) not in D.NC]; print('설계',len(D.nets()),'넷, 불일치',bad,'설계에 없는 핀',sorted(have-want-{'.'.join(x) for x in D.NC}),one)
