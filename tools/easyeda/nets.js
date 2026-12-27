// EasyEDA 가 추출한 넷리스트를 build/easyeda.net 으로 저장 (invoke codeFile 로 실행)
{const u=Object.values({{PGS}})[0],S=ms=>new Promise(r=>setTimeout(r,ms)),t=await eda.dmt_EditorControl.openDocument(u);await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S(1500);if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==u)return {abort:'회로도를 열지 못했다'}}   // PCB 가 앞에 있으면 빈 결과가 나온다
await new Promise(r=>setTimeout(r,4000));   // 다시 그린 직후에는 일부 연결이 빠진 채 나온다
const nl=await eda.sch_Netlist.getNetlist('Protel2');
await eda.sys_FileSystem.saveFileToFileSystem('{{BUILD}}easyeda.net',new Blob([nl]),undefined,true);
return nl.length;
