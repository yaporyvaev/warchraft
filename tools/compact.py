from map import *
from hashlib import sha256
import subprocess
subprocess.run([sys.executable,str(root/"tools/party/sync.py"),"--check"],check=True)
import struct
base=root/'ExTD v0.1.w3x'
target=root/'ExTD v0.6.w3x'
assert sha256(base.read_bytes()).hexdigest()=='218942ab698422f0896c575fc4a17f5f17cec2e2d5a02fafa59a556db28a8e2b'
from uuid import uuid4
staging=root/'tools'/('stage-'+uuid4().hex+'.w3x')
drop=set((root/'tools/exclude.txt').read_text(encoding='utf8').splitlines())
assert not staging.exists()
if '--release' in sys.argv:assert not target.exists()
archive(base)
names=read('(listfile)').decode().splitlines()
winter={'Winter\\'+p.name for p in (root/'source/Winter').iterdir() if p.suffix in ('.blp','.mdx')}
winter.update({r'ReplaceableTextures\CommandButtons\BTNGrinch.blp',r'ReplaceableTextures\CommandButtonsDisabled\DISBTNGrinch.blp'})
assert not drop.intersection(n.lower() for n in winter)
voices={'Party\\'+p.name for p in (root/'source/Party').glob('*.mp3')}
assert not drop.intersection(n.lower() for n in voices)
extra=(winter|voices)-set(names)
names+=sorted(extra)
expected={}
items={}
for n in names:
 b=read(n)
 if b is None and n not in extra:
  assert n.lower()==r'replaceabletextures\selection\selectioncirclemed.blp',n
  continue
 if n.lower() in drop:continue
 p=root/'source'/n.replace('\\','/')
 if n.lower()=='war3map.imp':p=root/'tools/compact.imp'
 if n.lower()=='war3mapmap.blp':p=root/'tools/minimap.blp'
 new=p.read_bytes()
 if new!=b:print('Updated',n)
 items[n]=p
 expected[n]=sha256(new).digest()
close()
assert winter<=items.keys()
with base.open('rb') as original:
 header=original.read(512)
end=header.index(0,8)
assert struct.unpack_from('<I',header,end+5)[0]==6
map_name=(root/'source/war3map.w3i').read_bytes()[12:].split(b'\0',1)[0]
assert map_name==target.stem.encode()
header=(header[:8]+map_name+header[end:end+5]+struct.pack('<I',6)).ljust(512,b'\0')
with staging.open('xb') as temp:temp.write(header)
check(dll.SFileCreateArchive(str(staging),0x00100000,1024,c.byref(h)))
for n,p in items.items():
 check(dll.SFileAddFileEx(h,str(p),n.encode(),0x200,2,2))
close()
archive(staging)
for n,digest in expected.items():assert sha256(read(n)).digest()==digest,n
for n in drop:assert read(n) is None,n
assert set(read('(listfile)').decode().splitlines())==set(items)
for n in ['war3map.w3i','war3map.wts','war3mapSkin.txt','scripts\\war3map.j']:
 b=read(n).lower()
 print(n,[k for k in (b'discord.gg',b'https://',b't.me/',b'bit.ly/') if k in b])
close()
with base.open('rb') as a,staging.open('rb') as b:
 assert header==b.read(512)
 assert b.read(4)==b'MPQ\x1a'
print('Verified',len(expected),'files;',base.stat().st_size,'->',staging.stat().st_size)
if '--release' in sys.argv:staging.rename(target)
else:
 folder=root/'build/classic'
 folder.mkdir(exist_ok=True,parents=True)
 staging.replace(folder/target.name)
 print(folder/target.name)
