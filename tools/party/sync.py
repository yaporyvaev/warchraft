"""Install the shared presentation layer. The generated source is also used by Next."""
from pathlib import Path
import argparse
import re
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUDIO = ROOT/'source/Party'
FILES = range(1,41)
BEGIN = '// PARTY BEGIN'
END = '// PARTY END'


def block(body):
    return BEGIN+'\n'+body.rstrip()+'\n'+END+'\n'


def clip_length(path):
    # Raw MPEG-1 Layer III, single channel, 48 kbit/s CBR, 44100 Hz.
    raw = path.read_bytes()
    pos = count = 0
    while pos < len(raw):
        header = raw[pos:pos+4]
        assert len(header)==4 and header[:2]==b'\xff\xfb' and header[2] >> 2 == 12 and header[3] >> 6 == 3, (path,pos,header)
        pos += 144*48000//44100 + ((header[2]>>1)&1)
        count += 1
    assert pos == len(raw) and count
    return (count*1152000+44099)//44100


def catalog():
    lines = (HERE/'lines.txt').read_text(encoding='utf8').splitlines()
    east = (HERE/'east.txt').read_text(encoding='utf8').splitlines()
    assert len(lines)==20 and len(east)==5 and len(set(lines+east))==25
    lines += east
    assert {p.stem for p in AUDIO.glob('*.mp3')}==set(map(str,FILES))
    init = ['function FunClips takes nothing returns nothing']
    for i, line in enumerate(lines,1):
        assert '"' not in line and '|' not in line
        init.append(f'set FunLine[{i}]="{line}"')
    for num in range(26,41):
        init.append(f'set FunLine[{num}]=FunLine[{num-20}]')
    for num in FILES:
        init.append(f'set FunDuration[{num}]={clip_length(AUDIO/f"{num}.mp3")}')
    init.append('endfunction')
    return '\n'.join(init)


def patch(script):
    script = re.sub(r'(?ms)^// PARTY BEGIN\n.*?^// PARTY END\n','',script)
    assert BEGIN not in script and END not in script
    def insert(fn, anchor, body, before=False, count=1):
        nonlocal script
        start = script.index('function '+fn+' takes ')
        end = script.index('\nendfunction',start)
        original = script[start:end]+'\n'
        assert original.count(anchor+'\n')==count,(fn,anchor)
        change = block(body)
        replacement=change+anchor+'\n' if before else anchor+'\n'+change
        script = script[:start]+original.replace(anchor+'\n',replacement)+script[end+1:]

    insert('main','call AnarchiDispelRing(RKing,900, 24)','call ExecuteFunc("FunBoot")')
    insert('CPE','call StartTimerBJ(ConstructionTimer,false,80.)','set FunIntroTime=FunTime+9')
    insert('D0E','set TI=GetRandomInt(12,19)','set FunSeed=TI')
    insert('F1E','set RX=true','call ExecuteFunc("FunStart")')
    insert('J_E','set Now_Level=Now_Level+1','call ExecuteFunc("FunFinal")')
    for fn in ('G2E','JWE'):
        insert(fn,'set RX=false','call ExecuteFunc("FunEnd")',before=True)
    insert('OnFighterSpawning','local integer hid = GetHandleId(spawned)','call FunSpawn(spawned)')
    insert('NBE','call GroupAddUnit(XA,u_1)','call FunEnemy(u_1)')
    for fn in ('P2E','PZE','P2E_OLD','PZE_OLD'):
        insert(fn,'call GroupAddUnit(XA,GetEnumUnit())','call FunEnemy(GetEnumUnit())')
    insert('CreateBothIncomeTexttags','if result_1==0 then',
           'set FunBought[GetPlayerId(p)]=FunBought[GetPlayerId(p)]+result_1+resultTrash',before=True)
    for side,(fn,king,flag) in enumerate([('eK','LKing','X6E'), ('iK','RKing','OXE')]):
        insert(fn,'call SetUnitState('+king+',UNIT_STATE_LIFE,wk)',f'call FunSave({side})')
        insert('XSE','set '+flag+'=0',f'if {flag}==1 then\ncall FunSave({side})\nendif',before=True)
    decl, funcs = [],[catalog()]
    for part in ('common','kings','book','awards','events'):
        text=(HERE/(part+'.j')).read_text(encoding='utf8')
        if 'endglobals' in text:
            init, text = text.split('endglobals')
            decl.append(init.split('globals\n',1)[1].strip())
        funcs.append(text.strip())
    script=script.replace('\nendglobals\n','\n'+block('\n'.join(decl))+'endglobals\n',1)
    return script.replace('function F1E takes ',block('\n\n'.join(funcs))+'function F1E takes ',1)


def imports(raw):
    version,count=struct.unpack_from('<II',raw)
    rows=raw[8:].split(b'\0')
    assert rows[-1]==b'' and count==len(rows)-1
    rows=[r for r in rows[:-1] if not r.startswith(b'\rParty\\')]
    rows.extend(f'\rParty\\{num}.mp3'.encode() for num in FILES)
    return struct.pack('<II',version,len(rows))+b''.join(r+b'\0' for r in rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args=parser.parse_args()
    path=ROOT/'source/scripts/war3map.j'
    raw=path.read_bytes()
    newline='\r\n' if b'\r\n' in raw else '\n'
    result=patch(raw.decode().replace('\r\n','\n')).replace('\n',newline).encode()
    changed={path:result}
    for path in (ROOT/'source/war3map.imp',ROOT/'tools/compact.imp'):
        changed[path]=imports(path.read_bytes())
    for path,data in changed.items():
        if path.read_bytes()!=data:
            if args.check:
                raise SystemExit(f'Stale {path.name}. Run python3 tools/party/sync.py')
            path.write_bytes(data)
    print('Party layer verified:',len(FILES),'clips')


if __name__=='__main__':
    main()
