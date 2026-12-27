// 회로도에 놓인 부품마다 번호·값 글자의 자리(부품 중심에서)와 실제 글자를 읽어 build/geo_text_new.json 에 쓴다. 그다음 python3 style.py merge 로 geo_text.json 에 더한다(이미 있는 값은 남긴다)
// 새 부품이나 새 방향을 그린 뒤 실행한다. 자리를 옮긴 것(tag)은 기본 자리가 아니므로 더하지 않는다
const S=ms=>new Promise(r=>setTimeout(r,ms)),PG={{PGS}};
const out={};
for(const [n,u] of Object.entries(PG)){const t=await eda.dmt_EditorControl.openDocument(u);await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S(1200);
  if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==u)return {abort:n};
  const A=await eda.sch_PrimitiveAttribute.getAll();
  for(const c of await eda.sch_PrimitiveComponent.getAll()){if(c.getState_ComponentType()!=='part')continue;
    const id=c.getState_PrimitiveId(),sub=String(c.getState_SubPartName()||'').split('.').pop(),o=c.getState_OtherProperty()||{},nm=c.getState_Name()||'';
    const k=[c.getState_SupplierId(),(c.getState_Rotation()%360+360)%360,c.getState_Mirror()?1:0,/^\d+$/.test(sub)?sub:''].join('|');if(out[k])continue;
    const e={t:nm.replace(/=\{(.*?)\}/g,(_,q)=>q==='Manufacturer Part'?c.getState_ManufacturerId():(o[q]||q))};
    for(const a of A)if(a.getState_ParentPrimitiveId()===id&&a.getState_ValueVisible()&&['Designator','Name'].includes(a.getState_Key()))e[a.getState_Key()[0]]=[a.getState_X()-c.getState_X(),a.getState_Y()-c.getState_Y(),a.getState_Rotation()||0];
    out[k]=e}}
await eda.sys_FileSystem.saveFileToFileSystem('{{BUILD}}geo_text_new.json',new Blob([JSON.stringify(out)]),undefined,true);return Object.keys(out).length;
