// Run from the project root. Only texture, preview and start markers are written.
const fs=require('node:fs'),w=require('./package/dist/war3-model.browser.js'),assert=require('node:assert/strict')
const read=ext=>fs.readFileSync('source/war3map.'+ext)
const t=read('w3e'),p=read('wpm'),d=read('doo'),info=read('w3i')
assert.equal(t.readInt32LE(69),129);assert.equal(p.readInt32LE(8),512)
const color=h=>[0,2,4].map(i=>parseInt(h.slice(i,i+2),16))
const mix=(a,b,k)=>a.map((v,i)=>Math.round(v+(b[i]-v)*k))
const palette=[[0,0,0]]
const shade=(hex,delta=0)=>color(hex).map(v=>Math.max(0,Math.min(255,v+delta)))
// 128 x 106 playable tiles centred in the square minimap.
const grid=Array.from({length:256},()=>Array(256).fill(null))
for(let y=22;y<234;y++)for(let x=0;x<256;x++){
 const wy=10368-64*y-32,wx=Math.abs(64*x-8192+32),a=Math.abs(wx-4544)
 const k=85+7*((129-(y>>1))*129+(x>>1)),tile=t[k+4]&15,level=t[k+6]&15
 const q=p[16+(515-2*y)*512+2*x],blocked=!!(q&2)
 let c
 if(wy>=6656)c=tile===8?'c6e7ef':'1e384f'
 else if(wy>=-960&&wx>=1152){
  if(blocked)c=level===2?'36546b':(['67869a','829fb0','54768b'][tile===0?1:tile===1?2:0])
  else if(a>1300)c='b8a88a'
  else if(wy>=5184)c='82b5c7'
  else if(wy>=2944)c='c4e0ea'
  else c=tile===2?'c4dbe6':'99c7d9'
 }else if(level===0||q&32)c='163453'
 else if(blocked)c='38576c'
 else if(wx<1088)c=wy>0&&wy<5500?(wy>2225&&wy<3125?'7da5bb':'a3cddd'):'688da4'
 else c='b1cdda'
 const noise=wy>=6656?0:((x*13+y*7+x*y)%7)-3
 grid[y][x]={rgb:shade(c,noise),blocked,level}
}
let rgba=Buffer.alloc(256*256*4,255)
function paint(x,y,c){
 if(x>=0&&y>=22&&x<256&&y<234)rgba.set(c,(y*256+x)*4)
}
for(let y=0;y<256;y++)for(let x=0;x<256;x++){
 let g=grid[y][x],c=g?g.rgb:palette[0]
 if(g&&y>=58){
  const adj=[grid[y-1][x],grid[y+1][x],grid[y][x-1],grid[y][x+1]]
  if(g.blocked&&adj.some(h=>h&&!h.blocked))c=color('243f54')
  else if(!g.blocked&&adj.some(h=>h?.blocked))c=mix(c,color('f1faff'),.43)
 }
 rgba.set(c,4*(256*y+x))
}
const mx=x=>Math.floor((8192+x)/64),my=y=>Math.ceil((10368-y)/64)
const trees=[]
for(let i=16;i<d.length-8;i+=50){
 const id=d.toString('ascii',i,i+4)
 if(!['LTlt','YTpc'].includes(id))continue
 trees.push([mx(d.readFloatLE(i+8)),my(d.readFloatLE(i+12)),id==='LTlt'])
}
for(const [x,y,wood] of trees.sort((a,b)=>a[1]-b[1])){
 const r=wood?2:1
 for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++)
  if(dx*dx+dy*dy<=r*r+1)paint(x+dx,y+dy,color(wood?(dy<0?'297454':'104336'):(dy<0?'365f69':'1b4051')))
}
assert.equal(trees.filter(v=>v[2]).length,32)
for(const x of [-6720,-2368,2368,6720]){
 const u=mx(x),v=my(4300)
 for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++)
  paint(u+i,v+j,color(Math.max(Math.abs(i),Math.abs(j))===3?'644e38':'e6c686'))
}
const mmp=Buffer.alloc(8+6*16)
mmp.writeUInt32LE(6,4)
const colors=[4294902531,0,4280084153,0,4294966273,0,4280336384,0,4287993495,4286496753]
let pos=info.indexOf('Player 1')-16
assert.equal(info.readInt32LE(pos-4),8)
for(let i=0,slot=0;slot<8;slot++){
 const pid=info.readInt32LE(pos)
 pos=info.indexOf(0,pos+16)+1
 const x=mx(info.readFloatLE(pos)),y=my(info.readFloatLE(pos+4))
 pos+=16
 if(pid===3||pid===7)continue
 assert(colors[pid]&&x>=0&&x<256&&y>=0&&y<256)
 ;[2,x,y,colors[pid]].forEach((v,k)=>mmp.writeUInt32LE(v,8+16*i+4*k))
 i++
}
const zlib=require('node:zlib')
function png(rgba,n){
 const u=x=>{let b=Buffer.alloc(4);b.writeUInt32BE(x>>>0);return b}
 const chunk=(tag,d)=>{let b=Buffer.concat([Buffer.from(tag),d]);return Buffer.concat([u(d.length),b,u(zlib.crc32(b))])}
 const raw=Buffer.concat(Array.from({length:n},(_,i)=>Buffer.concat([Buffer.from([0]),Buffer.from(rgba.slice(i*n*4,(i+1)*n*4))])))
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([u(n),u(n),Buffer.from([8,6,0,0,0])])),chunk('IDAT',zlib.deflateSync(raw)),chunk('IEND',Buffer.alloc(0))])
}
const header=Buffer.alloc(1180)
header.write('BLP1')
;[1,8,256,256,4,1].forEach((v,i)=>header.writeUInt32LE(v,4+4*i))
const levels=[header],cache=new Map()
let offset=1180
function index(r,g,b){
 const key=(r<<16)|(g<<8)|b
 if(cache.has(key))return cache.get(key)
 let best=0,dist=Infinity
 palette.forEach(([a,e,f],i)=>{
  const z=(r-a)**2+(g-e)**2+(b-f)**2
  if(z<dist){best=i;dist=z}
 })
 if(dist>48&&palette.length<256)best=palette.push([r,g,b])-1
 cache.set(key,best)
 return best
}
for(let n=256,l=0;n>=1;n/=2,l++){
 const pix=Buffer.alloc(n*n*2,255)
 for(let i=0;i<n*n;i++)pix[i]=index(rgba[4*i],rgba[4*i+1],rgba[4*i+2])
 header.writeUInt32LE(offset,28+l*4);header.writeUInt32LE(pix.length,92+l*4)
 levels.push(pix);offset+=pix.length
 if(n===1)break
 const next=new Uint8ClampedArray(n*n)
 for(let y=0;y<n;y+=2)for(let x=0;x<n;x+=2)for(let c=0;c<3;c++){
  const k=4*(y*n+x)+c
  next[y*n+x*2+c]=(rgba[k]+rgba[k+4]+rgba[k+n*4]+rgba[k+n*4+4])/4
 }
 rgba=next
}
palette.forEach(([r,g,b],i)=>header.set([b,g,r],156+4*i))
const data=Buffer.concat(levels),out=w.decodeBLP(Uint8Array.from(data).buffer)
for(let i=0;i<9;i++){
 const pixels=w.getBLPImageData(out,i).data
 assert.equal(pixels.length,4*(256>>i)**2)
 assert(pixels.every((v,k)=>k%4!==3||v===255))
}
fs.writeFileSync('tools/minimap.png',png(w.getBLPImageData(out,0).data,256))
fs.writeFileSync('tools/minimap.blp',data)
fs.writeFileSync('source/war3mapMap.blp',data)
fs.writeFileSync('source/war3map.mmp',mmp)

