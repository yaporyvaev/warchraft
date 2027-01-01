import re,json,collections
from map import root,archive,read,close,dll,check,h,shutil
original=root/'ExTD v0.1.w3x'
target=root/'ExTD v0.1 Tips.w3x'
assert not target.exists()
units={u['tower']['id']:u for u in json.loads((root/'balance/atlas.json').read_text('utf8'))['units'] if u['fighter']}
defense=dict(normal='Fortified',large='Heavy',small='Light',none='Unarmored',medium='Medium',hero='Hero')
changes=[]
files={}
archive(original)
for part in ['Unit','Ability']:
 p=root/'source/Units'/('Campaign'+part+'Strings.txt')
 name=str(p.relative_to(root/'source'))
 assert read(name)==p.read_bytes()
 lines=p.read_bytes().decode().splitlines(True)
 for i,line in enumerate(lines):
  if line.startswith('['):k=line[1:5]
  if not line.startswith('Ubertip='):continue
  old=line
  if part=='Unit' and k in units:
   u=units[k]
   line=line.replace('Damage: |cffccccccDamage: ','Damage: ')
   values={'Damage':'%d-%d'%(u['low'],u['high']),'Speed':u['interval'],'Range':u['distance'],'Hit Points':u['hp'],'Armor':u['armor'],'Attack Type':u['attack'].title(),'Defense Type':defense[u['defense']],'Regen hp':float(u['fighter']['stats']['regenHP'])}
   for field,v in values.items():
    m=re.search(re.escape(field)+r': *(?:(?:\|r|\|c[\da-f]{8}) *)*([A-Za-z]+|[+-]?\d+(?:\.\d+)?(?:-\d+)?)',line,re.I)
    if not m:continue
    a=m[1]
    if isinstance(v,str):
     if a==v or (a=='Fort' and v=='Fortified'):continue
    else:
     if float(a)==v:continue
     v=('%+g' if a.startswith('+') else '%g')%v
    changes.append((k,field,a,v))
    line=line[:m.start(1)]+v+line[m.end(1):]
  if part=='Ability' and k in ['A08M','A35J','A34J','A07G','A11G','A12G']:
   line=line.replace('150%','200%').replace('125%','200%').replace('Confuses the enemy by creating an illusion, illusion deal','Creates 2 illusions that deal').replace('creating 2 illusion, illusion deal','creating 2 illusions that deal').replace('creating 1 illusion, illusion deal','creating 1 illusion that deals').replace('and take 200%','and takes 200%' if k in ['A11G','A12G'] else 'and take 200%').replace('Создавает','Создаёт')
   assert '200%' in line
  lines[i]=line
  if line!=old and k not in [r[0] for r in changes]:changes.append((k,part,'text','updated'))
 files[name]=(p,''.join(lines).encode())
close()
print(collections.Counter(r[1] for r in changes),len(set(r[0] for r in changes)))
print([r for r in changes if r[1] in ('Regen hp','Attack Type','Defense Type')])
if __name__=='__main__' and '--apply' in __import__('sys').argv:
 for p,b in files.values():p.write_bytes(b)
 shutil.copyfile(original,target)
 archive(target,True)
 for n,(p,b) in files.items():check(dll.SFileAddFileEx(h,str(p),n.encode(),0x80000200,2,2))
 close()
 archive(original)
 content={n:read(n) for n in read('(listfile)').decode().splitlines()}
 close()
 archive(target)
 assert set(content)==set(read('(listfile)').decode().splitlines())
 changed={n for n,b in content.items() if read(n)!=b}
 assert {n.lower() for n in changed}=={n.lower() for n in files}
 for n,(p,b) in files.items():assert read(n)==b
 close()
 assert original.read_bytes()[:512]==target.read_bytes()[:512]
 print(len(content),changed)
