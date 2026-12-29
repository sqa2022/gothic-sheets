"use strict";
let sheetMode='back';
function backStudy(){
 const view=$('#back-grid'),back=sheetMode!=='front';
 view.innerHTML=group([['front',t('Vorne','Front')],['back',t('Hinten','Back')],['window',t('Hinten · Kontrast','Back · contrast')]],sheetMode,t('Ansicht','View'),'id="back-mode"')+
 trio.map(k=>{
   const v=D.verso[k],c=back?v.mate:k, [w,h]=I[c].image, [lo,hi]=v.window;
   const m=back?v.toMirror:D.survey.sheets[k].toPhoto;
   const g=188/(hi-lo),filter=sheetMode==='window'?`filter:grayscale(1) brightness(${127.5/((hi+lo)/2)}) contrast(${g*((hi+lo)/255)})`:'';
   return `<div class="spread caption" style="margin:18px 0 6px">${openK(c)}<span>${t('Höchster Kontrollwert hinten','Highest control on back')} &nbsp; ${n(v.maximum,2)}</span></div><div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px">
   ${[1,5,7,11].map((u,i)=>{
      const [x,y]=apply(m,u,4),len=Math.abs(apply(m,u+.91,4)[0]-apply(m,u-.91,4)[0]),r=v.sites[i];
      return `<figure><svg viewBox="${x-len/2} ${y-len/2} ${len} ${len}" style="width:100%;overflow:hidden" role="img" aria-label="${id(c)} · ${r.station}"><image style="${filter}" transform="${back?'translate('+w+' 0) scale(-1 1)':'translate(0 0)'}" width="${w}" height="${h}" href="${photo(c)}"/></svg>
      <figcaption style="text-align:center;margin-top:3px">${r.station}${back?' · '+n(r.response,2):''}</figcaption></figure>`
   }).join('')}</div>`
 }).join('')+`<p class="note" style="margin-top:10px">${t('Rückseiten sind gespiegelt. Die zusätzliche Kontrastansicht bildet die mittleren 99 % der Grauwerte im Bildinneren auf 188 Graustufen ab. Die Messungen verwenden die ursprünglichen Dateien.','Backs are mirrored. The contrast option maps the middle 99% of grey levels in each photograph’s interior to a span of 188 levels. Measurements use the original files.')} ${file('results/verso.csv',t('Messreihe','Measurements'))}</p>`
 listen('#back-mode',v=>{sheetMode=v;backStudy();$('#back-mode [aria-pressed=true]').focus({preventScroll:true})})
}
