from map import *
d=root/'tools/classic'
d.mkdir(exist_ok=True)
for p in Path('D:/Warcraft 3').glob('*.mpq'):
 archive(p)
 for name in ['common.j','Blizzard.j']:
  b=read('Scripts\\'+name) or read(name)
  if b:
   print(p.name,name,len(b))
   (d/(p.stem+'-'+name)).write_bytes(b)
 close()
for name in ['Winter_MM','Winter_Compact','Winter_2v2_Auto']:
 archive(root/('LegionTDx20_'+name+'.w3x'))
 (d/(name+'.j')).write_bytes(read('scripts\\war3map.j'))
 print(name, len(read('war3map.w3i')),read('war3map.w3i')[-14:])
 close()
