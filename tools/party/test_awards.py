"""Evaluate the common JASS routines with seeded wave histories, without a client."""
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'next'))
from test_reports import translate


def session():
    code = (HERE/'awards.j').read_text(encoding='utf8')
    assert not re.search(r'GetRandom|GetLocalPlayer|SetPlayerState|CreateUnit|FunGold|FunIncome', code)
    # Adapt scalar prefixes and integer division to the existing JASS test harness.
    code = re.sub(r'\bFA', 'NXFA', code).replace('pidFa/4', 'pidFa//4')
    logs, floats = [], []
    env = dict(true=True, false=False, null=None, ModuloInteger=lambda x,y:x%y,
               FunName=lambda p:f'<{p}>', FunAnnounce=lambda txt,d:logs.append((txt,d)),
               FunFloat=lambda actor,msg:floats.append((actor,msg)),
               GetUnitLifePercent=lambda u: u, GetWidgetLife=lambda u: u, GetUnitTypeId=lambda u: u or 0)
    for func in re.findall(r'^function (NXFA\w+) takes', code, re.M):
        translate(code, func, env)

    def start(seed=0):
        logs.clear()
        floats.clear()
        env.update(FunOn=True, FunWave=1, FunRand=random.Random(seed).randrange,
                   WC=list(range(100,109)), FunSample=[None]*8)
        for key in ('Active','Alive','Total','Kills','Damage','Leaks','Fails','Streak','Sent','Hits','Saves'):
            env['Fun'+key]=[0]*8
        for kind, array, name in re.findall(r'^(integer|boolean|string) (array )?(NXFA\w+)', code, re.M):
            default = dict(boolean=False, integer=0, string='')[kind]
            env[name] = [default]*100 if array else default
        env['NXFAInit']()
    start()
    return env, logs, floats, start


def exercise():
    e, logs, floats, start=session()
    for name,n in [('Title',41), ('Fact',41), ('Remark',82), ('Caption',15)]:
        texts=[v for v in e['NXFA'+name] if v]
        assert len(texts)==len(set(texts))==n

    # Last seat, fallback to its own barracks. Repeat callbacks and disabled mode.
    for chance in [14,15]:
        start()
        e['FunRand']=lambda n: chance if n==100 else 0
        e['FunOn']=False
        e['FunActive'][6]=True
        e['FunLeaks'][6]=1
        e['FunSample'][6]=0
        e['NXFAEnd']()
        assert not logs and not floats
        e['FunOn']=True
        e['NXFAEnd']()
        e['NXFAEnd']()
        assert len(logs)==1 and '<6>' in logs[0][0]
        if chance==14:
            assert len(floats)==1 and floats[0][0]==107
        else:
            assert not floats

    # Hidden events get a separate single slot even after six ordinary awards.
    start()
    e['FunActive'][0]=True
    e['NXFAWins']=6
    e['FunKills'][0]=42
    e['FunWave']=13
    e['NXFAEnd']()
    e['FunWave']=15
    e['NXFAEnd']()
    assert not logs
    e['FunWave']=16
    e['NXFAEnd']()
    assert len(logs)==1 and e['NXFASeen'][41]
    e['FunActive'][2]=True
    e['FunWave']=17
    e['FunAlive'][0]=e['FunAlive'][2]=1
    e['FunTotal'][0]=e['FunTotal'][2]=8
    e['NXFAEnd']()
    assert len(logs)==1 and e['NXFAWins']==6

    # Reachability, no repeated messages, no inactive recipients and caps.
    cards,scenes=set(),set()
    for seed in range(500):
        start(seed)
        rand=random.Random(seed+1)
        for wave in range(1,21):
            e['FunWave']=wave
            seats=(0,2,4,6) if seed%3 else (0,6)
            for pid in seats:
                e['FunActive'][pid]=True
                total=e['FunTotal'][pid]=rand.choice([3,5,7,8,12,17,21])
                alive=e['FunAlive'][pid]=rand.choice([0,1,total//2,total-1,total])
                e['FunSample'][pid]=rand.choice([3,80,90]) if alive else None
                leaks=e['FunLeaks'][pid]=rand.choice([0,0,0,0,1,6,12,23,52])
                e['FunKills'][pid]=rand.choice([0,6,42,61,73,117])
                e['FunFails'][pid]=(e['FunFails'][pid]+1) if leaks else 0
                e['FunStreak'][pid]=0 if leaks else e['FunStreak'][pid]+1
                e['FunSent'][pid]=rand.choice([0,100,500,1500])
                e['FunDamage'][pid]=rand.randint(100,10000)
                e['FunHits'][pid//4]=rand.choice([0,3,26])
                e['FunSaves'][pid//4]=rand.choice([0,0,0,0,1])
            before=len(logs),len(floats)
            e['NXFAEnd']()
            assert len(logs)-before[0]<=1 and len(floats)-before[1]<=1
            if len(logs)>before[0]:
                assert e['NXFAOwner'] in seats
                assert logs[-1][0].count('\n') == 2
                cards.add(e['NXFAId'])
            if len(floats)>before[1]:
                scenes.add(e['NXFAFloatId'])
        assert e['NXFAWins']<=6 and len(logs)==sum(e['NXFASeen'])<=7
        assert len(floats)==sum(e['NXFAShown'])
    # Force the two team-assist cases without unrelated higher-priority cards.
    for key in (16,17):
        start()
        for pid in (4,6):
            e['FunActive'][pid]=True
            e['FunTotal'][pid]=8
            e['FunAlive'][pid]=5
        e['FunLeaks'][6]=5 if key==16 else 22
        e['FunHits'][1]=1
        e['FunKills'][4]=36 if key==16 else 15
        e['FunKills'][6]=18
        e['NXFAEnd']()
        assert e['NXFAId']==key and e['NXFAOwner']==4
        cards.add(key)
    assert cards==set(range(1,42)),set(range(1,42))-cards
    assert scenes==set(range(1,16)),set(range(1,16))-scenes
    print('Awards: 35 cards, 6 secrets, 15 captions, 500 simulated games OK')


if __name__=='__main__':
    exercise()
