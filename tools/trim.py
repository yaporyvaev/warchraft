from pathlib import Path
src=Path('source')
files={str(p.relative_to(src)).lower():p for p in src.rglob('*') if p.is_file()}
text=b'\n'.join(p.read_bytes().lower().replace(b'\\\\',b'\\') for p in files.values() if p.suffix.lower() not in ('.mdx','.blp','.mp3','.tga','.imp') and p.name!='(listfile)')
def used(n,data):
 return n.encode() in data or (n.endswith('.mdx') and (n[:-1]+'l').encode() in data) or (n[:-4].encode()+b'"') in data
drop=set()
# Keep transitive model references, including implicit portraits.
for n,p in files.items():
 if n.endswith('.mp3'):drop.add(n)
 if n.endswith('.mdx') and not used(n,text) and not used(n.replace('_portrait',''),text):drop.add(n)
while True:
 models=b'\n'.join(p.read_bytes().lower() for n,p in files.items() if n.endswith('.mdx') and n not in drop)
 restore={n for n in drop if n.endswith('.mdx') and (used(n,models) or n.replace('_portrait','') not in drop)}
 if not restore:break
 drop-=restore
data=text+b'\n'+b'\n'.join(p.read_bytes().lower() for n,p in files.items() if n.endswith('.mdx') and n not in drop)
for n in files:
 if n.endswith('.blp') and not used(n,data) and '\\' not in n and n not in ('war3mapmap.blp','grid.blp'):drop.add(n)
 if n in ('drtemablp.blp','sweetblp2.blp',r'replaceabletextures\commandbuttons\ds333.png.blp'):drop.add(n)
 if n.startswith('textures\\slava\\'):drop.add(n)
from collections import Counter
import struct
# Icons and textures explicitly referenced only by discarded custom objects.
prior=b'\n'.join(p.read_bytes().lower().replace(b'\\\\',b'\\') for p in Path('tools/preopt').rglob('*') if p.is_file())
discarded=b'\n'.join(files[n].read_bytes().lower() for n in drop if n.endswith('.mdx'))
for n in files:
 if not n.endswith('.blp') or n.startswith('ui\\'):continue
 if n.startswith('war3mapimported\\') and n.encode() in discarded and n.encode() not in data:drop.add(n)
 if n.startswith('replaceabletextures\\commandbuttons\\') and n.encode() in prior and n.encode() not in data:
  drop.add(n)
  dis=n.replace('commandbuttons\\','commandbuttonsdisabled\\dis')
  if dis in files and dis.encode() not in data:drop.add(dis)
assert all(n in drop for n in ['discordblp.blp','t-bankblp.blp','vudiagblp.blp','qrtelegaltd.blp'])
assert not any(n.startswith('winter\\') for n in drop)
print(Counter(Path(n).suffix for n in drop))
print('kept top:',sorted([(p.stat().st_size,n) for n,p in files.items() if n not in drop and n.endswith('.mdx')],reverse=True)[:8])
def imports(b):
 records=b[8:].split(b'\0')
 assert records.pop()==b'' and len(records)==struct.unpack_from('<I',b,4)[0]
 keep=[]
 for row in records:
  n=row[1:].decode().lower()
  if row[0] in (5,8):n='war3mapimported\\'+n
  if n in files and n not in drop:keep.append(row)
 return b[:4]+struct.pack('<I',len(keep))+b''.join(x+b'\0' for x in keep)
Path('tools/exclude.txt').write_text('\n'.join(sorted(drop)),encoding='utf8')
Path('tools/compact.imp').write_bytes(imports(files['war3map.imp'].read_bytes()))
