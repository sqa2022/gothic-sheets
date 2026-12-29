"use strict";
const filters={text:'',group:'',mark:'',where:'',page:1};
const opts=(arr,key)=>arr.map(([v,h])=>`<option value="${esc(v)}" ${v===filters[key]?'selected':''}>${esc(h)}</option>`).join('');
const setOf=key=>Array.from(new Set(Object.values(I).map(i=>i[key]).filter(Boolean))).sort((a,b)=>a.localeCompare(b,'de')).map(i=>[i,i]);
function catalogue(){
 const title=t('Blätter im Vergleich','The catalogue');setTitle(title);
 const gs=[['',t('Alle 425 Einträge','All 425 records')],['pairs',t('Beide Seiten','Paired records')],['norev',t('Ohne Gegenstück','Unpaired')],['wm',t('Wasserzeichen','Watermarks')],['different',t('Abweichende Maße','Different sizes')],['samePhoto',t('Gleiches Foto','Same photograph')],['open',t('Zur Prüfung','For review')],['outgroup',t('19. Jahrhundert','19th century')],['saved',t('Mit Notizen','With notes')]];
 main.innerHTML=`<div class="headline"><div class="kicker">${t('Katalog · Wien','Catalogue · Vienna')}</div><h1>${title}</h1>
 <p class="sub">${t('425 Einträge, 422 verschiedene Fotografien. Die originalen Titel und Zuschreibungen bleiben auf Deutsch.','425 records, 422 distinct photographs. Original titles and attributions are retained in German.')}</p></div>
 <div class="toolbar"><input type="search" id="query" aria-label="${t('Suche','Search')}" placeholder="${t('Inventarnummer, Ort, Motiv, Name …','Inventory, place, motif, name …')}" value="${esc(filters.text)}">
 <select id="group" aria-label="${t('Auswahl','Selection')}">${opts(gs,'group')}</select>
 <select id="where" aria-label="${t('Ort','Place')}">${opts([['',t('Alle Orte','All places')],...setOf('place')],'where')}</select>
 <select id="mark" aria-label="${t('Motiv','Motif')}">${opts([['',t('Alle Motive','All motifs')],...setOf('type')],'mark')}</select>
 <button id="clearFilters">${t('Alle zeigen','Clear filters')}</button></div>
 <div class="spread" style="margin-top:16px"><span class="caption" id="count" role="status"></span><div class="row"><button id="back">← ${t('Zurück','Back')}</button><button id="next">${t('Weiter','Next')} →</button></div></div><div class="records" id="records"></div>
 <details id="review-list"><summary>${t('Lokale Notizen','Local notes')} (${Object.keys(notes).length})</summary><div id="n-list"></div><div class="row"><button id="down">JSON ↓</button><input aria-label="${t('Notizen importieren','Import notes')}" type="file" id="load" accept=".json"></div><p class="note">${t('Import ergänzt fehlende Vergleiche und lässt bestehende Notizen unverändert.','Import adds missing comparisons and preserves existing notes.')}</p></details>
 <p class="note">${t('Die Nummernfolge enthält drei spätere Blätter. Sie bleiben als Kontrollen auffindbar.','Three later drawings occur in the inventory range. They are retained as controls.')} <a href="#evidence">${t('Auswahl und Grenzen','Selection and limits')} →</a></p>`;
 const word=v=>v.toLocaleLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace('ß','ss').replace(/hz[\s-]+/g,'hz');
 function paint(){
  const q=word(filters.text.trim()).split(/\s+/);
  const f=Object.values(I).filter(i=>{
   if(filters.where&&i.place!==filters.where||filters.mark&&i.type!==filters.mark)return false;
   const w=word([i.id,i.title,i.date,i.paper,i.artist,i.wm,i.method,...(titles[i.id]||[])].join(' '));if(!q.every(x=>w.includes(x)))return false;
   switch(filters.group){
    case 'pairs':return !!i.mate;case 'norev':return !i.mate;case 'wm':return !!i.type;
    case 'different':return D.edges[root(i.id)]?.same==='False';case 'samePhoto':return !!i.samePhoto;
    case 'open':return ['HZ-16906r','HZ-16955r','HZ-16915r','HZ-16921r','HZ-16984r','HZ-16924r','HZ-16856','HZ-17017','HZ-17056','HZ-17038r','HZ-16992r','HZ-17055'].includes(i.id);
    case 'outgroup':return i.group==='outgroup';case 'saved':return Object.values(notes).some(o=>o.first===i.id||o.second===i.id)
   }return true
  });
  const len=24;let pages=Math.max(Math.ceil(f.length/len),1);filters.page=Math.max(1,Math.min(filters.page,pages));
  $('#back').disabled=filters.page===1;$('#next').disabled=filters.page===pages;$('#count').textContent=f.length+' '+t('Treffer','results')+' · '+t('Seite ','Page ')+filters.page+' / '+pages;
  $('#records').innerHTML=f.length?f.slice((filters.page-1)*len,filters.page*len).map(record).join(''):`<div class="prose">${t('Kein Treffer. Filter zurücksetzen.','No results. Clear the filters.')}</div>`;
 }
 $('#query').oninput=e=>{filters.text=e.target.value;filters.page=1;paint()};
 for(let name of ['group','mark','where'])$('#'+name).onchange=e=>{filters[name]=e.target.value;filters.page=1;paint()};
 $('#clearFilters').onclick=()=>{Object.assign(filters,{text:'',where:'',mark:'',group:'',page:1});catalogue()};
 $('#back').onclick=()=>{filters.page--;paint()};$('#next').onclick=()=>{filters.page++;paint()};paint();
 $('#down').onclick=downloadNotes;
 $('#n-list').innerHTML=Object.values(notes).map(x=>`<p>${openK(x.first+(x.second?'/'+x.second:''),id(x.first)+(x.second?' / '+id(x.second):''))} · ${esc(reviewLabel()[x.status])} · ${esc(x.note.slice(0,160))}</p>`).join('');
 $('#load').onchange=async e=>{try{
  const f=e.target.files[0];if(!f||f.size>5000000)throw Error();
  const pack=JSON.parse(await f.text());if(pack.format!=='Gothic Sheets 1')throw Error();
  let update={};
  for(let [key,x] of Object.entries(pack.reviews)){
   if(!x||typeof x.first!=='string'||typeof x.second!=='string'||key!==pid(x.first,x.second)||!Object.hasOwn(I,x.first)||(x.second&&!Object.hasOwn(I,x.second)&&!(x.first==='HZ-17056'&&x.second==='HZ-17056b'))||!Object.hasOwn(reviewLabel(),x.status)||typeof x.note!=='string'||x.note.length>3500||!Array.isArray(x.pins)||x.pins.length>40||x.pins.some(p=>!Number.isFinite(p.x)||!Number.isFinite(p.y)))throw Error();
   if(!notes[key])update[key]=x
  }
  notes={...notes,...update};const ok=mem.save('notes',notes);catalogue();$('#review-list').open=true;emit(ok?t('Notizen geladen','Notes imported'):t('Nur Arbeitsspeicher','In memory only'))
 }catch{emit(t('Datei bitte prüfen','Check file format'))}}
}
function network(code,dimension){
 if(!I[code])code='HZ-16915r';
 const q=I[code],all=Object.values(I).filter(x=>x.id!==code);
 const f=(k,label,v,arr)=>({k,label,v,arr});
 const shared=(key,lab,what)=>q[key]?f(key,lab,q[key],all.filter(i=>i[key]===q[key]&&(!what||what(i)))):null;
 const family=[f('design',t('Entwurf','Design'),t('Drei Gewölbe','Three vaults'),trio.includes(code)?trio.filter(c=>c!==code).map(c=>I[c]):[]),
   f('catalogue',t('Katalog','Catalogue'),t('Verweis','Link'),all.filter(x=>x.related.includes(code)||q.related.includes(x.id))),
   f('face',t('Material','Support'),t('Gegenseite','Other face'),q.mate?[I[q.mate]]:[]),
   shared('building',t('Bauwerk','Building'),x=>x.place===q.place),shared('place',t('Ort','Place')),shared('artist',t('Urheber','Maker')),
   shared('type',t('Motiv','Motif')),shared('meder','Meder WZ'),shared('period',t('Jahrzehnt','Decade')),
   f('neighbour',t('Fotos','Photos'),t('Bildsuche','Retrieval'),q.top.map(x=>I[x[0]]))].filter(e=>e&&e.arr.length);
 const chosen=family.find(x=>x.k===dimension)||family[0];
 const title=t('Spuren im Bestand','Collection links');setTitle(title);
 let xmid=335,ymid=248;
 const nodes=family.map((a,i)=>{let v=i*Math.PI*2/family.length-Math.PI/2;return {...a,x:xmid+243*Math.cos(v),y:ymid+194*Math.sin(v)}});
 main.innerHTML=`<div class="headline"><div class="kicker">${rowLabel(code)} &nbsp; / &nbsp; ${openK(code,t('Zum Blatt','View record'))}</div><h1>${title}</h1></div>
 <p class="sub">${headline(code,true)}</p>
 <div class="netwrap"><svg viewBox="0 0 670 500" aria-label="${t('Beziehungen des Blatts','Links for this drawing')}">
 ${nodes.map(o=>`<line x1="335" y1="248" x2="${o.x}" y2="${o.y}" stroke="#1f1e19" stroke-width="${o.k===chosen.k?2.5:.85}" stroke-dasharray="${o.k==='design'||o.k==='neighbour'?'5 4':'none'}"/>`).join('')}
 <rect x="243" y="164" width="184" height="168" fill="white"/><image href="${photo(code)}" x="250" y="170" width="170" height="130"/>
 <text font-family="Georgia" font-size="20" x="335" y="322" text-anchor="middle">${id(code)}</text>
 ${nodes.map(o=>`<a href="#network/${code}/${o.k}"><rect x="${o.x-76}" y="${o.y-27}" width="152" height="54" rx="1" fill="${o.k===chosen.k?'#171713':'white'}" stroke="#111"/><text x="${o.x}" y="${o.y+6}" text-anchor="middle" fill="${o.k===chosen.k?'white':'#111'}" font-size="16">${o.label} · ${o.arr.length}</text></a>`).join('')}</svg>
 <div class="facets"><div class="spread"><h3>${t('Verbindungen','Connections')}</h3><select id="anchor" aria-label="${t('Bezugsblatt','Anchor record')}">${Object.keys(I).map(k=>`<option value="${k}" ${k===code?'selected':''}>${id(k)}</option>`).join('')}</select></div>
 ${family.map(a=>`<button class="facet ${a===chosen?'selected':''}" data-key="${a.k}"><span><small>${a.label}</small><br>${esc(a.v)}</span><strong>${a.arr.length} ↘</strong></button>`).join('')}</div></div>
 <p class="note">${t('Gestrichelt sind unsere Bildvergleiche. Orts- und Gebäudenamen folgen den Titeln, Jahrzehnte der ersten vierstelligen Jahreszahl. Ein gemeinsames Motiv kann auf unterschiedliche Papierformen verweisen.',
 'Dashed connections come from our image comparisons. Place and building labels follow catalogue titles. Decades use the first four-digit date. One motif can occur in different papermaking moulds.')}</p>
 <div class="section"><h2>${chosen.label} &nbsp; / &nbsp; ${esc(chosen.v)}</h2><div class="records">${chosen.arr.map(record).join('')}</div></div>`;
 $$('.facet').forEach(x=>x.onclick=()=>{location.hash='network/'+code+'/'+x.dataset.key});
 $('#anchor').onchange=e=>location.hash='network/'+e.target.value
}
