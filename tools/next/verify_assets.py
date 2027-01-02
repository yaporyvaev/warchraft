"""Audit Next's new art references in memory. Never unpack or modify an MPQ.

Usage: python tools/next/verify_assets.py [path/to/Next.w3x] [--verbose]
Exit 0 = all found, 1 = missing or malformed, 2 = incomplete (e.g. LFS pointers).
"""
from collections import Counter, defaultdict, deque
from contextlib import contextmanager
from pathlib import Path, PureWindowsPath
import argparse
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import map as mpq

ROOT = mpq.root
DATA = ROOT / 'explorer/data'
CLASSIC = ROOT / 'ExTD v0.8.w3x'
NEXT = 'ExTD Next v0.10.w3x'
ARCHIVES = ('w2.mpq', 'w4.mpq', 'w3.mpq', 'w1.mpq')
GRAPHICS = ('.blp', '.mdl', '.mdx')
mpq.dll.SFileHasFile.restype = mpq.c.c_bool


def clean(raw):
    return re.sub(r'[\\/]+', lambda _: '\\', raw.strip().strip('"')).lstrip('\\')


def canonical(path):
    name = clean(path).lower()
    return name[:-4]+'.mdx' if name.endswith('.mdl') else name


def disabled(path):
    """Both passive and active buttons have disabled states in the same folder."""
    name = PureWindowsPath(clean(path))
    if name.parent.name.lower() in ('commandbuttons','passivebuttons') and name.name.lower().startswith(('btn','pasbtn')):
        return str(name.parent.parent / 'CommandButtonsDisabled' / ('DIS'+name.name))
    return None


def records(text):
    section = None
    for line in text.splitlines():
        if line.startswith('['):
            section = line[1:].split(']',1)[0]
        elif section and '=' in line and not line.startswith('//'):
            field,value=line.split('=',1)
            if 'art' in field.lower() or field.lower() in ('icon','file','model'):
                for path in value.strip('"').split(','):
                    path=clean(path)
                    # Several classic melee forms use ".mdl" as an empty missile.
                    if len(path)>4 and path.lower().endswith(GRAPHICS):
                        yield section+'.'+field, path


def models(text):
    key = None
    for line in text.splitlines():
        if line.startswith('C;X1;Y'):
            key=line.split(';K',1)[1].strip('"')
        elif line.startswith('C;X3;K') and key and key!='unitUIID':
            path=clean(line[7:])
            if not path or path in ('_',',','file','.'):
                continue
            if not path.lower().endswith(('.mdl','.mdx')):
                path+='.mdx'
            yield key+'.file',path


def script_art(text):
    function='globals'
    for line in text.splitlines():
        if line.startswith('function '):
            function=line.split()[1]
        if line.lstrip().startswith('//'):
            continue
        for match in re.finditer(r'"([^"\n]+\.(?:mdx|mdl|blp))"',line,re.I):
            value=clean(match[1])
            if value.lower() not in GRAPHICS and len(value)>4:
                yield function,value


def payload(name):
    data=mpq.read(name)
    if not data:
        raise ValueError(f'No map metadata: {name}')
    return data.decode('utf-8-sig')


def references(archive):
    """Use archive content, including repeated paths on new unit IDs and in new functions."""
    result=set()
    mpq.archive(archive)
    try:
        for location in payload('(listfile)').splitlines():
            norm=location.lower()
            if norm=='units\\unitui.slk':
                parser=models
            elif norm=='scripts\\war3map.j':
                parser=script_art
            elif re.match(r'^units\\[^\\]*(?:ability|unit)(?:func|strings)\.txt$',norm):
                if not mpq.dll.SFileHasFile(mpq.h,location.encode()):
                    continue
                text=mpq.read(location)
                if text:
                    for context,path in records(text.decode('utf-8-sig')):
                        result.add((location,context,path))
                continue
            else:
                continue
            for context,path in parser(payload(location)):
                result.add((location,context,path))
    finally:
        mpq.close()
    return result


def dependencies(data):
    """Read TEXS records and nested PREM model paths only. Ignore all sound events."""
    if data.startswith(b'MDLX'):
        pos=4
        while pos<len(data):
            if len(data)-pos<8:
                raise ValueError('truncated chunk header')
            tag,size=struct.unpack_from('<4sI',data,pos)
            pos+=8
            end=pos+size
            if end>len(data):
                raise ValueError(f'truncated {tag!r} chunk')
            if tag==b'TEXS':
                if size%268:
                    raise ValueError('bad TEXS length')
                for i in range(pos,end,268):
                    path=data[i+4:i+264].split(b'\0',1)[0]
                    if path:
                        yield path.decode('utf-8',errors='replace')
            elif tag==b'PREM':
                # PREM contains a variable-length node, then four floats and a 260-byte path.
                cur=pos
                while cur<end:
                    if end-cur<8:
                        raise ValueError('truncated PREM')
                    length,node=struct.unpack_from('<II',data,cur)
                    start=cur+4+node+16
                    if length<8 or cur+length>end or start+260>cur+length:
                        raise ValueError('bad PREM length')
                    path=data[start:start+260].split(b'\0',1)[0]
                    if path.lower().endswith((b'.mdl',b'.mdx',b'.blp')):
                        yield path.decode('utf-8',errors='replace')
                    cur+=length
            pos=end
    elif re.search(rb'\b(?:Version|Model)\s+',data[:4096]):
        for match in re.finditer(rb'\b(?:Image|Path)\s+"([^"]+\.(?:blp|mdl|mdx))"',data,re.I):
            yield match[1].decode('utf-8',errors='replace')
    else:
        raise ValueError('bad MDX/MDL signature')


@contextmanager
def libraries(paths):
    """Use StormLib's read-only flags and support MPQs without listfiles."""
    opened=[]
    unresolved=[]
    try:
        for path in paths:
            if not path.is_file():
                unresolved.append(path.name+' absent')
                continue
            actual=path
            with path.open('rb') as stream:
                header=stream.read(256)
            if header.startswith(b'version https://git-lfs.github.com/spec/'):
                # git lfs fetch can finish one archive before checkout updates
                # the working tree. Only use completed objects, never partials.
                oid=re.search(rb'oid sha256:([a-f0-9]{64})\s+size (\d+)',header)
                if oid:
                    digest=oid[1].decode('ascii')
                    actual=ROOT/'.git/lfs/objects'/digest[:2]/digest[2:4]/digest
                if not oid or not actual.is_file() or actual.stat().st_size!=int(oid[2]):
                    unresolved.append(path.name+' LFS pointer')
                    continue
            handle=mpq.c.c_void_p()
            if not mpq.dll.SFileOpenArchive(str(actual),0,0x100,mpq.c.byref(handle)):
                unresolved.append(path.name+' unreadable')
                continue
            opened.append((path,handle))
        yield opened,unresolved
    finally:
        for _,handle in opened:
            mpq.check(mpq.dll.SFileCloseArchive(handle))


def lookup(path,opened):
    # A model named *.mdl in object data normally lives as *.mdx in the MPQ.
    name=clean(path)
    options=[name]
    if name.lower().endswith(('.mdl','.mdx')):
        options=[name[:-4]+'.mdx',name[:-4]+'.mdl']
    for archive,handle in opened:
        for key in options:
            if mpq.dll.SFileHasFile(handle,key.encode('utf-8')):
                return archive,handle,key
    return None


def model_data(handle,name):
    previous=mpq.h
    try:
        mpq.h=handle
        return mpq.read(name) or b''
    finally:
        mpq.h=previous


def audit(target, folder=DATA, verbose=False):
    if not target.is_file():
        print('INCOMPLETE · build the Next archive first:',target)
        return 2
    new=references(target)
    prior=references(CLASSIC)
    if not any(loc.lower().endswith('war3map.j') and who.startswith('NX') for loc,who,_ in new):
        raise ValueError('No Next functions found in archive')
    paths={}
    owners=defaultdict(set)
    queue=deque()

    def add(path,owner):
        name=clean(path)
        key=canonical(name)
        if key not in paths:
            paths[key]=name
            queue.append(key)
        owners[key].add(owner)

    # Shared winter models can change geometry or textures without changing JASS paths.
    winter={ref for ref in new if canonical(ref[2]).startswith('winter\\')}
    winter.update(ref for ref in new if canonical(ref[2]).endswith('btngrinch.blp'))
    for location,context,path in sorted((new-prior)|winter):
        add(path,context)
        off=disabled(path)
        if off:
            add(off,context+' [disabled]')
    count=len(paths)
    if count==0:
        raise ValueError('No new assets detected')
    missing=set()
    malformed={}
    found=Counter()
    with libraries([target,*(folder/n for n in ARCHIVES)]) as (opened,unresolved):
        while queue:
            key=queue.popleft()
            result=lookup(paths[key],opened)
            if not result:
                missing.add(key)
                continue
            origin,handle,real=result
            found[origin.name]+=1
            if verbose:
                print(f'OK {origin.name} | {real}')
            if key.endswith('.mdx'):
                try:
                    for path in dependencies(model_data(handle,real)):
                        if path.lower().endswith(GRAPHICS):
                            add(path,paths[key])
                except (ValueError,struct.error,OSError) as exc:
                    malformed[key]=str(exc)
        print(f'{count} distinct direct references and disabled variants, {len(paths)-count} additional model dependencies, {len(new-prior)} new object/script bindings')
        print('Resolved:',dict(found))
        if unresolved:
            print('INCOMPLETE · '+', '.join(unresolved))
        for key in sorted(malformed):
            print('INVALID',paths[key],malformed[key])
        for key in sorted(missing):
            contexts=sorted(owners[key])
            rest='' if len(contexts)<=4 else f' (+{len(contexts)-4})'
            print('UNKNOWN' if unresolved else 'MISSING',paths[key],'<-',', '.join(contexts[:4])+rest)
        print(f'{len(missing)} unresolved, {len(malformed)} invalid models')
        if unresolved:
            return 2
        return int(bool(missing or malformed))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    default=ROOT/'build/next'/NEXT
    parser.add_argument('map',type=Path,nargs='?',default=default if default.is_file() else ROOT/NEXT)
    parser.add_argument('--data',type=Path,default=DATA)
    parser.add_argument('--verbose',action='store_true')
    args=parser.parse_args()
    raise SystemExit(audit(args.map,args.data,args.verbose))
