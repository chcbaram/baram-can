# -*- coding: utf-8 -*-
"""회로도를 그리기 전에 배치를 먼저 보려고, design.py 의 부품을 PCB 에 바로 올린다.
python3 pcb/preview.py -> build/preview_add.js (invoke, 끝날 때까지 되풀이) -> pcb/parts.js -> python3 pcb/preview.py nets (build/pcb_parts.json 에 넷을 채운다) -> pcb/place.py
회로도를 그린 뒤에는 이 부품들을 지우고 pcb/import.js 로 가져온다. 배치 값(layout.py)은 부품 번호로 찾으므로 그대로 쓴다."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import board as K, design as D
if sys.argv[1:]==['nets']:
    f=K.B+'pcb_parts.json'; J=json.load(open(f)); bad=[]
    for p in J:
        for q in p['pads']:
            q['net']=D.NET.get((p['ref'],q['n']),'')
        have={q['n'] for q in p['pads']}
        for (r,n) in D.NET:
            if r==p['ref'] and n not in have: bad.append((r,n,D.NET[r,n]))
        for q in p['pads']:
            if not q['net'] and (p['ref'],q['n']) not in D.NC: bad.append((p['ref'],q['n'],'설계에 없는 패드'))
    json.dump(J,open(f,'w')); print('부품',len(J),'빠짐',sorted(set(D.PARTS)-{p['ref'] for p in J}),'맞지 않는 핀',bad)
else:
    open(K.B+'preview_add.js','w').write(K.render('''const L=/*L*/,S=ms=>new Promise(r=>setTimeout(r,ms)),PCB='{{PCB}}',err=[],T0=Date.now();
let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument(PCB)}catch(e){}if(!t)await S(800)}await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S(800);
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:1};
const have=new Set((await eda.pcb_PrimitiveComponent.getAll()).map(c=>c.getState_Designator())),dev={};let n=0,left=0;
for(const [r,id,x,y] of L){if(have.has(r))continue;if(Date.now()-T0>85000){left++;continue}
 try{dev[id]=dev[id]||(await eda.lib_Device.getByLcscIds([id]))[0];if(!dev[id]){err.push('없음 '+r+' '+id);continue}
  const c=await eda.pcb_PrimitiveComponent.create(dev[id],1,x,y,0,false);if(!c){err.push('실패 '+r);continue}
  await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{designator:r});n++}catch(e){err.push(r+' '+(e.message||e))}}
await eda.pcb_Document.save();return {added:n,left,had:have.size,err};'''.replace('/*L*/',json.dumps([[r,v[0],4000+(i%14)*900,-(i//14)*900] for i,(r,v) in enumerate(D.PARTS.items())]))))
    print(K.B+'preview_add.js',len(D.PARTS))
