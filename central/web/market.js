(()=>{'use strict';
const form=document.getElementById('marketForm');
if(!form)return;
const $=s=>document.querySelector(s);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=(v,d=2)=>Number(v).toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
function render(data){
 const i=data.indicators||{}, l=data.levels||{};
 $('#marketResult').innerHTML=`<div class="market-head"><div><h3>${esc(data.symbol)} <span class="tag">${esc(data.market)} • ${esc(data.interval)}</span></h3><p class="muted small">Fonte: ${esc(data.source)} • Observado em ${esc(new Date(data.observed_at).toLocaleString('pt-BR'))}</p></div><span class="tag ${data.bias==='altista'?'green':data.bias==='baixista'?'red':'yellow'}">Viés ${esc(data.bias)}</span></div><div class="market-grid"><div class="market-value"><span>Último preço</span><strong>${fmt(data.price,8)}</strong></div><div class="market-value"><span>RSI 14</span><strong>${fmt(i.rsi14)}</strong></div><div class="market-value"><span>SMA 20</span><strong>${fmt(i.sma20,8)}</strong></div><div class="market-value"><span>SMA 50</span><strong>${fmt(i.sma50,8)}</strong></div><div class="market-value"><span>Volume / média 20</span><strong>${i.volume_vs_avg20==null?'—':fmt(i.volume_vs_avg20)+'x'}</strong></div><div class="market-value"><span>Volume do candle</span><strong>${fmt(data.volume,4)}</strong></div></div><div class="market-levels"><div><span>Resistência observada (20)</span><strong>${fmt(l.resistance_20,8)}</strong></div><div><span>Suporte observado (20)</span><strong>${fmt(l.support_20,8)}</strong></div></div><p class="market-rationale">${esc(data.rationale)}</p><h4>Limitações desta leitura</h4><ul>${(data.limitations||[]).map(x=>'<li>'+esc(x)+'</li>').join('')}</ul>`;
}
form.addEventListener('submit',async e=>{
 e.preventDefault();
 const token=window.centralGetApiToken?.();
 if(!token){$('#marketStatus').textContent='Conecte o banco primeiro usando o botão no topo.';return;}
 const symbol=$('#marketSymbol').value.trim().toUpperCase(), interval=$('#marketInterval').value;
 const button=$('#marketSubmit');button.disabled=true;button.textContent='Consultando...';$('#marketStatus').textContent='Buscando candles públicos na Binance...';
 try{
  const url='/api/market/analysis?'+new URLSearchParams({symbol,interval,limit:'100'});
  const response=await fetch(url,{headers:{Authorization:'Bearer '+token}});
  const body=await response.json();
  if(!response.ok)throw Error(body.detail||'Falha ao consultar mercado ('+response.status+').');
  render(body);$('#marketStatus').textContent='Consulta concluída. Dados somente leitura.';
 }catch(err){$('#marketResult').innerHTML='<div class="notice">'+esc(err.message)+'</div>';$('#marketStatus').textContent='Consulta não concluída.';}
 finally{button.disabled=false;button.textContent='Analisar ativo';}
});
})();