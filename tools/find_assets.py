from map import *
import re
archive(src)
names=set(n.lower() for n in read('(listfile)').decode().splitlines())
imp=read('war3map.imp')[8:].split(b'\0')
candidates=set()
for b in imp:
 if not b:continue
 n=b[1:].decode().lower()
 candidates.update([n,'war3mapimported\\'+n])
for n in names:
 b=read(n)
 if not b:continue
 if n.endswith('.mdx'):candidates.update(t.decode(errors='ignore').lower() for t in re.findall(rb'[ -~]{1,250}\.blp',b,re.I))
 if n.endswith(('.slk','.txt','.j')):
  candidates.update(t.decode(errors='ignore').lower().replace('.mdl','.mdx').replace('\\\\','\\') for t in re.findall(rb'[a-zA-Z0-9_\\ .()\-]+\.(?:md[lx]|blp)',b,re.I))
found={n:len(b) for n in candidates-names if (b:=read(n))}
print(found)
print('extra imports',[(b[0],b[1:]) for b in imp if b and b[1:].decode().lower() not in names][:16])
def good(n):return not re.match(r'^file\d{8}\.',n)
found={n:v for n,v in found.items() if good(n)}
for _ in range(3):
 for n in list(found):
  if not n.endswith('.mdx'):continue
  for t in re.findall(rb'[ -~]{1,250}\.blp',read(n),re.I):
   k=t.decode().lower()
   if k not in names and (b:=read(k)):found[k]=len(b)
print('Known',len(found),sorted(found))
Path('tools/extra.txt').write_text('\n'.join(sorted(found))+'\n')
close()
