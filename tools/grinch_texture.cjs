// Convert the supplied 188 x 268 RGB reference to Warcraft III BLP1.
// Run once with the source PNG path. Only the game textures ship with the map.
const fs=require('node:fs'),zlib=require('node:zlib'),assert=require('node:assert')
const png=fs.readFileSync(process.argv[2]),W=188,H=268,blocks=[]
assert(png.readUInt32BE(16)==W&&png.readUInt32BE(20)==H&&png[24]==8&&png[25]==2&&!png[28])
for(let i=8;i<png.length;i+=12+png.readUInt32BE(i)){
  if(png.toString('ascii',i+4,i+8)=='IDAT')blocks.push(png.subarray(i+8,i+8+png.readUInt32BE(i)))
}
const raw=zlib.inflateSync(Buffer.concat(blocks)),pix=Buffer.alloc(W*H*3)
for(let y=0;y<H;y++){
  const mode=raw[y*(W*3+1)]
  for(let x=0;x<W*3;x++){
    const i=y*W*3+x,a=x>=3?pix[i-3]:0,b=y?pix[i-W*3]:0,c=y&&x>=3?pix[i-W*3-3]:0
    const p=a+b-c,pa=Math.abs(p-a),pb=Math.abs(p-b),pc=Math.abs(p-c)
    const pred=[0,a,b,Math.floor((a+b)/2),pa<=pb&&pa<=pc?a:pb<=pc?b:c][mode]
    pix[i]=pred+raw[i+y+1]
  }
}
// Adaptive palette keeps the eyes and muzzle visible on the small in-game mesh.
const shades=[],indices=[]
for(let y=70;y<114;y++)for(let x=84;x<128;x++){
  const ofs=(y*W+x)*3, rgb=Array.from(pix.subarray(ofs,ofs+3))
  let best=Infinity,index=0
  for(let j=0;j<shades.length;j++){
    const d=rgb.reduce((s,v,k)=>s+(v-shades[j][k])**2,0)
    if(d<best){best=d;index=j}
  }
  if(best>230&&shades.length<256)index=shades.push(rgb)-1
  indices.push(index)
}
for(const disabled of [false,true]){
  const buf=Buffer.alloc(1180+5461)
  buf.write('BLP1')
  ;[1,0,64,64,5,1].forEach((v,i)=>buf.writeUInt32LE(v,4+4*i))
  shades.forEach((s,i)=>s.forEach((v,j)=>buf[156+4*i+2-j]=disabled?v>>1:v))
  let pos=1180
  for(let n=64,l=0;n;n>>=1,l++){
    buf.writeUInt32LE(pos,28+l*4);buf.writeUInt32LE(n*n,92+l*4)
    for(let y=0;y<n;y++)for(let x=0;x<n;x++)
      buf[pos++]=indices[Math.floor(44*(y+.5)/n)*44+Math.floor(44*(x+.5)/n)]
  }
  fs.writeFileSync('source/ReplaceableTextures/CommandButtons'+(disabled?'Disabled/DIS':'/')+'BTNGrinch.blp',buf)
}
