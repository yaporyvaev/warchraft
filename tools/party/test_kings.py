"""Exercise the actual voice scheduler with synchronized clocks and fake natives.

Run python3 tools/party/test_kings.py. Playback and repeated selection still
need testing in the 1.26 client. No generated map, local audio or MPQ required.
"""
import re
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'next'))
from test_reports import translate


def exercise():
    script = (HERE/'kings.j').read_text(encoding='utf8')
    assert not re.search(r'GetLocalPlayer|GetRandom|GetSound|TriggerSleep|SyncSelections', script)
    # The existing JASS test adapter recognizes global assignments by NX prefix.
    script = re.sub(r'\bFK(\w+)', r'NXFK\1', script)
    script = script.replace('FunVoiceUntil', 'NXVoiceUntil')
    script = script.replace('(msFK+1249)/1000', '(msFK+1249)//1000')
    reports, tags, sounds, stops = [], [], [], []
    pick = SimpleNamespace(pid=2, unit=10)

    def noop(*args):
        pass

    def play(handle):
        assert len(stops) == len(sounds), 'overlapping voices'
        assert handle.startswith('Party\\') and handle.endswith('.mp3')
        sounds.append(int(handle[6:-4]))

    state = dict(
        null=None, true=True, false=False, I2S=str, I2R=float, IMaxBJ=max,
        ModuloInteger=lambda x, y: x % y, FunRand=lambda n: 0,
        CreateTrigger=object, TriggerRegisterPlayerUnitEvent=noop, TriggerAddAction=noop,
        Player=int, GetPlayerId=int, EVENT_PLAYER_UNIT_SELECTED=0,
        GetTriggerPlayer=lambda: pick.pid, GetTriggerUnit=lambda: pick.unit,
        CreateSound=lambda path, *_: path, SetSoundChannel=noop, SetSoundVolume=noop,
        SetSoundDuration=noop, StartSound=play, StopSound=lambda h, *_: stops.append(h),
        bj_FORCE_ALL_PLAYERS=0, DisplayTimedTextToForce=lambda *args: reports.append(args[-1]),
        FunFloat=lambda *args: tags.append(args), UNIT_STATE_MAX_LIFE=1,
        GetWidgetLife=lambda k: 100., GetUnitState=lambda k, t: 100.,
        FunOn=True, FunTime=0, FunBattle=False, FunWave=0,
        FunKing=[10, 11], FunDuration=[4250]*41, FunLine=list(map(str, range(41))),
        NXVoiceUntil=0, NXFKTurn=0, NXFKVoice=None,
    )
    for name in re.findall(r'array (NXFK\w+)', script):
        state[name] = [0]*44
    for name in ('FunAtKing','FunLeaks','FunHits','FunCrowd','FunFails'):
        state[name] = [0]*8
    state['FunLow'] = [100, 100]
    for name in re.findall(r'^function (NXFK\w+)', script, re.M):
        translate(script, name, state)

    def run(name, *args):
        return state['NXFK'+name](*args)

    def tick(t):
        state['FunTime'] = t
        run('Tick')

    run('Init')
    indices = []
    for cue, count in enumerate(state['NXFKVariants']):
        if count:
            indices.extend(range(cue, cue+count))
    assert indices == list(range(1,21))
    run('Intro')
    tick(1)
    assert state['NXVoiceUntil'] == 6 and sounds == [1]
    tick(5)
    assert sounds == [1]
    tick(6)
    assert sounds == [1,21]
    assert 'Запада' in reports[0] and 'Востока' in reports[1]
    assert tags == [(10, '|cffffce521|r'), (11, '|cff7edaff21|r')]

    # Critical thresholds bypass 30 s, with the highest of concurrent events first.
    state.update(FunBattle=True, FunWave=1, FunHits=[1,1], FunLow=[20,9])
    run('Start')
    tick(8)
    tick(11)
    assert sounds[-1] == 34
    tick(16)
    assert sounds[-1] == 13
    state['FunLow'][0] = 9
    tick(21)
    assert sounds[-1] == 14
    run('Save', 0)
    tick(26)
    assert sounds[-1] == 15
    run('Save', 0)
    tick(31)
    assert len(sounds) == 6
    # A new wave allows the same emergency again, even beyond six plays.
    state.update(FunWave=2, FunLow=[100, 20], FunHits=[0, 1])
    run('Start')
    tick(32)
    assert sounds[-1] == 33 and len(sounds) == 7

    # Cooldown is per king. Repeated clicks do not accumulate across selectors.
    state.update(FunBattle=False, FunTime=55)
    for _ in range(5):
        run('Select')
    tick(55)
    assert len(sounds) == 7
    tick(56)
    for pid in (0, 0, 2, 0, 0):
        pick.pid = pid
        run('Select')
    tick(57)
    assert len(sounds) == 7
    run('Select')
    tick(58)
    assert sounds[-1] == 20
    state.update(FunOn=False)
    run('Reset')
    assert len(stops)==len(sounds) and state['NXVoiceUntil']==0
    run('Intro')
    tick(100)
    assert len(sounds)==8 and state['NXFKPending'][:2]==[0,0]

    state.update(FunOn=True, FunWave=3, FunBattle=True, FunHits=[0,0],
                 FunLow=[100,100], FunCrowd=[10,11])
    run('Start')
    tick(101)
    tick(106)
    group = [(x-1)%20+1 for x in sounds[-2:]]
    group.append(run('Draw',5,0))
    assert set(group)=={5,6,7} and run('Draw',5,0)!=group[-1]
    state.update(FunWave=4, FunAtKing=[1,0,1,0,0,0,0,0])
    run('Start')
    tick(140)
    assert sounds[-1] in (8,9)
    state.update(FunBattle=False, FunWave=9, FunTime=180)
    run('Ten')
    state.update(FunWave=10, FunBattle=True, FunCrowd=[0,0], FunAtKing=[0]*8)
    run('Start')
    tick(180)
    assert sounds[-1] in (18,38)
    state.update(FunBattle=False, FunTime=211)
    run('End')
    tick(211)
    tick(216)
    assert set(sounds[-2:])=={19,39}
    # Draw a full cycle from each cue on both sides, using the real selector.
    run('Stop')
    for side in (0,1):
        for cue,count in enumerate(state['NXFKVariants']):
            seen=set()
            for _ in range(count):
                state['NXFKPending'][side]=cue
                run('Play',side)
                clip=sounds[-1]
                seen.add(clip)
                assert tags[-1]==(10+side, ('|cffffce52','|cff7edaff')[side]+str(clip)+'|r')
                assert reports[-1].endswith('|r  '+str(clip))
                run('Stop')
            assert seen==set(range(cue+20*side,cue+20*side+count))
    print('King voices: 40 clips, two speakers, priority, cooldown, selection and reset OK')


if __name__ == '__main__':
    exercise()
