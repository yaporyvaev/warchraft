from map import *
import struct,re
archive(root/'tools/packed-test.w3x')
dll.SFileAddListFile(h,str(root/'tools/extra.txt'),0)
dll.SFileFindFirstFile.restype=c.c_void_p
b=c.create_string_buffer(2048)
q=c.c_void_p(dll.SFileFindFirstFile(h,b'*',b,None))
while q.value:
 n=b.value.decode(errors='replace')
 if n.startswith('File'):
  data=read(n)
  print(n,len(data) if data else None, (data[24:94].split(b'\0')[0],re.findall(rb'[ -~]{1,120}\.blp',data)[:4]) if data and n.endswith('mdx') else '')
 if not dll.SFileFindNextFile(q,b):break
close()

