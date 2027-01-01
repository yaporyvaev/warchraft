from map import *
import re
archive(src)
names={n.lower() for n in read('(listfile)').decode().splitlines()}
candidates=set((root/'tools/extra.txt').read_text().splitlines())
for n in names:
 b=read(n)
 if not b:continue
 if n.endswith(('.txt','.slk','.j','.w3a','.w3d','.w3b','.mdx','.imp')):
  for t in re.findall(rb'[ -~]{1,260}?\.(?:mdx|mdl|blp|tga)',b,re.I):
   k=t.decode().lower().replace('.mdl','.mdx').replace('\\\\','\\')
   k=re.split(r'["=,;|()]',k)[-1].strip()
   if k.endswith(('.mdx','.blp','.tga')):candidates.add(k)
  if n.endswith(('.txt','.slk')):
   for k in re.findall(rb'(?:custom_)?[a-zA-Z0-9]{4}',b):
    if k.startswith(b'custom_'):candidates.add('war3mapimported\\'+k.decode().lower()+'.blp')
  for t in re.findall(rb'C;X3;K"([^"]+)"',b):
   candidates.add(t.decode(errors='ignore').lower().removesuffix('.mdl')+'.mdx')
for k in range(1,101):candidates.add('war3mapimported\\spell%d.blp'%k)
for k in list(candidates|names):
 if k.endswith('.mdx'):candidates.add(k[:-4]+'_portrait.mdx')
 if k.startswith('replaceabletextures\\commandbuttons\\'):
  candidates.add(k.replace('commandbuttons\\','commandbuttonsdisabled\\dis'))
found=[]
for n in candidates-names:
 if not re.match(r'^[a-z0-9_() \\.!\x27-]+$',n) or n.startswith(('file000','\\','.')) or '..' in n:continue
 b=read(n)
 if not b:continue
 p=root/'source'/n
 if not p.exists():
  p.parent.mkdir(parents=True,exist_ok=True)
  p.write_bytes(b)
 found.append(n)
close()
print(len(found),sorted(found))
Path('tools/extra.txt').write_text('\n'.join(sorted(found))+'\n')
