"use strict";
// A participant sees the source details in a shuffled order. Measurements are kept in this tab.
const fieldwork=(()=>{
 const key='gs1.reading.v1';
 function newSet(){
  let order=Array.from({length:12},(_,i)=>i);
  for(let i=11;i>0;i--){let j=Math.floor(Math.random()*(i+1));[order[i],order[j]]=[order[j],order[i]]}
  return {order,at:0,answers:order.map(()=>({points:[],status:''})),revealed:false}
 }
 function load(){
  try{
   const a=JSON.parse(sessionStorage.getItem(key));
   if(a&&a.order.length===12&&a.answers.length===12&&Number.isInteger(a.at)&&a.at>=0&&a.at<12&&
    [...a.order].sort((a,b)=>a-b).every((x,i)=>x===i)&&a.answers.every(x=>
    ['','open','uncertain','measured'].includes(x.status)&&Array.isArray(x.points)&&x.points.length<=4&&
    x.points.every(q=>Array.isArray(q)&&q.length===2&&q.every(Number.isFinite))))return a;
  }catch{}
  return newSet()
 }
 let state,cursor;
 const save=()=>{try{sessionStorage.setItem(key,JSON.stringify(state))}catch{}};
 function frame(num){
   const k=trio[Math.floor(num/4)],i=num%4;
   const H=D.survey.sheets[k].toPhoto,u=[1,5,7,11][i];
   const [x,y]=apply(H,u,4),size=apply(H,u+.88,4)[0]-apply(H,u-.88,4)[0];
   return {k,i,x,y,size}
 }
 function value(num){
   let {k,i}=frame(num),a=state.answers[num],p=a.points;
   const m=D.survey.sheets[k].toPhoto;
   // Invert the corner-only projective map to recover the common drawing coordinates.
   const [a0,b,c,d,e,f,g,h,j]=m;
   const inv=[e*j-f*h,c*h-b*j,b*f-c*e,f*g-d*j,a0*j-c*g,c*d-a0*f,d*h-e*g,b*g-a0*h,a0*e-b*d];
   const uv=p.map(x=>apply(inv,...x)),dist=(u,v)=>Math.hypot(u[0]-v[0],u[1]-v[1]);
   const result=p.length===4?(dist(uv[0],uv[2])+dist(uv[1],uv[3]))/2:null;
   return {code:k,station:'ABCD'[i],order:1+state.order.indexOf(num),status:a.status,photoXY:p,diameter:result,study:D.stats.widths[Math.floor(num/4)].diameters[i]}
 }
 function report(){
   const rows=state.answers.map((_,i)=>value(i)),ratio=list=>{
      if(list.some(x=>x==null))return '—';
      const median=list.slice(0,3).sort((a,b)=>a-b)[1];
      return median?n(100*list[3]/median,0)+' %':'—'
   };
   const results=trio.map((k,i)=>{
     let values=rows.slice(4*i,4*i+4);
     return [openK(k),...values.map(v=>v.status==='open'?t('offen','open'):v.status==='uncertain'?'?':n(v.diameter,3)),ratio(values.map(v=>v.diameter)),ratio(values.map(v=>v.study))]
   });
   const pairs=rows.filter(v=>v.diameter!=null&&v.study!=null);
   const error=pairs.map(t=>Math.abs(t.diameter-t.study)).sort((x,y)=>x-y);
   const middle=error.length? n((error[Math.floor(error.length/2)]+error[Math.floor((error.length-1)/2)])/2,3):'—';
   main.innerHTML=`<section class="headline"><div class="kicker">12 / 12</div><h1>${t('Ihre Messung','Your reading')}</h1></section>
   <p class="sub">${t('A bis D folgen dem Foto von links nach rechts. Die letzten Spalten vergleichen D mit dem Median von A bis C. Ein Strich bedeutet, dass ein Maß für den Vergleich fehlt.','A to D follow each photograph from left to right. The last columns compare D with the median of A to C. A dash means that a required measurement is missing.')}</p>
   ${table([t('Blatt','Sheet'),'A','B','C','D',t('Ihr D / A–C','Your D / A–C'),t('Studie','Study')],results)}
   <p class="caption">${t('Median der absoluten Differenzen','Median absolute difference')} · ${middle} &nbsp; (${pairs.length} ${t('vergleichbare Messungen im 12 × 8-Raster','comparable readings in the 12 × 8 grid')})</p>
   <div class="row" style="margin:24px 0"><button class="solid" id="myexport">${t('Messpunkte speichern','Save readings')} ↓ JSON</button> ${linkBtns('essay',t('Studie lesen','Read study'))}<button id="doagain">${t('Neue Runde','New round')}</button></div>
   <div id="renew" class="row"></div>
   <h3>${t('Einzelne Stellen nachsehen','Inspect individual stations')}</h3>
   ${table([t('Blatt','Sheet'),t('Stelle','Site'),t('Ihre Lesung','Your reading'),t('Studie','Study'),t('Reihenfolge','Order')],rows.map(v=>[openK(v.code),v.station,v.status==='measured'?n(v.diameter,3):v.status==='open'?t('offen','open'):'?',v.study==null?t('offen','open'):n(v.study,3),v.order]))}`;
   $('#myexport').onclick=()=>exportData({format:'Gothic Sheets reading 1',unit:'mean of the two diagonals in the 12 x 8 grid',points:'JPEG pixels L T R B',rows},'gothic-sheets-reading.json');
   $('#doagain').onclick=()=>{
     $('#renew').innerHTML=`<p>${t('Diese Runde ersetzen? Speichern Sie vorher die Messpunkte.','Replace this set? Save your readings first.')}</p><button id="okreset">${t('Ersetzen','Replace')}</button><button id="cancelreset">${t('Abbrechen','Cancel')}</button>`;
     $('#cancelreset').onclick=()=>$('#renew').replaceChildren();
     $('#okreset').onclick=()=>{state=newSet();save();render();window.scrollTo(0,0)}
   }
 }
 function render(){
   if(!state)state=load();
   setTitle(t('Selbst messen','Measure'));
   if(state.revealed){report();return}
   const num=state.order[state.at],a=state.answers[num],m=frame(num),p=a.points;
   const valid=()=>p.length===4&&p[0][0]<Math.min(p[1][0],p[3][0])&&p[2][0]>Math.max(p[1][0],p[3][0])&&p[1][1]<Math.min(p[0][1],p[2][1])&&p[3][1]>Math.max(p[0][1],p[2][1]);
   const corner=t(['links','oben','rechts','unten'],['left','top','right','bottom']);
   const start=[m.x-m.size/2,m.y-m.size/2];
   main.innerHTML=`<div class="spread" style="margin-bottom:20px"><h2>${t('Selbst messen','Measure a detail')}</h2>
   <span class="mono">${t('Ausschnitt','Detail')} ${state.at+1} / 12</span></div>
   <div class="readpair"><div class="readpaper"><svg id="readsvg" viewBox="${start.join(' ')} ${m.size} ${m.size}" tabindex="0" role="application" aria-describedby="readhelp" aria-label="${t('Detail mit beweglichem Messpunkt','Detail with movable measuring point')}">${picture(m.k)}<g id="ink"></g></svg></div>
   <aside><h3>${t('Ist die Raute geschlossen?','Does the lozenge close?')}</h3>
   <p id="readhelp">${t('Markieren Sie die vier Spitzen der kleinen Raute in der Bildmitte. Beginnen Sie links und folgen Sie dem Uhrzeigersinn.','Mark the four tips of the small central lozenge. Start at the left and move clockwise.')}</p>
   <p id="step" role="status"></p>
   <div class="row"><button id="nooutline">${t('Kein geschlossener Umriss','No closed outline')}</button><button id="unsure">${t('Unklar','Unsure')}</button></div>
   <div class="row"><button id="previous" ${state.at?'':'disabled'}>← ${t('Zurück','Back')}</button><button id="undo">${t('Zurücknehmen','Undo')}</button>
   <button id="advance" class="solid">${state.at===11?t('Auflösen','Reveal'):t('Weiter','Next')} →</button></div>
   <p class="caption muted">${t('Zwölf Ausschnitte in zufälliger Reihenfolge. Erst am Ende sehen Sie die Zuordnung und die Vergleichswerte. Ihre Punkte bleiben im Tab.','Twelve details appear in random order. The sheet identities and comparison readings are shown at the end. Your points stay in this tab.')}</p>
   <p class="caption muted">${t('Am Bildschirm klicken oder tippen. Mit der Tastatur das Bild fokussieren, mit den Pfeiltasten zielen und mit Enter markieren.','Click or tap the image. With a keyboard, focus the image, aim with the arrow keys and mark with Enter.')}</p></aside></div>`;
   const svg=$('#readsvg');
   function draw(){
     const tag=p.length===4?'polygon':'polyline';
     $('#ink').innerHTML=(p.length>1?`<${tag} fill="none" stroke="black" stroke-dasharray="1.8 1" stroke-width=".35" points="${p.map(z=>z.join(',')).join(' ')}"/>`:'')+
     p.map(([x,y],i)=>`<g transform="translate(${x} ${y})"><circle r="1.26" fill="white" stroke="black" stroke-width=".45"/><text x="2" y="-1.7" font-size="4" font-weight="bold">${i+1}</text></g>`).join('')+
     (cursor?`<path stroke="black" stroke-width=".4" fill="none" d="M${cursor[0]-4} ${cursor[1]}h8m-4 -4v8"/>`:'');
     $('#step').textContent=a.status==='open'?t('Kein geschlossener Umriss','No closed outline'):a.status==='uncertain'?t('Unklar','Unsure'):p.length===4?(valid()?t('Vier Punkte erfasst','Four points marked'):t('Reihenfolge prüfen. Links, oben, rechts, unten.','Check the order. Left, top, right, bottom.')):`${p.length+1} / 4 · ${corner[p.length]}`;
     $('#advance').disabled=!a.status;$('#undo').disabled=!(p.length||a.status);
     $('#nooutline').setAttribute('aria-pressed',a.status==='open');$('#unsure').setAttribute('aria-pressed',a.status==='uncertain')
   }
   function add(x,y){
     if(p.length>=4||x<start[0]||y<start[1]||x>start[0]+m.size||y>start[1]+m.size)return;
     p.push([+x.toFixed(2),+y.toFixed(2)]);a.status=valid()?'measured':'';save();draw()
   }
   svg.onclick=e=>{
     const point=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
     cursor=null;add(point.x,point.y)
   };
   svg.onkeydown=e=>{
     if(!['ArrowRight','ArrowLeft','ArrowDown','ArrowUp','Enter',' '].includes(e.key))return;
     e.preventDefault();if(!cursor)cursor=[m.x,m.y];
     if(e.key==='Enter'||e.key===' '){add(...cursor);return}
     const i=+(e.key==='ArrowDown'||e.key==='ArrowUp');
     cursor[i]=Math.max(start[i],Math.min(start[i]+m.size,cursor[i]+(e.shiftKey?6:1)*(['ArrowRight','ArrowDown'].includes(e.key)?1:-1)));
     draw()
   };
   const mark=s=>{p.length=0;a.status=s;cursor=null;save();draw()};
   $('#nooutline').onclick=()=>mark('open');$('#unsure').onclick=()=>mark('uncertain');
   $('#undo').onclick=()=>{p.pop();a.status='';cursor=null;save();draw()};
   const turn=di=>{
     cursor=null;
     if(state.at+di===12)state.revealed=true;else state.at+=di;
     save();render();main.focus({preventScroll:true});window.scrollTo(0,0)
   };
   $('#previous').onclick=()=>turn(-1);$('#advance').onclick=()=>turn(1);
   draw()
 }
 return render
})();

