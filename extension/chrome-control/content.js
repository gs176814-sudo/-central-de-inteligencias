(()=>{'use strict';
if(window.__centralSafeContentInstalled)return;window.__centralSafeContentInstalled=true;
const BLOCK=/(password|passwd|senha|token|secret|card|cart[aã]o|cvv|cvc|bank|banco|payment|pagamento|withdraw|saque|transfer|order|ordem|buy|sell|trade|negoci|checkout|wallet|carteira|pix|deposit|submit|enviar|confirmar|delete|excluir|remover|cancelar)/i;
function describe(el){return [el?.innerText,el?.textContent,el?.getAttribute?.("aria-label"),el?.getAttribute?.("name"),el?.id,el?.getAttribute?.("autocomplete"),el?.getAttribute?.("type"),el?.getAttribute?.("title")].filter(Boolean).join(" ").slice(0,1000);}
function safe(el){if(!el||BLOCK.test(describe(el)))throw Error("Elemento sensível ou ação bloqueada.");if(el.closest("form")&&el.matches("button,input[type=submit],input[type=image]"))throw Error("Envio de formulário bloqueado.");}
chrome.runtime.onMessage.addListener((msg,_sender,reply)=>{
 if(msg?.target!=="central-safe-content")return;
 try{
  if(location.protocol!=="https:")throw Error("Somente HTTPS.");
  if(msg.action==="inspect"){
   const text=(document.body?.innerText||"").slice(0,4000);
   reply({ok:true,title:document.title,url:location.href,text,finished_at:new Date().toISOString()});return;
  }
  const selector=String(msg.selector||"").trim();if(!selector||selector.length>300)throw Error("Seletor CSS inválido.");
  let el;try{el=document.querySelector(selector);}catch{throw Error("Seletor CSS inválido.");}
  if(!el||!el.isConnected||el.disabled||el.getAttribute("aria-disabled")==="true")throw Error("Elemento não encontrado ou indisponível.");
  safe(el);
  if(msg.action==="click"){
   if(!el.matches("button,[role=button],input[type=button],input[type=reset]")||el.tagName==="A")throw Error("Clique permitido somente em controles simples; use Navegar para abrir links.");
   if(el.closest("form"))throw Error("Clique dentro de formulário bloqueado.");
   el.click();reply({ok:true,title:document.title,url:location.href,message:"Clique acionado; resultado visual deve ser conferido na aba.",finished_at:new Date().toISOString()});return;
  }
  if(msg.action==="type"){
   const type=(el.getAttribute("type")||"text").toLowerCase();
   if(!(el.matches("textarea,[contenteditable=true],input")&&["text","search","url"].includes(type)))throw Error("Somente campos comuns de texto, busca ou URL.");
   const value=String(msg.value||"");if(!value||value.length>2000)throw Error("Texto vazio ou acima do limite.");
   el.focus();if(el.isContentEditable)el.textContent=value;else{const setter=Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el),"value")?.set;if(setter)setter.call(el,value);else el.value=value;}
   el.dispatchEvent(new Event("input",{bubbles:true}));el.dispatchEvent(new Event("change",{bubbles:true}));
   reply({ok:true,title:document.title,url:location.href,message:"Texto inserido. Formulário não enviado.",finished_at:new Date().toISOString()});return;
  }
  throw Error("Ação não reconhecida.");
 }catch(e){reply({ok:false,error:e.message,title:document.title,url:location.href,finished_at:new Date().toISOString()});}
});
})();