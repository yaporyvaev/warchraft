"""Integration invariants for the staged map and the catalogues read back from MPQ."""
from pathlib import Path
import json
import re
import struct
import sys
from hashlib import sha256
import council, fighters, heroes_verify
from heroes import Table

root = Path(__file__).resolve().parents[2]
src=root/'build/next/source'
classic=root/'source'
j=(src/'scripts/war3map.j').read_text(encoding='utf8')
prior=(classic/'scripts/war3map.j').read_text(encoding='utf8')

def body(fn,source=j):
    return source.split('function '+fn+' takes ',1)[1].split('\nendfunction',1)[0]

def atlas(folder,variant='next'):
    return json.loads((root/'balance'/variant/folder/'atlas.json').read_text(encoding='utf8'))

def lobby():
    data=(src/'war3map.w3i').read_bytes()
    base=(classic/'war3map.w3i').read_bytes()
    assert data[data.index(b'Player 1')-20:]==base[base.index(b'Player 1')-20:]
    assert struct.unpack_from('<I',data,data.index(b'Player 1')-20)==(8,)
    for fn in ['InitCustomTeams','InitCustomPlayerSlots']:
        assert body(fn)==body(fn,prior)
    assert 'SetPlayers(8)' in body('config') and 'SetTeams(2)' in body('config')
    assert body('InitCustomPlayerSlots').count('MAP_CONTROL_USER')==6
    assert re.findall(r'IsInGameWhenQEXP\[(\d)\]=true',j)==list('0246')
    for spare in (3,7):
        assert f'GetPlayerSlotState(Player({spare}))==PLAYER_SLOT_STATE_PLAYING' in body('main')
    assert body('main').index('function NXSeats')<body('main').index('call initGlobals()')

def wave():
    for line in ['set WV[','set QX[','set UV[','set ZX=','set VO=']:
        assert [x for x in j.splitlines() if x.startswith(line)]==[x for x in prior.splitlines() if x.startswith(line)]
    for fn in ('DuoReward','Y9E','UnitTeleportInArena','K1E','KPE','RefreshWaveOrder'):
        assert body(fn)==body(fn,prior),fn
    for field in ('ZX','VO'):
        items=re.search('set '+field+'="(.*?)"',body('DIE'))[1].split(',')
        assert int(items[10])==dict(ZX=17,VO=30)[field]
    assert 'Now_Level==10 and XG!=4' in body('NBE')
    assert 'DuoScaleWave' not in j and 'DuoDiceTwice' not in j
    assert 'call TimerStart(OG,0.18,true,ref_function_NYE)' in body('N_E')
    assert body('NBE').index('set u_1=CreateUnit')<body('NBE').index('call NXWaveUnit')
    assert "set id_1='HXsh'" in body('NBE') and 'set FixedChampionUnit[NCE]=u_1' in body('NBE')
    assert 'if j==0 then\ncall SetUnitBaseDamage(BHE,GetUnitBaseDamage(BHE)+120)' in body('Call_Champion_Function')
    assert '750.' not in body('Z1E') and 'GetUnitBaseDamage(uu_1)-120' in body('Z1E')
    assert body('NYE').index('call NBE(SJ,id_1,7)')<body('NYE').index('call Call_Champion_Function()')
    assert "Now_Level==10 and XG==4" in body('NYE')
    assert "Now_Level!=10 then\ncall Call_Champion_Function()" in body('F1E')
    assert body('XIX')==body('XIX',prior)
    assert 'IsUnitInGroup(who,XA)' in body('NXLeak')
    assert body('NXBoot').count('TriggerRegisterEnterRectSimple_FIX(leakNx,')==2
    assert body('FWE').count('call DuoReward(')==16
    for name in ('unitbalance','unitweapons','unitui','unitdata','unitabilities'):
        t=Table(src/'Units',name)
        base=Table(classic/'Units',name)
        for key in ('H05I','H05J','HWgr'):
            assert t.row(key)==base.row(key)
        for key in ('HXdm','HXsh'):
            assert key in t.rows
    def cell(sheet,code,col):
        table=Table(src/'Units',sheet)
        return table.row(code)[table.fields[col]].strip('"')
    assert cell('abilitydata','AXdm','UnitID1')=='HXdm'
    assert cell('unitweapons','HXdm','weapTp1')=='missile'
    assert cell('unitweapons','HXdm','rangeN1')=='550'
    assert cell('unitabilities','HXsh','abilList')=='_'
    assert cell('unitbalance','HXsh','type')=='sapper'
    assert cell('abilitydata','AXdm','DataA1')=='HWgr'
    for k in ('HWgr','HXdm','HXsh'):
        assert cell('unitui',k,'file')==r'Winter\Grinch.mdl'
    hp=float(cell('unitbalance','HWgr','HP'))
    shadow=float(cell('unitbalance','HXsh','HP'))
    factor=float(re.search(r'UNIT_STATE_MAX_LIFE\)\*([\d.]+)',body('NXWaveUnit'))[1])
    assert abs(hp*17-(16*shadow+factor*hp))<.01
    print('Wave 10 · raw HP per lane before champion',hp*17,'· nominal bounty',17*30)

def pipeline():
    for fn in ('F1E','J_E'):
        assert body(fn).index('ExecuteFunc("NXRoundStart")')<body(fn).index('TriggerExecute(UU)')
    for fn in ('G2E','JWE'):
        assert body(fn).index('ExecuteFunc("NXRoundEnd")')<body(fn).index('TriggerExecute(VW)')
    assert 'SaveInteger(HASH_UnitBarahlo, hid, BawenkaHandleID' in body('OnFighterSpawning')
    for fn in ('P2E','PZE','P2E_OLD','PZE_OLD'):
        assert body(fn).count('call NXTrack(GetEnumUnit())')==1
        assert body(fn).count('set NXLumber[')==1
    assert 'NXSummary(recipient)' in body('ExRoundReport')
    assert 'if NXBoard then\ncall ExecuteFunc("NXBoardTick")\nelse\ncall B4X1()' in body('B5X')
    assert 'set TableUnitCount[startIndex]=null' in body('B5X')
    assert 'call NXCloseBoard()' in body('NXRoundStart')
    assert 'set NXBoard=NXWave>0 and not AE' in body('NXRoundEnd')
    assert 'EVENT_PLAYER_UNIT_DESELECTED' in body('NXBoot') and 'function NXUnpick' in body('NXBoot')
    assert 'call NXCard(pidNx,GetTriggerUnit())' in body('NXPick')
    assert 'set waveNx=31' in body('NXForecast')
    assert len(re.findall(r'set NXPreview\[\d+\]=',j))==35
    for prefix in ('NHx','NFx','NCx'):
        for method in ('Hit','Start','End','Spawn'):
            assert j.count('function '+prefix+method+' takes')==1
            assert j.count(prefix+method+'(')==1
    definitions=set(re.findall(r'(?m)^function\s+(\w+)\s+takes\s+nothing\s+returns\s+nothing\b',j))
    for fn in re.findall(r'ExecuteFunc\(\s*"(\w+)"\s*\)',j):
        assert fn in definitions,fn
    for file in (src/'Units').glob('*.slk'):
        data=file.read_bytes()
        if data==(classic/'Units'/file.name).read_bytes():continue
        sizes=re.search(rb'B;X(\d+);Y(\d+)',data)
        rows=re.findall(rb'(?m)^C;X1;Y(\d+);K"([^"]+)"',data)
        assert max(int(y) for y,_ in rows)<=int(sizes[2]),file
        assert len(rows)==len(set(y for y,_ in rows))==len(set(k for _,k in rows)),file
    print('Lobby, round lifecycle, damage dispatch, SLK and forecast OK')

def catalogs(digest):
    for sub in ('','heroes','sends'):
        data=atlas(sub)
        assert data['sha256']==digest and data['version']=='ExTD Next v0.10'
        assert digest in (root/'balance/next'/sub/'index.html').read_text(encoding='utf8')
    prices={raw:int(cost) for raw,cost in re.findall(r"SaveInteger\(NXPrices,-1,'(\w{4})',(\d+)\)",body('NXCatalog'))}
    for obj in atlas('')['units']+atlas('heroes')['units']:
        if isinstance(obj['tier'],int) or obj['tier']=='Алтарь':
            assert prices[obj['tower']['id']]==obj['gold'],obj['path']
    old=set(x['id'] for x in atlas('sends','')['units'] if x['status']=='Засыл')
    new={x['id']:x for x in atlas('sends')['units'] if x['status']=='Засыл'}
    assert len(old)==28 and new.keys()-old=={'xCP1','xCM1','xCJ1','xCD1'} and len(new)==32
    for key,obj in new.items():
        assert f"SaveInteger(NXPrices,-3,'{key}',{obj['wood']})" in body('NXCatalog'),key
        if key not in old:assert obj['checks']==[],key
    for unit in fighters.UNITS:
        entry=next(x for x in atlas('')['units'] if x['tower']['id']==unit.we)
        assert entry['gold']==unit.total and entry['fighter']['id']==unit.ye and not entry['checks']
    print('Catalogue versions, 12 new fighter paths, 30 hero levels, 32 sends and report prices OK')

if __name__=='__main__':
    lobby()
    wave()
    pipeline()
    fighters.verify(src)
    council.verify(src)
    heroes_verify.verify(src)
    catalogs(sha256(Path(sys.argv[1] if len(sys.argv)>1 else root/'ExTD Next v0.10.w3x').read_bytes()).hexdigest())
