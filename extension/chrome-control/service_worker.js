const API="https://central-de-inteligencias-2vea.onrender.com";
let polling=false;
async function getState(){return chrome.storage.local.get(["deviceId","deviceToken","authorizedTabId","authorizedOrigin","allowedOrigins"]);}
async function navigateWithinOrigin(tabId,target,origin){
 await new Promise((resolve,reject)=>{
  let settled=false;
  const finish=error=>{if(settled)return;settled=true;clearTimeout(timer);chrome.tabs.onUpdated.removeListener(listener);error?reject(error):resolve();};
  const listener=(updatedId,info)=>{if(updatedId===tabId&&info.status==="complete")finish();};
  const timer=setTimeout(()=>finish(Error("Tempo esgotado aguardando a navegação.")),12000);
  chrome.tabs.onUpdated.addListener(listener);
  chrome.tabs.update(tabId,{url:target}).catch(finish);
 });
 const finalTab=await chrome.tabs.get(tabId);
 const finalUrl=new URL(finalTab.url);
 if(finalUrl.origin!==origin){
  await chrome.storage.local.set({authorizedTabId:null,authorizedOrigin:null});
  throw Error("Redirecionamento para outra origem detectado; autorização local revogada.");
 }
 return {ok:true,action:"navigate",url:finalUrl.href,title:finalTab.title,finished_at:new Date().toISOString()};
}

async function poll(){
 if(polling)return;polling=true;
 try{
  const s=await getState();if(!s.deviceToken||!s.deviceId)return;
  const response=await fetch(API+"/api/browser/device/next",{headers:{Authorization:"Bearer "+s.deviceToken},cache:"no-store"});
  if(response.status===401){await chrome.storage.local.remove(["deviceId","deviceToken","authorizedTabId","authorizedOrigin"]);return;}
  if(!response.ok)throw Error("API "+response.status);
  const data=await response.json();const command=data.command;if(!command)return;
  const local=await chrome.storage.local.get(["startedCommandIds"]);
  const started=Array.isArray(local.startedCommandIds)?local.startedCommandIds:[];
  if(started.includes(command.id)){
   await fetch(API+"/api/browser/device/result",{method:"POST",headers:{Authorization:"Bearer "+s.deviceToken,"Content-Type":"application/json"},body:JSON.stringify({command_id:command.id,lease_token:command.lease_token,status:"failed",result:{ok:false,error:"Repetição bloqueada localmente: este comando já foi iniciado neste dispositivo.",finished_at:new Date().toISOString()}})});
   return;
  }
  await chrome.storage.local.set({startedCommandIds:[...started.slice(-199),command.id]});
  let result;
  try{
   const [tab]=await chrome.tabs.query({active:true,lastFocusedWindow:true});
   if(!tab?.id||tab.id!==s.authorizedTabId)throw Error("A aba autorizada não está ativa.");
   const current=new URL(tab.url);if(current.origin!==s.authorizedOrigin||current.origin!==command.origin)throw Error("A origem/aba não corresponde à autorização local.");
   if(!(s.allowedOrigins||[]).includes(current.origin))throw Error("Origem fora da allowlist.");
   if(command.action==="navigate"){
    const target=new URL(command.url);if(target.origin!==current.origin||target.protocol!=="https:")throw Error("Navegação fora da origem autorizada.");
    result=await navigateWithinOrigin(tab.id,target.href,current.origin);
   }else{
    await chrome.scripting.executeScript({target:{tabId:tab.id},files:["content.js"]});
    result=await chrome.tabs.sendMessage(tab.id,{target:"central-safe-content",action:command.action,selector:command.selector,value:command.value});
   }
  }catch(e){result={ok:false,error:e.message,finished_at:new Date().toISOString()};}
  await fetch(API+"/api/browser/device/result",{method:"POST",headers:{Authorization:"Bearer "+s.deviceToken,"Content-Type":"application/json"},body:JSON.stringify({command_id:command.id,lease_token:command.lease_token,status:result.ok?"completed":"failed",result})});
 }catch(e){/* transient network errors are retried by the next alarm */}finally{polling=false;}
}
chrome.tabs.onUpdated.addListener(async(tabId,change,tab)=>{
 if(!change.url)return;
 const s=await getState();
 if(tabId!==s.authorizedTabId||!s.authorizedOrigin)return;
 try{if(new URL(change.url).origin!==s.authorizedOrigin)await chrome.storage.local.set({authorizedTabId:null,authorizedOrigin:null});}
 catch{await chrome.storage.local.set({authorizedTabId:null,authorizedOrigin:null});}
});
chrome.runtime.onInstalled.addListener(()=>chrome.alarms.create("central-browser-poll",{periodInMinutes:0.5}));
chrome.runtime.onStartup.addListener(()=>chrome.alarms.create("central-browser-poll",{periodInMinutes:0.5}));
chrome.alarms.onAlarm.addListener(alarm=>{if(alarm.name==="central-browser-poll")poll();});
chrome.runtime.onMessage.addListener(message=>{if(message?.type==="CENTRAL_START_POLL"){chrome.alarms.create("central-browser-poll",{periodInMinutes:0.5});poll();}if(message?.type==="CENTRAL_STOP_POLL")chrome.alarms.clear("central-browser-poll");});
