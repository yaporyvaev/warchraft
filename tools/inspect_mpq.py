from map import *
import struct,collections
archive(root/'tools/packed-test.w3x')
dll.SFileFindFirstFile.restype=c.c_void_p
b=c.create_string_buffer(2048)
q=c.c_void_p(dll.SFileFindFirstFile(h,b'*',b,None))
r=[]
while q.value:
 n=b.value.decode(errors='replace')
 sz=struct.unpack_from('<6I',b,272)
 r.append((sz[4],n,sz[2]))
 if not dll.SFileFindNextFile(q,b):break
print(len(r),sum(x[0] for x in r),sorted(r,reverse=True)[:6])
print([(n,v,t) for v,n,t in r if n.startswith('File')][:35])
close()
