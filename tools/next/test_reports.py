"""Run report, damage and shield routines from local JASS against deterministic natives.

python3 tools/next/test_reports.py [build/next/source/scripts/war3map.j]
No client simulation of pathing, armour, projectiles, or UI dimensions.
"""
import ast
import re
import sys
from itertools import count
from math import isclose
from pathlib import Path
from types import SimpleNamespace


def translate(script, name, env):
    """Translate just the control flow and expressions used by these routines."""
    header, body = re.search(
        rf'^function {name} takes (.*?) returns \w+\s*\n(.*?)^endfunction',
        script, re.MULTILINE | re.DOTALL).groups()
    params = [] if header == 'nothing' else [v.split()[-1] for v in header.split(',')]
    assigned = set(re.findall(r'^set (NX\w+)\s*=', body, re.MULTILINE))
    lines = [f"def {name}({','.join(params)}):"]
    if assigned:
        lines.append('    global ' + ','.join(sorted(assigned)))
    depth = 1
    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith('//'):
            continue
        if line.startswith(('endif', 'else', 'endloop')):
            depth -= 1
        if line in ('endif', 'endloop'):
            continue
        if line.startswith('local '):
            line = line.split(' ', 2)[2]
            if '=' not in line:
                line += '=null'
        elif line.startswith(('set ', 'call ')):
            line = line.split(' ', 1)[1]
        elif line == 'loop':
            line = 'while True:'
        elif line.startswith('exitwhen '):
            line = 'if ' + line[9:] + ': break'
        elif line == 'else':
            line = 'else:'
        elif line.startswith(('if ', 'elseif ')):
            assert line.endswith(' then'), raw
            line = line[:-5].replace('elseif ', 'elif ') + ':'
        elif not line.startswith('return'):
            raise ValueError(f'Unsupported JASS in {name}: {raw}')
        # These divisions operate on integer operands in the page and team indices.
        line = line.replace('NXOwner[rowNx]/4','NXOwner[rowNx]//4').replace('pidNx/4', 'pidNx//4').replace('(sizeNx+4)/5', '(sizeNx+4)//5')
        lines.append('    ' * depth + line.replace('function ', ''))
        if line.endswith(':'):
            depth += 1
    assert depth == 1, name
    tree = ast.parse('\n'.join(lines))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            assert isinstance(node.func, ast.Name), name
        assert not isinstance(node, (ast.Attribute, ast.Import, ast.ImportFrom, ast.ClassDef)), name
    exec(compile(tree, f'<JASS:{name}>', 'exec'), env)


def exercise(script):
    guid = count(100)
    units = {}
    timers = {}
    logs = []
    tags = {}
    def make_tag():
        key = next(guid)
        tags[key] = SimpleNamespace(visible=False)
        return key

    def column(key):
        value = tags[env['NXTags'][key]].text
        assert '|n' not in value, value
        return re.sub(r'\|c[\da-fA-F]{8}|\|r', '', value).split('\n')

    event = SimpleNamespace(player=0, target=None, source=None, amount=0., text='', timer=None)

    def unit(owner, code, life=1000., slot=1):
        key = next(guid)
        units[key] = SimpleNamespace(owner=owner, code=code, hp=life, maximum=life, slot=slot)
        return key

    def display(pid, _x, _y, _seconds, text):
        assert '|n' not in text, text
        logs.append((pid, re.sub(r'\|c[\da-fA-F]{8}|\|r', '', text)))

    def set_life(handle, value):
        obj = units[handle]
        obj.hp = min(value, obj.maximum)

    def timer_start(key, seconds, repeat, callback):
        assert not repeat
        timers[key] = (env['NXTime'] + seconds, callback)

    def advance(seconds):
        env['NXTime'] += seconds
        for key, (deadline, callback) in sorted(list(timers.items())):
            if deadline <= env['NXTime']:
                event.timer = key
                callback()
                assert key not in timers, 'expired timer was not destroyed'

    noop = lambda *_: None
    env = dict(
        AE=False, Player=int, GetPlayerName=lambda p: 'Player'+str(p), PV=['']*9,
        GetLocalPlayer=lambda: event.viewer, Most_Kills=[10]*9, ModuloInteger=lambda x,y:x%y,
        laneInfoX=[-6524,0,-2176,0,2576,0,6974], laneInfoY=[5150]*7, laneInfoEnabled=[True]*7,
        GetUnitX=float, GetUnitY=float, CreateTextTag=make_tag, DestroyTextTag=tags.pop,
        SetTextTagPermanent=noop, SetTextTagTextBJ=lambda k,t,_: setattr(tags[k],'text',t),
        SetTextTagVisibility=lambda k,v: setattr(tags[k],'visible',v),
        SetTextTagPos=lambda k,x,y,z: setattr(tags[k],'pos',(x,y)),
        __builtins__={}, true=True, false=False, null=None, I2S=str, I2R=float, R2I=int,
        RMaxBJ=max, RMinBJ=min, IMaxBJ=max, IMinBJ=min, GetHandleId=lambda x: x or 0,
        GetPlayerId=int, GetObjectName=str, StringCase=lambda s, up: s.upper() if up else s.lower(),
        S2I=lambda s: int(s) if s.strip().isdigit() else 0, SubString=lambda s,a,b: s[a:b],
        GetTriggerPlayer=lambda: event.player, GetTriggerUnit=lambda: event.target,
        GetEventPlayerChatString=lambda: event.text, GetEventDamage=lambda: event.amount,
        GetEventDamageSource=lambda: event.source, GetAttacker=lambda: event.source,
        GetEnteringUnit=lambda: event.target, GetUnitUserData=lambda u: units[u].slot,
        GetOwningPlayer=lambda u: units[u].owner, GetUnitTypeId=lambda u: units[u].code if u else 0,
        IsUnitEnemy=lambda u, player: units[u].owner != player, IsUnitInGroup=lambda u, g: u in g,
        IsUnitType=lambda u, t: units[u].hp <= .405, IsUnitIllusion=lambda u: False,
        GetWidgetLife=lambda u: units[u].hp if u else 0., SetWidgetLife=set_life,
        SetUnitMaxLife=lambda u, v: setattr(units[u], 'maximum', v),
        GetUnitState=lambda u, state: units[u].maximum, UNIT_STATE_MAX_LIFE=1, UNIT_TYPE_DEAD=2,
        CreateTimer=lambda: next(guid), TimerStart=timer_start, DestroyTimer=timers.pop,
        GetExpiredTimer=lambda: event.timer, InitHashtable=dict, FlushParentHashtable=dict.clear,
        FlushChildHashtable=lambda table, p: [table.pop(k) for k in list(table) if k[1] == p],
        AddSpecialEffectTarget=lambda *_: next(guid), DestroyEffect=noop, EVENT_UNIT_DAMAGED=1,
        CreateTrigger=set, TriggerAddAction=noop, DestroyTrigger=noop, TriggerExecute=noop,
        TriggerRegisterUnitEvent=lambda trigger, u, event_id: trigger.add(u), GroupClear=set.clear,
        LKing=unit(8, 'left'), RKing=unit(9, 'right'), XA=set(), Now_Level=1, booleanArenaTrueFalse=False,
        WV=list(range(36)), DisplayTimedTextToPlayer=display, NFxMarked=lambda _: 1.,
        NHxActual=noop, NFxHit=lambda s,t,v,b: v, NHxHit=lambda s,t,v,b: v, NCxHit=lambda s,t,v,b: v,
    )
    for kind, default in [('integer', 0), ('real', 0.), ('boolean', False), ('unit', None),
                          ('effect', None), ('texttag', None), ('string', '')]:
        for match in re.finditer(rf'^{kind} (array )?(NX\w+)(?:=([^\n]+))?$', script, re.M):
            array, var, initial = match.groups()
            assert initial in (None, '0', '0.', 'false', 'null'), var
            env[var] = [default] * 8192 if array else default
    env.update(NXBook={}, NXData={}, NXPrices={}, NXSends=set(), NXOnSpawn=set())
    for native, default in [('Integer', 0), ('Real', 0.), ('Boolean', False),
                            ('EffectHandle', None), ('UnitHandle', None)]:
        env['Load'+native] = lambda t,p,c,n=native,d=default: t.get((n,p,c), d)
        env['Save'+native] = lambda t,p,c,v,n=native: t.__setitem__((n,p,c), v)
        env['RemoveSaved'+native] = lambda t,p,c,n=native: t.pop((n,p,c), None)
    env['RemoveSavedHandle'] = env['RemoveSavedEffectHandle']
    for prefix in ('NFx', 'NHx', 'NCx'):
        env[prefix+'Start'] = env[prefix+'End'] = noop
    for suffix in ('Alive Track Credit Attack Wound Healed Heal Guard GuardEnd DropGuard Shield '
                   'RestoreCap Refund Record Spawn Transfer Summary Metric Pick Inspect Show Forecast Chat '
                   'Rank Tag DropTag CloseBoard HealthCount HealingText Lane TeamColumn KingBoard BoardTick Card Unpick '
                   'ClearRing ClearTen DamageEvent RoundStart RoundEnd Leak').split():
        translate(script, 'NX'+suffix, env)

    def chat(text, pid=0):
        logs.clear()
        event.text, event.player = text, pid
        env['NXChat']()
        assert all(who==pid for who, _ in logs), 'private command leaked to another player'
        return '\n'.join(line for _, line in logs)

    def spawn(name, price=100, owner=0, hero=False):
        tower = unit(owner, name)
        actor = unit(8 if owner<4 else 9, 'combat '+name, slot=owner+1)
        env['SaveInteger'](env['NXPrices'], -1, name, price)
        env['SaveBoolean'](env['NXPrices'], -2, name, hero)
        env['NXSpawn'](actor, tower)
        assert actor in env['NXDamage']
        return actor, tower

    def damage(src, dst, value, basic=True):
        assert dst in env['NXDamage']
        event.source, event.target, event.amount = src, dst, float(value)
        if basic:
            env['NXAttack']()
        env['NXDamageEvent']()
        # WC3 1.26 resolves the original damage after EVENT_UNIT_DAMAGED.
        set_life(dst, units[dst].hp-value)
        advance(0.)

    assert 'после боя' in chat('-stats')
    event.viewer=0
    env['Now_Level'] = 10
    env['NXRoundStart']()
    assert 'после боя' in chat('-unit')
    enemy = unit(10, 'boss', 20000.)
    env['NXTrack'](enemy)
    a, first = spawn('Base')
    b, second = spawn('Base')
    ally, ally_tower = spawn('Base', owner=2)
    child = unit(8, 'summon')
    env['NXCredit'](a, child)
    damage(a, enemy, 800)
    damage(child, enemy, 100)
    damage(b, enemy, 300)
    damage(ally, enemy, 2200)
    damage(enemy, a, 300)
    damage(enemy, b, 1300)  # 300 overkill excluded.
    assert env['NXCopies']==3 and env['NXRows']==2
    env['XA'].add(enemy)
    event.target = enemy
    env['NXLeak']()
    env['NXLeak']()
    env['NXLumber'][0] = 220
    env['NXLumber'][1] = 420
    env['Most_Kills'][1]+=15
    env['Most_Kills'][3]+=19
    env['NXRoundEnd']()
    assert 'Base ×2   живы 1/2   всего 1200   ср. 600' in chat('-stats')
    assert 'Base ×1   живы 1/1   всего 2200' in chat('-stats', 2)
    assert 'всего 1300   ср. 650' in chat('-taken')
    assert 'Base ×2   200 зол.   600' in chat('-value')
    assert 'нет записанных данных' in chat('-heal')
    logs.clear()
    env['NXSummary'](0)
    assert 'Выжили 1/2   Прорыв с линии 1   Засыл против команды 220' in logs[0][1]
    env['NXSummary'](4)
    assert logs[1][0] == 4 and 'Засыл против команды 420' in logs[1][1]
    env['NXBoardTick']()
    assert column(35)[1]=='Живы  2/3'
    assert column(36)==['Player0','1/2','15','1200','1300','—','600','1',' '],column(36)
    assert column(37)==['Player2','1/1','19','2200','0','—','2200','0',' ']
    assert column(0)==['Волна 10   1/1','Base','Вся армия']
    assert column(2)==['Урон','1200','1200']
    assert '220 дер.' in column(35)[-1] and '420 дер.' in column(38)[-1]
    assert not tags[env['NXTags'][38]].visible
    event.player,event.target=2,first
    env['NXPick']()
    assert '+50%' in column(43)[1] and not tags[env['NXTags'][43]].visible
    event.player=4
    env['NXPick']()
    assert env['NXTags'][45] is None
    event.player=0
    units[second].code='upgrade-after-round'
    event.target=second
    env['NXPick']()
    assert '-50%' in column(41)[1] and tags[env['NXTags'][41]].visible
    assert column(41)[0].startswith('Base ')
    env['NXUnpick']()
    assert env['NXTags'][41] is None
    inspection=chat('-unit')
    assert 'среднее\nУрон 300 / 600' in inspection and 'Получено 1000 / 650' in inspection, inspection
    assert 'Лечение' not in inspection, inspection
    upgraded = unit(0, 'replacement')
    copy = env['LoadInteger'](env['NXBook'], second, -1)
    env['NXTransfer'](copy, upgraded)
    assert env['LoadInteger'](env['NXBook'], second, -1) == 0
    assert 'Выберите свою постройку' in chat('-unit')
    event.target = upgraded
    env['NXPick']()
    assert chat('-unit') == inspection
    event.target=ally_tower
    env['NXPick']()
    assert 'Выберите свою постройку' in chat('-unit')
    assert '2200' in column(41)[1]
    assert 'нет записанных данных' in chat('-stats', 4)
    advance(7.1)
    env['NXBoardTick']()
    assert env['NXTags'][41] is None and env['NXTags'][43] is None
    print('Reports: copies, snapshots, replacement, summons, privacy, deaths, overkill, leak count OK')

    env['Now_Level']=11
    env['NXRoundStart']()
    assert not tags
    assert env['NXRows']==env['NXCopies']==0 and env['NXLeaks'][0]==0
    env['NXTrack'](enemy)
    for i in [3,0,6,2,4,5,1]:
        member,_=spawn(f'Grade{i}', 0 if i==0 else i*100, hero=i==5)
        damage(member, enemy, 100+i*100)
    env['NXRoundEnd']()
    env['NXBoardTick']()
    assert column(0)[1:-1]==['Grade6','Grade5','Grade4','Grade3','Grade2']
    assert column(2)[-1]=='2800'
    before=set(tags)
    for _ in range(6):
        advance(1.)
        env['NXBoardTick']()
    assert column(0)[1:-1]==['Grade1','Grade0'] and column(2)[-1]=='2800'
    assert set(tags)==before
    for _ in range(6):
        advance(1.)
        env['NXBoardTick']()
    assert '1/2' in column(0)[0]
    page1=chat('-STATS')
    page2=chat('-stats 2')
    assert re.findall('Grade[0-9]',page1)==['Grade6','Grade5','Grade4','Grade3','Grade2']
    assert re.findall('Grade[0-9]',page2)==['Grade1','Grade0']
    assert 'Герой Grade5' in page1 and '1/2' in page1 and '2/2' in page2
    assert page1==chat('-stats 0') and page2==chat('-stats 9999')
    assert not chat('-statsx')
    event.target=first
    env['NXPick']()
    assert 'Выберите свою постройку' in chat('-unit'), 'previous wave handle reused'
    assert 'Grade0' not in chat('-value 2') and 'Grade1 ×1   100 зол.   200' in chat('-value')
    assert re.findall('Grade[0-9]',chat('-taken 2'))==['Grade5','Grade1']
    assert 'нет записанных данных' in chat('-heal 2')
    print('Reports: 5+2 sorting, page bounds, hero flag, zero price and absent healing omitted OK')

    env['Now_Level']=12
    env['NXRoundStart']()
    patient,_=spawn('Tank')
    healer,home=spawn('Healer')
    env['NXShield'](patient,400.,5.)
    damage(enemy,patient,100)
    assert units[patient].hp==units[patient].maximum==1000
    assert env['NXGuard'](patient)==300 and env['NXHurt'][1]==0
    env['NXShield'](patient,200.,5.)
    assert env['NXGuard'](patient)==300
    advance(2.)
    env['NXShield'](patient,800.,5.)
    advance(3.)
    assert env['NXGuard'](patient)==800, 'old shield timer cancelled stronger shield'
    damage(enemy,patient,1000)
    assert units[patient].hp==800 and env['NXGuard'](patient)==0
    env['NXWound'](patient,.4,5.)
    env['NXHeal'](healer,patient,200.)
    assert units[patient].hp==880
    advance(5.1)
    env['NXHeal'](healer,patient,500.)
    env['NXHeal'](healer,patient,500.)
    assert units[patient].hp==1000 and env['NXHealed'](patient)==200
    assert env['NXHurt'][1]==200
    env['NXRoundEnd']()
    env['NXBoardTick']()
    assert column(4)==['Лечение','—','200','200']
    assert 'Healer ×1   живы 1/1   всего 200   ср. 200' in chat('-heal')
    assert 'Tank' not in chat('-heal')
    event.target=home
    env['NXPick']()
    assert 'Лечение Next 200 / 200' in chat('-unit')
    print('Reports: shield consumption, replacement, stale timer, max life, wound, overheal OK')

    # Independent bonuses use the original hit. Apply the mark once, then absorb the shield.
    # An immediate secondary spell from the same fighter must not consume a second basic hit.
    env['Now_Level']=13
    env['NXRoundStart']()
    sniper,_=spawn('Shooter')
    dummy=unit(10,'dummy')
    env['NXTrack'](dummy)
    env['NXShield'](dummy,60.,3.)
    hits=[]
    env.update(NHxHit=lambda s,t,v,b: 1.25*v if b else v,
               NFxHit=lambda s,t,v,b: 1.60*v if b else v,
               NCxHit=lambda s,t,v,b: 1.15*v if b else v,
               NFxMarked=lambda _: 1.15,
               NHxActual=lambda s,t,v: hits.append(v))
    damage(sniper,dummy,200)
    assert isclose(units[dummy].hp,600.) and isclose(env['NXPersonal'][1],400.)
    damage(sniper,dummy,100,basic=False)
    assert isclose(units[dummy].hp,485.) and isclose(env['NXDealt'][1],515.)
    assert len(hits)==1 and isclose(hits[0],400.)
    damage(sniper,dummy,300)
    assert len(hits)==2 and isclose(hits[1],485.)
    assert isclose(env['NXPersonal'][1],1000.) and isclose(env['NXDealt'][1],1000.)
    env['NXRoundEnd']()
    print('Damage: additive bonuses, mark before shield, secondary hit, actual damage callback OK')

    env['Now_Level']=9
    assert 'Затем арена' in chat('-waves')
    env['Now_Level']=20
    assert re.findall(r'(?m)^(\d+) ',chat('-waves'))==['31','32','33']
    env['NXRoundStart']()
    right, right_tower=spawn('East', owner=6)
    spawn('West',owner=0)
    env['NXRoundEnd']()
    for viewer in (0,2,4,6,8):
        event.viewer=viewer
        env['NXPageTick']=0
        env['NXBoardTick']()
        visible={i for i,k in enumerate(env['NXTags'][:41]) if k and tags[k].visible}
        expected=({0,1,2,3,4,35,36,37} if viewer in (0,2) else
                  {30,31,32,33,34,38,39,40} if viewer in (4,6) else set())
        assert visible==expected,(viewer,visible)
    event.viewer=event.player=4
    event.target=right_tower
    env['NXPick']()
    assert 'Средний 0' in column(45)[1] and '%' not in column(45)[1]
    env['AE']=True
    env['NXBoardTick']()
    assert not tags
    print('Field reports: allied visibility on wave 20, cards, totals, paging and cleanup OK')
    print('Forecast: arena and 20 → 31 transition OK')


if __name__ == '__main__':
    here = Path(__file__).parent
    exercise(Path(sys.argv[1]).read_text(encoding='utf8') if len(sys.argv)>1 else
             '\n'.join((here / file).read_text(encoding='utf8') for file in ('runtime.j','reports.j','events.j')))
