const el=id=>document.getElementById(id);
function draw(){
 const t=+el('gap').value,u=+el('unit').value,g=t/100,r=observe(t,u),v=trial(g),mixed=r.label.startsWith('Could');
 const say=f=>f?'Fires':'Below threshold';
 const ms=x=>x.toFixed(u===100?0:1)+' ms';
 if(!returnLab.hidden)comparePrediction();
 el('value').textContent=g.toFixed(2)+' ms';

 el('actual').textContent=g.toFixed(2)+' ms · '+say(v.fires);
 el('voltage').textContent=v.peak.toFixed(4)+' mV above rest · threshold 6 mV';
 el('reading').textContent='Recorded gap · '+ms(r.report);
 el('verdict').textContent=r.label;
 el('decision').classList.toggle('mixed',mixed);
 el('range').textContent=r.low.toFixed(2)+' ≤ gap '+(r.high===40?'≤ ':'< ')+r.high.toFixed(2)+' ms';
 el('why').textContent='Taking '+ms(r.report)+' literally gives “'+say(r.point)+'”. '+(mixed?'The rounding interval straddles the cutoff. We need more precise timing to decide from the report alone.':'Every compatible gap gives that answer.');
 for(const b of document.querySelectorAll('button[data-t]'))b.setAttribute('aria-pressed',+b.dataset.t===t);
 const center=Math.round(r.report*100);
 const lo=Math.max(0,center-u/2),hi=Math.min(4000,center+u/2-1);
 let fired=0;
 for(let k=lo;k<=hi;k++)if(trial(k/100).fires)fired++;
 const total=hi-lo+1;
 el('count').textContent=total+' settings round to '+ms(r.report)+'. '+fired+' fire and '+(total-fired)+' stay below threshold.';
 for(const [id,k,label] of [['last',lo+fired-1,'Last firing gap'],['next',lo+fired,'First non-firing gap']]){
  const b=el(id);
  b.hidden=!(fired && fired<total);
  b.textContent=b.hidden?'':label+' · '+(k/100).toFixed(2)+' ms';
  b.setAttribute('aria-pressed',String(!b.hidden && t===k));
  b.onclick=b.hidden?null:()=>{el('gap').value=k;draw()};
 }
 const detail=el('detail');
 detail.hidden=!mixed;
 if(mixed){
  const left=lo+fired-1;
  detail.style.setProperty('--split',((v.limit*100-left)*100)+'%');
  el('cut').textContent=v.limit.toFixed(5);
  detail.querySelectorAll('.pair span').forEach((label,i)=>{
   const k=left+i, selected=t===k;
   label.replaceChildren((k/100).toFixed(2)+' ms',document.createElement('br'),say(trial(k/100).fires));
   label.classList.toggle('on',selected);
   detail.querySelectorAll('i')[i].classList.toggle('on',selected);
  });
 }
 el('gap').setAttribute('aria-valuetext',g.toFixed(2)+' ms, '+say(v.fires)+'. Recorded as '+ms(r.report)+': '+r.label);
 const pad=u/200;
 const a=Math.max(0,Math.min(r.low,v.limit)-pad),z=Math.min(40,Math.max(r.high,v.limit)+pad);
 const x=n=>14+532*(n-a)/(z-a),c=x(v.limit);
 document.querySelector('svg').innerHTML=`
 <rect x="14" width="${c-14}" y="43" height="32" fill="#8fcab7"/><rect x="${c}" y="43" width="${546-c}" height="32" fill="#dae1e4"/>
 <rect x="${x(r.low)}" y="37" width="${x(r.high)-x(r.low)}" height="44" fill="none" stroke="#ab540c" stroke-width="3"/>
 <path d="M${c} 27 V90" stroke="#112f36" stroke-dasharray="4 3" stroke-width="2"/>
 <circle cx="${x(g)}" cy="59" r="7" fill="#112f36" stroke="white" stroke-width="2"/>
 <g fill="#112f36" font-family="system-ui" font-size="16"><text x="${Math.max(108,Math.min(c,452))}" y="20" text-anchor="middle">≈13.863 ms cutoff</text>
 <text x="14" y="103">${a.toFixed(2)} ms</text><text x="546" text-anchor="end" y="103">${z.toFixed(2)} ms</text>
 <text x="280" y="127" text-anchor="middle">● Exact gap　 ▭ Possible gaps</text></g>`;
}
const returnLab=document.createElement('section');
returnLab.hidden=true;
const comparison=document.createElement('p');
comparison.setAttribute('role','status');
const resume=document.createElement('button');
resume.id='resume';
returnLab.append(comparison,resume);
el('gap').after(returnLab);
function comparePrediction(){
 const [ticks,unit]=cards[turn];
 const original=observe(ticks,unit).report;
 const selected=+el('gap').value;
 const current=observe(selected,unit);
 const format=n=>n.toFixed(unit===100?0:1)+' ms';
 comparison.textContent='Prediction '+(turn+1)+' used '+format(original)+' at '+unit/100+' ms resolution. '+
   'At that resolution, '+(selected/100).toFixed(2)+' ms reads '+format(current.report)+
   (current.report===original?' and fits the original display.':' and falls outside the original display.')+
   (current.actual?' The model fires.':' The model stays below threshold.');
}
resume.onclick=()=>{
 returnLab.hidden=true;
 el('quiz').showModal();
 el('more').focus();
};
el('gap').oninput=el('unit').onchange=draw;
for(const b of document.querySelectorAll('button[data-t]'))b.onclick=()=>{el('gap').value=b.dataset.t;if(['1385','1394'].includes(b.dataset.t))el('unit').value='10';draw()};
draw();

// Same displayed magnitude, different precision, then two transfer tasks.
const cards=[[1400,100],[1400,10],[1380,10],[1390,10]];
const choices=Array.from(el('choices').children);
// Only the current four predictions are kept, in memory, until the next round.
const roundAnswers=[];
const recap=document.createElement('dialog');
recap.id='recap';
recap.setAttribute('aria-labelledby','recapTitle');
const review=document.createElement('button');
review.id='compareAnswers';
review.hidden=true;
review.textContent='Review';
el('more').parentElement.append(review);
const reviewStyle=document.createElement('style');
reviewStyle.textContent=`
#quiz .row:has(#compareAnswers:not([hidden])){gap:4px}
#quiz .row:has(#compareAnswers:not([hidden])) button{padding:6px;font-size:13px}
#recap{max-height:92dvh;overflow:auto;line-height:1.45}
`;
document.head.append(reviewStyle);
document.body.append(recap);
const addLine=(host,tag,words)=>{
 const node=document.createElement(tag);
 node.textContent=words;
 host.append(node);
 return node;
};
review.onclick=()=>{
 if(roundAnswers.length!==cards.length)return;
 recap.replaceChildren();
 const heading=addLine(recap,'h2','What changed between 14 and 14.0?');
 heading.id='recapTitle';
 heading.tabIndex=-1;
 heading.style.margin='0 0 8px';
 const same=roundAnswers[0]===roundAnswers[1];
 addLine(recap,'p',(same?'You chose the same answer for both. ':'You chose different answers. ')+
  'At 14 ms the possible gaps cross the firing cutoff. At 14.0 ms even the shortest gap is above it. The last digit tells us the clock resolution here.');
 const close=addLine(recap,'button','Back to prediction 4');
 close.id='closeRecap';
 close.onclick=()=>recap.close();
 const labels=['Fires','Below threshold','Either outcome'];
 cards.forEach(([tick,unit],i)=>{
  const r=observe(tick,unit);
  const expected=['Fires','Below threshold','Could go either way'].indexOf(r.label);
  const ok=roundAnswers[i]===expected;
  const box=document.createElement('div');
  box.style.cssText='border-left:4px solid '+(ok?'#12635b':'#a65621')+';padding:8px 12px;margin:12px 0;background:white;line-height:1.45';
  box.dataset.correct=String(ok);
  addLine(box,'strong',r.report.toFixed(unit===100?0:1)+' ms · '+(ok?'Correct':'Revisit'));
  addLine(box,'div',r.low.toFixed(2)+' ≤ gap < '+r.high.toFixed(2)+' ms');
  addLine(box,'div','You chose: '+labels[roundAnswers[i]]);
  if(!ok)addLine(box,'div','Model: '+labels[expected]);
  recap.append(box);
 });
 addLine(recap,'p','Compare the last two ranges with the 13.86294 ms cutoff. One ends before it. The other crosses it. A new round clears these answers.');
 const done=addLine(recap,'button','Return to prediction 4');
 done.onclick=()=>recap.close();
 recap.showModal();
 heading.focus();recap.scrollTop=0;
};
recap.onclose=()=>{if(el('quiz').open&&!review.hidden&&!recap.open)review.focus()};

let turn=0;
function card(){
 review.hidden=true;
 if(turn===0){roundAnswers.length=0;recap.replaceChildren()}
 const [ticks,u]=cards[turn];
 const r=observe(ticks,u);
 el('progress').textContent='Prediction '+(turn+1)+' / '+cards.length;
 el('report').textContent=r.report.toFixed(u===100?0:1)+' ms';
 el('precision').textContent='Rounded to the nearest '+u/100+' ms';
 el('explain').textContent='';
 for(const id of ['explain','more','explore'])el(id).hidden=true;
 choices.forEach((b,i)=>{
  b.disabled=false;
  b.removeAttribute('aria-pressed');
  b.onclick=()=>{
   const correct=['Fires','Below threshold','Could go either way'].indexOf(r.label);
   roundAnswers[turn]=i;
   review.hidden=turn!==cards.length-1;
   choices.forEach(c=>c.disabled=true);
   b.setAttribute('aria-pressed','true');
   const note=el('explain');
   const first=Math.floor(trial(0).limit*100);
   const proof=correct===2?
    (first/100).toFixed(2)+' ms fires. '+((first+1)/100).toFixed(2)+' ms does not. Both round to this display.':
    correct===0?'The entire interval falls before the cutoff.':'Even the shortest compatible delay exceeds the cutoff.';
   note.textContent=(correct===i?'Correct. ':'Check the interval. ')+choices[correct].textContent+'. '+r.low.toFixed(2)+' ≤ gap < '+r.high.toFixed(2)+' ms. '+proof;
   note.hidden=false;
   el('more').textContent=turn===cards.length-1?'Try again':'Next readout →';
   el('more').hidden=el('explore').hidden=false;
   el('more').focus();
  };
 });
 el('quiz').scrollTop=0;
 choices[0].focus();
}
el('practice').onclick=()=>{returnLab.hidden=true;turn=0;el('quiz').showModal();card()};
el('more').onclick=()=>{turn=(turn+1)%cards.length;card()};
el('exit').onclick=()=>el('quiz').close();
el('explore').onclick=()=>{
 const [t,u]=cards[turn];
 resume.textContent='Return to prediction '+(turn+1)+' / '+cards.length;
 returnLab.hidden=false;
 el('unit').value=u;el('gap').value=t;draw();el('quiz').close();
 el('gap').focus();
};

function inspectTail(tau) {
 const cutoff = trial(0,tau).limit;
 const sample = Array.from({length:10},(_,i)=>trial((1385+i)/100,tau)).filter(v=>v.fires);
 const point = trial(13.949,tau);
 const all = cutoff>=13.95;
 el('sample').textContent=sample.length+' / 10 fire';
 el('continuous').textContent=all?'All fire':'Either outcome';
 el('band').classList.toggle('mixed',!all);
 el('green').style.width=Math.min(100,Math.max(0,(cutoff-13.94)*10000))+'%';
 el('witness').textContent='At 13.949 ms the peak is '+point.peak.toFixed(6)+' mV above rest. '+(point.fires?'It reaches the 6 mV threshold.':'It falls short of the 6 mV threshold.');
 el('reason').textContent='Cutoff ≈ '+cutoff.toFixed(6)+' ms. '+(all?'Every compatible gap is shorter than this cutoff.':'The last slider position fires. The dashed line shows a gap that does not.');
 document.querySelectorAll('[data-tau]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.tau===tau)));
}
document.querySelectorAll('[data-tau]').forEach(b=>b.onclick=()=>inspectTail(+b.dataset.tau));
inspectTail(20.12);
