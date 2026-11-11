import {journal} from './variants/journal.js';
import {club} from './variants/club.js';
import {night} from './variants/night.js';
import {icon,escape,bibi,photo} from './shared.js';

const foods = [
  {id:1,name:'A bowl of comfort',key:'noodles',place:'ShuiMu',type:'Noodles',price:75,kcal:520,protein:24,badge:'Comfort pick',vegetarian:false},
  {id:2,name:'Dumplings, with company',key:'dumplings',place:'XiaoChiBu',type:'Dumplings',price:65,kcal:430,protein:18,badge:'Budget favorite',vegetarian:false},
  {id:3,name:'The colorful lunch bowl',key:'salad',place:'FungYunLou',type:'Salad',price:85,kcal:340,protein:12,badge:'Plant-powered',vegetarian:true},
  {id:4,name:'A slice between classes',key:'pizza',place:'XiaoChiBu',type:'Pizza',price:80,kcal:610,protein:23,badge:'Share a slice',vegetarian:true},
  {id:5,name:'Slow morning pancakes',key:'pancakes',place:'ShuiMu',type:'Breakfast',price:60,kcal:410,protein:10,badge:'Morning ritual',vegetarian:true},
  {id:6,name:'Avocado on toast',key:'toast',place:'FungYunLou',type:'Breakfast',price:55,kcal:290,protein:9,badge:'Small good things',vegetarian:true},
];
const parties = [
  {id:1,name:'Noodles & new faces',place:'ShuiMu',time:'12:15',count:2,max:4,host:'Mina',color:'pink',tag:'Easy conversation'},
  {id:2,name:'The dumpling delegation',place:'XiaoChiBu',time:'12:30',count:3,max:5,host:'Theo',color:'blue',tag:'Budget buddies'},
  {id:3,name:'More greens, more friends',place:'FungYunLou',time:'13:00',count:1,max:3,host:'Ari',color:'gold',tag:'Plant-powered'},
];
const state = {
  tab:'discover', query:'', filter:'all', maxPrice:null, result:'', day:0, plans:{0:[6,1]}, attended:new Set(),
  saved:new Set(), joined:new Set(), tableFilter:'all', sort:'recommended', feed:'community',
  likes:new Set(), comments:{}, posts:[], rank:'campus', map:'ShuiMu', reduced:false,
};
const tabs = {discover:'Discover',planner:'Planner',feed:'Feed',table:'Table',profile:'Profile'};
const stage = document.getElementById('stage');
const picker = document.querySelector('.proto-picker');
const highlight = picker.querySelector('.proto-picker-highlight');
const items = [...picker.querySelectorAll('.proto-picker-item:not(.proto-picker-replay)')];
const replay = picker.querySelector('.proto-picker-replay');
const dialog = document.getElementById('detail-dialog');
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
let current = 0;
let motion;
let toastTimer;
let renderGeneration = 0;

function matchingFoods() {
  return foods.filter(f => {
    if(state.maxPrice!==null && f.price>state.maxPrice) return false;
    if(state.filter==='budget' && f.price>65) return false;
    if(state.filter==='protein' && f.protein<20) return false;
    if(state.filter==='vegetarian' && !f.vegetarian) return false;
    return !state.query || `${f.name} ${f.place} ${f.type}`.toLowerCase().includes(state.query.toLowerCase());
  });
}
function mealCards() {
  let list = matchingFoods();
  if(state.sort==='price') list.sort((a,b)=>a.price-b.price);
  if(state.sort==='protein') list.sort((a,b)=>b.protein/b.price-a.protein/a.price);
  if(!state.query && state.maxPrice===null && state.filter==='all' && state.sort==='recommended') list=list.slice(0,3);
  return `<div class="dish-grid" id="meal-results">${list.length?list.map(f=>`<article class="dish-card"><button class="dish-photo" data-dish="${f.id}" aria-label="View ${f.name}">${photo(f.key,`Illustrative ${f.type.toLowerCase()} dish`)}<span class="dish-badge">${f.badge}</span></button><button class="save-dish" data-save="${f.id}" aria-label="${state.saved.has(f.id)?'Unsave':'Save'} ${f.name}" aria-pressed="${state.saved.has(f.id)}">${icon('bookmark')}</button><div class="dish-info"><span class="eyebrow">${f.place} · ${f.type}</span><h3>${f.name}</h3><div class="dish-bottom"><b>NT$ ${f.price}</b><span>~${f.kcal} kcal · ${f.protein} g protein</span></div></div></article>`).join(''):'<p class="empty">No sample meals match. Try another word or clear the filters.</p>'}</div>`;
}

function searchBox() {
  return `<section class="bibi-search" aria-label="Bibi meal search"><div class="search-intro">${bibi()}<b>Ask Bibi</b><span>UI demo · no Gemini call</span></div><form id="bibi-form"><label class="sr-only" for="bibi-input">Describe a meal or search the sample menu</label><div class="search-row">${icon('sparkles')}<input id="bibi-input" name="query" value="${escape(state.query)}" placeholder="A warm lunch under NT$ 80, please…" maxlength="200" autocomplete="off"><button class="primary" type="submit">Find my bite ${icon('arrow-right')}</button></div></form><div class="search-chips">${[['all','utensils','All bites'],['budget','wallet','Under NT$ 65'],['protein','zap','More protein'],['vegetarian','leaf','Plant-powered']].map(([key,i,label])=>`<button class="chip" data-filter="${key}" aria-pressed="${state.filter===key}">${icon(i)}${label}</button>`).join('')}<button class="chip" data-action="sort">${icon('arrow-down-wide-narrow')}${state.sort==='recommended'?'Sort meals':state.sort==='price'?'Price: low first':'Protein / TWD'}</button></div>${state.result?`<p class="search-result" role="status">${escape(state.result)}</p>`:''}</section>`;
}

function tableCards(limit=2) {
  const list=parties.filter(p=>state.tableFilter==='all'||p.place===state.tableFilter).slice(0,limit);
  return `<div class="table-grid">${list.map(p=>`<article class="table-card"><div class="table-top"><span class="tag">${escape(p.tag)}</span><span class="subtle">${state.joined.has(p.id)?p.count+1:p.count}/${p.max} seats</span></div><h3>${escape(p.name)}</h3><p>${escape(p.place)} · Today, ${escape(p.time)} · ${escape(p.host)}'s table</p><div class="table-bottom"><div class="avatar-stack" aria-label="${state.joined.has(p.id)?p.count+1:p.count} people at this table"><span class="avatar ${p.color}">${escape(p.host.slice(0,1))}</span><span class="avatar blue">T</span>${p.count>2?'<span class="avatar gold">A</span>':''}${state.joined.has(p.id)?'<span class="avatar you">JL</span>':''}</div><button class="secondary" data-party="${p.id}">${state.joined.has(p.id)?'Open your table':'Pull up a chair'} ${icon('arrow-up-right')}</button></div></article>`).join('')}</div>`;
}

function heading(eyebrow,title,description,action='') {
  return `<div class="page-heading"><div><span class="eyebrow">${eyebrow}</span><h1>${title}</h1><p>${description}</p></div>${action}</div>`;
}

function plannerPage() {
  const selected=state.plans[state.day]||[];
  const meals=selected.map(id=>foods.find(f=>f.id===id));
  const kcal=meals.reduce((v,f)=>v+f.kcal,0), protein=meals.reduce((v,f)=>v+f.protein,0),cost=meals.reduce((v,f)=>v+f.price,0);
  const days=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
  return `${heading('A little planning goes a long way','Your week, well fed.','Make room for good meals. Keep an eye on your budget.',`<button class="primary" data-action="choose-meal">${icon('plus')} Add a meal</button>`)}<div class="week-strip" aria-label="Sample week">${days.map((d,i)=>`<button class="week-day" data-day="${i}" aria-pressed="${i===state.day}"><span>${d}</span><strong>${9+i}</strong></button>`).join('')}</div><div class="two-col"><section class="panel"><h2>${days[state.day]}'s menu</h2><p class="subtle">Sample week · November 9–15</p>${meals.length?meals.map((f,i)=>`<article class="meal-slot">${photo(f.key,`Illustrative ${f.type.toLowerCase()} meal`)}<div class="slot-body"><span class="eyebrow">${i===0?'Breakfast':i===1?'Lunch':'Dinner'}</span><h3>${f.name}</h3><p>NT$ ${f.price} · ~${f.kcal} kcal</p></div><button class="secondary" data-attend="${state.day}-${i}" aria-pressed="${state.attended.has(`${state.day}-${i}`)}">${state.attended.has(`${state.day}-${i}`)?icon('check')+' Logged':'Ate this'}</button></article>`).join(''):'<div class="empty">An open day, a fresh appetite.<br>Choose a meal to start your plan.</div>'}<button class="text-button" data-action="copy-plan">${icon('copy')} Copy this plan to tomorrow</button></section><aside class="panel"><span class="eyebrow">Planned, not consumed</span><h2>Today's overview</h2><div class="nutrition-total"><div><strong>${kcal.toLocaleString()}</strong><br><small>of 2,000 sample kcal goal</small></div><div class="nutrition-ring">${Math.round(kcal/20)}%<small>planned</small></div></div><div class="macro-row"><span>Estimated protein</span><b>${protein} g</b></div><div class="meter"><span style="--fill:${Math.min(protein,100)}%"></span></div><div class="macro-row"><span>Meals planned</span><b>${meals.length}</b></div><div class="budget"><span class="subtle">Estimated budget<br><small>From sample menu prices</small></span><strong>NT$ ${cost}</strong></div><p class="subtle" style="margin-top:18px">Nutrition is illustrative. Logging a meal updates only this prototype.</p></aside></div>`;
}

function feedPage() {
  const posts=[...state.posts,{id:'m',name:'Mina Chen',initials:'MC',color:'pink',time:'12 min ago',place:'ShuiMu',key:'dumplings',title:'The best part was the company.',text:'Came for dumplings. Stayed for the conversation. One more reason to take a real lunch break.',likes:24,price:65,group:'friends'},{id:'t',name:'Theo Wu',initials:'TW',color:'blue',time:'38 min ago',place:'FungYunLou',key:'salad',title:'A little more color at lunch.',text:'Found a new favorite bowl between classes. What should I try next?',likes:17,price:85,group:'following'}];
  const list=posts.filter(p=>state.feed==='community'||p.group===state.feed||p.id.startsWith('own'));
  return `${heading('Campus stories, one meal at a time','Around the table.','Good finds, little reviews, and the people who make lunch better.',`<button class="primary" data-action="compose">${icon('plus')} Share a bite</button>`)}<div class="feed-tabs" aria-label="Feed audience">${['community','friends','following'].map(f=>`<button class="chip" data-feed="${f}" aria-pressed="${state.feed===f}">${f[0].toUpperCase()+f.slice(1)}</button>`).join('')}</div><div class="two-col"><section>${list.map(p=>`<article class="panel post"><div class="post-header"><span class="avatar ${p.color}">${escape(p.initials)}</span><div><b>${escape(p.name)}</b><small>${escape(p.time)} · ${escape(p.place)}</small></div><span class="tag">Meal story</span></div>${photo(p.key,'Illustrative food photo shared in a sample post','post-image')}<div class="post-body"><span class="eyebrow">${escape(p.place)} · NT$ ${p.price}</span><h3>${escape(p.title)}</h3><p>${escape(p.text)}</p><div class="post-actions"><button data-like="${p.id}" aria-pressed="${state.likes.has(p.id)}" aria-label="${state.likes.has(p.id)?'Unlike':'Like'} ${escape(p.name)}'s post">${icon('heart')} ${p.likes+(state.likes.has(p.id)?1:0)}</button><button data-comment="${p.id}">${icon('message-circle')} ${(state.comments[p.id]||[]).length} comments</button><button data-action="share-post">${icon('send')} Share</button></div>${(state.comments[p.id]||[]).map(c=>`<p class="comment"><b>You</b> ${escape(c)}</p>`).join('')}</div></article>`).join('')}</section><aside><section class="panel"><span class="eyebrow">Your lunch circle</span><h2>A seat is waiting.</h2><p class="subtle">Meet someone over a meal.</p><div class="summary-list">${parties.slice(0,2).map(p=>`<button data-party="${p.id}"><span class="avatar ${p.color}">${p.host[0]}</span><span><b>${p.name}</b><small>${p.place} · ${p.time}</small></span>${icon('arrow-up-right')}</button>`).join('')}</div></section><section class="panel" style="margin-top:20px"><span class="eyebrow">The weekly campus board</span><h2>Food brings us places.</h2><p class="subtle">See your food heatmap and the people exploring campus.</p><button class="text-button" data-tab="profile">Open the leaderboard ${icon('arrow-right')}</button></section></aside></div>`;
}

function tablePage() {
  return `${heading('A table for more than one','Pull up a chair.','Find your lunch people. A shared table is a good place to start.',`<button class="primary" data-action="create-table">${icon('plus')} Start a table</button>`)}<div class="filter-bar">${['all','ShuiMu','XiaoChiBu','FungYunLou'].map(f=>`<button class="chip" data-table-filter="${f}" aria-pressed="${state.tableFilter===f}">${f==='all'?'All canteens':f}</button>`).join('')}</div>${tableCards(20)}<div class="section-head"><div><span class="eyebrow">Make something to remember</span><h2>One lunch. Four little memories.</h2></div></div><div class="two-col"><section class="panel"><h2>Your table's photobooth</h2><p>Three food photos, one little keepsake. Make a strip and choose whether to share it.</p><button class="text-button" data-action="photobooth">Preview a photo strip ${icon('arrow-up-right')}</button></section><section class="panel"><span class="eyebrow">A little credit for showing up</span><h2>Good company adds up.</h2><p class="subtle">Completed meals can earn CP. Preview your achievements and weekly campus rankings.</p><button class="text-button" data-tab="profile">See your campus rank ${icon('trophy')}</button></section></div>`;
}

function heatmap() {
  const places=[['ShuiMu',100,160,12],['XiaoChiBu',320,95,8],['FungYunLou',350,245,5]];
  return `<div class="legend"><span>Sample meal visits</span><span class="swatches"><i style="--opacity:.2"></i><i style="--opacity:.45"></i><i style="--opacity:.7"></i><i style="--opacity:1"></i></span><span>Less → more</span></div><svg class="heatmap" viewBox="0 0 480 330" role="group" aria-label="Schematic NTHU food heatmap, sample data, not a geographic map"><path d="M-20 200 115 180 195 80 285 85 365 160 510 150M190 80l-10-100M195 80l40 115 5 155M115 180l-30 170M235 195l135 60 130 10" stroke="currentColor" stroke-width="18" fill="none" opacity=".09"/><path d="M-20 200 115 180 195 80 285 85 365 160 510 150M195 80l40 115 5 155M235 195l135 60 130 10" stroke="currentColor" stroke-width="1" stroke-dasharray="4 5" fill="none" opacity=".3"/><g fill="currentColor" opacity=".07"><rect x="27" y="27" width="65" height="45" rx="8"/><rect x="124" y="37" width="34" height="29" rx="5"/><rect x="22" y="256" width="42" height="50" rx="7"/><rect x="272" y="145" width="39" height="45" rx="5"/><rect x="320" y="24" width="80" height="25" rx="5"/><rect x="405" y="186" width="43" height="20" rx="5"/></g><ellipse cx="184" cy="254" rx="30" ry="45" fill="currentColor" opacity=".08"/><text x="155" y="312" font-size="9" fill="currentColor" opacity=".65">Success Lake</text><text x="25" y="110" font-size="9" fill="currentColor" opacity=".65">NTHU CAMPUS</text>${places.map(([name,x,y,count])=>`<g class="map-place" data-map="${name}" tabindex="0" role="button" aria-label="${name}, ${count} sample visits" aria-pressed="${state.map===name}"><circle cx="${x}" cy="${y}" r="${state.map===name?40:31}" fill="var(--accent)" opacity=".13"/><circle cx="${x}" cy="${y}" r="22" fill="var(--accent)"/><text x="${x}" y="${y+4}" text-anchor="middle" fill="var(--on-accent)" font-size="13" font-weight="700">${count}</text><rect x="${x-49}" y="${y+29}" width="98" height="24" rx="5" fill="var(--paper)"/><text x="${x}" y="${y+45}" text-anchor="middle" fill="currentColor" font-size="11">${name}</text></g>`).join('')}</svg><div class="map-info" role="status"><b>${state.map}</b><span>${places.find(p=>p[0]===state.map)[3]} sample meals · Schematic map</span></div>`;
}

function leaderboard() {
  const people=state.rank==='campus'?[['01','Mina Chen','MC','pink','EECS','682,000'],['02','Theo Wu','TW','blue','Humanities','615,000'],['03','Jamie Lin','JL','you','EECS · You','542,000'],['04','Ari Huang','AH','gold','Science','489,000']]:[['01','Mina Chen','MC','pink','EECS','682,000'],['02','Jamie Lin','JL','you','EECS · You','542,000'],['03','Robin Kao','RK','blue','EECS','421,000']];
  return `<div class="feed-tabs" aria-label="Leaderboard scope">${[['campus','All campus'],['guild','My faculty']].map(([id,label])=>`<button class="chip" data-rank="${id}" aria-pressed="${state.rank===id}">${label}</button>`).join('')}</div><p class="subtle">This week · Sample scores</p>${people.map(([rank,name,initials,color,faculty,score])=>`<div class="rank-row ${color==='you'?'self':''}"><span class="rank-number">${rank}</span><span class="avatar ${color}">${initials}</span><span><b>${name}</b><small>${faculty}</small></span><strong>${score}<small> CP</small></strong></div>`).join('')}`;
}

function profilePage() {
  return `<div class="profile-hero"><span class="avatar you">JL</span><div><span class="eyebrow">NTHU / EECS / Level 08</span><h1>Jamie Lin</h1><p>Always up for noodles and a new story.</p></div><button class="primary" data-action="settings">${icon('settings-2')} Your settings</button></div><div class="badge-row"><span class="achievement">${icon('utensils')} Noodle navigator</span><span class="achievement">${icon('users')} Table maker</span><span class="achievement">${icon('compass')} Campus explorer</span></div><div class="profile-grid"><section class="panel"><span class="eyebrow">Your campus food passport</span><h2>A well-traveled appetite.</h2><div class="profile-metrics"><div><b>542k</b><span>Combat power</span></div><div><b>25</b><span>Meals logged</span></div><div><b>08</b><span>Shared tables</span></div></div><h3 style="margin-bottom:16px">Your food heatmap</h3>${heatmap()}</section><section class="panel"><span class="eyebrow">A little friendly competition</span><h2>The campus leaderboard.</h2>${leaderboard()}</section></div><div class="section-head"><div><span class="eyebrow">People, places, little memories</span><h2>Your photobooth scrapbook</h2></div><button class="text-button" data-action="photobooth">Make a photo strip ${icon('arrow-up-right')}</button></div><div class="scrapbook">${[['noodles','dumplings','salad'],['toast','pancakes','noodles'],['salad','pizza','dumplings']].map((set,i)=>`<button class="photo-strip" data-action="photobooth" aria-label="Open sample meal photo strip ${i+1}">${set.map(k=>photo(k,'Illustrative food memory')).join('')}<small>NTHU BITE / ${['ShuiMu','FungYunLou','XiaoChiBu'][i]} / Sample memory</small></button>`).join('')}</div>`;
}

function render(i=current,animate=true) {
  const generation=++renderGeneration;
  motion?.revert();
  document.body.dataset.direction=['journal','club','night'][i];
  document.documentElement.style.colorScheme=i===2?'dark':'light';
  const content=({planner:plannerPage,feed:feedPage,table:tablePage,profile:profilePage}[state.tab]||(()=>''))();
  const view=[journal,club,night][i];
  stage.innerHTML=view({tab:state.tab,title:tabs[state.tab],content,search:searchBox(),dishes:mealCards(),tables:tableCards()});
  window.lucide?.createIcons({attrs:{'aria-hidden':'true'}});
  if(animate&&window.gsap&&!state.reduced) {
    motion=gsap.matchMedia();
    motion.add('(prefers-reduced-motion: no-preference)',()=> {
      const title=stage.querySelector('h1');
      if(title) gsap.from(title,{y:12,opacity:0,duration:.28,ease:'power3.out'});
      const art=stage.querySelector('.club-hero-art .bibi');
      if(art) gsap.from(art,{y:15,rotation:-5,duration:.28,ease:'power3.out'});
      const indicator=stage.querySelector('.app-nav button[aria-current]');
      if(indicator) gsap.from(indicator,{opacity:.65,duration:.16});
    },stage);
  }
  requestAnimationFrame(()=>{if(generation===renderGeneration) moveHighlight();});
}

function moveHighlight() {
  const el=items[current];
  highlight.style.width=el.offsetWidth+'px';
  highlight.style.transform=`translateX(${el.offsetLeft}px)`;
}
function mount(i) {
  motion?.revert();
  stage.innerHTML='';
  requestAnimationFrame(()=>render(i));
}
function setActive(i) {
  if(i<0||i>=3) return;
  current=i;
  if(dialog.open) dialog.close();
  items.forEach((el,j)=>{el.toggleAttribute('data-active',j===i);if(j===i)el.setAttribute('aria-current','true');else el.removeAttribute('aria-current');});
  moveHighlight();
  const url=new URL(location);url.searchParams.set('v',i+1);history.replaceState(null,'',url);
  mount(i);
}
items.forEach((el,i)=>el.addEventListener('click',()=>setActive(i)));
replay.addEventListener('click',()=>mount(current));
function placePicker() { picker.toggleAttribute('data-position',false);if(innerWidth<=760)picker.setAttribute('data-position','top');moveHighlight(); }
window.addEventListener('resize',placePicker);
document.addEventListener('keydown',e=>{
  if(/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)||e.target.isContentEditable||e.metaKey||e.ctrlKey||e.altKey||dialog.open) return;
  const num=parseInt(e.key,10);
  if(num>=1&&num<=3)setActive(num-1);
  else if(e.key==='ArrowRight')setActive((current+1)%3);
  else if(e.key==='ArrowLeft')setActive((current-1+3)%3);
  else if(e.key==='r'||e.key==='R')mount(current);
});

function go(tab) { state.tab=tab;render();window.scrollTo({top:0,behavior:'instant'});stage.querySelector('main')?.focus({preventScroll:true}); }
function toast(message) {
  const el=document.getElementById('toast');
  clearTimeout(toastTimer); gsap?.killTweensOf(el);el.textContent=message;
  if(reduced.matches||state.reduced)el.style.opacity='1';
  else gsap.fromTo(el,{opacity:0,y:6},{opacity:1,y:0,duration:.18,ease:'power3.out'});
  toastTimer=setTimeout(()=>{if(reduced.matches||state.reduced)el.style.opacity='0';else gsap.to(el,{opacity:0,duration:.12});},3200);
}
function openDialog(title,body,image='') {
  if(dialog.open)dialog.close();
  dialog.innerHTML=`${image}<div class="dialog-inner"><button class="icon-button dialog-close" data-action="close" aria-label="Close dialog">${icon('x')}</button><h2 id="dialog-title">${title}</h2>${body}</div>`;
  window.lucide?.createIcons({attrs:{'aria-hidden':'true'}});dialog.showModal();
  if(!reduced.matches&&!state.reduced)gsap.fromTo(dialog,{opacity:0,y:12},{opacity:1,y:0,duration:.22,ease:'power3.out'});
}
function showFood(id) {
  const f=foods.find(f=>f.id===id);
  openDialog(f.name,`<span class="eyebrow">${f.place} / ${f.type}</span><p>A sample meal for exploring the interface. Photos are illustrative; this is not a verified campus menu listing.</p><div class="dialog-facts"><span><b>NT$ ${f.price}</b><small>Sample price</small></span><span><b>~${f.kcal}</b><small>Estimated kcal</small></span><span><b>${f.protein} g</b><small>Est. protein</small></span></div><button class="primary" data-add="${f.id}">${icon('plus')} Add to my meal plan</button>`,photo(f.key,'Illustrative sample meal','dialog-photo'));
}
function showParty(id) {
  const p=parties.find(p=>p.id===id);
  const joined=state.joined.has(id);
  openDialog(escape(p.name),`<span class="eyebrow">${escape(p.place)} · Today, ${escape(p.time)}</span><p>${escape(p.host)} saved a seat for a little food and conversation. ${p.max-(p.count+(joined?1:0))} sample seats remain.</p>${joined?`<div class="comment"><b>${escape(p.host)}</b><p>Let's meet by the entrance. Look for the green tote bag.</p></div><div id="party-messages"></div><form id="chat-form"><label class="form-field">Your message<input name="message" required maxlength="500" placeholder="Say hello to the table…"></label><button class="primary">Send message ${icon('send')}</button></form><button class="text-button" data-leave="${id}">Leave this table</button>`:`<p class="subtle">This is a local UI interaction. No real invitation will be sent.</p><button class="primary" data-join="${id}">${icon('armchair')} Join this table</button>`}`);
}
function photobooth() {
  openDialog('A little lunch keepsake.',`<p>Sample strip · Keep it private or preview sharing it to the BITE Feed.</p><div class="scrapbook" style="grid-template-columns:1fr;max-width:220px;margin-inline:auto"><div class="photo-strip">${['noodles','dumplings','salad'].map(k=>photo(k,'Illustrative meal memory')).join('')}<small>NTHU BITE · SHUIMU<br>GOOD FOOD. BETTER COMPANY.</small></div></div><button class="primary" data-action="share-strip">${icon('messages-square')} Share strip to Feed</button><button class="text-button" data-action="download-strip">${icon('download')} Download sample strip</button>`);
}

document.addEventListener('click',e=>{
  const button=e.target.closest('button,[data-map]');
  if(!button||button.closest('.proto-picker'))return;
  const d=button.dataset;
  if(d.tab){go(d.tab);return;}
  if(d.dish){showFood(Number(d.dish));return;}
  if(d.save){const id=Number(d.save);state.saved.has(id)?state.saved.delete(id):state.saved.add(id);button.setAttribute('aria-pressed',state.saved.has(id));button.setAttribute('aria-label',`${state.saved.has(id)?'Unsave':'Save'} ${foods.find(f=>f.id===id).name}`);toast(state.saved.has(id)?'Saved to your sample favorites.':'Removed from sample favorites.');return;}
  if(d.filter){state.filter=d.filter;state.maxPrice=null;state.query='';state.result='Sample menu filter updated.';render(current,false);return;}
  if(d.day){state.day=Number(d.day);render(current,false);return;}
  if(d.attend){state.attended.has(d.attend)?state.attended.delete(d.attend):state.attended.add(d.attend);render(current,false);toast('Sample meal log updated.');return;}
  if(d.add){(state.plans[state.day]??=[]).push(Number(d.add));dialog.close();go('planner');toast('Added to your sample plan.');return;}
  if(d.party){showParty(Number(d.party));return;}
  if(d.join){const id=Number(d.join);state.joined.add(id);render(current,false);showParty(id);toast('You joined the sample table.');return;}
  if(d.leave){state.joined.delete(Number(d.leave));dialog.close();render(current,false);toast('You left the sample table.');return;}
  if(d.tableFilter){state.tableFilter=d.tableFilter;render(current,false);return;}
  if(d.feed){state.feed=d.feed;render(current,false);return;}
  if(d.like){state.likes.has(d.like)?state.likes.delete(d.like):state.likes.add(d.like);render(current,false);return;}
  if(d.comment){openDialog('Leave a little note.',`<form id="comment-form" data-post="${d.comment}"><label class="form-field">Your comment<textarea name="comment" required maxlength="1000"></textarea></label><button class="primary">Post comment ${icon('arrow-right')}</button></form>`);return;}
  if(d.rank){state.rank=d.rank;render(current,false);return;}
  if(d.map){const scroll=scrollY;state.map=d.map;render(current,false);scrollTo(0,scroll);return;}
  switch(d.action){
    case 'close':dialog.close();break;
    case 'focus-bibi':document.getElementById('bibi-input')?.focus();break;
    case 'random':{const candidates=matchingFoods();if(!candidates.length){toast('No sample meals match. Clear a filter to roll again.');break;}showFood(candidates[Math.floor(Math.random()*candidates.length)].id);break;}
    case 'sort':state.sort=state.sort==='recommended'?'price':state.sort==='price'?'protein':'recommended';render(current,false);break;
    case 'choose-meal':dialog.close();go('discover');document.getElementById('bibi-input')?.focus();break;
    case 'copy-plan':state.plans[(state.day+1)%7]=[...(state.plans[state.day]||[])];state.day=(state.day+1)%7;render(current,false);toast('Copied to the next day in the sample week.');break;
    case 'share-post':toast('Sharing preview: this post stays inside the local prototype.');break;
    case 'notifications':openDialog('Your campus circle.',`<p class="comment"><b>A seat at ShuiMu</b><br>Mina's sample lunch table has room for two more.</p><p class="comment"><b>Your weekly board</b><br>You are #3 in this sample campus leaderboard.</p><button class="primary" data-action="open-profile-dialog">View your leaderboard ${icon('trophy')}</button>`);break;
    case 'open-profile-dialog':dialog.close();go('profile');break;
    case 'create-table':openDialog('Start a little lunch club.',`<form id="table-form"><label class="form-field">Table name<input name="name" required maxlength="60" placeholder="Noodles and new faces"></label><label class="form-field">Canteen<select name="place"><option>ShuiMu</option><option>XiaoChiBu</option><option>FungYunLou</option></select></label><label class="form-field">Meeting time<input type="time" name="time" value="12:30" required></label><label class="form-field">Seats, including you<input type="number" name="max" min="2" max="5" value="4" required></label><button class="primary">Create sample table ${icon('plus')}</button></form>`);break;
    case 'compose':openDialog('Share a little bite.',`<form id="post-form"><label class="form-field">A title for your meal<input name="title" required maxlength="100" placeholder="A new favorite between classes"></label><label class="form-field">Your short review<textarea name="text" required maxlength="1000"></textarea></label><label class="form-field">Sample meal<select name="food">${foods.map(f=>`<option value="${f.id}">${f.name}</option>`).join('')}</select></label><label class="form-field">Audience<select name="audience"><option value="community">Community</option><option value="friends">Friends</option><option value="private">Only me</option></select></label><button class="primary">Publish sample post ${icon('arrow-up-right')}</button></form>`);break;
    case 'photobooth':photobooth();break;
    case 'share-strip':openDialog('Share this memory?',`<p>Group photos need everyone's permission. This sample uses food photos only.</p><label class="settings-row"><span>I have permission to share these photos</span><input id="photo-consent" type="checkbox"></label><button class="primary" data-action="confirm-strip">Share sample to Feed</button><p id="consent-error" class="error-text" role="alert"></p>`);break;
    case 'confirm-strip':if(!document.getElementById('photo-consent').checked){document.getElementById('consent-error').textContent='Confirm permission before sharing.';break;}state.posts.unshift({id:'own'+Date.now(),name:'Jamie Lin',initials:'JL',color:'you',time:'Just now',place:'ShuiMu',key:'noodles',title:'One lunch, a few good memories.',text:'A sample photobooth memory from our table.',likes:0,price:75,group:'community'});dialog.close();state.feed='community';go('feed');toast('Sample memory added to the local Feed.');break;
    case 'download-strip':downloadStrip();break;
    case 'settings':openDialog('Make BITE yours.',`<form id="settings-form"><label class="settings-row"><span>Reduce motion</span><input type="checkbox" name="reduced" ${state.reduced?'checked':''}></label><label class="settings-row"><span>Sample activity notifications</span><input type="checkbox" checked></label><p>Preferences apply only to this design session. Your device's reduced-motion preference is always respected.</p><button class="primary">Save preview settings ${icon('check')}</button></form>`);break;
    case 'credits':openDialog('Photographs & libraries.',`<p>Food photographs are visual stand-ins from the project's existing Unsplash source list. Sample prices and nutrition do not describe the photographed dishes.</p><p>Photos: Alison Marras, Abhishek Sanwa Limbu, Ivan Torres, Anna Pelzer, Joseph Gonzalez. See <a href="assets/photo-credits.json" target="_blank" rel="noopener">sources and licenses</a>.</p><p>GSAP 3.13.0 · Lucide 0.468.0 · Google Fonts. Details are in README.md and assets.</p>`);break;
  }
});

document.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches('[data-map]')){e.preventDefault();e.target.dispatchEvent(new MouseEvent('click',{bubbles:true}));}});
document.addEventListener('submit',e=>{
  if(!['bibi-form','comment-form','table-form','post-form','chat-form','settings-form'].includes(e.target.id))return;
  e.preventDefault();const form=e.target;const data=new FormData(form);
  if(form.id==='bibi-form'){
    const text=String(data.get('query')||'').trim();
    const budget=text.match(/(?:under|below|less than|dưới|<)\s*(?:nt\$?|twd)?\s*(\d+)/i);
    state.query=text;state.filter='all';state.maxPrice=budget?Number(budget[1]):null;
    if(budget){state.query='';}
    if(/protein|đạm/i.test(text)){state.filter='protein';state.query='';}
    if(/plant|vegetarian|vegan|chay/i.test(text)){state.filter='vegetarian';state.query='';}
    if(/warm|comfort|noodle/i.test(text)&&!budget&&!/protein/i.test(text)){state.query='noodles';}
    state.result='Preview uses simple sample filters, not Gemini. Results use illustrative menu data.';
    render(current,false);
    return;
  }
  if(form.id==='comment-form'){const text=String(data.get('comment')).trim();if(!text)return;(state.comments[form.dataset.post]??=[]).push(text);dialog.close();render(current,false);toast('Comment added to this prototype.');return;}
  if(form.id==='table-form'){const name=String(data.get('name')).trim();if(!name)return;const max=Number(data.get('max'));if(max<2||max>5)return;const id=Math.max(...parties.map(p=>p.id))+1;parties.unshift({id,name,place:String(data.get('place')),time:String(data.get('time')),count:1,max,host:'Jamie',color:'gold',tag:'Your table'});state.joined.add(id);dialog.close();go('table');toast('Your sample table is ready.');return;}
  if(form.id==='post-form'){const title=String(data.get('title')).trim(),text=String(data.get('text')).trim();if(!title||!text)return;const food=foods.find(f=>f.id===Number(data.get('food')));state.posts.unshift({id:'own'+Date.now(),name:'Jamie Lin',initials:'JL',color:'you',time:'Just now',place:food.place,key:food.key,title,text,likes:0,price:food.price,group:String(data.get('audience'))});dialog.close();go('feed');toast('Sample post saved with the selected audience.');return;}
  if(form.id==='chat-form'){const text=String(data.get('message')).trim();if(!text)return;document.getElementById('party-messages').insertAdjacentHTML('beforeend',`<div class="comment"><b>You</b><p>${escape(text)}</p></div>`);form.reset();return;}
  if(form.id==='settings-form'){state.reduced=data.has('reduced');dialog.close();render(current,false);toast('Preview settings saved for this session.');}
});

async function downloadStrip() {
  const canvas=document.createElement('canvas');canvas.width=700;canvas.height=1600;
  const ctx=canvas.getContext('2d');ctx.fillStyle='#fff9ec';ctx.fillRect(0,0,700,1600);
  const images=await Promise.all(['noodles','dumplings','salad'].map(key=>new Promise((resolve,reject)=>{const img=new Image();img.onload=()=>resolve(img);img.onerror=reject;img.src=`assets/${key}.webp`;})));
  images.forEach((img,i)=>{const ratio=Math.max(620/img.width,420/img.height);const w=img.width*ratio,h=img.height*ratio;ctx.save();ctx.beginPath();ctx.rect(40,40+i*450,620,420);ctx.clip();ctx.drawImage(img,40+(620-w)/2,40+i*450+(420-h)/2,w,h);ctx.restore();});
  ctx.fillStyle='#24372b';ctx.textAlign='center';ctx.font='bold 48px sans-serif';ctx.fillText('NTHU BITE',350,1465);ctx.font='20px sans-serif';ctx.fillText('SAMPLE MEMORY / SHUIMU',350,1510);
  canvas.toBlob(blob=>{if(!blob){toast('Could not create the sample strip.');return;}const url=URL.createObjectURL(blob);const link=document.createElement('a');link.href=url;link.download='bite-sample-photobooth.png';link.click();setTimeout(()=>URL.revokeObjectURL(url),5000);toast('Sample PNG created.');},'image/png');
}
dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});
reduced.addEventListener('change',()=>render(current,false));
const requested=Number(new URLSearchParams(location.search).get('v'));
setActive(Number.isInteger(requested)&&requested>=1&&requested<=3?requested-1:0);
placePicker();
requestAnimationFrame(()=>requestAnimationFrame(()=>picker.setAttribute('data-ready','')));
