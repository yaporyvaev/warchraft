"""Reproducible Next overlay. The tracked classic sources and MPQ are read only."""
import argparse, importlib, os, re, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
from hashlib import sha256
from datetime import datetime
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from map import archive, close, read, root, dll, check, c, h

name = 'ExTD Next v0.10'
classic = root/'ExTD v0.8.w3x'
target = root/(name+'.w3x')
build = root/'build/next'
src = build/'source'

def baseline():
    digest=sha256(classic.read_bytes()).hexdigest()
    import json
    for folder in ('balance','balance/heroes','balance/sends'):
        data=json.loads((root/folder/'atlas.json').read_text(encoding='utf8'))
        assert data['sha256']==digest and data['version']==classic.stem,folder
    archive(classic)
    try:
        paths=read('(listfile)').decode().splitlines()
        for key in paths:
            p=root/'source'/key.replace('\\','/')
            if key.lower()=='war3map.imp':p=root/'tools/compact.imp'
            assert p.read_bytes()==read(key),('classic differs from source',key)
    finally:close()
    return paths

def compile_jass():
    program=os.getenv('PJASS') or shutil.which('pjass') or str(here.parent/'pjass.exe')
    def parse(script):
        cmd=[program,'tools/common.clean.j','tools/Blizzard.clean.j',
             '+checkstringlength','+checklongnames','+checkstringhash',
             '+nomodulooperator','+filter',str(script)]
        result=subprocess.run(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        output=result.stdout.decode('utf8','replace')
        if result.returncode or 'Parse successful' not in output:
            raise RuntimeError(output[:4000])
        return output
    original=parse(root/'source/scripts/war3map.j')
    new=parse(src/'scripts/war3map.j')
    assert re.findall(r'\d+ errors ignored',original)==re.findall(r'\d+ errors ignored',new)
    (build/'pjass.log').write_text(original+new,encoding='utf8')
    print(new)
    j=(src/'scripts/war3map.j').read_text(encoding='utf8')
    arrays=set(re.findall(r'(?m)^\w+ array (\w+)',j.split('endglobals')[0]))
    for fn,body in re.findall(r'(?ms)^function ((?:NX|NHx|NCx|NFx)\w+) takes (.*?)^endfunction',j):
        assert not arrays.intersection(re.findall(r'\b(?:integer|real|unit|boolean|string|player|group|timer|trigger|effect)\s+(\w+)',body)),fn

def pack(paths,path):
    header=classic.read_bytes()[:512]
    end=header.index(0,8)
    assert header[8:end]==classic.stem.encode()
    header=(header[:8]+name.encode()+header[end:end+9]).ljust(512,b'\0')
    path.write_bytes(header)
    check(dll.SFileCreateArchive(str(path),0x00100000,1024,c.byref(h)))
    changes=[]
    try:
        for key in paths:
            f=src/key.replace('\\','/')
            if key.lower()!='war3map.imp' and f.read_bytes()!=(root/'source'/f.relative_to(src)).read_bytes():changes.append(key)
            check(dll.SFileAddFileEx(h,str(f),key.encode(),0x200,2,2))
    finally:close()
    assert path.read_bytes()[:516]==header+b'MPQ\x1a'
    archive(path)
    try:
        assert set(read('(listfile)').decode().splitlines())==set(paths)
        for key in paths:
            assert read(key)==(src/key.replace('\\','/')).read_bytes(),key
        assert read('war3map.w3i')[12:].split(b'\0')[0]==name.encode()
        assert ('call SetMapName("'+name+'")').encode() in read('scripts\\war3map.j')
        for key in ('war3map.w3e','war3map.wpm','war3map.doo','war3map.mmp','war3mapMap.blp','war3map.imp'):
            assert key not in changes
    finally:close()
    print('Verified',len(paths),'files, changed',changes)
    print(path.stat().st_size,sha256(path.read_bytes()).hexdigest())

def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--release',action='store_true')
    args=parser.parse_args()
    paths=baseline()
    build.mkdir(parents=True,exist_ok=True)
    if src.exists():shutil.rmtree(src)
    shutil.copytree(root/'source',src)
    shutil.copyfile(root/'tools/compact.imp',src/'war3map.imp')
    for module in ('fighters','heroes','council','core'):
        importlib.import_module(module).apply(src)
    subprocess.run([sys.executable,str(here/'test_lobby.py'),str(src/'scripts/war3map.j'),name],check=True,cwd=root)
    compile_jass()
    subprocess.run([sys.executable,str(here/"test_reports.py"),str(src/"scripts/war3map.j")],check=True,cwd=root)
    subprocess.run([sys.executable,str(here/'test_winter.py')],check=True,cwd=root)
    with tempfile.TemporaryDirectory(dir=build) as temp:
        path=Path(temp)/target.name
        pack(paths,path)
        subprocess.run([sys.executable,'tools/atlas.py','--next',str(path)],check=True,cwd=root)
        subprocess.run([sys.executable,str(here/'verify.py'),str(path)],check=True,cwd=root)
        if args.release:
            if target.exists() and path.read_bytes()!=target.read_bytes():
                saved=root/'archive'/datetime.now().strftime('Next-%Y%m%d-%H%M%S-%f')
                saved.mkdir(parents=True)
                shutil.copy2(target,saved/target.name)
            path.replace(target)
        else:
            path.replace(build/target.name)
if __name__=='__main__':run()
