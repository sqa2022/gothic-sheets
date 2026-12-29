"use strict";
function transferStudy(page) {
 const X=window.TRANSFERS;
 const pages={Meisenheim:t('Vier Pläne','Four plans'),Star:t('Ein Strich','One stroke'),Choir:t('Zwei Rückseiten','Two reverses'),Scale:t('Maße & Papier','Scale & paper')};
 const active=Object.hasOwn(pages,page)?page:'Meisenheim';
 const subtitle=t('Was wandert mit dem Muster?','What travels with a design?');
 setTitle(subtitle);
 const tabs=Object.entries(pages).map(([tag,label],i)=>`<a href="#transfer/${tag}" ${tag===active?'aria-current="page"':''}>0${i+1} &nbsp;${label}</a>`).join('');
 main.innerHTML=`<div class="headline"><div class="kicker">${t('Wiener Baurisse · Studie 02','Vienna architectural drawings · Study 02')}</div><h1>${subtitle}</h1></div>
 <div class="xfTabs">${tabs}</div><article id="xf"></article>
 <div class="section plate"><h3>${t('Nachmessen','Measure again')}</h3>
 <p class="note">${t('Fünf nach der Sichtung ausgewählte Gruppen. Alle Maße sind Näherungen aus den Fotos. Die Inventarnummer öffnet das Blatt. Die Datei transfers.json enthält alle Messpunkte und die Koordinaten für die Überlagerungen.', 'Five groups selected after inspection. Measurements are estimates from photographs. Each inventory number opens the sheet. The transfers.json file includes the readings and coordinates for overlays.')}</p><div class="row caption">${source('https://github.com/sqa2022/gothic-sheets/blob/main/protocol/transfer-notes.md',t('Messverfahren','Measurement protocol'))} ${file('protocol/transfers.json',t('Ablesungen','Readings'))} ${['transfers.json','transfers.csv','triangles.csv','axis.csv','rings.csv','bosses.csv','paper.csv','star.csv','star-colour.csv','choir.csv'].map(f=>file('results/'+f,f)).join(' ')}</div></div>`;
 const article=$('#xf');

 function fig(k,box,strokes,foot,turn=false){
    const [w,h]=I[k].image,[x,y,s,r]=box;
    const transform=turn?`rotate(180 ${x+s/2} ${y+r/2})`:'';
    return `<figure class="xfFig"><svg viewBox="${box.join(' ')}" role="img" aria-label="${esc(id(k)+' · '+foot)}"><g transform="${transform}"><image href="${photo(k)}" width="${w}" height="${h}"/>${strokes}</g></svg><figcaption>${openK(k)} &nbsp; ${foot}</figcaption></figure>`;
 }
 function path(a,extra=''){return `<polyline class="xfTrace" points="${a.map(p=>p.join(',')).join(' ')}" ${extra}/>`}
 const circle=([x,y],r=4)=>`<circle class="xfMark" cx="${x}" cy="${y}" r="${r}"/>`;
 const next=(tag,text)=>`<p class="xfNext"><a href="#transfer/${tag}">${text} →</a></p>`;
 function meisenheim(){
    let mode='tri';
    const docs=X.groups.Meisenheim;
    const rows=X.models.filter(r=>r.reading==='read');
    article.innerHTML=`<div class="xfHeading"><h2>${t('Zwei Kreise geben den Maßstab vor','Two circles set the scale')}</h2>
    <p class="sub">${t('Die vier Pläne der Fürstenkapelle in Meisenheim zeigen je zwei Kreise in der Mitte. Reicht ihr Abstand, um die vier weiter außen liegenden Kreise zu finden? Wechseln Sie die Konstruktion und achten Sie auf die Spitzen der Dreiecke.', 'Two circles sit near the centre of each drawing of the princes’ chapel in Meisenheim. Can their spacing predict the four circles above and below? Switch constructions and watch where the tips of the triangles fall.')}</p></div>
    <div class="row">${group([['tri',t('Gleichseitig','Equilateral')],['unit',t('Höhe = Abstand','Height = spacing')],['raw',t('Ohne Linien','Photographs')]],mode,t('Konstruktion','Construction'),'id="xfModel"')}</div>
    <div id="xfPlates" class="xfPair"></div>
    <div class="story section"><div><h3>${t('Die engste Verwandtschaft überbrückt zehn Jahre','The closest match spans a decade')}</h3></div><div class="copy">
    <p>${t('Bei HZ 16962r und HZ 17053r trifft die gleichseitige Konstruktion die vier Mittelpunkte mit weniger als einem Prozent mittlerer Abweichung. Der Katalog datiert die Kopien um 1505 und um 1515. Die beiden um 1515 datierten Kopien stimmen untereinander weniger gut überein.', 'On HZ 16962r and HZ 17053r, the equilateral construction predicts the four centres with less than one per cent mean error. The catalogue dates these copies to about 1505 and 1515. The two copies dated to about 1515 correspond less closely to one another.')}</p>
    ${table([t('Blatt','Sheet'),t('Gleichseitig','Equilateral'),t('Höhe = Abstand','Height = spacing')],rows.map(r=>[openK(r.id),n(r.triangular,2)+' %',n(r.equalHeight,2)+' %']))}
    <p class="caption">${t('Mittlere Entfernung der vier Punkte in Prozent des Abstands der beiden mittleren Kreise. Auf der horizontalen Achse beträgt jede Dreiecksseite an der Basis einen halben Abstand. Der Abstand zwischen oberer und unterer Spitze beträgt dann √3/2 oder, im zweiten Modell, einen ganzen Abstand.', 'Mean distance at the four predicted centres as a percentage of the spacing of the two central circles. Each triangle has a half-spacing base. The vertical span between opposite tips is √3/2 spacings in the equilateral construction and one spacing in the alternative.')}</p>
    <p>${t('Eine Ringsuche ab den zwei mittleren Kreisen findet alle 16 Prüfstellen bis auf 1,42 Pixel wieder. Die äußeren Kreise auf der Mittelachse fehlen in HZ 17068r als geschlossene Ringe. Dort sind die Linien der Entwurfsfigur gut zu sehen.', 'A ring search seeded only from the central pair locates all 16 test centres within 1.42 pixels of the readings. On HZ 17068r the two outer stations on the horizontal axis show the design lines without the closed rings seen on the other three sheets.')}</p>
    <p>${t('Die Zeichner konnten ein Gerüst mit denselben Verhältnissen in unterschiedlich große Felder setzen. Die beiden enger verwandten Blätter tragen verschiedene Wasserzeichen, Waage und Anker. Ein gemeinsames Konstruktionsprinzip erklärt die Nähe auch ohne direkte Kopie von Blatt zu Blatt.', 'The same proportions fit fields of different sizes. The two closest drawings carry different watermark types, scales and anchor. A shared construction rule could account for their similarity without direct copying from one sheet to the other.')}</p></div></div>
    ${next('Star',t('Eine Verbindung ändert sich','A connection changes'))}`;
    function plot(){
      $('#xfPlates').innerHTML=rows.map(row=>{
        const k=row.id,z=docs[k],a=z.points[2],b=z.points[3];
        const step=z.mm.map((m,i)=>m/(z.bounds[i+2]-z.bounds[i]));
        const [u,v]=a.map((x,i)=>(b[i]-x)*step[i]);
        const pt=(x,y)=>[a[0]+(x*u-y*v)/step[0],a[1]+(x*v+y*u)/step[1]];
        const h=mode==='tri'?Math.sqrt(3)/4:.5;
        const marks=[-.25,1.25].map(x=>path([pt(x-.25,0),pt(x,-h),pt(x+.25,0),pt(x,h),pt(x-.25,0)])+circle(pt(x,-h),5)+circle(pt(x,h),5)).join('')+path([a,b],'stroke-dasharray="8 5"')+circle(a)+circle(b);
        const pitch=b[0]-a[0];
        let caption = (mode==='raw'?'':n(mode==='tri'?row.triangular:row.equalHeight)+' % · ')+z.date;
        if(lang==='en')caption=caption.replace('Kopie: um','Copy c.').replace('Entwurf: um','Design c.');
        return fig(k,[a[0]-.7*pitch,a[1]-.7*pitch,2.4*pitch,1.4*pitch],mode==='raw'?'':marks,caption);
      }).join('');
    }
    plot();listen('#xfModel',s=>{mode=s;switchBtn('#xfModel',s);plot()});
 }
 function star(){
   let mode='trace',crop='detail';
   article.innerHTML=`<div class="xfHeading"><h2>${t('Wohin führt die Diagonale?','Where does the diagonal lead?')}</h2><p class="sub">${t('Beide Blätter tragen laut Katalog eine Leiter im Kreis mit Stern als Wasserzeichen. Die Zeichnung auf der Kopie ist rund 14 Prozent größer. Am unteren Rand nimmt eine Linie einen anderen Weg.', 'The catalogue records a ladder in a circle with a star on both sheets. The drawing on the copy is about 14% larger. Along the lower edge a diagonal takes a different route.')}</p></div>
   <div class="spread">${group([['trace',t('Verlauf','Trace')],['plain',t('Ohne Linien','Photographs')]],mode,t('Ebene','Layer'),'id="xfTrace"')}${group([['detail',t('Ausschnitt','Detail')],['whole',t('Ganzes Feld','Whole field')]],crop,t('Ausschnitt','Crop'),'id="xfCrop"')}</div>
   <div id="xfStar" class="xfPair"></div>
   <div class="story section"><h3>${t('Eine Ausnahme an 16 Stellen','One exception in 16 positions')}</h3><div class="copy">
   <p>${t('Jede der vier Seiten hat zwei Hälften. In 15 von 16 Fällen liegen zwei getrennte Anschlüsse vor. Nur an der markierten Stelle auf HZ 16965 läuft eine einzelne Diagonale vom äußeren Knoten zum seitlichen Endpunkt. Die Überlagerung markiert die gemessenen Teilstrecken.', 'Each of four sides has two halves. At 15 of the 16 positions two separate connections appear. Only in the highlighted area on HZ 16965 does a single diagonal join the outer node to the lateral endpoint. The overlay marks the sampled portions.')}</p>
   ${table([t('Unterer Rand','Lower edge'),t('Zur Mitte','To centre'),t('Zur Seite','To side'),t('Direkt','Direct')],Object.keys(X.groups.Star).map(k=>[openK(k),...X.strokes.filter(r=>r.id===k&&r.edge==='bottom'&&r.hand===1).map(r=>n(r.signal))]))}
   <p class="caption">${t('Medianer Linienkontrast in Graustufen bei ±14 Pixeln Suchweite. Alle 48 Strecken wurden auch mit ±8 und ±20 Pixeln geprüft. Der Befund bleibt bei beiden Weiten und in jedem Farbkanal erhalten.', 'Median line contrast in grey levels with a ±14 pixel search. The same pattern holds for all 48 paths at ±8 and ±20 pixels and for each colour channel at ±14.')}</p>
   <p>${t('Sehr nahe an der Diagonale verläuft ein Riss. Am Original wäre zu prüfen, wie sich Tusche, Rille und Beschädigung zueinander verhalten. Über den Grund für den Verlauf gibt die Fotografie keine Auskunft.', 'A tear runs close to the diagonal. Examination of the original could separate the ink, ruling and physical damage here. The photograph leaves the reason for the change open.')}</p>
   <p>${t('Die vier Ecken richten beide Zeichnungen aus. 17 weitere Punkte liegen danach im Median nur 0,47 Prozent der kurzen Seite auseinander. Die Größenänderung und der lokale Verlauf lassen sich getrennt prüfen.', 'The four corners align the two drawings. The median separation of 17 other points is then just 0.47% of the short side. The change of scale and the local change of route can be examined separately.')}</p></div></div>
   ${next('Choir',t('Die Spur auf der Rückseite','A clue on the reverse'))}`;
   function plot(){
     $('#xfStar').innerHTML=Object.entries(X.groups.Star).map(([k,z])=>{
       const strokes=X.strokes.filter(r=>r.id===k&&r.edge==='bottom'&&r.hand===1&&r.signal>5);
       const overlay=strokes.map(r=>{const [a,b]=r.photo;const p=t=>a.map((v,i)=>v+t*(b[i]-v));return path([p(.13),p(.87)])+circle(p(.13),3)+circle(p(.87),3)}).join('');
       const [x,y]=z.frame[0],w=z.frame[1][0]-x;
       return fig(k,crop==='detail'?[x+.22*w,y+.58*w,.58*w,.46*w]:[x-.05*w,y-.05*w,1.1*w,1.1*w],mode==='trace'?overlay:'',n(z.span[0],1)+' × '+n(z.span[1],1)+' mm');
     }).join('');
   }
   plot();listen('#xfTrace',v=>{mode=v;switchBtn('#xfTrace',v);plot()});listen('#xfCrop',v=>{crop=v;switchBtn('#xfCrop',v);plot()});
 }

function choir(){
   const z=X.choir, [a,b]=Object.keys(z.fragments);
   const line=(p)=>path(p)+p.map(q=>circle(q,3.5)).join('');
   const credit=source('https://sammlung.wienmuseum.at/objekt/980812-dom-zu-st-stephan-in-wien-schematische-darstellung-des-grundrisses-in-seiner-historischen-entwicklung-nach-den-haupt-bau-epochen/','Friedrich von Schmidt, 1881 · Wien Museum 157226 · CC0');
   article.innerHTML=`<div class="xfHeading"><h2>${t('Ein Vorsprung am Chor','A projection on the choir')}</h2><p class="sub">${t('Vorne liegen die vier Rauten und ein Entwurf für Meisenheim. Hinten zeigen beide Blätter Fragmente vom Chor des Wiener Stephansdoms. Der Katalog datiert beide Rückseiten um 1515.', 'One front shows the four lozenges, the other a design for Meisenheim. Both reverses carry fragments of the choir of St Stephen’s in Vienna. The catalogue dates both reverses to around 1515.')}</p></div>
   <div class="spread">${group([['guide',t('Ecken','Corners')],['raw',t('Ohne Linien','Photographs')]],'guide',t('Ansicht','View'),'id="xfGuide"')}
   <div class="row caption">${openK('HZ-16906r',t('Vorderseite 16906','Front of 16906'))}${openK('HZ-17053r',t('Vorderseite 17053','Front of 17053'))}</div></div>
   <div class="xfPair" id="xfBack"></div>
   <div class="story section"><div><h3>${t('Eine Ecke festhalten','Hold one corner fixed')}</h3>
   <svg viewBox="-52 -50 88 102" style="width:min(100%,310px);margin:20px auto" aria-label="${t('Zwei Linienzüge in gleicher Größe','Two paths at the same scale')}" role="img">${z.aligned.map((p,i)=>`<polyline points="${p.join(' ')}" fill="none" stroke="${i?'#171713':'#888'}" stroke-width="${i?.6:1.15}" stroke-dasharray="${i?'2 1':'none'}"/>`).join('')}<circle r="1.3"/><path stroke="black" stroke-width=".4" d="M-40,34v2h10v-2"/><text x="-40" y="41" font-size="4">10 mm</text></svg>
   <p class="caption">HZ 16906v — &nbsp; HZ 17053v - - -</p></div><div class="copy">
   <p>${t('HZ 17053v ist um 180° gedreht. Aus Papierkanten und Katalogmaßen ergibt sich der Maßstab für jedes Foto. Legt man die zweite Ecke aufeinander, bleiben die übrigen vier höchstens 1,64 mm auseinander. Die erste Strecke misst jeweils rund 53 mm.', 'HZ 17053v is turned through 180°. Each image has its own scale from the paper edges and the catalogue dimensions. With the second corner fixed, the other four fall within 1.64 mm of each other. Both lead-in segments measure about 53 mm.')}</p>
   ${table([t('Stelle','Position'),'1','2','3','4'],z.profiles.slice(0,3).map(r=>[id(r.label),...[r.run,r.arm,r.cap,r.returnArm].map(u=>n(u,1))]))}
   <p class="caption">${t('Vier Strecken in mm. Die Zeile B bezeichnet einen zweiten Vorsprung auf demselben Blatt. An einer dritten, angeschnittenen Stelle misst die Stirnseite 17,9 mm.', 'Four segments in mm. Row B is a second projection on the same sheet. The cap on a third, cropped projection measures 17.9 mm.')}</p>
   <p>${t('Das Maß wiederholt sich schon auf einem Blatt. Es erlaubt deshalb keine Zuordnung zu einem einzigen Strebepfeiler. Ein etwa gleich großer Plan oder eine geteilte Maßvorgabe würde zu beiden Fragmenten passen.', 'The dimension repeats on one sheet. It cannot identify a unique buttress. Both fragments are consistent with a plan drawn at a similar scale or a shared dimensional rule.')}</p>
   </div></div>
   <div class="section plate"><h3>${t('Zwölf Richtungen, andere Breiten','Twelve directions, different widths')}</h3>
   <div class="xfPair" id="xfSchmidt"></div>
   <div class="xfPair copy"><p>${t('Der Verlauf der zwölf aufeinanderfolgenden Kanten an der Chorecke stimmt in beiden Darstellungen bis auf 3,6° je Strecke überein. Die Zeichnungen bleiben in der Orientierung der Aufnahmen.', 'The directions of twelve successive edges at the choir recess agree to within 3.6° per segment. Both images retain their photographed orientation.')}</p>
   <p>${t('Die Stirnseite des Vorsprungs im Verhältnis zur anliegenden Diagonale erreicht in den drei alten Profilen 33–35 Prozent. Im schematischen Plan von 1881 sind es an acht Enden von vier Diagonalen 17–22 Prozent. Die Breite unterscheidet die Darstellungen. Eine Bauveränderung lässt sich daraus allein nicht ableiten.', 'The cap spans 33–35% of the adjacent diagonal in the three early profiles. In the schematic plan of 1881, the eight ends of four diagonal runs give 17–22%. The relative width distinguishes the drawings. Establishing an alteration to the building would require other evidence.')}</p></div></div>
   ${next('Scale',t('Größe und Wasserzeichen vergleichen','Compare dimensions and watermarks'))}`;
   function plot(mark){
     $('#xfBack').innerHTML=fig(a,[21,90,244,290],mark?line(z.fragments[a].path):'',t('Aufnahmerichtung','As photographed'))+fig(b,[677,385,322,383],mark?line(z.fragments[b].path):'',t('Um 180° gedreht','Turned 180°'),true);
     const shape=z.schmidtElbow.map(([x,y])=>[x+z.origin[0],y+z.origin[1]]);
     $('#xfSchmidt').innerHTML=fig(b,[139,61,909,752],mark?line(z.elbow):'',t('Um 1515','c. 1515'))+`<figure class="xfFig"><svg viewBox="1896 710 539 446" role="img" aria-label="Wien Museum 157226"><image href="data/supplement/Schmidt-1881.jpg" width="3500" height="4755"/>${mark?line(shape):''}</svg><figcaption>${credit}</figcaption></figure>`;
   }
   plot(true);listen('#xfGuide',v=>{switchBtn('#xfGuide',v);plot(v==='guide')});
}
function scale(){
   const names={Vienna:t('Die vierte Raute','The fourth lozenge'),Pressburg:'Pressburg',Monzingen:'Monzingen',Star:t('Sterngewölbe','Star vault'),Meisenheim:'Meisenheim'};
   const measures=X.paper.map(r=>{
     const v=X.groups[r.group][r.id],wm=r.meder?`${r.meder} (${r.stems})`:'–';
     return [names[r.group],openK(r.id),n(v.span[0],1)+' × '+n(v.span[1],1),wm,r.back?openK(r.back):'–'];
   });
   article.innerHTML=`<div class="xfHeading"><h2>${t('Dasselbe Maß?','The same size?')}</h2>
   <p class="sub">${t('Dreizehn Blätter in fünf Gruppen. Die Ausdehnung des gezeichneten Feldes lässt sich über die Papierkanten und die Maße im Katalog abschätzen.', 'Thirteen sheets in five groups. Paper edges and catalogue dimensions give an estimate of the size of the drawn field.')}</p></div>
   <div class="story xfText"><div class="copy"><h3>${t('Was blieb erhalten?','What survived?')}</h3>
   <p>${t('In Pressburg sind beide Felder rund 497 mm breit. In Monzingen sind es 338 und 339 mm, wenn man HZ 17020r um 180° dreht. Bei den drei Rautenplänen schwankt die Höhe um weniger als zwei Millimeter. Eine Weitergabe in ähnlicher Größe ist in diesen Fällen möglich.', 'Both Pressburg fields are about 497 mm wide. At Monzingen they span 338 and 339 mm with HZ 17020r turned through 180°. The three lozenge plans vary in height by less than two millimetres. Transmission at a similar size is plausible in all three groups.')}</p>
   <p>${t('Nur zwei Stammnummern tragen die Meder-Nummer 49. Sie gehören zu den beiden Sterngewölben. Gerade hier trennen sich die Feldgrößen am deutlichsten. Selbst bei versetzten Papier- und Feldecken liegen in beiden Richtungen noch über 27 mm zwischen den geschätzten Bereichen.', 'Only two inventory stems carry Meder 49. They belong to the star vaults, where the field sizes diverge most clearly. Even after perturbing paper and frame edges, the estimated ranges remain over 27 mm apart on both axes.')}</p></div>
   <div>${table([t('Gruppe','Group'),t('Blatt','Sheet'),t('Feld in mm','Field in mm'),'Meder',t('Wenden','Turn over')],measures)}
   <p class="caption">${t('Meder-Nummern aus dem Katalog. In Klammern steht die Zahl der Stammnummern mit diesem Verweis unter 286 Stammnummern. Ein Strich bedeutet, dass kein solcher Verweis extrahiert wurde. Die vollständige Beschreibung steht im Katalog.', 'Meder numbers from the catalogue. Parentheses count inventory stems carrying that reference among 286 stems. A dash indicates no extracted Meder reference. Full wording is in the catalogue.')}</p></div></div>
   <div class="story section"><h3>${t('Zwei Wege zwischen den Gruppen','Two links between groups')}</h3><div class="copy"><p>${t('HZ 16906 und HZ 17053 verbinden die Rautenpläne mit Meisenheim über den Chor von St. Stephan auf den Rückseiten. Ein zweiter Weg führt über HZ 16955 und HZ 16962. Sie tragen beide den Wasserzeichenverweis Meder 45. Dieser Typ kommt bei vier Stammnummern vor.', 'HZ 16906 and HZ 17053 link the lozenge plans to Meisenheim through the choir of St Stephen’s on their reverses. A second link runs through HZ 16955 and HZ 16962. Both carry the watermark reference Meder 45, a type recorded on four inventory stems.')}</p><p>${t('Der Katalog unterscheidet zwischen Entwurfs- und Kopierzeit. Bei HZ 17020r liegt eine Kopie um 1515 auf einem Blatt mit einem um 1460–1470 datierten Entwurf auf der Rückseite. Das Datum der Rückseite lässt sich daher nicht einfach auf die Vorderseite von HZ 16906 übertragen.', 'The catalogue distinguishes design dates from copy dates. HZ 17020r is a copy of about 1515 on a sheet whose reverse carries a design dated around 1460–70. This cautions against transferring the date of HZ 16906v to the drawing on the front.')}</p><p>${t('Die Vergleiche betreffen die Überlieferung von Formen. Die Daten reichen für keine sichere Abfolge einzelner Kopien oder Zuschreibung an eine Hand. Ein Wasserzeichentyp identifiziert keine einzelne Papierform.', 'These comparisons trace the transmission of shapes. They leave the order of copying and the identity of the hands open. A catalogue watermark type cannot identify an individual papermaking mould.')}</p></div></div>
   ${next('Meisenheim',t('Zur Konstruktion','Return to the construction'))}`;
}
 if(active==='Meisenheim')meisenheim();
 else if(active==='Star')star();
 else if(active==='Choir')choir();
 else scale();
}
