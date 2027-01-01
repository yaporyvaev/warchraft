from map import *
import struct
archive(src)
names=read('(listfile)').decode().splitlines()
original={n:read(n) for n in names}
close()
archive(root/'LegionTDx20_Winter.w3x')
changed=[n for n in names if original[n]!=read(n)]
print(changed)
assert len(changed)==5
for n in ('war3map.wpm','war3map.doo','war3map.w3i','war3mapSkin.txt','war3mapMap.blp'):
 assert read(n)==original[n]
assert read('war3map.w3e')[69:]==original['war3map.w3e'][69:]
b=read('war3map.w3b')
i=4
for table in range(2):
 count=struct.unpack_from('<I',b,i)[0]; i+=4
 for j in range(count):
  fields=struct.unpack_from('<I',b,i+8)[0];i+=12
  for k in range(fields):
   t=struct.unpack_from('<I',b,i+4)[0];i+=8
   i=(b.index(0,i)+1 if t==3 else i+4)+4
assert i==len(b)
for p in (root/'source/Winter').iterdir():
 n='Winter\\'+p.name
 assert n.encode() in read('war3map.imp') and read(n)==p.read_bytes()
print('Checked geometry, UI, pathing, imports, trees. Listfile:',len(read('(listfile)').splitlines()))
close()
