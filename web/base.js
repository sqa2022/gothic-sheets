"use strict";
const $=q=>document.querySelector(q), $$=q=>[...document.querySelectorAll(q)], D=window.ATLAS,I=Object.assign(Object.create(null),D.items),main=$('main');
const mem={load(k,d){try{return JSON.parse(localStorage.getItem('gs1.'+k))??d}catch{return d}},save(k,v){try{localStorage.setItem('gs1.'+k,JSON.stringify(v));return true}catch{return false}}};
let lang=mem.load('lang','de'),notes=mem.load('notes',{}),dispose=()=>{},timer=0;
const t=(de,en)=>lang==='de'?de:en, esc=v=>String(v??'').replace(/[<>&"']/g,z=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[z]));
const n=(x,p=2)=>Number(x).toLocaleString(lang,{minimumFractionDigits:p,maximumFractionDigits:p}), id=k=>esc(k.replace('HZ-','HZ '));
const root=k=>k.replace(/[rv]$/,''), photo=k=>k==='HZ-17056b'?'data/supplement/HZ-17056b.jpg':'data/studies/'+k+'.jpg';
const source=(url,text)=>`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${text} ↗</a>`;
const file=(p,title)=>`<a href="${esc(p)}" download>${esc(title)} ↓</a>`;
const openK=(k,tx='')=>`<a href="#view/${k}">${tx||id(k)}</a>`;
const emit=msg=>{clearTimeout(timer);$('#live').textContent=msg;timer=setTimeout(()=>$('#live').textContent='',3800)};
const setTitle=v=>document.title=v+' · Gothic Sheets';
function group(vals,sel,name,attrs=''){return `<div class="group" role="group" aria-label="${esc(name)}" ${attrs}>${vals.map(([k,v])=>`<button type="button" aria-pressed="${k==sel}" data-choice="${esc(k)}">${v}</button>`).join('')}</div>`}
function listen(name,fn){$$(name+' button[data-choice]').forEach(b=>b.onclick=()=>fn(b.dataset.choice))}
function switchBtn(name,sel){$$(name+' button[data-choice]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.choice==sel))}
const table=(head,body)=>`<div class="scrolltable"><table><thead><tr>${head.map(k=>`<th scope="col">${k}</th>`).join('')}</tr></thead><tbody>${body.map(v=>`<tr>${v.map(a=>`<td>${a}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const linkBtns=(target,tx)=>`<a class="button" href="#${target}">${tx} <span>→</span></a>`;
const titles={'HZ-16915r':['Wien, Stephansdom, Langhaus','Vienna, St Stephen’s, nave'],'HZ-16906r':['Zwei Chorjoche, Ort unbekannt','Two choir bays, site unknown'],'HZ-16955r':['Zweijochiges Gewölbe','Two-bay vault'],'HZ-16984r':['Grundriss und Aufriss','Plan and elevation'],'HZ-16984v':['Zwei Grundrisse mit Gewölben','Two vaulted plans'],'HZ-16921r':['Dreiseitiger Baldachinaufbau','Three-sided canopy'],'HZ-16921v':['Maria am Gestade, Westempore','Maria am Gestade, west gallery'],'HZ-16992r':['Chor mit Netzgewölbe','Choir with net vault'],'HZ-16992v':['Kapelle und Vierung','Chapel and crossing'],'HZ-17056':['Vier Maßwerkzeichnungen','Four tracery designs'],'HZ-16856':['Wien, Stephansdom, Orgelfuß','Vienna, St Stephen’s, organ base']};
const headline=(code,full=false)=>titles[code]&&!full?t(...titles[code]):esc(I[code].title);
const label=(k,v)=>v?`<dt>${k}</dt><dd>${v}</dd>`:'';
const states=()=>({invariant:t('Lage unverändert','Invariant position'),reflected:t('Lage mitgespiegelt','Position reflected'),repeated:t('Lage wiederholt','Position repeated'),other:t('Andere Lage','Other placement'),unspecified:t('Keine eindeutige Lage beidseits','Position unspecified on one or both faces')});
const displayDate=a=>lang==='de'?a:a.replace('unbekannt','unknown').replace('um ','c. ').replace('vor ','before ').replace('nach ','after ').replace('Ende ','late ').replace('Jahrhundert','century');
const rowLabel=(c)=>`<span class="mono">${id(c)}</span>`;
const reviewLabel=()=>({open:t('Offen','Open'),yes:t('Bestätigt','Agree'),no:t('Widerspruch','Disagree'),check:t('Original prüfen','Check original')});
function saved(k){return notes[k]||{status:'open',note:'',pins:[]}}
function exportData(data,name){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
function downloadNotes(){exportData({format:'Gothic Sheets 1',exported:new Date().toISOString(),reviews:notes},'gothic-sheets-reviews.json')}
function brand(route){
 document.documentElement.lang=lang;$('#skip').textContent=t('Zum Inhalt','Skip to content');
 $('nav').innerHTML=[['essay',t('Studie','Study')],['transfer',t('Varianten','Variants')],['measure',t('Messen','Measure')],['view',t('Vergleich','Compare')],['catalog',t('Katalog','Catalogue')],['network',t('Bezüge','Links')],['evidence',t('Daten & Methode','Data & methods')]].map(([k,v])=>`<a href="#${k}" ${route===k?'class="on" aria-current="page"':''}>${v}</a>`).join('');
 $('#langs').innerHTML=['de','en'].map(k=>`<button class="${lang===k?'selected':''}" lang="${k}" aria-label="${k==='de'?'Deutsch':'English'}" aria-pressed="${lang===k}">${k.toUpperCase()}</button>`).join('');$$('#langs button').forEach(b=>b.onclick=()=>{if(b.lang!==lang){lang=b.lang;mem.save('lang',lang);routeNow(true)}});
 $('footer').innerHTML=`<p>${t('Aufnahmen','Photographs')} © Kupferstichkabinett der Akademie der bildenden Künste Wien · ${source('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')}<br>${t('Ausschnitte, Spiegelungen und Messlinien werden im Browser erzeugt.','Crops, reflections and measurement guides are generated in the browser.')} ${file('results/credits.csv',t('Bildnachweise','Credits'))}</p><p>Gothic Sheets &nbsp; / &nbsp; Qi-An Sun &nbsp; / &nbsp; 2026<br>${source('https://github.com/sqa2022/gothic-sheets',t('Quellcode und Daten','Source and data'))}</p>`
}
function record(q){return `<a class="record" href="#view/${q.id}"><img src="${photo(q.id)}" alt="${esc(q.title)}" loading="lazy"><div class="spread">${rowLabel(q.id)} <small>${q.mate?'r / v':q.group==='outgroup'?t('Vergleich','Control'):''}</small></div><h4>${headline(q.id)}</h4><p class="caption muted">${esc(displayDate(q.date))} &nbsp; ${q.size.join(' × ')} mm</p></a>`}
function listLinks(k){return `<a href="#network/${k}">${t('Bezüge anzeigen','Explore links')} →</a>`}

