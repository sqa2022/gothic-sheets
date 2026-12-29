"use strict";
let cover=1,searchIdx=0,analysed=false;
function coordinate(k,x,y){
 const m=D.survey.sheets[k].toPhoto, scale=m[6]*x+m[7]*y+m[8];
 return [(m[0]*x+m[1]*y+m[2])/scale,(m[3]*x+m[4]*y+m[5])/scale]
}
function picture(k){
 const [w,h]=I[k].image;
 return `<image href="${photo(k)}" width="${w}" height="${h}"/>`
}
function maskSearch(){
 const k=trio[searchIdx], m=D.masked[k][cover], [w,h]=I[k].image;
 const mask=[1,5,7,11].map(x=>{
   let points=cover?[[0,-1.848],[1.12,0],[0,1.848],[-1.12,0]]:Array.from({length:60},(_,i)=>[.84*Math.cos(Math.PI*i/30),.84*Math.sin(Math.PI*i/30)]);
   return `<polygon fill="#fff" stroke="#222" stroke-width="1.6" points="${points.map(([dx,dy])=>coordinate(k,x+dx,4+dy).join(',')).join(' ')}"/>`
 }).join('');
 $('#maskstudy').innerHTML=`<div class="spread">${group(trio.map((v,i)=>[i,id(v)]),searchIdx,t('Suchbild','Search image'),'id="testpic"')}${group([[0,t('Rauten','Lozenges')],[1,t('Ganze Felder','Entire cells')]],cover,t('Abdeckung','Masks'),'id="masktype"')}</div>
 <figure style="margin-top:14px"><svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${id(k)} ${t('mit vier Abdeckungen','with four masks')}">${picture(k)}${mask}</svg></figure>
 <div class="note">${t('Weiße Flächen zeigen die ausgesparten Stellen. Auch ein schmaler Rand des Zeichenfelds bleibt bei der Suche außen vor.','White areas show the excluded zones. The search also omits a narrow strip along the drawing frame.')}</div>
 ${table([t('Rang','Rank'),t('Blatt','Sheet'),t('Wert','Score'),t('Vergleich','Compare')],m.best.map(([v,s],i)=>[i+1,openK(v),n(s,4),`<a href="#view/${k}/${v}">${t('Öffnen','Open')} ↗</a>`]))}
 <div class="note">${file('results/'+m.file,t('Alle 425 Einträge inkl. beider Seiten des Ausgangsblatts','All 425 records including both faces of the query'))}</div>`;
 listen('#testpic',v=>{searchIdx=+v;maskSearch();$('#testpic [aria-pressed=true]').focus({preventScroll:true})});
 listen('#masktype',v=>{cover=+v;maskSearch();$('#masktype [aria-pressed=true]').focus({preventScroll:true})})
}
function localDetail(){
 const k='HZ-16955r';
 $('#armstudy').innerHTML=`<div class="spread"><h3>${id(k)}</h3>
 ${group([[0,t('Original','Original')],[1,t('Messstrecken','Test segments')]],Number(analysed),t('Messstrecken','Test segments'),'id="showarms"')}</div>
 <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-block:14px">${['A','D'].map((s,i)=>{
    const [x,y]=coordinate(k,i?11:1,4),v=D.arms.filter(r=>r.code===k&&r.station===s);
    return `<figure><svg viewBox="${x-100} ${y-155} 200 310" role="img" aria-label="${id(k)} ${s}">${picture(k)}
    ${analysed?v.map(r=>{
      const p=coordinate(k,+r.u1,+r.v1),q=coordinate(k,+r.u2,+r.v2);
      return `<polyline points="${p.join(',')} ${q.join(',')}" fill="none" stroke="black" stroke-width="1.5" stroke-dasharray="${r.family==='arm'?'4 3':'none'}"><title>${esc(r.segment)} · ${n(r.contrast)}</title></polyline>`
    }).join(''):''}</svg><figcaption><strong>${s}</strong> · ${t('Anschlüsse','Arms')} ${v.slice(0,4).map(r=>n(r.contrast,1)).join(' / ')}</figcaption></figure>`
 }).join('')}</div>
 <div class="note">${t('Die Werte folgen dem Uhrzeigersinn, beginnend oben. Gestrichelt sind die vier erwarteten Anschlüsse, durchgezogen die Kontrollstrecken am Rand.','Values run clockwise from the top. Broken lines indicate the four expected arms and solid lines the control segments along the rim.')} ${file('results/arms.csv',t('Messwerte','Readings'))}</div>`;
 listen('#showarms',v=>{analysed=!!+v;localDetail();$('#showarms [aria-pressed=true]').focus({preventScroll:true})})
}

