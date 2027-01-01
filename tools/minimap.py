from map import *
import hashlib
base=root/'LegionTDx20_Winter.w3x'
dest=root/'LegionTDx20_Winter_MM.w3x'
texture=root/'tools/minimap.blp'
key='war3mapMap.blp'
def contents(path):
    archive(path)
    try:
        return {n:hashlib.sha256(b).digest() for n in read('(listfile)').decode().splitlines() if (b:=read(n)) is not None}
    finally:close()
before=contents(base)
assert not dest.exists()
shutil.copyfile(base,dest)
archive(dest,True)
check(dll.SFileAddFileEx(h,str(texture),key.encode(),0x80000200,2,2))
close()
after=contents(dest)
assert before[key]!=after[key]
before[key]=hashlib.sha256(texture.read_bytes()).digest()
assert before==after
print(len(after),'verified')
