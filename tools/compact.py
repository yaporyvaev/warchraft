from map import *
from hashlib import sha256
import struct
base=root/'LegionTDx20_Winter_MM.w3x'
use_previous=not base.exists()
if use_previous:base=root/'archive/ExTD-pre-lobby/ExTD v0.1.w3x'
target=root/'ExTD v0.1.w3x'
from uuid import uuid4
staging=root/'tools'/('stage-'+uuid4().hex+'.w3x')
drop=set((root/'tools/exclude.txt').read_text(encoding='utf8').splitlines())
assert not staging.exists()
if '--release' in sys.argv:assert not target.exists()
archive(base)
names=read('(listfile)').decode().splitlines()
if not use_previous:names+=(root/'tools/extra.txt').read_text().splitlines()
expected={}
items={}
for n in names:
 b=read(n)
 if b is None:
  assert n.lower()==r'replaceabletextures\selection\selectioncirclemed.blp',n
  continue
 if n.lower() in drop:continue
 p=root/'source'/n
 if n.lower()=='war3map.imp':p=root/'tools/compact.imp'
 if n.lower()=='war3mapmap.blp':p=root/'tools/minimap.blp'
 new=p.read_bytes()
 if new!=b:print('Updated',n)
 items[n]=p
 expected[n]=sha256(new).digest()
close()
if not use_previous:assert set(n.lower() for n in names)>=drop
with base.open('rb') as original:
 header=original.read(512)
end=header.index(0,8)
assert struct.unpack_from('<I',header,end+5)[0]==(4 if use_previous else 8)
map_name=(root/'source/war3map.w3i').read_bytes()[12:].split(b'\0',1)[0]
assert map_name==b'ExTD v0.1'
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
else:print(staging)
