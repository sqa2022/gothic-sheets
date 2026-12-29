"use strict";
function metadata(k){
 if(k==='HZ-17056b')return `<div class="refline"><div class="kicker">${t('Zusatzbild','Additional image')}</div><h3>${t('Die zweite Fotografie','The second photograph')}</h3><p>${t('Beide Fotos sind unter HZ 17056 abrufbar. „b“ unterscheidet hier die Dateien. Die Akademie führt diese Aufnahme unter derselben Inventarnummer.','Both photographs are available under HZ 17056. The local suffix “b” distinguishes the files. The Academy uses the same inventory number.')}</p>${source(I['HZ-17056'].src,t('Quelle','Source'))}</div>`;
 const q=I[k],ref=D.piccard[k];
 let text=`<div class="refline">${rowLabel(k)}<h3>${headline(k,true)}</h3><p class="caption">${source(q.src,t('Katalog der Akademie','Academy catalogue'))} &nbsp; ${listLinks(k)}</p>
 <dl>${label(t('Urheber','Maker'),esc(q.artist)||t('Nicht benannt','Unidentified'))}
 ${label(t('Datierung','Date'),esc(q.action)+' · '+esc(displayDate(q.date)))}
 ${label(t('Maße','Size'),q.size.join(' × ')+' mm · '+esc(q.paper))}${label(t('Technik','Medium'),esc(q.method))}${label(t('Herkunft','Provenance'),esc(q.prov))}</dl>
 ${q.wm?`<p class="label">${t('Wasserzeichen · Katalog','Watermark · catalogue')}</p><p class="caption" lang="de">${esc(q.wm)}</p>`:''}`;
 if(ref)text+=`<p class="note">${source(ref.source,'Piccard Print Online')} · ${ref.volume} ${ref.division} ${ref.start}${ref.end===ref.start?'':'–'+ref.end}</p>`;
 if(ref?.flag)text+=`<p class="caption">${t('Der Katalog nennt IV. Im Index steht der Buchstabe P in Band IV, der Anker in VI. Als Suchhilfe dient hier VI, V, 215.','The catalogue gives IV. The index assigns volume IV to letter P and VI to anchors. Try VI, V, 215.')}</p>`;
 if(ref?.other)text+=`<p class="caption">${t('Die Nummer steht im Index unter','The index places this number under')} ${esc(ref.other)}. ${t('Abteilung prüfen.','Check the section.')}</p>`;
 if(q.samePhoto)text+=`<p class="caption">${t('Bytegleiches Foto bei','Identical photograph for')} ${q.samePhoto.map(c=>openK(c)).join(', ')}</p>`;
 if(q.related.length)text+=`<p class="caption">${t('Verweise der Akademie','Academy links')} · ${q.related.map(c=>openK(c)).join(', ')}</p>`;
 return text+'</div>'
}
function caseInfo(k,b,triple,reg){
 const stem=root(k),r=D.edges[stem],col=D.evidence[stem];
 const caseText={
 'HZ-16984':t('Beide Einträge geben 309 mm Höhe an. Für die Breite stehen 439 und 409 mm zur Wahl. Das ergäbe Seitenverhältnisse von 1,421 und 1,324. Die vier Papierränder liefern 1,419 und 1,417. Der längere Wert passt auf beiden Seiten. Eine Messung am Original könnte die Katalogangabe klären.','Both entries give a height of 309 mm. Widths of 439 and 409 mm imply aspect ratios of 1.421 and 1.324. The four paper edges give 1.419 and 1.417, favouring the longer width on both sides. A measurement on the original could settle the entry.'),
 'HZ-16921':t('Die Lilie oben in der Mitte erscheint auf der gedrehten Gegenseite rechts. Der Profiltest ergibt für beide Fotos fast dasselbe Verhältnis. Der Katalog nennt 384 × 281 und 290 × 386 mm.','A lily at top centre appears on the right in the turned photograph. The profile test gives almost the same ratio on both images. The catalogue lists 384 × 281 and 290 × 386 mm.'),
 'HZ-16924':t('Der linke Rand verläuft schräg. Beide Mittellinien liegen näher an der Höhe 283 als an 293 mm. Hier ist die Lage der Messstelle besonders wichtig.','The left edge slopes. Both midline readings favour a height of 283 over 293 mm. The choice of measuring point matters here.'),
 'HZ-16992':t('Ein lehrreicher Fehlschlag. Die Rückenansicht kam im Haupttest auf Rang drei. Die reine Textursuche führt zum passenden Foto. Auch der Katalog nennt den Bären oben und auf der Rückseite links.','A useful failure. The reverse ranked third in the primary test. Texture alone placed it first. The bear recorded above also appears on the left in the reverse description.'),
 'HZ-17056':t('Hier diente das zweite Foto als zusätzliche Probe. Seine Zugehörigkeit ließ sich mit feinen Strukturen überprüfen.','The second photograph served as a further check using fine surface details.'),
 'HZ-17038':t('Die Kontur verjüngt sich. Eine einzige Breite beschreibt diesen Umriss unzureichend.','The contour tapers. One width is a poor description of this outline.')
 };
 if(triple){
 let c=D.stats.comparisons.find(a=>[a.a,a.b].includes(k)&&[a.a,a.b].includes(b));
 return `<p>${t('Die Außenlinien des gezeichneten Feldes bestimmen die Projektion. Die 24 Knoten zeigen, wie genau sie auch im Inneren passt.','The boundary of the drawn field sets the projection. The 24 junctions show how closely the interior agrees.')}</p><div class="scrolltable">${table([t('Knoten','Nodes'),t('Median / kurze Seite','Median / short side'),t('Maximum','Maximum')],[[24,n(c.median_short_pct,2)+' %',n(c.max*12.5,2)+' %']])}</div><p class="note">${t('Kreise zeigen die erste, Kreuze die zweite Zeichnung. Messwerte beziehen sich auf die Ausgangslage.','Circles denote the first plan and crosses the second. Reported distances refer to the initial alignment.')}</p>`
 }
 let content=caseText[stem]?`<p>${caseText[stem]}</p>`:'';
 if(reg)content+=`<p class="caption">${t('Spiegelung, dann Drehung gegen den Uhrzeigersinn','Reflection followed by counterclockwise rotation')} ${reg.k*90}° · ${reg.n_ok}/${reg.n_test} ${t('Prüffelder innerhalb von 5 px','check patches within 5 px')} · ${t('Median','Median')} ${n(reg.median)} px (768 × 768).</p>`;
 if(r&&reg&&r.clean==='True')content+=`<p class="caption">${t('Profiltest · lange / kurze Seite','Profile test · long / short side')} &nbsp; r ${n(r.recto,3)} &nbsp; v ${n(r.verso,3)}</p>`;
 if(col&&reg)content+=`<p class="caption">${t('Farbkorrelation abseits kräftiger Linien','Colour correlation away from strong lines')} ${n(col.chroma,3)} · ${t('höchster versetzter Vergleich','highest displaced control')} ${n(col.offset_chroma,3)}. ${states()[D.water[stem]]}.</p>`;
 return content
}
const pid=(a,b)=>a+'|'+(b||'');
function reviewBox(key){
 let v=saved(key);
 return `<div class="review"><div class="spread"><h4>${t('Befund notieren','Record a reading')}</h4><select id="rstatus" aria-label="${t('Urteil','Verdict')}">${Object.entries(reviewLabel()).map(([k,s])=>`<option value="${k}" ${v.status===k?'selected':''}>${s}</option>`).join('')}</select></div>
 <textarea aria-label="${t('Notiz','Note')}" id="rnote" rows="2" maxlength="3500" placeholder="${t('Welche Spur ist entscheidend?','Which detail matters?')}">${esc(v.note)}</textarea>
 <div class="row"><button id="save" class="solid">${t('Lokal speichern','Save locally')}</button><button id="putpin" aria-pressed="false">${t('Punkt setzen','Add point')}</button><button id="droppin">${t('Letzten entfernen','Undo point')}</button><button id="dump">JSON ↓</button></div>
 <p class="note" id="rinfo"></p></div>`
}
function viewer(a,b){
 if(!I[a])a='HZ-16984r';
 const k=a,other=I[a].mate||(a==='HZ-17056'?'HZ-17056b':'');
 if(!b||(!I[b]&&b!=='HZ-17056b')||k===b||b==='HZ-17056b'&&a!=='HZ-17056')b=other;
 const triple=trio.includes(k)&&trio.includes(b),normal=b&&b===other;
 const reg=normal?(b==='HZ-17056b'?D.extra:D.alignment[root(k)]):null;
 const key=pid(k,b),labelB=b==='HZ-17056b'?t('Foto 2','Photo 2'):id(b||''),title=triple?t('Zwei Entwürfe','Two designs'):id(k);
 setTitle(title);mem.save('last',k);
 const state={mode:b?'split':'first',panX:0,panY:0,scale:1,level:50,dx:0,dy:0,angle:0,gain:1,pick:false,marks:false,pins:saved(key).pins.slice(),mirror:false};
 main.innerHTML=`<div class="spread"><div><div class="kicker">${t('Vergleich','Compare')} &nbsp; / &nbsp; ${b?id(k)+' &nbsp; · &nbsp; '+labelB:t('Einzelansicht','Single view')}</div><h1 class="viewer-title">${triple?title:headline(k)}</h1></div><div class="row"><a href="#catalog">${t('Katalog','Catalogue')}</a>
 <label class="caption">${t('Zweites Bild','Second image')} <select id="partner">${b==='HZ-17056b'||k==='HZ-17056'?`<option value="HZ-17056b">${t('Foto 2','Photo 2')}</option>`:''}${!b?'<option value="">—</option>':''}${Object.keys(I).filter(v=>v!==k).map(c=>`<option value="${c}" ${c===b?'selected':''}>${id(c)}${c===other?' *':''}</option>`).join('')}</select></label></div></div>
 <div class="subnav">${trio.includes(k)?trio.filter(c=>c!==k).map(c=>`<a href="#view/${k}/${c}">${t('mit','with')} ${id(c)}</a>`).join(' '):''}${other?`<a href="#view/${k}">${t('Beide Seiten','Both sides')}</a>`:''}
 ${b&&I[b]?`<a href="#view/${b}/${k}">⇄ ${t('Tauschen','Swap')}</a>`:''}${listLinks(k)}</div>
 <div class="viewer-grid"><div><div class="tooldock">
 ${group(b?[['first',id(k)],['split',t('Trennlinie','Wipe')],['mix',t('Mischen','Blend')],['second',labelB]]:[['first',id(k)]],state.mode,t('Ansicht','View'),'id="mode"')}
 <div class="group"><button id="out" aria-label="Zoom −">−</button><button id="reset">100 %</button><button id="in" aria-label="Zoom +">+</button></div></div>
 <div class="stage"><canvas id="stage" tabindex="0" aria-label="${t('Zeichnungen. Passen Sie den Bildausschnitt mit Plus, Minus und den Pfeiltasten an.','Drawings. Use plus, minus and arrow keys to adjust the view.')}"></canvas></div>
 <div class="spread readout">${b?`<label class="row caption"><span id="rangeTxt">${t('Trennlinie','Wipe')}</span> <input type="range" id="mix" min="0" max="100" value="50"><span id="alpha">50 %</span></label>`:''}
 ${triple||reg?`<label class="check"><input type="checkbox" id="mark">${triple?t('24 Knoten','24 nodes'):t('Prüffelder','Test patches')}</label>`:''}
 <button id="fit" class="textbtn">${t('Zurücksetzen','Reset')}</button></div>
 <p class="note">${t('Zum Verschieben ziehen. Mausrad, + oder − zum Zoomen.','Drag to pan. Zoom with the mouse wheel, + or −.')} ${!normal&&!triple&&b?t('Freier Vergleich. Die Fotos sind zunächst zentriert.','Free comparison. Photos start centred.') : ''}</p>
 ${b?`<details class="fine"><summary>${t('Zweites Foto fein ausrichten','Fine-tune second photograph')}</summary><div class="row">
 ${[['dx',-300,300,0,'X'],['dy',-300,300,0,'Y'],['angle',-180,180,0,'°'],['gain',40,200,100,'%']].map(([h,lo,hi,v,l])=>`<label>${l} <input id="${h}" type="range" min="${lo}" max="${hi}" value="${v}" step="${h==='angle'?.25:1}"><output id="o${h}">${v}</output></label>`).join('')}
 <label class="check"><input type="checkbox" id="flipper">${t('Spiegeln','Reflect')}</label></div></details>`:''}
 <div class="stack" style="margin:18px 0">${caseInfo(k,b,triple,reg)}</div>${reviewBox(key)}</div>
 <aside>${metadata(k)}${b?metadata(b):''}</aside></div>
 <section class="section"><div class="kicker">${t('Bildsuche · fünf höchste Werte','Image retrieval · five highest scores')}</div>
 <p class="note">${t('Die Rangfolge nutzt die Pixel des ersten Fotos. Ein hoher Wert kann auch von einer Wiederholung des Musters stammen.','Ranked from the first photograph. A recurring design can also score highly.')}</p>
 ${table([t('Rang','Rank'),t('Bild','Image'),t('Wert','Score'),t('Vergleich','Compare')],I[k].top.map(([c,s],j)=>[j+1,openK(c),n(s,3),`<a href="#view/${k}/${c}">${esc(I[c].title)} ↗</a>`]))}</section>`;
 $('#partner').onchange=e=>{location.hash='view/'+k+'/'+e.target.value};
 comparison(k,b,state,key,reg,triple)
}
