// 조립하지 않는 부품(BOM 에서 뺀 것)의 3D 모델을 뗀다(사용자 지정 2026-12-27). 회로도 부품에서도 떼어야 다시 가져와도 그대로다
const S=ms=>new Promise(r=>setTimeout(r,ms)),K3=['3D Model','3D Model Title','3D Model Transform'],o={sch:[],pcb:[],err:[]};
const open=async u=>{const t=await eda.dmt_EditorControl.openDocument(u);await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S(1200);return (await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid===u};
const strip=p=>{const q={...p};for(const k of K3)q[k]='';return q};
for(const u of Object.values({{PGS}})){if(!await open(u)){o.err.push(u);continue}let n=0;
  for(const c of await eda.sch_PrimitiveComponent.getAll()){if(c.getState_ComponentType()!=='part'||c.getState_AddIntoBom())continue;const p=c.getState_OtherProperty()||{};if(!p['3D Model'])continue;
    try{c.setState_OtherProperty(strip(p));await c.done();o.sch.push(c.getState_Designator());n++}catch(e){o.err.push(c.getState_Designator()+' '+(e.message||e))}}
  if(n){await S(800);await eda.sch_Document.save()}}
if(await open('{{PCB}}')){for(const c of await eda.pcb_PrimitiveComponent.getAll()){if(c.getState_AddIntoBom())continue;const p=c.getState_OtherProperty()||{};if(!p['3D Model'])continue;
    try{await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{otherProperty:strip(p)});o.pcb.push(c.getState_Designator())}catch(e){o.err.push('pcb '+c.getState_Designator()+' '+(e.message||e))}}
  await S(800);await eda.pcb_Document.save();o.left=(await eda.pcb_PrimitiveComponent.getAll()).filter(c=>!c.getState_AddIntoBom()).map(c=>[c.getState_Designator(),(c.getState_OtherProperty()||{})['3D Model'],c.getState_Model3D()])}
return o;
