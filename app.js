const $ = (id) => document.getElementById(id);
const distribution = $('distribution'), parameters = $('parameters'), eventSelect = $('event');
let latest = null, showRelated = false;
const specs = {
  binomial: [['n','Ensayos n',12,1,500,1],['p','Éxito p',0.35,0,1,0.01]],
  binomial_negativa: [['r','Éxitos requeridos r',4,1,500,1],['p','Éxito p',0.4,0.001,1,0.01]],
  geometrica: [['p','Éxito p',0.3,0.001,1,0.01]], poisson: [['lam','Media λ',4,0,500,0.1]],
  hipergeometrica: [['N','Población N',40,1,500,1],['M','Éxitos M',15,0,500,1],['n','Muestra n',8,1,500,1]],
  uniforme_discreta: [['a','Valor mínimo a',1,-10000,10000,1],['b','Valor máximo b',8,-10000,10000,1]],
  normal: [['mu','Media μ',0,-10000,10000,0.1],['sigma','Desv. estándar σ',1,0.001,10000,0.1]],
  uniforme: [['a','Límite inferior a',0,-10000,10000,0.1],['b','Límite superior b',10,-10000,10000,0.1]],
  exponencial: [['lam','Tasa λ',1,0.001,10000,0.1]],
  discreta_general: [['xs','Valores x (separados por coma)','0, 1, 2, 3','text'],['ps','Probabilidades p(x)','0.1, 0.2, 0.3, 0.4','text']],
  continua_general: [['xs','Puntos x (separados por coma)','0, 1, 2, 3, 4','text'],['fs','Densidad f(x) (separada por coma)','0, 0.5, 1, 0.5, 0','text']],
  aproximacion_binomial: [['n','Ensayos n',40,1,5000,1],['p','Éxito p',0.4,0.001,0.999,0.01]],
  proceso_poisson: [['lam','Tasa λ por unidad de tiempo',3,0.001,500,0.1],['t','Tiempo t',2,0,1000,0.1]],
  descriptiva: [['datos','Datos (separados por coma o espacio)','2, 3, 3, 4, 5, 7','text'],['p','Percentil deseado p',0.9,0,1,0.01]]
};
const names={binomial:'Binomial',binomial_negativa:'Binomial negativa',geometrica:'Geométrica',poisson:'Poisson',hipergeometrica:'Hipergeométrica',normal:'Normal',uniforme:'Uniforme continua',uniforme_discreta:'Uniforme discreta',exponencial:'Exponencial',discreta_general:'Distribución discreta general',continua_general:'Densidad continua general',aproximacion_binomial:'Aproximación normal a binomial',proceso_poisson:'Proceso Poisson y exponencial',descriptiva:'Estadística descriptiva'};
const eventChoices={
  discreta:['igual','menor','mayor','intervalo'],
  continua:['menor','mayor','intervalo'],
  normal:['menor','mayor','intervalo','tipificar','percentil'],
  aproximacion_binomial:['igual','menor','mayor','intervalo'],
  proceso_poisson:['igual','menor','mayor','intervalo'],
  discreta_general:['igual','menor','mayor','intervalo'], continua_general:['menor','mayor','intervalo']
};
const labels={igual:'P(X = a)',menor:'P(X ≤ a)',mayor:'P(X ≥ a)',intervalo:'P(a ≤ X ≤ b)',tipificar:'Tipificar x → z',percentil:'Obtener x para P(X≤x)'};

function renderFields(){
  const tipo=distribution.value;
  parameters.innerHTML=specs[tipo].map(([id,label,value,min,max,step])=>{
    const isText=step==='text';return `<div class="field ${isText?'wide-field':''}"><label for="p-${id}">${label}</label>${isText?`<textarea id="p-${id}" rows="2" required>${value}</textarea>`:`<input id="p-${id}" type="number" value="${value}" min="${min}" max="${max}" step="${step}" required>`}</div>`;
  }).join('');
  $('dist-badge').textContent=names[tipo].toUpperCase();
  const isDescriptive=tipo==='descriptiva'; $('event-controls').classList.toggle('hidden',isDescriptive);
  $('event-title').textContent=isDescriptive?'Estadística':'Operación';
  const allowed=eventChoices[tipo]||( ['normal','uniforme','exponencial','continua_general'].includes(tipo)?eventChoices.continua:eventChoices.discreta );
  for(const opt of eventSelect.options){opt.hidden=!allowed.includes(opt.value);}
  eventSelect.value=tipo==='normal'?'menor':allowed[0]; eventSelectChanged();
  $('a').value=tipo==='normal'?0:tipo==='uniforme'?3:tipo==='exponencial'?1:tipo==='aproximacion_binomial'?10:2;
  $('b').value=tipo==='uniforme'?7:tipo==='aproximacion_binomial'?15:4;
  showRelated=false;
}
function eventSelectChanged(){
  const op=eventSelect.value; $('b-wrap').classList.toggle('hidden',op!=='intervalo');
  const aLabel=op==='igual'?'a':op==='tipificar'?'x':op==='percentil'?'Probabilidad acumulada p':'a';
  $('a-label').textContent=aLabel;
  $('a').step=op==='percentil'?'0.01':'any';
  $('a').min=op==='percentil'?'0':''; $('a').max=op==='percentil'?'1':'';
  $('formula').textContent='';
}
distribution.addEventListener('change',renderFields);eventSelect.addEventListener('change',eventSelectChanged);
$('toggle-table').addEventListener('click',()=>{const table=$('table-wrap');table.classList.toggle('hidden');$('toggle-table').textContent=table.classList.contains('hidden')?'Ver tabla ↓':'Ocultar tabla ↑';});
$('related-toggle').addEventListener('click',()=>{showRelated=!showRelated;$('related-toggle').textContent=showRelated?'Ver conteo de eventos':'Ver tiempos exponenciales';drawLatest();});

function format(v){return Number(v).toLocaleString('es-MX',{maximumFractionDigits:5});}
function pointProbability(x,event,a,b){if(event==='intervalo')return x>=a&&x<=b;if(event==='igual')return Math.abs(x-a)<1e-8;return false;}
function resizeCanvas(canvas){const rect=canvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1;canvas.width=Math.max(1,rect.width*dpr);canvas.height=Math.max(1,rect.height*dpr);const ctx=canvas.getContext('2d');ctx.scale(dpr,dpr);return {ctx,w:rect.width,h:rect.height};}
function draw(canvas,xs,ys,opts={}){
  const {ctx,w,h}=resizeCanvas(canvas),pad={l:49,r:14,t:15,b:30},pw=w-pad.l-pad.r,ph=h-pad.t-pad.b;ctx.clearRect(0,0,w,h);if(!xs.length)return;
  const minX=xs[0],maxX=xs.at(-1),span=maxX-minX||1,maxY=Math.max(...ys,1e-8)*1.12;const X=x=>pad.l+(x-minX)/span*pw,Y=y=>pad.t+ph-(y/maxY)*ph;
  ctx.font='10px DM Mono, monospace';ctx.textAlign='right';ctx.textBaseline='middle';
  for(let j=0;j<=4;j++){const y=maxY*j/4,py=Y(y);ctx.strokeStyle='#f0e8df';ctx.beginPath();ctx.moveTo(pad.l,py);ctx.lineTo(w-pad.r,py);ctx.stroke();ctx.fillStyle='#a2968b';ctx.fillText(y.toFixed(maxY<1?2:1),pad.l-7,py);}
  ctx.textAlign='center';ctx.textBaseline='top';for(let j=0;j<=4;j++){const px=pad.l+pw*j/4;ctx.fillStyle='#a2968b';ctx.fillText(format(minX+span*j/4),px,h-20);}
  if(opts.discrete){const barW=Math.max(2,Math.min(24,pw/xs.length*.62));xs.forEach((x,i)=>{const top=Y(ys[i]),hot=pointProbability(x,opts.event,opts.a,opts.b);ctx.fillStyle=hot?'#d96738':'#f2b28b';ctx.beginPath();ctx.roundRect(X(x)-barW/2,top,barW,pad.t+ph-top,Math.min(4,barW/3));ctx.fill();});}
  else{ctx.beginPath();xs.forEach((x,i)=>i?ctx.lineTo(X(x),Y(ys[i])):ctx.moveTo(X(x),Y(ys[i])));ctx.strokeStyle=opts.cdf?'#678c70':'#df7446';ctx.lineWidth=2.5;ctx.stroke();ctx.lineTo(X(xs.at(-1)),Y(0));ctx.lineTo(X(xs[0]),Y(0));ctx.closePath();ctx.fillStyle=opts.cdf?'#6a8a7312':'#e8784317';ctx.fill();}
}
function drawLatest(){if(!latest)return;const d=showRelated&&latest.related?latest.related:latest,continuous=d.densityLabel!=='P(X=x)'&&d.densityLabel!=='Frecuencia relativa';
  $('chart-title').textContent=showRelated?'Densidad de tiempos entre eventos':latest.descriptive?'Distribución empírica':latest.approximation?'Curva normal aproximada':'Función de probabilidad / densidad';
  $('chart-subtitle').textContent=d.densityLabel==='P(X=x)'?'Masa de probabilidad · P(X=x)':d.densityLabel==='Frecuencia relativa'?'Frecuencia relativa observada':d.densityLabel;
  $('mass-header').textContent=d.densityLabel;draw($('chart'),d.x,d.y,{discrete:!continuous,event:latest.request?.evento,a:Number(latest.request?.a),b:Number(latest.request?.b)});draw($('cdf-chart'),d.x,d.cdf,{cdf:true});
  $('table-body').innerHTML=d.x.map((x,i)=>`<tr><td>${format(x)}</td><td>${format(d.y[i])}</td><td>${format(d.cdf[i])}</td></tr>`).join('');
}
function show(data,request){
  latest={...data,request};$('empty').classList.add('hidden');$('result-content').classList.remove('hidden');$('error').classList.add('hidden');$('dist-badge').textContent=data.name.toUpperCase();
  $('mean').textContent=format(data.mean);$('variance').textContent=format(data.variance);$('sd').textContent=format(data.sd);
  $('probability-card').classList.toggle('hidden',data.descriptive);$('descriptive-extra').classList.toggle('hidden',!data.descriptive&&data.skewness===undefined);
  $('quantile-summary').classList.toggle('hidden',!data.descriptive);$('relation-info').classList.toggle('hidden',!data.relation);
  if(data.descriptive){$('median').textContent=format(data.median);$('modes').textContent=data.modes.map(format).join(', ');$('skewness').textContent=format(data.skewness);$('kurtosis').textContent=format(data.kurtosis);
    $('quantile-summary').innerHTML=`<strong>Cuartiles:</strong> Q1 ${format(data.quartiles[0])} · Q2 ${format(data.quartiles[1])} · Q3 ${format(data.quartiles[2])}<br><strong>Deciles:</strong> ${data.deciles.map((v,i)=>`D${i+1} ${format(v)}`).join(' · ')}<br><strong>Percentil ${format(data.customP*100)}:</strong> ${format(data.customQuantile)} · n=${data.n}`;
  }
  if(data.relation){const r=data.relation;$('relation-info').innerHTML=`<strong>Relación de tasas:</strong> N(t) ~ Poisson(λt), con λt = ${format(r.expectedEvents)} eventos esperados. El tiempo entre eventos T ~ Exponencial(λ); P(N(t)=0)=P(T&gt;t)=${format(r.probNoEvents)}.`;$('related-toggle').classList.remove('hidden');}
  else if(data.areaOriginal!==undefined){$('relation-info').innerHTML=`La densidad se normalizó con el área tabulada ${format(data.areaOriginal)}. Se integró con la regla trapezoidal.`;$('relation-info').classList.remove('hidden');$('related-toggle').classList.add('hidden');}
  else {$('related-toggle').classList.add('hidden');}
  if(!data.descriptive){const op=request.event,sym={igual:'=',menor:'≤',mayor:'≥',intervalo:'≤ X ≤',tipificar:'→ z',percentil:'con P(X≤x)'}[op];
    $('probability').textContent=format(data.probability);$('formula').textContent=op==='intervalo'?`P(${request.a} ${sym} ${request.b})`:op==='tipificar'?`z = (${request.a} − μ) / σ`:op==='percentil'?`Cuantil normal para p=${request.a}`:`P(X ${sym} ${request.a})`;
    const captions={tipificar:'VALOR TIPIFICADO z',percentil:'PERCENTIL x',igual:'PROBABILIDAD DEL EVENTO',menor:'PROBABILIDAD ACUMULADA',mayor:'PROBABILIDAD DE COLA',intervalo:'PROBABILIDAD DEL INTERVALO'};$('probability-card').querySelector('.result-caption').textContent=captions[op]||'PROBABILIDAD';
  }
  $('descriptive-extra').classList.toggle('hidden',data.skewness===undefined);drawLatest();
}
async function calculate(){
  const button=$('calculate'),err=$('error');err.classList.add('hidden');button.disabled=true;button.querySelector('span').textContent='Calculando…';
  const tipo=distribution.value,params=Object.fromEntries(specs[tipo].map(([id])=>[id,$(`p-${id}`).value]));
  const request={tipo,parametros:params,evento:tipo==='descriptiva'?'descriptiva':eventSelect.value,a:tipo==='descriptiva'?0:$('a').value,b:$('b').value};
  try{const response=await fetch('/api/calcular',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(request)});const data=await response.json();if(!response.ok)throw new Error(data.error||'No se pudo calcular.');show(data,request);}
  catch(e){err.textContent=location.protocol==='file:'?'La página está abierta como archivo. Inicia el servidor Python y entra por http://localhost:8000.':`No se pudo calcular. Comprueba que web_app.py siga activo. Detalle: ${e.message}`;err.classList.remove('hidden');}
  finally{button.disabled=false;button.querySelector('span').textContent='Calcular y graficar';}
}
$('calculate').addEventListener('click',calculate);
window.addEventListener('resize',drawLatest);
renderFields();
