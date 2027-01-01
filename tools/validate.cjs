const fs=require('node:fs'),assert=require('node:assert/strict')
const wc=require('./package/dist/war3-model.browser.js')
const read=n=>Uint8Array.from(fs.readFileSync('source/Winter/'+n)).buffer
const tex=wc.decodeBLP(read('Festive.blp'))
const pixels=wc.getBLPImageData(tex,0).data
assert.equal(new Set(new Uint32Array(pixels.buffer)).size,16)
for(const n of fs.readdirSync('source/Winter').filter(n=>n.endsWith('.mdx'))){
 const m=wc.parseMDX(read(n))
 assert.equal(m.Textures[0].Image,'Winter\\Festive.blp')
 assert.equal(m.Sequences[0].Name,'Stand')
 for(const g of m.Geosets){
   assert.equal(g.Normals.length,g.Vertices.length)
   assert.equal(g.TVertices[0].length,g.Vertices.length/3*2)
   assert(g.Faces.every(i=>i<g.Vertices.length/3))
   assert(g.Vertices.every(Number.isFinite))
   assert(g.TVertices[0].every(v=>v>=0&&v<=1))
 }
 console.log(n,'OK')
}
