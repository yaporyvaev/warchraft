'use strict';
const byId=id=>document.getElementById(id);
const base='https://www.hiveworkshop.com/threads/';
const key='extd.hive.v1', rows=new Map(), favorites=new Set();
const categories={'Все разделы':'','Бойцы':'Unit','Герои':'Hero','Здания':'Building','Декорации':'Doodad','Эффекты':'Effect','Снаряды':'Missile','Без тегов':'-'};
for(const [name,value] of Object.entries(categories))byId('group').add(new Option(name,value));
let only=false,page=0;
function parse(url){
 try{
  const u=new URL(url,'https://www.hiveworkshop.com/');
  if(!['www.hiveworkshop.com','hiveworkshop.com'].includes(u.hostname)||!/^https?:$/.test(u.protocol))return;
  const m=u.pathname.match(/^\/threads\/((?:[\w%.-]+\.)?(\d+))(?:\/|$)/i);
  if(m)return {slug:m[1],id:m[2]};
 }catch{}
}
function insert(data,overwrite=false){
 if(!Array.isArray(data)||typeof data[1]!=='string')return;
 const match=parse(base+data[1]+'/');
 if(!match||(!overwrite&&rows.has(match.id)))return;
 const clean=i=>typeof data[i]==='string'?data[i].trim().slice(0,240):'';
 const title=clean(0)||match.slug.replace(/\.\d+$/,'').replaceAll('-',' ');
 rows.set(match.id,[title,match.slug,clean(2),clean(3),clean(4)]);
}
function merge(data){
 if(!Array.isArray(data?.models))throw Error('Неверный формат');
 data.models.forEach(r=>insert(r,true));
 if(Array.isArray(data.favorites))for(const id of data.favorites)if(rows.has(id))favorites.add(id);
}
function json(){return JSON.stringify({models:[...rows.values()],favorites:[...favorites]})}
function persist(msg=''){
 try{localStorage.setItem(key,json())}catch{msg+=' Сохранение недоступно. Скачайте JSON перед закрытием.'}
 byId('note').textContent=msg;
}
hiveSeed.forEach(r=>insert(r));
try{if(localStorage.getItem(key))merge(JSON.parse(localStorage.getItem(key)))}catch{byId('note').textContent='Локальную коллекцию прочитать не удалось.'}
function node(tag,text,cls=''){
 const e=document.createElement(tag);e.className=cls;e.textContent=text;return e;
}
function draw(){
 const terms=byId('query').value.toLowerCase().trim().split(/\s+/);
 const group=byId('group').value;
 const found=[...rows].filter(([id,r])=>(!only||favorites.has(id))&&(group==='-'?!r[3]:r[3].includes(group))&&terms.every(t=>r.join(' ').toLowerCase().includes(t)));
 const pages=Math.max(1,Math.ceil(found.length/24));
 page=Math.min(page,pages-1);
 byId('count').textContent='Найдено '+found.length+' из '+rows.size+'  ·  ★ '+favorites.size;
 byId('stars').classList.toggle('selected',only);
 byId('back').disabled=page===0;byId('forward').disabled=page+1>=pages;
 byId('number').textContent=(page+1)+' / '+pages;
 const list=byId('list');list.replaceChildren();
 for(const [id,[title,slug,author,tags,size]] of found.slice(page*24,page*24+24)){
  const card=node('div','','entry'),head=node('div','','line'),foot=node('footer','');
  const star=node('button',favorites.has(id)?'★':'☆');
  star.title='Избранное';
  star.onclick=()=>{if(favorites.has(id))favorites.delete(id);else favorites.add(id);persist();draw()};
  head.append(node('small','#'+id+'  '+size),star);
  const a=node('a','Открыть на Hive ↗');
  a.href=base+slug+'/';a.target='_blank';a.rel='noopener noreferrer';
  const edit=node('button','Изменить');
  edit.onclick=()=>{
   const r=rows.get(id);
   const name=prompt('Название',title);
   if(!name?.trim())return;
   r[0]=name.trim().slice(0,240);
   r[2]=(prompt('Автор',author)??author).slice(0,240);
   r[3]=(prompt('Теги через запятую, например Unit, Human',tags)??tags).slice(0,240);
   persist();draw();
  };
  foot.append(a,edit);
  card.append(head,node('h2',title),node('div',author),node('p',tags),foot);
  list.append(card);
 }
}
function reset(){page=0;draw()}
byId('query').oninput=byId('group').onchange=reset;
byId('stars').onclick=()=>{only=!only;reset()};
byId('back').onclick=()=>{page--;draw();scrollTo(0,0)};
byId('forward').onclick=()=>{page++;draw();scrollTo(0,0)};
byId('links').onpaste=e=>{
 const html=e.clipboardData.getData('text/html');
 if(!html)return;
 const t=document.createElement('template');t.innerHTML=html;
 const links=new Map();
 for(const el of t.content.querySelectorAll('a[href]')){
  const m=parse(el.getAttribute('href'));
  if(!m||links.has(m.id))continue;
  const label=el.textContent.replace(/\s+/g,' ').trim();
  if(label)links.set(m.id,base+m.slug+'/ '+label);
 }
 if(links.size){
  e.preventDefault();
  e.target.setRangeText([...links.values()].join('\n')+'\n',e.target.selectionStart,e.target.selectionEnd,'end');
 }
};
function finish(before){
 only=false;byId('group').value=byId('query').value='';
 persist('Добавлено записей — '+(rows.size-before)+'. Повторы пропущены.');
 reset();
}
byId('save').onclick=()=>{
 const before=rows.size;
 for(const line of byId('links').value.split('\n')){
  const urls=line.match(/https?:\/\/[^\s<>]+/gi)||[];
  for(const url of urls){
   const m=parse(url);
   if(m)insert([urls.length===1?line.replace(url,'').trim():'',m.slug]);
  }
 }
 if(rows.size>before)byId('links').value='';
 finish(before);
};
byId('out').onclick=()=>{
 const a=node('a','');a.download='ExTD-Hive.json';
 a.href=URL.createObjectURL(new Blob([json()],{type:'application/json'}));
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000);
};
byId('upload').onchange=async e=>{
 const before=rows.size;
 try{merge(JSON.parse(await e.target.files[0].text()));finish(before)}
 catch{byId('note').textContent='Нужен JSON из коллекции Hive.'}
 e.target.value='';
};
draw();
