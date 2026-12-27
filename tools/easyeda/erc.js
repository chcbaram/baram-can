// 회로도 DRC. 결과 요약을 돌려준다
{const u=Object.values({{PGS}})[0],S=ms=>new Promise(r=>setTimeout(r,ms)),t=await eda.dmt_EditorControl.openDocument(u);await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S(1500);if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==u)return {abort:'회로도를 열지 못했다'}}   // PCB 가 앞에 있으면 빈 결과가 나온다
const r=await eda.sch_Drc.check(true,false,true);return JSON.parse(JSON.stringify(r,(k,v)=>v===undefined?null:v));
