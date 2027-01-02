"""Run the actual JASS betting and medal routines against synthetic wave snapshots."""
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'next'))
from test_reports import translate

SCRIPT = (HERE / 'book.j').read_text(encoding='utf-8')
# The existing interpreter recognises global scalar assignments with an NX prefix.
TEST_JASS = re.sub(r'\bFB', 'NXFB', SCRIPT)
SLOTS = (0, 2, 4, 6)


def session():
    assert not re.search(r"GetRandom|GetLocalPlayer|SetPlayerState|CreateUnit|FunGold|FunIncome|FunSent", SCRIPT)
    logs = []
    env = dict(null=None, true=True, false=False, R2I=int, I2S=str, ModuloInteger=lambda x, y: x % y,
               FunName=lambda pid: f'|cff123456<player{pid}>|r',
               FunAnnounce=lambda txt, duration: logs.append((env['FunWave'], txt, duration)))
    for fn in re.findall(r'^function (NXFB\w+) takes', TEST_JASS, re.M):
        translate(TEST_JASS, fn, env)

    def start(seed):
        logs.clear()
        env.update(FunOn=True, FunWave=1, FunRand=random.Random(seed).randrange)
        for key in ('Active', 'Total', 'Alive', 'Kills', 'Leaks', 'Damage', 'Streak', 'Fails', 'Hits'):
            env['Fun' + key] = [0] * 8
        for pid in SLOTS:
            env['FunActive'][pid] = True
        for kind, array, name in re.findall(r'^(integer|boolean|string) (array )?(NXFB\w+)', TEST_JASS, re.M):
            default = dict(boolean=False, integer=0, string='')[kind]
            env[name] = [default] * 160 if array else default
        env['NXFBInit']()
    start(0)
    return env, logs, start


def outcomes():
    env, logs, _ = session()
    for name, count in [('Text', 135), ('Title', 15), ('Comment', 75)]:
        strings = [s for s in env['NXFB' + name] if s]
        assert len(set(strings)) == len(strings) == count
    env.update(NXFBPlayer=0, NXFBOther=2, NXFBLastKills=3, NXFBTarget=4)
    for pid in SLOTS:
        env['FunTotal'][pid] = 4
    # True and false outcomes for every scenario, including strict ties, exactly
    # half the fighters alive, and the difference between 2x and strictly ahead.
    for leaks, hits, alive, dmg, kills, expected in [
        (2, [1, 1], 0, 4, 6, {1, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 15}),
        (0, [0, 0], 4, 2, 2, {2, 9, 12}),
        (0, [0, 2], 2, 3, 5, {2, 5, 8, 9, 15}),
    ]:
        env['FunLeaks'][0] = leaks
        env['FunHits'] = hits
        for pid in SLOTS:
            env['FunAlive'][pid] = alive
            env['FunKills'][pid] = kills if not pid else 2
            env['FunDamage'][pid] = dmg if not pid else 2
        for scenario in range(1, 16):
            env['NXFBPending'] = scenario
            assert env['NXFBWin']() == (scenario in expected), scenario
    env['FunTotal'] = [0] * 8
    env['FunAlive'] = [0] * 8
    env['FunDamage'] = [0] * 8
    for scenario in (4, 6, 10, 12):
        env['NXFBPending'] = scenario
        assert not env['NXFBWin']()
    env['NXFBReset']()
    env['FunWave'] = 4
    env['NXFBEnd']()
    assert not logs


def seasons():
    env, logs, start = session()
    seen = set()
    medals = set()
    for seed in range(150):
        start(seed)
        rand = random.Random(seed + 500)
        targets = []
        for wave in range(1, 21):
            env['FunWave'] = wave
            env['NXFBStart']()
            for pid in SLOTS:
                leak = rand.choice([0, 0, 0, 0, 0, 1, 3, 8])
                env['FunLeaks'][pid] = leak
                env['FunFails'][pid] = env['FunFails'][pid] + 1 if leak else 0
                env['FunStreak'][pid] = 0 if leak else env['FunStreak'][pid] + 1
                env['FunDamage'][pid] = rand.randrange(5000)
                env['FunKills'][pid] = rand.randrange(60)
                env['FunTotal'][pid] = 10
                env['FunAlive'][pid] = rand.randrange(11)
                env['FunHits'][pid // 4] = rand.randrange(3)
            before = len(logs)
            env['NXFBEnd']()
            env['NXFBEnd']()  # A duplicate end notification must not pay or count twice.
            assert len(logs) <= before + 1
            if env['NXFBPending']:
                assert env['NXFBTarget'] == wave + 1 and wave != 10
                targets.append(env['NXFBTarget'])
                seen.add(env['NXFBPending'])
            if wave in (5, 15):
                assert env['NXFBScore'][14] == 50 and env['NXFBScore'][15] == 5
                msg = logs[-1][1]
                for pid in SLOTS:
                    assert msg.count(f'<player{pid}>') == 1
                assert len(msg.encode('utf-8')) < 950
                assert msg.count('\n') == 4
                medals.update(i for i, used in enumerate(env['NXFBClaimed']) if used)
        assert [w for w, _, duration in logs if duration == 12] == [5, 15]
        assert all(text.count('\n') == 1 for _, text, duration in logs if duration == 7)
        assert [w for w, _, duration in logs if duration == 7] == [
            w for target in targets for w in (target - 1, target)]
        assert len(targets) == sum(env['NXFBUsed']) <= 3
    assert seen == set(range(1, 16)), seen
    assert set(range(1, 15)) <= medals, medals

    # Even an idle player has a truthful title in the absence of other counters.
    start(31)
    env['NXFBScore'][15] = 5
    assert env['NXFBTitle'][15] in env['NXFBDecorate'](0)
    # No public prediction for an empty seat. No orphan verdict after a toggle.
    start(8)
    env['FunActive'][4] = False
    for wave in range(1, 21):
        env['FunWave'] = wave
        env['NXFBStart']()
        env['NXFBEnd']()
    assert len(logs) == 2 and all('<player4>' not in msg for _, msg, _ in logs)
    start(9)
    env['FunOn'] = False
    for wave in range(1, 21):
        env['FunWave'] = wave
        env['NXFBStart']()
        env['NXFBEnd']()
    assert not logs
    start(10)
    env['NXFBWindow'][0] = 1
    env['NXFBEnd']()
    assert env['NXFBPending']
    env['NXFBReset']()
    env['FunWave'] = 2
    env['NXFBStart']()
    env['NXFBEnd']()
    assert len(logs) == 1


if __name__ == '__main__':
    outcomes()
    seasons()
    print('Book and medals: texts, outcomes, 150 matches, five-wave totals, toggles, seats OK')
