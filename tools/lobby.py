from map import *
d=root/'tools/classic'
for n in ['Winter_MM','Winter_Compact','Winter_2v2_Auto']:
 archive(root/('LegionTDx20_'+n+'.w3x'))
 (d/(n+'.w3i')).write_bytes(read('war3map.w3i'))
 close()
def make(n,base='Winter_Compact',script=None,info=None):
 p=d/(n+'.w3x')
 assert not p.exists()
 shutil.copyfile(root/('LegionTDx20_'+base+'.w3x'),p)
 archive(p,True)
 for key,f in [('scripts\\war3map.j',script),('war3map.w3i',info)]:
  if f:check(dll.SFileAddFileEx(h,str(d/f),key.encode(),0x80000200,2,2))
 close()
if __name__=='__main__':
 make('LTD_A',script='Winter_MM.j')
 make('LTD_B',info='Winter_MM.w3i')
 make('LTD_C',base='Winter_MM',script='Winter_Compact.j')
