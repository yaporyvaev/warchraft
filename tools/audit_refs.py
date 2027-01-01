from map import *
import struct,re,collections
archive(root/'LegionTDx20_Winter_MM.w3x')
known=set(read('(listfile)').decode().lower().splitlines())|set(Path('tools/extra.txt').read_text().splitlines())
drop=set(Path('tools/exclude.txt').read_text().splitlines())
j=Path('source/scripts/war3map.j').read_text(encoding='utf8')
txt=b'\n'.join(p.read_bytes() for p in Path('source').rglob('*') if p.is_file() and p.suffix.lower() in ('.j','.slk','.txt','.w3d','.w3a','.w3b','.w3i','.wts'))
refs=set()
for v in re.findall(rb'[a-zA-Z0-9_ .\\()!\x27-]{1,250}\.(?:blp|mdl|mdx|tga|mp3)',txt,re.I):
 n=v.decode().replace('\\\\','\\').lower().removesuffix('.mdl')
 if v.lower().endswith(b'.mdl'):n+='.mdx'
 refs.add(n)
for n in known-drop:
 if not n.endswith('.mdx'):continue
 b=read(n)
 if not b:print('Missing model',n);continue
 i=4
 while i+8<=len(b):
  tag,sz=struct.unpack_from('<4sI',b,i);i+=8
  if tag==b'TEXS':
   for k in range(i,i+sz,268):
    t=b[k+4:k+264].split(b'\0')[0].decode(errors='ignore').lower()
    if t:refs.add(t)
  i+=sz
for k in range(1,101):refs.add('war3mapimported\\spell%d.blp'%k)
for n in list(refs):
 if n.endswith('.mdx'):refs.add(n[:-4]+'_portrait.mdx')
 if n.startswith('replaceabletextures\\commandbuttons\\'):refs.add(n.replace('commandbuttons\\','commandbuttonsdisabled\\dis'))
print('references to excluded:',refs&drop)
print('extra matches:',[(n,len(b)) for n in refs-known if not n.startswith('file000') and (b:=read(n))])
print('All retained model dependencies checked',len(refs))
for key in ('NNE','NXE','PPE','ARX','FHE','B4X','UpdateGameTime','FOX','W3E'):
 b=re.search(r'^function '+key+r' takes .*?^endfunction',j,re.S|re.M)[0]
 print(key,'unit spawns',b.count('CreateUnit('),'enum',b.count('GroupEnumUnitsInRect('),'calls',b.count('call '))
close()
