'use strict';
const $=id=>document.getElementById(id);
const ui=Object.fromEntries([...document.querySelectorAll('[id]')].map(e=>[e.id,e]));
const {viewer,parsers}=ModelViewer;
const types=['Все модели','Юниты','Герои','Здания','Декорации','Эффекты','Ауры','Снаряды','Предметы','Портреты','Прочие','BTN','DISBTN','★ Избранное'];
const races={human:'Альянс',orc:'Орда',undead:'Нежить',nightelf:'Ночные эльфы',creeps:'Нейтральные',critters:'Животные',naga:'Наги',demon:'Демоны',other:'Другие'};
const norm=s=>s.toLowerCase().replaceAll('/','\\').replace(/\.mdl$/,'.mdx');
let archives=[],items=[],kind=0,page=0,current,engine,scene,instance,chosen,serial=0,generation=0;
let favorites=new Set();
try{favorites=new Set(JSON.parse(localStorage.extdStars||'[]'))}catch{}
const file=path=>{
 for(const a of archives){
  const f=a.get(norm(path));
  if(f)return f;
 }
};
function units(){
 const rows=new Map(),ids=new Map();
 let y=1;
 for(const line of (file('Units\\UnitUI.slk')?.text()||'').split(/\r?\n/)){
  const m=line.match(/^C;X(\d+)(?:;Y(\d+))?;K(.*)/);
  if(!m)continue;
  y=Number(m[2]||y);
  if(!rows.has(y))rows.set(y,{});
  rows.get(y)[m[1]]=m[3].replace(/^"|"$/g,'');
 }
 for(const r of rows.values()){
  if(!r[3]||!r[1])continue;
  const key=norm(r[3]).replace(/\.mdx$/,'');
  if(!ids.has(key))ids.set(key,[]);
  ids.get(key).push(r[1]);
 }
 return ids;
}
function category(path,base,ids){
 if(/\.(blp|tga)$/.test(base))return base.startsWith('disbtn')?12:11;
 if(base.includes('portrait'))return 9;
 if(path.startsWith('units\\'))return ids.some(id=>/^[A-Z]/.test(id))||base.includes('hero')?2:1;
 if(path.startsWith('buildings\\'))return 3;
 if(path.startsWith('doodads\\'))return 4;
 if(path.includes('\\inventoryitems\\'))return 8;
 if(path.includes('aura'))return 6;
 if(path.includes('\\weapons\\')||base.includes('missile'))return 7;
 if(/^(abilities|objects\\spawnmodels)\\/.test(path))return 5;
 return 10;
}
async function load(){
 if(location.protocol==='file:'){
  ui.status.textContent='Для доступа к data запустите start.cmd из папки explorer.';
  return;
 }
 // Patch, localized expansion, expansion, base game.
 const order=['w2.mpq','w4.mpq','w3.mpq','w1.mpq'];
 try{
 const paths=new Map();
 for(const name of order){
  ui.status.textContent='Чтение data/'+name+'…';
  const response=await fetch('data/'+name);
  if(!response.ok)throw Error('data/'+name+' (HTTP '+response.status+')');
  const a=new parsers.mpq.Archive();
  a.load(await response.arrayBuffer(),true);
  archives.push(a);
  for(const path of (a.get('(listfile)')?.text()||'').split(/\r?\n/)){
   if(/\.mdx$|(?:^|\\)(?:dis)?btn[^\\]*\.(blp|tga)$/i.test(path))paths.set(norm(path),path);
  }
 }
 const ids=units();
 const names=new Map();
 for(const race of ['Human','Orc','Undead','NightElf','Neutral','Campaign','Common','Naga']){
  const strings=file('Units\\'+race+'UnitStrings.txt');
  if(!strings)continue;
  const text=new TextDecoder().decode(strings.arrayBuffer());
  let id;
  for(const line of text.split(/\r?\n/)){
   if(line.startsWith('['))id=line.slice(1,5);
   if(id&&line.startsWith('Name='))names.set(id,line.slice(5).split(',')[0].trim());
  }
 }
 for(const [key,path] of paths){
  const parts=key.split('\\'),base=parts.at(-1),name=path.split('\\').at(-1).slice(0,-4);
  const links=ids.get(key.slice(0,-4))||ids.get(key.slice(0,-4).replace(/\d+$/,''))||[];
  const type=category(key,base,links);
  const race=parts.slice(1,-1).find(p=>Object.hasOwn(races,p))||'other';
  const labels=[...new Set(links.map(id=>names.get(id)).filter(Boolean))];
  items.push({key,path,name,type,race,links,labels,search:[key,...labels,...links,types[type],races[race]].join(' ').toLowerCase()});
 }
 if(!items.length)throw Error('Не найден список моделей');
 items.sort((a,b)=>a.name.localeCompare(b.name));
 ui.source.textContent=items.filter(i=>i.type<11).length+' MDX  ·  '+items.filter(i=>i.type>=11).length+' иконок';
 ui.status.textContent='';
 ui.welcome.hidden=true;
 document.querySelector('main').hidden=false;

 init();
 const start=items.find(i=>i.name.toLowerCase()==='footman')||items[0];
 kind=start.type;
 page=Math.floor(items.filter(i=>i.type===kind).indexOf(start)/(innerWidth>=1450?12:8));
 ui.search.value='';
 draw();
 show(start);
 }catch(e){ui.status.textContent='Ошибка открытия. '+e.message+' · Обновите страницу для повтора.';console.error(e)}
}
function button(text,click){const b=document.createElement('button');b.textContent=text;b.onclick=click;return b}
ui.race.add(new Option('Все расы',''));
for(const [v,label] of Object.entries(races))ui.race.add(new Option(label,v));
ui.race.onchange=ui.search.oninput=()=>{page=0;draw()};
ui.prev.onclick=()=>{page--;draw()};
ui.next.onclick=()=>{page++;draw()};
const match=(i,k)=>k===13?favorites.has(i.key):k===0?i.type<11:i.type===k;
function draw(){
 const rev=++generation;
 const terms=ui.search.value.toLowerCase().trim().split(/\s+/);
 const all=items.filter(i=>(!ui.race.value||i.race===ui.race.value)&&terms.every(t=>i.search.includes(t)));
 ui.types.replaceChildren(...types.map((label,k)=>{
  const b=button(label,()=>{kind=k;page=0;draw()});
  const count=document.createElement('span');
  count.textContent=all.filter(i=>match(i,k)).length;
  b.append(count);
  b.classList.toggle('selected',kind===k);
  return b;
 }));
 const list=all.filter(i=>match(i,kind));
 const size=innerWidth>=1450?12:8;
 const pages=Math.max(1,Math.ceil(list.length/size));
 page=Math.max(0,Math.min(page,pages-1));
 ui.total.textContent='Найдено '+list.length;
 ui.page.textContent=(page+1)+' / '+pages;
 ui.prev.disabled=!page;ui.next.disabled=page===pages-1;
 ui.cards.replaceChildren();
 if(!list.length)ui.cards.textContent='Нет совпадений. Проверьте раздел и фильтры.';
 const queue=[];
 for(const item of list.slice(page*size,(page+1)*size)){
  const b=button(item.labels[0]||item.name,()=>show(item));
  b.title=item.path;b.dataset.key=item.key;
  b.classList.toggle('selected',item===current);
  const c=document.createElement('canvas');
  b.prepend(c);ui.cards.append(b);queue.push([item,c]);
 }
 previews(queue,rev);
}
function icon(item,c){
 const tga=item.key.endsWith('.tga');
 const img=tga?new parsers.tga.Image():new parsers.blp.Image();
 img.load(file(item.path).arrayBuffer());
 const data=tga?img.data:img.getMipmap(0);
 c.width=data.width;c.height=data.height;
 c.getContext('2d').putImageData(data,0,0);
}
const cache=new Map(),urls=new Map();
function solve(path){
 if(typeof path!=='string')return path;
 const key=norm(path);
 const f=file(key);
 if(!f)return;
 if(/\.(slk|txt|blp|tga)$/i.test(key)){
  if(!urls.has(key))urls.set(key,URL.createObjectURL(new Blob([f.arrayBuffer()])));
  return urls.get(key);
 }
 if(/\.(wav|mp3|flac)$/i.test(key))return;
 return f.arrayBuffer();
}
function model(item){
 if(!cache.has(item.key)){
  if(cache.size>=36){
   const oldest=cache.keys().next().value;
   cache.get(oldest).then(m=>{if(m)engine.unload(m)});
   cache.delete(oldest);
  }
  cache.set(item.key,engine.load(item.path,solve));
 }
 return cache.get(item.key);
}
function idle(m){return Math.max(0,m.sequences.findIndex(s=>/^stand\b/i.test(s.name)))}
function attach(m,s){
 const obj=m.addInstance();
 if(m.sequences.length)obj.setSequence(idle(m));
 obj.setSequenceLoopMode(2);
 obj.setScene(s);
 return obj;
}
let angle,tilt,zoom,drag,team=0,paused=false;
function reset(){angle=.58;tilt=.24;zoom=1}
ui.reset.onclick=reset;
function frame(s,m,w,h,a,t,z){
 const bounds=m.sequences[idle(m)]?.bounds;
 const b=bounds?.r>1?bounds:m.bounds;
 const r=b.r||70;
 const dist=r*3.35*z/Math.min(w/h,1);
 const {x,y,z:height}=b;
 s.viewport.set([0,0,w,h]);
 s.camera.perspective(.78,w/h,.1,Math.max(10000,dist+10*r));
 s.camera.moveToAndFace([x+dist*Math.cos(t)*Math.cos(a),y+dist*Math.cos(t)*Math.sin(a),height+dist*Math.sin(t)],[x,y,height],[0,0,1]);
}

async function previews(queue,rev){
 for(const [item,c] of queue){
  if(generation!==rev)return;
  try{
   if(item.type>=11){icon(item,c);continue}
   const m=await model(item);
   await engine.whenAllLoaded();
   await new Promise(requestAnimationFrame);
   if(generation!==rev)return;
   if(!m)continue;
   const thumb=engine.addScene();
   try{
    thumb.color.set([.082,.118,.169]);
    const size=Math.min(ui.view.width,ui.view.height,256);
    attach(m,thumb);
    frame(thumb,m,size,size,.58,.23,1);
    thumb.update(80);
    thumb.render();
    c.width=c.height=size;
    c.getContext('2d').drawImage(ui.view,0,ui.view.height-size,size,size,0,0,size,size);
   }finally{thumb.clear();engine.removeScene(thumb);render(0)}
  }catch(e){c.title=e.message;console.warn(e)}
 }
}
let pinned;
ui.compare.onclick=()=>{
 if(pinned){
  pinned.scene.clear();
  engine.removeScene(pinned.scene);
  pinned=null;
  ui.compare.textContent='Сравнить';
  ui.reference.textContent='';
 }else if(chosen){
  const second=engine.addScene();
  second.color.set([.11,.15,.21]);
  const obj=attach(chosen,second);
  obj.setTeamColor(team);
  if(chosen.sequences.length)obj.setSequence(ui.anim.selectedIndex);
  pinned={scene:second,m:chosen,obj};
  ui.compare.textContent='Убрать';
  ui.reference.textContent=current.labels[0]||current.name;
 }
};
function render(dt){
 const c=ui.view;
 if(c.hidden)return;
 const w=Math.round(c.clientWidth*devicePixelRatio),h=Math.round(c.clientHeight*devicePixelRatio);
 if(!w||!h)return;
 if(c.width!==w||c.height!==h){c.width=w;c.height=h}
 const left=pinned?Math.floor(w/2):0;
 if(chosen){
  frame(scene,chosen,w-left,h,angle,tilt,zoom);
  scene.viewport[0]=left;
 }
 if(pinned)frame(pinned.scene,pinned.m,left,h,angle,tilt,zoom);
 engine.updateAndRender(paused?0:dt*Number(ui.speed.value));
}
function init(){
 engine=new viewer.ModelViewer(ui.view);
 engine.on('error',e=>console.warn(e.error,e.src,e.reason));
 for(const handler of [viewer.handlers.blp,viewer.handlers.tga,viewer.handlers.mdx])engine.addHandler(handler,solve);
 scene=engine.addScene();
 scene.color.set([.082,.118,.169]);
 reset();
 ui.view.onpointerdown=e=>{drag=e;ui.view.setPointerCapture(e.pointerId)};
 ui.view.onpointermove=e=>{
  if(!drag)return;
  angle-=(e.clientX-drag.clientX)*.012;
  tilt=Math.min(1.48,Math.max(-1.48,tilt+(e.clientY-drag.clientY)*.012));
  drag=e;
 };
 ui.view.onlostpointercapture=()=>drag=null;
 ui.view.onwheel=e=>{e.preventDefault();zoom=Math.max(.1,Math.min(10,zoom*Math.exp(e.deltaY*.001)))};
 ui.view.ondblclick=reset;
 let last=performance.now();
 function tick(now){
  try{render(Math.min(now-last,80))}catch(e){ui.hint.textContent=e.message;chosen=null;scene.clear()}
  last=now;requestAnimationFrame(tick);
 }
 requestAnimationFrame(tick);
}
async function show(item){
 const rev=++serial;
 ui.icon.width=1;
 current=item;
 for(const b of ui.cards.children)b.classList.toggle('selected',b.dataset.key===item.key);
 ui.name.textContent=item.labels[0]||item.name;
 ui.name.title=item.labels.join(' · ');
 ui.tag.textContent=types[item.type]+' · '+races[item.race];
 ui.star.textContent=favorites.has(item.key)?'★':'☆';
 ui.path.textContent=item.path;ui.copy.textContent='Копировать';
 ui.info.textContent='';
 const image=item.type>=11;
 ui.reference.hidden=image;
 ui.compare.disabled=image&&!pinned;
 ui.view.hidden=ui.controls.hidden=ui.reset.hidden=image;
 ui.icon.hidden=!image;
 ui.hint.textContent='';
 scene.clear();chosen=instance=null;reset();
 ui.anim.replaceChildren();
 try{
  const bytes=file(item.path).arrayBuffer().byteLength;
  ui.info.textContent=(bytes/1024).toFixed(1)+' КиБ'+(item.links.length?' · ID '+item.links.join(', '):'');
  if(image)return icon(item,ui.icon);
  const m=await model(item);
  if(rev!==serial)return;
  if(!m)throw Error('Не удалось прочитать MDX');
  chosen=m;instance=attach(m,scene);instance.setTeamColor(team);
  m.sequences.forEach((s,i)=>ui.anim.add(new Option(s.name,i)));
  if(!m.sequences.length)ui.anim.add(new Option('Статичная модель'));
  ui.anim.disabled=!m.sequences.length;
  ui.anim.selectedIndex=idle(m);
  ui.hint.textContent='Перетащите для вращения · Колесо для масштаба';
 }catch(e){ui.hint.textContent=e.message}
}
ui.anim.onchange=()=>instance?.setSequence(ui.anim.selectedIndex);
ui.play.onclick=()=>{paused=!paused;ui.play.textContent=paused?'▶':'Ⅱ'};
'ff0303 0042ff 1ce6b9 540081 fffc01 fe8a0e 20c000 e55bb0 959697 7ebff1 106246 4e2a04 272727 dadada 666666 ffffff'.split(' ').forEach((color,i)=>{
 const b=button('',()=>{
  team=i;pinned?.obj.setTeamColor(i);instance?.setTeamColor(i);
  for(const other of ui.colors.children)other.classList.toggle('selected',other===b);
 });
 b.style.background='#'+color;b.title='Цвет '+(i+1);
 if(!i)b.className='selected';
 ui.colors.append(b);
});
ui.star.onclick=()=>{
 if(!current)return;
 const key=current.key;
 if(favorites.has(key))favorites.delete(key);else favorites.add(key);
 ui.star.textContent=favorites.has(key)?'★':'☆';
 try{localStorage.extdStars=JSON.stringify([...favorites])}catch{ui.status.textContent='Избранное доступно до закрытия страницы'}
 draw();
};
ui.copy.onclick=async()=>{
 if(!current)return;
 try{await navigator.clipboard.writeText(current.path);ui.copy.textContent='Скопировано'}catch{window.prompt('Скопируйте путь',current.path)}
};


load();
