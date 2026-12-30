(()=>{'use strict';
if(location.origin!=='https://central-de-inteligencias-2vea.onrender.com'||window.centralBrowserControl)return;
const pending=new Map();
let sequence=0;
function request(action,extra={}){
 return new Promise(resolve=>{
  const id='central-browser-'+Date.now()+'-'+(++sequence);
  const timeout=setTimeout(()=>{pending.delete(id);resolve({ok:false,error:'Tempo esgotado. Verifique se a extensão está instalada e se a aba de destino foi autorizada.'});},7000);
  pending.set(id,payload=>{clearTimeout(timeout);pending.delete(id);resolve(payload);});
  window.postMessage({channel:'CENTRAL_BROWSER_REQUEST',id,action,...extra},location.origin);
 });
}
window.addEventListener('message',event=>{
 if(event.source!==window||event.origin!==location.origin)return;
 const data=event.data;
 if(data?.channel==='CENTRAL_BROWSER_RESPONSE'&&pending.has(data.id))pending.get(data.id)(data.payload);
});
window.centralBrowserControl={status:()=>request('status'),inspect:()=>request('inspect'),click:selector=>request('click',{selector}),type:(selector,value)=>request('type',{selector,value}),navigate:url=>request('navigate',{url})};

const panel=document.createElement('section');
panel.id='central-browser-control-panel';
panel.style.cssText='position:fixed;right:16px;bottom:16px;z-index:2147483000;width:min(340px,calc(100vw - 32px));max-height:70vh;overflow:auto;background:#111c2b;color:#edf3fb;border:1px solid #47617b;border-radius:12px;padding:12px;box-shadow:0 8px 32px #0008;font:13px system-ui,sans-serif';
const heading=document.createElement('div');heading.textContent='Controle do navegador';heading.style.cssText='font-weight:700;margin-bottom:8px';
const note=document.createElement('p');note.textContent='Instale a extensão e autorize uma aba pelo ícone dela. Domínios financeiros permanecem bloqueados.';note.style.cssText='color:#aab8c8;line-height:1.4;margin:6px 0';
const action=document.createElement('select');action.style.cssText='width:100%;padding:8px;margin:4px 0;background:#0b1421;color:#fff;border:1px solid #40566d;border-radius:6px';
[['inspect','Inspecionar aba'],['click','Clicar por seletor CSS'],['type','Preencher campo'],['navigate','Navegar para URL']].forEach(([v,t])=>{const o=document.createElement('option');o.value=v;o.textContent=t;action.append(o);});
function field(placeholder){const el=document.createElement('input');el.placeholder=placeholder;el.style.cssText='width:100%;box-sizing:border-box;padding:8px;margin:4px 0;background:#0b1421;color:#fff;border:1px solid #40566d;border-radius:6px';return el;}
const selector=field('Seletor CSS (ex.: input[name=q])');
const value=field('Texto ou URL');
const run=document.createElement('button');run.textContent='Executar ação';run.style.cssText='width:100%;padding:9px;margin-top:6px;background:#245c91;color:white;border:0;border-radius:7px;cursor:pointer';
const status=document.createElement('pre');status.style.cssText='white-space:pre-wrap;overflow-wrap:anywhere;max-height:180px;overflow:auto;color:#b8cce0;font-size:11px';
const close=document.createElement('button');close.textContent='Ocultar painel';close.style.cssText='width:100%;padding:7px;margin-top:5px;background:#27374a;color:white;border:0;border-radius:7px';
function updateFields(){selector.style.display=action.value==='inspect'?'none':'block';value.style.display=['type','navigate'].includes(action.value)?'block':'none';value.placeholder=action.value==='navigate'?'URL https://...':'Texto a preencher';}
action.addEventListener('change',updateFields);updateFields();
run.addEventListener('click',async()=>{
 const selected=action.value;
 if(selected==='click'&&!confirm('Autorizar o clique solicitado na aba previamente autorizada?'))return;
 if(selected==='type'&&!confirm('Autorizar o preenchimento do campo selecionado?'))return;
 run.disabled=true;status.textContent='Enviando comando...';
 let result;
 if(selected==='inspect')result=await request('inspect');
 else if(selected==='click')result=await request('click',{selector:selector.value});
 else if(selected==='type')result=await request('type',{selector:selector.value,value:value.value});
 else result=await request('navigate',{url:value.value});
 status.textContent=JSON.stringify(result,null,2);run.disabled=false;
});
close.addEventListener('click',()=>panel.remove());
panel.append(heading,note,action,selector,value,run,status,close);document.documentElement.append(panel);
})();
