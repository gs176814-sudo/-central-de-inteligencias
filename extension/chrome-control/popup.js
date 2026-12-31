const API="https://central-de-inteligencias-2vea.onrender.com";
const $=id=>document.getElementById(id);
const status=$("status");
async function state(){const s=await chrome.storage.local.get(["deviceId","deviceToken","authorizedTabId","authorizedOrigin"]);status.textContent=s.deviceToken?"Pareado • "+s.deviceId+"\nAba autorizada: "+(s.authorizedOrigin||"nenhuma")+"\nA fila consulta a Central em segundo plano.": "Não pareado.";}
$("pair").addEventListener("click",async()=>{
 const code=$("code").value.trim().toUpperCase();if(!code){status.textContent="Informe o código temporário gerado na Central.";return;}
 $("pair").disabled=true;status.textContent="Validando código...";
 try{
  const response=await fetch(API+"/api/browser/pair",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code,device_label:"Chrome do CEO"})});
  const data=await response.json();if(!response.ok)throw Error(data.detail||"Falha no pareamento.");
  await chrome.storage.local.set({deviceId:data.device_id,deviceToken:data.device_token,allowedOrigins:data.allowed_origins,authorizedTabId:null,authorizedOrigin:null});
  chrome.runtime.sendMessage({type:"CENTRAL_START_POLL"});$("code").value="";
  status.textContent="Pareamento concluído. Guarde o dispositivo na Central e autorize a aba desejada.";
 }catch(e){status.textContent="Pareamento não concluído: "+e.message;}
 finally{$("pair").disabled=false;await state();}
});
$("authorize").addEventListener("click",async()=>{
 try{
  const [tab]=await chrome.tabs.query({active:true,lastFocusedWindow:true});if(!tab?.id||!tab.url)throw Error("Nenhuma aba ativa.");
  const url=new URL(tab.url);if(url.protocol!=="https:")throw Error("Somente páginas HTTPS públicas podem ser autorizadas.");
  const s=await chrome.storage.local.get(["deviceToken","allowedOrigins"]);if(!s.deviceToken)throw Error("Pareie o dispositivo primeiro.");
  const origin=url.origin;if(!(s.allowedOrigins||[]).includes(origin))throw Error("Esta origem não está na allowlist do pareamento. Gere outro pareamento na Central incluindo "+origin+".");
  await chrome.scripting.executeScript({target:{tabId:tab.id},files:["content.js"]});
  await chrome.storage.local.set({authorizedTabId:tab.id,authorizedOrigin:origin});
  status.textContent="Aba autorizada: "+origin+"\nID da aba: "+tab.id+"\nA autorização é local e pode ser revogada fechando a aba ou desconectando.";
  chrome.runtime.sendMessage({type:"CENTRAL_START_POLL"});
 }catch(e){status.textContent="Aba não autorizada: "+e.message;}
});
$("stop").addEventListener("click",async()=>{await chrome.storage.local.remove(["deviceId","deviceToken","allowedOrigins","authorizedTabId","authorizedOrigin"]);chrome.runtime.sendMessage({type:"CENTRAL_STOP_POLL"});status.textContent="Credencial local removida. Revogue também o dispositivo no painel da Central."});
state();