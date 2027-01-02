"""Exercise the actual wave spawner and morph controller using deterministic natives."""
import math
import re
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
from test_reports import translate
from heroes import Table


def check_king_gold(code):
    """Run FWE after the leak penalty, including the actual two-slot distribution."""
    start = code.index('if KillingUnit==LKing then', code.index('function FWE takes'))
    end = code.index("if GetUnitTypeId(KillingUnit) == 'h1AN'", start)
    branches = code[start:end].replace('MaxGoldWave','NXMaxGoldWave').replace('Nagrada/','Nagrada//')
    snippet = ('function Pay takes unit KillingUnit,unit TriggerUnit,integer Nagrada returns nothing\n'
               + branches + 'endfunction')
    paid = []
    env = dict(LKing=8, RKing=9, Player=int, GetUnitTypeId=str, DuoOdd=defaultdict(bool),
               GetUnitAbilityLevel=lambda unit,ability: int(unit=='h04P' and ability=='AA63'),
               IsPlayerInForce=lambda p,group:p in group,
               DuoCredit=lambda p,amount,unit:paid.append((p,amount)))
    translate(code.replace('amount/2','amount//2'), 'DuoReward', env)
    translate(snippet, 'Pay', env)
    rates = re.search('set VO="(.*?)"',code.split('function DIE takes')[1])[1].split(',')
    shares = [1,1,1,1,3,1,1,1,1,30,3,3,6,4,4,3,7,6,7,50]
    cases = [(w, 'h00I' if w==5 else 'creep', int(rates[w]), 0, share)
             for w,share in enumerate(shares,1)]
    cases += [(1,'h04P',5,0,1), (1,'h04P',3,0,0), (1,'creep',0,0,1),
              (6,'creep',6,794,1), (6,'creep',6,795,0), (6,'creep',6,1194,1),
              (10,'creep',30,571,0), (13,'creep',12,1689,0), (20,'creep',50,501,0)]
    for king,team in ((8,4),(9,0)):
        for slots in ((team,team+2),(team,),(team+2,),()):
            env['ZI'] = set(slots) | {4-team,6-team}
            for wave,victim,amount,prior,share in cases:
                paid.clear()
                env.update(Now_Level=wave, NXMaxGoldWaveWest=prior if king==8 else 0,
                           NXMaxGoldWaveEast=prior if king==9 else 0)
                env['Pay'](king,victim,amount)
                assert paid == [(pid,share) for pid in slots if share], (king,slots,wave,paid)
                assert not env['DuoOdd'][team]
    print('King gold: waves 1–20, AA63, caps, rounding, both teams and empty slots OK')


def check_waves(j, raw, env):
    assert 'DuoScaleWave' not in j and 'DuoDiceTwice' not in j
    assert j.count('call TimerStart(OG,0.18,true,ref_function_NYE)')==1
    assert '0,18 с' in j and '140 Quilbeast по 200 HP' in j
    sizes=re.search('set ZX="(.*?)"',j.split('function DIE takes')[1])[1].split(',')
    assert len(raw)==35 and sizes[4:9]==['140','105','126','126','100']
    for wave, token in enumerate(raw,1):
        if wave==10:  # Tested separately with both rosters and the morph controller.
            continue
        kind=bytes.fromhex(token[1:]).decode() if token.startswith('$') else token.strip("'")
        size=int(sizes[wave])
        env['WV'][wave]=kind
        env['QX'][wave]=size
        env['Now_Level']=wave
        original=env['CreateUnit'](10,kind)
        for _ in range(size):
            env['NYE']()
        assert env['NXIndex']==size
        env['NYE']()
        assert env['NXIndex']==0 and len(env['XA'])==4*size
        for lane, line in env['IG'].items():
            assert len(line)==size
            for unit in line:
                assert unit.lane==lane and unit.kind==kind
                assert unit.hp==unit.cap==original.hp and unit.power==original.power, wave
            assert env['FixedChampionUnit'][lane] is (line[34] if wave<=19 else None)
            line.clear()
        for group in [env['XA'],*env['MA'].values(),env['FunMeter']]:
            if group is not None:
                group.clear()
    env['Now_Level']=10
    print('Waves 1–9 and 11–35: actual spawns, lane sizes, champions and unmodified stats OK')


def test(path):
    j=path.read_text(encoding='utf8')
    nxt='function NXWaveUnit takes' in j
    # Strip end-of-line comments on conditions. The translator recognizes NX globals.
    code=re.sub(r'//[^\n]*','',j)
    code=re.sub(r'\bXG\b','NXIndex',code)
    code=code.replace('returns nothing \n','returns nothing\n')
    check_king_gold(code)
    raw=re.findall(r"(?m)^set WV\[EE\]=(\S+)",j)
    assert raw[9]=="'HWgr'"
    size=int(re.search('set ZX="(.*?)"',j.split('function DIE takes')[1])[1].split(',')[10])
    assert size==17
    units=path.parents[1]/'Units'
    bal=Table(units,'unitbalance')
    weap=Table(units,'unitweapons')
    def create(owner,kind,*args):
        hp=float(bal.row(kind)[bal.fields['HP']])
        damage=int(weap.row(kind)[weap.fields['dmgplus1']])
        return SimpleNamespace(owner=owner,kind=kind,hp=hp,cap=hp,power=damage,scale=1)
    def noop(*args):pass
    def prop(key):return lambda unit,value,*extra:setattr(unit,key,value)
    def effect(path,x,y):
        assert abs(math.hypot(x,y)-300)<.0001
        return (x,y)
    def enum(group,x,y,radius,query):
        assert radius==300
        group.extend(['enemy','building','ally','dead'])
    table=defaultdict(lambda:None)
    lanes=(1,3,5,7)
    candidates={}
    calls=[]; hits=[]; orders=[]; removed=[]
    def order(who,ability):
        assert ability=='metamorphosis'
        orders.append(who)
        return len(orders)>1
    env=dict(null=None,true=True,false=False,Now_Level=10,NXIndex=0,WV={10:raw[9].strip("'")},QX={10:size},
        BJ=1,DJ=3,PJ=5,SJ=7,Player=int,HY={},GetHandleId=id,LoadReal=lambda *a:a[-1],
        GetRandomReal=lambda a,b:a,ModuloInteger=lambda a,b:int(a)%b,CreateUnit=create,
        FixedChampionUnit=candidates,GroupAddUnit=list.append,IssuePointOrderByIdLoc=noop,
        CO=table,MA={1:[],2:[]},XA=[],IG={l:[] for l in lanes},GetExpiredTimer=noop,PauseTimer=noop,
        IsInGameWhenQEXP={l-1:True for l in lanes},Call_Champion_Function=lambda:calls.append(candidates.copy()),
        GetUnitAbilityLevel=lambda u,code:0,GetUnitBaseDamage=lambda u:u.power,
        SetUnitBaseDamage=prop('power'),SetUnitMaxLife=prop('cap'),SetUnitState=lambda u,k,v:setattr(u,'hp',v),
        GetUnitState=lambda u,k:u.cap,UNIT_STATE_MAX_LIFE=1,UNIT_STATE_LIFE=0,SetWidgetLife=prop('hp'),
        GetWidgetLife=lambda u:u.hp,SetUnitUserData=prop('lane'),SetUnitScale=prop('scale'),
        NXTrack=noop,SaveBoolean=noop,NXData={},UnitAddAbility=prop('ability'),UnitMakeAbilityPermanent=noop,
        SetUnitVertexColor=prop('tint'),NXTime=1.,GetUnitTypeId=lambda u:u.kind,
        NXAlive=lambda u:u!='dead' if isinstance(u,str) else u.hp>0,IssueImmediateOrder=order,
        RMaxBJ=max,RMinBJ=min,AddUnitAnimationProperties=prop('animation'),HI=1,GO=2,
        CreateGroup=list,GetUnitX=lambda u:0,GetUnitY=lambda u:0,I2R=float,Cos=math.cos,Sin=math.sin,bj_PI=math.pi,
        AddSpecialEffect=effect,DestroyEffect=removed.append,GroupEnumUnitsInRange=enum,DestroyGroup=noop,
        FirstOfGroup=lambda g:g[0] if g else None,GroupRemoveUnit=list.remove,GetOwningPlayer=lambda u:u.owner,
        IsUnitEnemy=lambda v,p:v!='ally',IsUnitType=lambda v,k:v=='building',UNIT_TYPE_STRUCTURE=1,
        NXDeal=lambda u,v,d:hits.append((v,d)))
    for key in ('Ten','Heat','Phase','Cap','Power','BeforeMorph','Fire'):
        env['NX'+key]=defaultdict(lambda:None)
    observed=[]
    env.update(FunMeter=None if nxt else observed, EVENT_UNIT_DAMAGED=1,
               TriggerRegisterUnitEvent=lambda meter,unit,event:meter.append(unit))
    for fn in ['FunEnemy','NYE','NBE']+(['NXWaveUnit','NXTenStep','NXScorch','NXClearRing','NXClearTen'] if nxt else []):
        translate(code,fn,env)
    active=set()
    env.update(PLAYER_SLOT_STATE_PLAYING=1, MAP_CONTROL_USER=1,
               GetPlayerSlotState=lambda p:int(p in active),
               GetPlayerController=lambda p:int(p!=5), IsPlayerObserver=lambda p:p==7)
    translate(code,'EastHasActivePlayer',env)
    active.update([5,7])
    spawn=env['NBE']
    lanes_seen=[]
    env['NBE']=lambda rect,kind,lane:lanes_seen.append(lane)
    env['NYE']()
    assert lanes_seen==[1,3]
    env.update(NBE=spawn,NXIndex=0)
    active.add(6)
    assert env['EastHasActivePlayer']()
    active.clear()
    active.add(4)
    paid=[]
    env.update(ZI=active,DuoOdd=defaultdict(bool),IsPlayerInForce=lambda p,g:p in g,
               DuoCredit=lambda p,n,u:paid.append((p,n)))
    translate(code.replace('amount/2','amount//2'),'DuoReward',env)
    for _ in range(2): env['DuoReward'](4,5,None)
    assert paid==[(4,3),(4,2)]
    active.add(6)
    env['DuoReward'](4,6,None)
    assert paid[-2:]==[(4,3),(6,3)]
    check_waves(j,raw,env)
    for _ in range(18):env['NYE']()
    assert env['NXIndex']==0 and len(env['XA'])==68
    assert observed==([] if nxt else env['XA'])
    for lane in lanes:
        line=env['IG'][lane]
        assert len(line)==17 and candidates[lane] is line[4]
        assert [u.kind for u in line]==['HWgr' if not nxt or i==4 else 'HXsh' for i in range(17)]
        assert math.isclose(sum(u.hp for u in line),4375*17)
        for i, unit in enumerate(line):
            expected=(18375,370) if i==4 else (3500,164)
            assert (unit.hp,unit.power)==(expected if nxt else (4375,180))
        if nxt:
            assert calls==[candidates] and line[4].ability=='AXdm' and line[4].scale==1.55
            assert all(u.scale==.66 for u in line if u.kind=='HXsh')
            assert env['NXTen'][lane] is line[4]
    print(path,'4 lanes x 17, champion #5, HP and unit IDs OK')
    if not nxt:return
    boss=env['NXTen'][1]
    power=boss.power
    step=env['NXTenStep']
    step(1)
    assert not hits and not orders, ('Full HP',hits,orders)
    boss.hp=boss.cap/2
    step(1)
    assert not hits and not orders
    boss.hp-=1
    before=boss.hp
    step(1)
    assert len(orders)==1 and env['NXPhase'][1]==0
    env['NXTime']=1.5
    step(1)
    assert len(orders)==1
    env['NXTime']=2.
    step(1)
    assert len(orders)==2 and env['NXPhase'][1]==1
    # The native ability would change the type. Supply a successful callback.
    boss.kind='HXdm'
    boss.hp=boss.cap
    step(1)
    assert boss.hp==before and boss.power==power+110 and boss.scale==2.25
    assert env['NXPhase'][1]==2 and boss.animation=='alternate'
    step(1)
    assert hits==[('enemy',45)] and not removed
    env['NXTime']=2.99
    step(1)
    assert len(hits)==1
    env['NXTime']=3.
    step(1)
    assert hits==[('enemy',45)]*2 and len(removed)==12
    boss.hp=0
    step(1)
    assert env['NXTen'][1] is None and len(removed)==24
    env['NXTen'][3].hp=0
    step(3)
    assert len(orders)==2 and env['NXTen'][3] is None
    env['NXClearTen']()
    assert all(env['NXTen'][lane] is None and env['NXPhase'][lane]==0 for lane in lanes)
    print('50%, retry, alternate, life clamp, 45/s, 300 radius, target filter, lethal damage and cleanup OK')


if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]
    for folder in ('source','build/next/source'):
        test(root/folder/'scripts/war3map.j')
