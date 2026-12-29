"use strict";
const apply=(H,x,y)=>{let d=H[6]*x+H[7]*y+H[8];return [(H[0]*x+H[1]*y+H[2])/d,(H[3]*x+H[4]*y+H[5])/d]};
function localTransform(s,x,y){
 const t=new DOMMatrix();t.translateSelf(x+s.dx,y+s.dy);t.rotateSelf(s.angle);t.scaleSelf(s.gain*(s.mirror?-1:1),s.gain);return t.translateSelf(-x,-y)
}
function regMatrix(a,b,f,rev){
 const [m,p,x,q,r,y]=f.H;
 const O=[[-1,0,0,1,1,0],[0,1,1,0,0,0],[1,0,0,-1,0,1],[0,-1,-1,0,1,1]];
 const flip=new DOMMatrix(O[f.k]),T=new DOMMatrix([m,q,p,r,x,y]);
 let align=rev?flip.multiply(T):T.inverse().multiply(flip);
 return new DOMMatrix().scale(a.width,a.height).multiply(align).scale(1/b.width,1/b.height);
}
function projected(a,b,H){
 const cache=document.createElement('canvas');cache.width=a.width;cache.height=a.height;const g=cache.getContext('2d');
 // Sample the projective map in small tiles. Corners and measurement points use the full map.
 const u=b.width/24,v=b.height/24;
 for(let i=0;i<24;i++)for(let j=0;j<24;j++){
 let x=i*u,y=j*v,[tx,ty]=apply(H,x,y),[rx,ry]=apply(H,x+u,y),[lx,ly]=apply(H,x,y+v);
 g.setTransform((rx-tx)/u,(ry-ty)/u,(lx-tx)/v,(ly-ty)/v,tx,ty);
 g.drawImage(b,x,y,u+1,v+1,0,0,u+1,v+1)
 }
 return cache
}
function comparison(k,b,s,key,reg,triple){
 const canvas=$('#stage'),ctx=canvas.getContext('2d'),A=new Image(),B=new Image();let transform=new DOMMatrix(),plane,projectedB,done=false,alive=true,pointer=null;
 const trace=t=>{let node=$('#rinfo');node.textContent=t};
 const status=()=>trace(t('Punkte auf dem ersten Foto','Points on first photograph')+' · '+s.pins.length+'  '+s.pins.map(v=>v.x+', '+v.y).join(' / '));
 function paint(){
 if(!done||!alive)return;
 const w=canvas.clientWidth,h=canvas.clientHeight,ratio=Math.min(window.devicePixelRatio||1,2);
 if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio)}
 const z=Math.min(w/A.width,h/A.height)*s.scale,px=(w-z*A.width)/2+s.panX,py=(h-z*A.height)/2+s.panY;
 transform=new DOMMatrix([z,0,0,z,px,py]);
 ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,w,h);
 const adjust=localTransform(s,A.width/2,A.height/2);
 ctx.save();ctx.transform(z,0,0,z,px,py);ctx.drawImage(A,0,0);ctx.restore();
 if(b&&s.mode!=='first'){
  ctx.save();
  if(s.mode==='split'){ctx.beginPath();ctx.rect(w*s.level/100,0,w,h);ctx.clip()}
  if(s.mode==='second'||s.mode==='split'){ctx.fillStyle='#f2f1ec';ctx.fillRect(0,0,w,h)}
  const m=transform.multiply(adjust).multiply(plane);
  ctx.transform(m.a,m.b,m.c,m.d,m.e,m.f);if(s.mode==='mix')ctx.globalAlpha=s.level/100;
  ctx.drawImage(projectedB||B,0,0);ctx.restore();
  if(s.mode==='split'){
   let x=w*s.level/100;ctx.fillStyle='#141411';ctx.fillRect(x-.75,0,1.5,h);
   ctx.beginPath();ctx.arc(x,h/2,15,0,2*Math.PI);ctx.fill();
   ctx.font='16px Arial';ctx.fillStyle='white';ctx.textAlign='center';ctx.fillText('↔',x,h/2+5)
  }
 }
 function mark(x,y,txt,form,T=transform){
   const p=T.transformPoint({x,y});x=p.x;y=p.y;
   ctx.beginPath();if(form==='cross'){ctx.moveTo(x-5,y);ctx.lineTo(x+5,y);ctx.moveTo(x,y-5);ctx.lineTo(x,y+5)}
   else if(form==='rect'){ctx.rect(x-6,y-6,12,12)}else ctx.arc(x,y,form==='pin'?10:7,0,Math.PI*2);
   ctx.strokeStyle='#fff';ctx.lineWidth=3.6;ctx.stroke();ctx.lineWidth=1.5;ctx.strokeStyle='#121211';ctx.stroke();
   if(form==='pin'){ctx.fillStyle='#111';ctx.fill();ctx.fillStyle='white';ctx.font='12px Arial';ctx.textAlign='center';ctx.fillText(txt,x,y+4)}
 }
 if(s.marks&&triple){
   const r=D.survey.sheets[k],m=r.fromOther[b];r.points.forEach(([x,y])=>mark(x,y,'','circle'));
   D.survey.sheets[b].points.forEach(([x,y])=>mark(...apply(m,x,y),'','cross',transform.multiply(adjust)))
 }
 if(s.marks&&reg){
   const inv=k.endsWith('v'),O=[(x,y)=>[768-x,y],(x,y)=>[y,x],(x,y)=>[x,768-y],(x,y)=>[768-y,768-x]];
   reg.samples.forEach(([x,y,u,v,q,r,err])=>{let [e,f]=inv?O[reg.k](u,v):[x,y];mark(e*A.width/768,f*A.height/768,'',err<=5?'rect':'cross')})
 }
 s.pins.forEach((p,i)=>mark(p.x,p.y,''+(i+1),'pin'));
 $('#reset').textContent=Math.round(100*s.scale)+' %';
 }
 function ready(){
 if(!A.naturalWidth||b&&!B.naturalWidth||done||!alive)return;done=true;
 plane=new DOMMatrix();
 if(triple)projectedB=projected(A,B,D.survey.sheets[k].fromOther[b]);
 else if(reg)plane=regMatrix(A,B,reg,k.endsWith('v'));
 else if(b){let d=Math.min(A.width/B.width,A.height/B.height);plane.translateSelf((A.width-B.width*d)/2,(A.height-B.height*d)/2);plane.scaleSelf(d)}
 paint()
 }
 A.onload=B.onload=ready;A.onerror=B.onerror=()=>{if(alive)emit(t('Bilddatei prüfen','Check the image file'))};
 A.src=photo(k);if(b)B.src=photo(b);
 const watch=new ResizeObserver(paint);watch.observe(canvas);dispose=()=>{watch.disconnect();alive=false};
 const refresh=()=>{if(b){$('#alpha').textContent=s.level+' %';$('#mix').value=s.level;$('#mix').disabled=['first','second'].includes(s.mode);$('#rangeTxt').textContent=s.mode==='mix'?t('Deckkraft','Opacity'):t('Trennlinie','Wipe')}switchBtn('#mode',s.mode);paint()};
 function zoom(inc,x=canvas.clientWidth/2,y=canvas.clientHeight/2){
 let z=Math.min(9,Math.max(.65,s.scale*inc));let r=z/s.scale;
 s.panX=s.panX*r+(x-canvas.clientWidth/2)*(1-r);s.panY=s.panY*r+(y-canvas.clientHeight/2)*(1-r);s.scale=z;paint()
 }
 const reset=()=>{s.panX=s.panY=0;s.scale=1;paint()};
 $('#in').onclick=()=>zoom(1.4);$('#out').onclick=()=>zoom(1/1.4);$('#reset').onclick=reset;
 listen('#mode',mode=>{s.mode=mode;refresh()});
 if(b){$('#mix').oninput=e=>{s.level=+e.target.value;refresh()};
 for(let h of ['dx','dy','angle','gain'])$('#'+h).oninput=e=>{const v=+e.target.value;s[h]=h==='gain'?v/100:v;$('#o'+h).value=v;paint()};
 $('#flipper').onchange=e=>{s.mirror=e.target.checked;paint()}}
 $('#fit').onclick=()=>{if(b){for(let h of ['dx','dy','angle','gain']){const x=$('#'+h);x.value=h==='gain'?100:0;x.oninput({target:x})}s.mirror=$('#flipper').checked=false;s.level=50;s.mode='split'}reset();refresh()};
 if($('#mark'))$('#mark').onchange=e=>{s.marks=e.target.checked;paint()};
 canvas.onwheel=e=>{if(!done)return;e.preventDefault();zoom(e.deltaY<0?1.12:1/1.12,e.offsetX,e.offsetY)};
 canvas.onkeydown=e=>{const q=e.key;if(['+','=','-','0','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(q))e.preventDefault();else return;
 if(q==='0')return reset();if(q==='+'||q==='=')return zoom(1.33);if(q==='-')return zoom(1/1.33);
 s.panX+=q==='ArrowRight'?-28:q==='ArrowLeft'?28:0;s.panY+=q==='ArrowDown'?-28:q==='ArrowUp'?28:0;paint()};
 const pick=x=>{s.pick=x;$('#putpin').setAttribute('aria-pressed',x);canvas.classList.toggle('marking',x)};
 canvas.onpointerdown=e=>{
  if(!done)return;
  if(s.pick){
   let p=transform.inverse().transformPoint({x:e.offsetX,y:e.offsetY});
   if(p.x>=0&&p.y>=0&&p.x<A.width&&p.y<A.height&&s.pins.length<40){s.pins.push({x:Math.floor(p.x),y:Math.floor(p.y)});status();pick(false);paint()}return
  }
  canvas.setPointerCapture(e.pointerId);pointer={id:e.pointerId,x:e.clientX,y:e.clientY,a:s.panX,c:s.panY,move:s.mode==='split'&&Math.abs(e.offsetX-canvas.clientWidth*s.level/100)<24}
 };
 canvas.onpointermove=e=>{if(pointer&&pointer.id===e.pointerId){if(pointer.move){s.level=Math.max(0,Math.min(100,Math.round(e.offsetX/canvas.clientWidth*100)));refresh()}else{s.panX=pointer.a+e.clientX-pointer.x;s.panY=pointer.c+e.clientY-pointer.y;paint()}}};
 canvas.onpointerup=canvas.onpointercancel=()=>{pointer=null};
 $('#putpin').onclick=()=>pick(!s.pick);$('#droppin').onclick=()=>{s.pins.pop();status();paint()};
 $('#save').onclick=()=>{
 notes[key]={status:$('#rstatus').value,note:$('#rnote').value,pins:s.pins.slice(),time:new Date().toISOString(),first:k,second:b,source:I[k].src};
 if(!s.pins.length&&!notes[key].note&&notes[key].status==='open')delete notes[key];
 const ok=mem.save('notes',notes);emit(ok?t('Lokal gespeichert','Saved locally'):t('Nur im Speicher. JSON exportieren.','In memory only. Export JSON.'));status()
 };
 $('#dump').onclick=()=>{$('#save').click();downloadNotes()};status();refresh()
}
