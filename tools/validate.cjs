const fs=require('node:fs'),assert=require('node:assert/strict')
const wc=require('./package/dist/war3-model.browser.js')
const read=n=>Uint8Array.from(fs.readFileSync('source/Winter/'+n)).buffer
const tex=wc.decodeBLP(read('Festive.blp'))
const pixels=wc.getBLPImageData(tex,0).data
assert.equal(new Set(new Uint32Array(pixels.buffer)).size,16)
for(const n of fs.readdirSync('source/Winter').filter(n=>n.endsWith('.mdx'))){
 const m=wc.parseMDX(read(n))
 if(n==='Twilight.mdx'){
   assert.equal(m.Lights.length,1)
   assert.equal(m.Lights[0].LightType,1)
   assert.equal(m.Lights[0].Color.Keys.length,6)
   assert.equal(m.Lights[0].AmbColor.Keys.length,6)
   continue
 }
 const actor=['Grinch.mdx','Parcel.mdx'].includes(n)
 assert.equal(m.Textures[0].Image,actor?'Winter\\Coat.blp':'Winter\\Festive.blp')
 if(actor){
   assert.equal(m.Version,800)
   assert.equal(m.PivotPoints.length,m.Nodes.length)
   for(const g of m.Geosets){
     assert.equal(g.Anims.length,m.Sequences.length)
     assert(g.VertexGroup.every(i=>i<g.Groups.length))
     for(const ids of g.Groups)assert(ids.every(i=>i<m.Bones.length))
   }
   for(const b of m.Bones){
     for(const k of b.Rotation?.Keys||[])assert(Math.abs(Math.hypot(...k.Vector)-1)<1e-5)
   }
   if(n==='Grinch.mdx'){
     assert.equal(m.Attachments.length,6)
     assert.equal(m.CollisionShapes.length,1)
     assert.equal(m.Cameras.length,1)
     for(const form of ['',' Alternate'])for(const action of ['Stand','Walk','Attack','Death','Dissipate','Portrait','Morph']){
       const q=m.Sequences.find(x=>x.Name===action+form)
       assert(q && q.Interval[1]>q.Interval[0])
       for(const bone of m.Bones)assert((bone.Rotation||bone.Scaling).Keys.some(k=>k.Frame===q.Interval[0]))
     }
   }
 }
 for(const t of m.Textures){
   assert(t.Image.startsWith('Winter\\'))
   const img=wc.getBLPImageData(wc.decodeBLP(read(t.Image.slice(7))),0)
   assert.equal(img.data.length,64*64*4)
 }
 for(const mat of m.Materials)for(const l of mat.Layers)assert(m.Textures[l.TextureID])
 if(n.endsWith('Lodge.mdx')){
   assert.equal(m.ParticleEmitters2.length,1)
   assert.equal(m.Textures[m.ParticleEmitters2[0].TextureID].Image,'Winter\\Mist.blp')
 }
 assert.equal(m.Sequences[0].Name,'Stand')
 for(const g of m.Geosets){
   assert(m.Materials[g.MaterialID])
   assert(g.Normals.every(Number.isFinite))
   assert.equal(g.Normals.length,g.Vertices.length)
   assert.equal(g.TVertices[0].length,g.Vertices.length/3*2)
   assert(g.Faces.every(i=>i<g.Vertices.length/3))
   assert(g.Vertices.every(Number.isFinite))
   assert(g.TVertices[0].every(v=>v>=0&&v<=1))
 }
 console.log(n,'OK')
}
