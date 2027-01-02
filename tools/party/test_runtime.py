"""Simulate the shared round hooks of both assembled JASS scripts."""
import re
import sys
from pathlib import Path
from types import SimpleNamespace
from sync import HERE, ROOT, FILES, AUDIO, clip_length

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'next'))
from test_reports import translate
from test_lobby import TOKEN


def check_text(script, nxt):
    for token in TOKEN.finditer(script.encode()):
        if token[0].startswith(b'"'):
            assert b'|n' not in token[0], token[0][:80]
    # Execute just the single-line F9 calls, keeping the JASS concatenation.
    calls = [line for line in script.splitlines() if line.startswith(
        ('call CreateQuestBJ(2,"Выход волн"', 'call CreateQuestBJ(2,"ExTD Next'))]
    tips = []
    env = dict(__builtins__={}, CreateQuestBJ=lambda _,title,text,icon: tips.append(text))
    translate('function Tips takes nothing returns nothing\n'+'\n'.join(calls)+'\nendfunction', 'Tips', env)
    env['Tips']()
    assert [tip.count('\n') for tip in tips] == ([4,5,4] if nxt else [4])
    assert len(tips[0].split('\n\n')) == 3


def exercise(path, nxt):
    j = path.read_text(encoding='utf8')
    check_text(j, nxt)
    def body(name):
        return re.search(r'(?ms)^function '+name+r' takes .*?^endfunction',j)[0]

    assert ('set FunNext=true' in body('main')) == nxt
    for name, hook in [('main','FunBoot'),('F1E','FunStart'),('G2E','FunEnd'),
                       ('JWE','FunEnd'),('J_E','FunFinal')]:
        fn=body(name)
        assert fn.count(f'ExecuteFunc("{hook}")')==1
        if nxt and hook=='FunEnd':
            assert fn.index('FunEnd') < fn.index('NXRoundEnd')
    assert not re.search(r'GetRandom(Int|Real)', '\n'.join(re.findall(
        r'(?ms)^// PARTY BEGIN\n(.*?)^// PARTY END',j)))
    code = re.sub(r'\bFun', 'NXFun', j).replace('seatFun/4','seatFun//4')
    seen, handlers, destroyed = [], [], []
    event = SimpleNamespace(target=8, damage=80, command='-funoff')
    def noop(*args):
        pass
    def foreach(group, fn):
        for unit in group:
            event.actor=unit
            fn()
    env = dict(true=True,false=False,null=None,Now_Level=1,ZI={0,2,4,6},
        Player=int,IsPlayerInForce=lambda p,g:p in g,GetPlayerSlotState=lambda p:1,
        PLAYER_SLOT_STATE_PLAYING=1,Most_Kills=[0]*9,LKing=8,RKing=9,
        PL=1,LK=2,XA={4},UNIT_STATE_MAX_LIFE=1,EVENT_UNIT_DAMAGED=1,
        GroupClear=set.clear,GroupAddUnit=set.add,ForGroup=foreach,CreateGroup=set,
        IsUnitInGroup=lambda u,g:u in g,GetUnitUserData=lambda u:u+1,
        GetTriggerUnit=lambda:event.target,GetEnteringUnit=lambda:event.target,
        GetWidgetLife=lambda u:100.,GetUnitState=lambda u,t:100.,
        GetEventDamage=lambda:event.damage,GetEventDamageSource=lambda:0,
        GetEnumUnit=lambda:event.actor,IsUnitType=lambda *args:False,UNIT_TYPE_DEAD=2,
        CreateTrigger=object,DestroyTrigger=destroyed.append,CreateSound=lambda *args:1,
        TriggerRegisterPlayerChatEvent=lambda tr,p,c,m:handlers.append((p,c,m)),
        GetEventPlayerChatString=lambda:event.command,CreateTimer=object,
        R2I=int,IMinBJ=min,IMaxBJ=max,RMinBJ=min,RMaxBJ=max,ModuloInteger=int.__mod__,
        NXFunNext=nxt,NXFunBattle=False,NXFunTime=0,NXFunWave=0,NXFunOn=True,
        NXFunTail=2,NXFunHead=0,NXFunNextText=0,NXFunMeter=None,NXFunSeed=31,
        bj_FORCE_ALL_PLAYERS=0,NXCopies=1,NXOwner=[0,0],NXRow=[0,1],
        NXPersonal=[0,80.],NXActor=[None,0],NXAlive=lambda u:True)
    env['ExecuteFunc']=lambda name:env[name]()
    for name in ('TriggerRegisterEnterRectSimple_FIX TriggerAddAction TriggerRegisterUnitInRange '
                 'TriggerRegisterUnitEvent SetSoundVolume TimerStart CreateQuestBJ FKInit FBInit FAInit '
                 'NXFunTick StopSound DisplayTimedTextToForce FKReset FBReset FKStart FBStart').split():
        env[name]=noop
    for name in ('FKEnd','FBEnd','FAEnd'):
        env[name]=lambda n=name:seen.append(n)
    for name in re.findall(r'array (NXFun\w+)',code):
        env[name]=[0]*45
    for name in ('Boot Clips Switch Hit Reach Cross Strike Spawn Survivor ResetKings Start End Final Rand'
                 + (' ReadNext' if nxt else '')).split():
        translate(code,'NXFun'+name,env)
    def run(name,*args):
        return env['NXFun'+name](*args)
    run('Boot')
    assert handlers==[(0,'-funoff',True),(0,'-funon',True)]
    assert {i:d for i,d in enumerate(env['NXFunDuration']) if d}=={
        i:clip_length(AUDIO/f'{i}.mp3') for i in FILES}
    west=(HERE/'lines.txt').read_text(encoding='utf8').splitlines()
    east=(HERE/'east.txt').read_text(encoding='utf8').splitlines()+west[5:]
    assert env['NXFunLine'][1:41]==west+east and len(set(west+east))==25
    assert len(set(run('Rand',100) for _ in range(100)))>40
    run('Switch')
    assert not env['NXFunOn'] and env['NXFunHead']==2
    event.command='-funon'
    run('Switch')
    assert env['NXFunOn']
    for wave in range(1,21):
        env['Now_Level']=wave
        run('Start')
        run('Start')
        assert (env['NXFunMeter'] is None)==nxt
        event.target=4
        for _ in range(2):
            run('Cross')
            run('Reach')
        assert env['NXFunLeaks'][4]==env['NXFunAtKing'][4]==env['NXFunCrowd'][1]==1
        run('Spawn',0)
        if not nxt:
            run('Strike')
        event.target=8
        run('Hit')
        assert env['NXFunLow'][:2]==[20,100]
        env['Most_Kills'][1]+=3
        run('End')
        run('End')
        assert env['NXFunKills'][0]==3 and env['NXFunDamage'][0]==80
        assert env['NXFunTotal'][0]==env['NXFunAlive'][0]==1
        assert not env['NXFunBattle'] and env['NXFunMeter'] is None
    assert len(destroyed)==(0 if nxt else 20) and seen==['FKEnd','FBEnd','FAEnd']*20
    event.target,event.damage=9,90
    for wave in range(31,36):
        env['Now_Level']=wave
        run('Final')
        assert env['NXFunLow'][:2]==[100,100] and env['NXFunWave']==wave
        run('Hit')
        assert env['NXFunLow'][1]==10 and env['NXFunHits'][1]==1
    print(path, 'hooks, clips, toggles, attribution, 20 waves and 5 final waves OK')


if __name__=='__main__':
    for nxt in (False,True):
        exercise(ROOT/('build/next' if nxt else '.')/'source/scripts/war3map.j',nxt)
