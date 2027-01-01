from map import *
import hashlib
archive(src)
names=read('(listfile)').decode('utf8').splitlines()
original={}
changes={}
for n in names:
    p=(root/'source'/n).resolve()
    if not p.is_relative_to(root/'source') or ':' in n: raise ValueError(n)
    b=read(n)
    if b is None:
        print('Unavailable',ascii(n))
        continue
    original[n]=hashlib.sha256(b).digest()
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists(): p.write_bytes(b)
    if p.read_bytes()!=b: changes[n]=p
close()
for p in (root/'source/Winter').glob('*'):
    if p.suffix.lower() in ('.mdx','.blp') and p.is_file():
        changes['Winter\\'+p.name]=p
print(len(original),'read',len(changes),'changed')
if '--build' in sys.argv or '--test' in sys.argv:
    test='--test' in sys.argv
    out=root/('roundtrip.w3x' if test else 'LegionTDx20_Winter.w3x')
    if out.exists(): raise FileExistsError(out)
    if test:
        changes={'scripts\\war3map.j':root/'source/scripts/war3map.j'}
    shutil.copyfile(src,out)
    archive(out,True)
    for n,p in changes.items():
        check(dll.SFileAddFileEx(h,str(p),n.encode(),0x80000200,2,2))
        if not test: original[n]=hashlib.sha256(p.read_bytes()).digest()
    close()
    archive(out)
    for n,d in original.items():
        if hashlib.sha256(read(n)).digest()!=d: raise ValueError(n)
    close()
    print('Verified',len(original))
