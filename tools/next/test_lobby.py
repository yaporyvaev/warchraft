"""Static string limits and simulated roster checks for the local Next script."""
import re
import struct
from itertools import product
from pathlib import Path
import sys
from test_reports import translate


# Count UTF-8 bytes as stored, including physical newlines and escape sequences.
# Reserve one byte for the terminating zero. Skip comments and rawcodes.
TOKEN = re.compile(rb"""//[^\r\n]*|'[^'\r\n]{1,4}'|"(?:[^"\\]|\\.)*" """, re.S | re.X)


def check_literals(script):
    sizes = []
    errors = []
    for token in TOKEN.finditer(script):
        if token[0].startswith(b'"'):
            size = len(token[0]) - 2
            sizes.append(size)
            if size > 1023:
                line = script.count(b'\n', 0, token.start()) + 1
                errors.append(f'line {line}: {size} bytes')
    if errors:
        raise ValueError('JASS string exceeds 1023 bytes: ' + ', '.join(errors))
    return len(sizes), max(sizes, default=0)


def test_limits():
    assert check_literals(b'// "ignore"\r\n' + b'"' + b'a'*1023 + b'"') == (1, 1023)
    assert check_literals(br'''call F("a\"//b"+"c",'a"bc')''') == (2, 6)
    assert check_literals(b'"a\r\nb"') == (1, 4)
    try:
        check_literals(('"' + 'я'*512 + '"').encode())
    except ValueError as exc:
        assert '1024 bytes' in str(exc)
    else:
        raise AssertionError('Oversized UTF-8 literal accepted')


def check_slots(info, locations, slots, assigned, controllers):
    """Compare the simulated JASS configuration with the W3I player and force tables."""
    offset = info.index(b'Player 1') - 20
    count, = struct.unpack_from('<I', info, offset)
    assert count == len(slots)
    offset += 4
    players = set()
    for _ in range(count):
        pid, kind, _, fixed = struct.unpack_from('<4I', info, offset)
        assert pid not in players and fixed == 1
        players.add(pid)
        assert kind == {'user':1, 'computer':2}[controllers[pid]]
        offset = info.index(0, offset+16) + 1
        assert struct.unpack_from('<ff', info, offset) == locations[slots[pid]]
        offset += 16  # coordinates and two alliance masks
    forces, = struct.unpack_from('<I', info, offset)
    assert forces == 2
    offset += 4
    for team in range(forces):
        flags, mask = struct.unpack_from('<II', info, offset)
        assert flags & 1 and mask == sum(1 << pid for pid in players if assigned[pid] == team)
        offset = info.index(0, offset+8) + 1


def exercise(script, name, info):
    """Run config and the pre-init part of main. No simulation of Warcraft networking."""
    users = (0, 2, 3, 4, 6, 7)
    teams = {0:0, 2:0, 3:0, 8:0, 4:1, 6:1, 7:1, 9:1}
    controllers, slots, forced, assigned, locations, allies = {}, {}, {}, {}, {}, set()
    settings, messages, timers, ended, initialized = [], [], [], [], []
    noop = lambda *_: None
    env = dict(
        __builtins__={}, true=True, false=False, null=None, Player=int,
        SetMapName=settings.append, SetMapDescription=noop, SetPlayers=settings.append,
        SetTeams=settings.append, SetGamePlacement=noop, MAP_PLACEMENT_TEAMS_TOGETHER=1,
        DefineStartLocation=lambda i,x,y: locations.update({i:(x,y)}),
        SetPlayerStartLocation=slots.__setitem__, ForcePlayerStartLocation=forced.__setitem__,
        SetPlayerColor=noop, ConvertPlayerColor=int, RACE_PREF_HUMAN=1,
        SetPlayerRacePreference=noop, SetPlayerRaceSelectable=noop,
        SetPlayerController=controllers.__setitem__, MAP_CONTROL_USER='user',
        MAP_CONTROL_COMPUTER='computer', SetPlayerTeam=assigned.__setitem__,
        SetPlayerAllianceStateAllyBJ=lambda a,b,v: allies.add((a,b,v)),
        PLAYER_SLOT_STATE_PLAYING=True, InitHashtable=lambda: initialized.append(True),
        CreateTimer=lambda: 1, GetExpiredTimer=lambda: 1, DestroyTimer=noop,
        TimerStart=lambda *args: timers.append(args), EndGame=ended.append,
        DisplayTimedTextToPlayer=lambda pid,x,y,t,text: messages.append((pid,text)),
    )
    # The test interpreter reads one statement per line.
    script = re.sub(r'call SetMapDescription\("[^"]*"\)', 'call SetMapDescription("")', script)
    for fn in ('InitCustomPlayerSlots','InitCustomTeams','config','NXSeats','NXInvalidRoster'):
        translate(script, fn, env)
    env['config']()
    assert settings == [name,8,2]
    assert assigned == teams and controllers == {**dict.fromkeys(users,'user'),8:'computer',9:'computer'}
    assert slots == forced == dict(zip((*users,8,9),range(8)))
    assert set(locations) == set(range(8)) and len(set(locations.values())) == 8
    assert allies == {(a,b,True) for a in teams for b in teams if a!=b and teams[a]==teams[b]}
    check_slots(info, locations, slots, assigned, controllers)

    boundary = 'set HASH = InitHashtable()'
    start = script.index('function main takes ')
    translate(script[start:script.index(boundary,start)] + boundary + '\nendfunction', 'main', env)
    for occupied in product((False, True), repeat=len(users)):
        playing = dict(zip(users,occupied))
        env['GetPlayerSlotState'] = playing.__getitem__
        for log in (messages,timers,ended,initialized):
            log.clear()
        env['main']()
        if playing[3] or playing[7]:
            assert not initialized and timers == [(1,.5,False,env['NXSeats'])]
            timers.pop()[3]()
            assert [pid for pid,text in messages if '10 секунд' in text] == list(range(8))
            assert not ended and timers == [(1,10.,False,env['NXInvalidRoster'])]
            timers.pop()[3]()
            assert ended == [True]
        else:
            assert initialized == [True] and not (timers or ended or messages)
    print('Simulated config, teams, alliances, 64 seat combinations and delayed exit OK')


if __name__ == '__main__':
    test_limits()
    path = Path(sys.argv[1])
    count, longest = check_literals(path.read_bytes())
    print('JASS literals:', count, 'max bytes:', longest)
    exercise(path.read_text(encoding='utf8'), sys.argv[2], (path.parents[1]/'war3map.w3i').read_bytes())
