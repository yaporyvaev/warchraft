"""Check both release histories, including the shared LAN additions."""
from winter_checks import ICONS, SHEETS, rows, terrain, normalize_wave, check_units
import json
import re
import struct
import sys
from hashlib import sha256
from pathlib import Path
from map import archive, close, read, root

BASES = {
    'ExTD': '218942ab698422f0896c575fc4a17f5f17cec2e2d5a02fafa59a556db28a8e2b',
    'ExTD Next': 'd8416fcd54021a96310189692c9512709b3e082750f973b96c372eba77ad1afc',
}
JASS = r'scripts\war3map.j'
WINTER = 'Winter\\'
NEXT_WINTER = '629205d06369a4edbb6e641a9d18b977c5f7cddf1e32593740c0b469ee8d4cac'
WAVE_SHA = {
    'ExTD v0.3': 'fcd0df11af6c38ac2b1c0a8786d3db96e94d87ed57fde8fd01176141129a3cd4',
    'ExTD Next v0.4': '07eb046eb510fde8f2bf16d82d1cf696ee6e75c42cd1dbf33f7a786a08c65c7d',
}
FIRST_PARTY = {'ExTD v0.4': 'ExTD v0.3', 'ExTD Next v0.5': 'ExTD Next v0.4'}
PARTY_SHA = {
    'ExTD v0.4': 'cf99c831bad4fd4ad11cad558fb4ad2b6f375092c569f35a6ce2b1d75a362c07',
    'ExTD Next v0.5': 'b4249541e6d417a74f7d703f198d4367e175056e47806624da345393a0c3df05',
}
PARTY_BASE = {'ExTD v0.5': 'ExTD v0.4', 'ExTD Next v0.6': 'ExTD Next v0.5'}
VOICE_FILES = [rf'Party\{i}.mp3' for i in range(1,41)]
FIRST_VOICES = VOICE_FILES[:20]+VOICE_FILES[25:]


def unpack(path):
    archive(path)
    try:
        data = {n: read(n) for n in read('(listfile)').decode().splitlines()}
        assert all(content is not None for content in data.values())
        return data
    finally:
        close()


def gameplay(script):
    # Remove only the decorative hooks, version labels, credits and F9 text.
    body = re.sub(r'(?ms)^function WinterWorker takes .*?^endfunction\n', '', script)
    ignore = ('//', 'call WinterWorker(', r'call AddSpecialEffect("Winter\\',
              'call SetDayNightModels(', 'call SetAmbientDaySound(',
              'call SetAmbientNightSound(', 'call SetTerrainFogEx(',
              'call CreateQuestBJ(2,"ExTD Next v')
    return [s.replace('v0.2','v0.1') for s in body.splitlines() if not s.startswith(ignore)]


def check_scene(data, script, is_next):
    models = {n for n in data if n.startswith(WINTER) and n.endswith('.mdx')}
    art = set(re.findall(r'"(Winter\\\\\w+\.mdx)"', script))
    assert {s.replace('\\\\','\\') for s in art} == models-{WINTER+"Grinch.mdx",WINTER+"Parcel.mdx"}
    rows = data['war3map.imp'][8:].split(b'\0')[:-1]
    assert len(rows) == struct.unpack_from('<I',data['war3map.imp'],4)[0]
    for n in data:
        if n.startswith(WINTER):
            assert rows.count(b'\r'+n.encode()) == 1, n
            assert data[n] == (root/'source'/n.replace('\\','/')).read_bytes()
    placements = re.findall(r'call AddSpecialEffect\("Winter\\\\(\w+)\.mdx",(-?\d+)\.,(-?\d+)\.\)', script)
    assert len(placements) == (298 if is_next else 294)
    assert len(set(placements)) == len(placements)
    for model, x, y in placements:
        x, y = int(x), int(y)
        assert not model.startswith('West' if x>0 else 'East')
        mdx = data[WINTER+model+'.mdx']
        # MODL bounds include both solid geometry and additive light quads.
        pos = mdx.index(b'MODL')+8+80+260+4
        left, bottom, _, right, top, _ = struct.unpack_from('<6f',mdx,pos)
        for cx in (-4544,4544):
            assert (x+right < cx-1248 or x+left > cx+1248 or
                    y+top < 2944 or y+bottom > 5184), (model,x,y,'grid')
            if y < 2944:
                assert x+right < cx-384 or x+left > cx+384, (model,x,y,'lane')
    assert script.count('call WinterWorker(')==5
    assert 'call WinterWorker(GetTrainedUnit())' in script
    assert 'GetUnitTypeId(GetTrainedUnit())==$65303033' in script
    assert script.count('.,4724.)') == (4 if is_next else 0)
    print(len(models),'models,',len(placements),'placements outside grids and central lanes')


def check_catalogs(path, is_next):
    digest = sha256(path.read_bytes()).hexdigest()
    folder = root/('balance/next' if is_next else 'balance')
    for section in ('','heroes','sends'):
        atlas = json.loads((folder/section/'atlas.json').read_text(encoding='utf8'))
        assert atlas['version']==path.stem and atlas['sha256']==digest
    print(path.name, 'catalogs verified', digest)


def verify_reports(path):
    previous = root/'ExTD Next v0.2.w3x'
    verify(previous)
    old, new = unpack(previous), unpack(path)
    assert old.keys() == new.keys()
    assert {k for k in old if old[k]!=new[k]} == {JASS, 'war3map.w3i'}
    for before, after in [(previous.read_bytes()[:512], path.read_bytes()[:512]),
                          (old['war3map.w3i'], new['war3map.w3i'])]:
        assert after == before.replace(previous.stem.encode(),path.stem.encode())
    def functions(data):
        script = data[JASS].decode().replace(path.stem, previous.stem)
        return dict(re.findall(r'(?ms)^function (\w+) (.*?)^endfunction',script))
    before, after = functions(old), functions(new)
    assert before.keys() <= after.keys()
    assert {k for k in before if before[k]!=after[k]} == {
        'B5X','NXPick','NXShow','NXRoundStart','NXRoundEnd','NXBoot'}
    assert all(k.startswith('NX') for k in after.keys()-before.keys())
    assert f'call SetMapName("{path.stem}")'.encode() in new[JASS]
    check_scene(new,new[JASS].decode(),True)
    assert sha256(path.read_bytes()).hexdigest() == "7d4fa046bda1fd324ecfad6847a9afabb71076d20659cd68abde7a4a7637e2cc"


def verify_waves(path, previous):
    verify(previous)
    old, new = unpack(previous), unpack(path)
    assert old.keys() == new.keys()
    assert {k for k in old if old[k]!=new[k]} == {JASS, 'war3map.w3i'}
    for before, after in [(previous.read_bytes()[:512], path.read_bytes()[:512]),
                          (old['war3map.w3i'], new['war3map.w3i'])]:
        assert after == before.replace(previous.stem.encode(),path.stem.encode())
    script = new[JASS].decode()
    expected = old[JASS].decode().replace(previous.stem, path.stem)
    assert f'call SetMapName("{path.stem}")' in script
    assert script.count('call CreateQuestBJ(2,"Волны 4–8"') == 1
    stripped = re.sub(r'(?m)^call CreateQuestBJ\(2,"Волны 4–8".*?\n', '', script)
    pattern = r'(?ms)^function DuoScaleWave takes .*?^endfunction'
    # The same releases also received the upstream LAN wave fixes.
    def functions(text):
        return dict(re.findall(r'(?ms)^function (\w+) (.*?)^endfunction',text))
    before, after = functions(expected), functions(stripped)
    assert after.keys()-before.keys() == {'EastHasActivePlayer'}
    assert before.keys() <= after.keys()
    assert {k for k in before if before[k]!=after[k]} == {
        'D4X','DuoLaneClear','DuoReward','DuoScaleWave','EDX','EHX','EKX','ENX',
        'ETX','J5E','NYE','N_E','RYE','RZE','VKX'}
    assert 'boolean waveSpawning=false' in stripped
    assert 'if EastHasActivePlayer() then' in after['NYE']
    source = unpack(root/'ExTD v0.5.w3x')[JASS].decode()
    assert re.search(pattern, script)[0].splitlines() == re.search(pattern, source)[0].splitlines()
    # Current catalogs now describe the LAN releases, not these two archives.
    assert sha256(path.read_bytes()).hexdigest() == WAVE_SHA[path.stem]
    print(path.name, len(new), 'members, verified against', previous.name)


def without_party(script):
    """Keep the original bytes, including whitespace outside the inserted blocks."""
    kept = []
    inside = False
    blocks = 0
    for line in script.splitlines(keepends=True):
        if line.strip() == b'// PARTY BEGIN':
            assert not inside, 'nested party block'
            inside = True
        elif line.strip() == b'// PARTY END':
            assert inside, 'unmatched party end'
            inside = False
            blocks += 1
        elif not inside:
            kept.append(line)
    assert blocks and not inside, 'missing or unclosed party block'
    return b''.join(kept)


def check_party(path, previous):
    """Shared with the classic pre-release check, before catalog regeneration."""
    first = path.stem in FIRST_PARTY
    voices = FIRST_VOICES if first else VOICE_FILES
    assert previous.stem == (FIRST_PARTY if first else PARTY_BASE)[path.stem]
    assert sha256(previous.read_bytes()).hexdigest() == (WAVE_SHA if first else PARTY_SHA)[previous.stem]
    assert path.stat().st_size <= 8 * 1024 * 1024
    old, new = unpack(previous), unpack(path)
    expected = old.keys() | set(voices)
    assert new.keys() == expected, new.keys() ^ expected
    altered = {name for name in old if old[name] != new[name]}
    assert altered == {JASS, 'war3map.w3i', 'war3map.imp'}, altered
    for before, after in [(previous.read_bytes()[:512], path.read_bytes()[:512]),
                          (old['war3map.w3i'], new['war3map.w3i']),
                          (old[JASS] if first else without_party(old[JASS]), without_party(new[JASS]))]:
        assert after == before.replace(previous.stem.encode(), path.stem.encode())
    script = new[JASS].decode()
    assert f'call SetMapName("{path.stem}")' in script
    arrays = set(re.findall(r'(?m)^\w+ array (\w+)', script.split('endglobals')[0]))
    for fn, body in re.findall(r'(?ms)^function ((?:Fun|FK|FA|FB)\w+) takes (.*?)^endfunction', script):
        locals_used = set(re.findall(r'\b(?:integer|real|boolean|string|unit|trigger|timer|player|group|sound|texttag)\s+(\w+)', body))
        assert not arrays & locals_used, (fn, arrays & locals_used)

    before, after = old['war3map.imp'], new['war3map.imp']
    # Keep the original import entries byte-for-byte, followed by ordered audio paths.
    version, count = struct.unpack_from('<II', before)
    original = before[8:]
    if not first:
        suffix = b''.join(b'\r'+n.encode()+b'\0' for n in FIRST_VOICES)
        assert original.endswith(suffix)
        original = original[:-len(suffix)]
        count -= len(FIRST_VOICES)
    prefix = struct.pack('<II', version, count + len(voices)) + original
    assert after == prefix + b''.join(b'\r'+n.encode()+b'\0' for n in voices)
    assert len({new[n] for n in voices}) == len(voices)
    for n in voices:
        clip = new[n]
        assert clip == (root/'source'/n.replace('\\','/')).read_bytes(), n
        assert len(clip) > 4 and (clip.startswith(b'ID3') or
                                  (clip[0] == 255 and clip[1] & 0xe6 == 0xe2)), n
    check_scene(new, script, path.stem.startswith('ExTD Next'))
    print(path.name, len(new), 'members, voices and baseline verified against', previous.name)


WAVE_BASE = {'ExTD v0.6': 'ExTD v0.5', 'ExTD Next v0.7': 'ExTD Next v0.6'}
VOICE_SHA = {
    'ExTD v0.5': '811b0a15ab7520cf6f415716b1158ad17ed823e2a8a4cfb8eab534798ca27955',
    'ExTD Next v0.6': '7a4cad8aa9dc857f9d988eb2b5854d37059d512cca318dc11741a68f6086b8f2',
}


def check_base_waves(path):
    previous = root/(WAVE_BASE[path.stem]+'.w3x')
    assert sha256(previous.read_bytes()).hexdigest() == VOICE_SHA[previous.stem]
    old, new = unpack(previous), unpack(path)
    assert old.keys() == new.keys() and path.stat().st_size <= 8*1024*1024
    assert {k for k in old if old[k]!=new[k]} == {JASS, 'war3map.w3i'}
    for before, after in [(previous.read_bytes()[:512], path.read_bytes()[:512]),
                          (old['war3map.w3i'], new['war3map.w3i'])]:
        assert after == before.replace(previous.stem.encode(),path.stem.encode())
    script = new[JASS].decode()
    assert f'call SetMapName("{path.stem}")' in script
    assert 'DuoScaleWave' not in script and 'DuoDiceTwice' not in script
    # Compare the complete script outside the retired scaling, timer and F9 entry.
    expected = old[JASS].decode().replace(previous.stem, path.stem)
    expected = re.sub(r'(?m)^integer array DuoDiceTwice\r?\n', '', expected)
    expected = re.sub(r'(?m)^// Twice the average dice roll.*\n(?:set DuoDiceTwice.*\n){35}', '', expected)
    expected = re.sub(r'(?ms)^// Scale only natural spawns[^\n]*\nfunction DuoScaleWave .*?^endfunction\r?\n', '', expected)
    expected = re.sub(r'(?m)^call DuoScaleWave\(u_1,.*\n', '', expected)
    expected = re.sub(r'(?m)^// Final wave respawns.*\nif Now_Level==35.*\ncall DuoScaleWave\(PE,35,0\)\r?\nendif\r?\n', '', expected)
    expected = expected.replace('TimerStart(OG,0.14,true,','TimerStart(OG,0.18,true,')
    tip = next(line for line in script.splitlines() if line.startswith('call CreateQuestBJ(2,"Выход волн"'))
    assert '0,18 с' in tip and '140 Quilbeast по 200 HP' in tip and '25,2 с' in tip
    assert script == re.sub(r'(?m)^call CreateQuestBJ\(2,"Волны 4–8"[^\r\n]*', lambda _:tip, expected)

    base = root/'BASE.w3x'
    assert sha256(base.read_bytes()).hexdigest() == '41ee26f59724195d3a6b032023afe18f7805e21d2317355a8d0b31ca033ded11'
    archive(base)
    try:
        original = read(JASS).decode()
        for key in ('war3mapMisc.txt','war3map.w3a'):
            assert read(key)==new[key]
        for sheet in SHEETS-{r'Units\unitui.slk'}:
            before, after = rows(read(sheet)), rows(new[sheet])
            ids = re.findall(r"(?m)^set WV\[EE\]=(\S+)", original)
            assert len(ids)==35
            for token in ids:
                key = bytes.fromhex(token[1:]).decode() if token.startswith('$') else token.strip("'")
                assert before[key]==after['HWgr' if key=='H05I' else key], (sheet,key)
    finally:
        close()
    def wave_data(text):
        return [s.split('//')[0].strip() for s in text.splitlines()
                if s.startswith(('set WV[EE]=','set ZX=','set VO=','call TimerStart(OG,','call StartTimerBJ(ConstructionTimer,','set XO['))]
    assert wave_data(normalize_wave(script)) == wave_data(original)
    respawn = r'(?ms)^function Y9E takes .*?^endfunction'
    assert re.search(respawn,script)[0].splitlines()==re.search(respawn,original)[0].splitlines()
    print(path.name, len(new), 'members, 35 wave definitions and final respawn match BASE')


def check_next_help(path):
    previous = root/'ExTD Next v0.7.w3x'
    assert sha256(previous.read_bytes()).hexdigest() == 'd7317313be7821403e49dc641a0ca90c477aa3ec7e5d81fd5f4ae5dd82e86951'
    verify(previous)
    old, new = unpack(previous), unpack(path)
    assert old.keys() == new.keys() and path.stat().st_size <= 8*1024*1024
    assert {k for k in old if old[k]!=new[k]} == {JASS, 'war3map.w3i'}
    def renamed(data):
        return data.replace(previous.stem.encode(),path.stem.encode())
    assert path.read_bytes()[:512] == renamed(previous.read_bytes()[:512])
    assert new['war3map.w3i'] == renamed(old['war3map.w3i'])
    # Join only the two F9 descriptions and compare every script byte to v0.7.
    script = new[JASS].decode()
    pattern = r'(?m)^call CreateQuestBJ\(2,"ExTD Next [^"]+","([^"]+)"\+"([^"]+)",'
    parts = re.findall(pattern, script)
    assert [(len(a.encode()),len(b.encode())) for a,b in parts] == [(433,630),(442,664)]
    joined = re.sub(pattern, lambda m: m[0].replace('"+"',''), script)
    assert joined.encode() == renamed(old[JASS])
    print(path.name, len(new), 'members, F9 text and gameplay match', previous.name)


LINE_BASE = {
    'ExTD v0.7': ('ExTD v0.6', '8b7c752d5f21fdb861ee6618978e949a251bc2831f386d7412131acc7a9c4fde', 17),
    'ExTD Next v0.9': ('ExTD Next v0.8', '170a0329badd0e4456f85aaee9b869b22512a30928af05989b76f1192a9aa692', 63),
}


def check_line_breaks(path):
    name, digest, count = LINE_BASE[path.stem]
    previous = root/(name+'.w3x')
    assert sha256(previous.read_bytes()).hexdigest() == digest
    old, new = unpack(previous), unpack(path)
    assert old.keys() == new.keys() and path.stat().st_size <= 8*1024*1024
    assert {k for k in old if old[k]!=new[k]} == {JASS, 'war3map.w3i'}
    def renamed(data):
        return data.replace(name.encode(), path.stem.encode())
    assert path.read_bytes()[:512] == renamed(previous.read_bytes()[:512])
    assert new['war3map.w3i'] == renamed(old['war3map.w3i'])
    lines = renamed(old[JASS]).splitlines(keepends=True)
    assert sum(line.count(b'|n') for line in lines if not line.lstrip().startswith(b'//')) == count
    expected = b''.join(line if line.lstrip().startswith(b'//') else line.replace(b'|n', br'\n')
                        for line in lines)
    assert new[JASS] == expected
    print(path.name, len(new), 'members,', count, 'JASS line breaks, gameplay and TXT unchanged')


GOLD_BASE = {
    'ExTD v0.8': ('ExTD v0.7', '21d211c4dc3a52b4c32e20dd59c8beb843eb841b50086e8427a8ac0d79464a30'),
    'ExTD Next v0.10': ('ExTD Next v0.9', 'e78f7a1a7b18cda25bfee2211eb5d31358358617ee951382270a883e13df5174'),
}


def check_gold(path):
    name, digest = GOLD_BASE[path.stem]
    previous = root/(name+'.w3x')
    assert sha256(previous.read_bytes()).hexdigest() == digest
    old, new = unpack(previous), unpack(path)
    assert old.keys() == new.keys() and path.stat().st_size <= 8*1024*1024
    assert {k for k in old if old[k]!=new[k]} == {JASS, 'war3map.w3i'}
    def renamed(data):
        return data.replace(name.encode(), path.stem.encode())
    assert path.read_bytes()[:512] == renamed(previous.read_bytes()[:512])[:512]
    assert new['war3map.w3i'] == renamed(old['war3map.w3i'])

    # Read the per-player divisors from the original 4v4 archive, in FWE branch order.
    archive(root/'BASE.w3x')
    try:
        original = read(JASS).decode().split('function FWE takes')[1].split('endfunction')[0]
    finally:
        close()
    payouts = re.findall(r'(?m)^call SetPlayerState\( Player\(([04])\).*?Nagrada / (\d)', original)
    assert [team for team,_ in payouts] == list('44444440000000')
    branches = iter(payouts)
    def restore_share(match):
        team, divisor = next(branches)
        assert match[1] == team and int(match[2]) * int(divisor) == 4
        share = 'Nagrada' if divisor=='1' else f'(Nagrada/{divisor})'
        return f'call DuoReward({team},{share}*2,TriggerUnit)'
    expected, count = re.subn(r'call DuoReward\(([04]),Nagrada\*([124]),TriggerUnit\)',
                              restore_share, renamed(old[JASS]).decode())
    assert count == len(payouts)
    script = new[JASS].decode()
    assert script.count('call CreateQuestBJ(2,"Золото за прорывы",') == 1
    script = re.sub(r'(?m)^(?:call CreateQuestBJ\(2,"Золото за прорывы",|// BASE rounds down ).*\n', '', script)
    assert script == expected
    print(path.name, len(new), 'members, 14 king payouts match BASE, other gameplay unchanged')


def verify(path):
    if path.stem in GOLD_BASE:
        verify(root/(GOLD_BASE[path.stem][0]+'.w3x'))
        check_gold(path)
        return check_catalogs(path, path.stem.startswith('ExTD Next'))
    if path.stem in LINE_BASE:
        verify(root/(LINE_BASE[path.stem][0]+'.w3x'))
        return check_line_breaks(path)
    if path.stem == 'ExTD Next v0.8':
        return check_next_help(path)
    if path.stem in WAVE_BASE:
        verify(root/(WAVE_BASE[path.stem]+'.w3x'))
        check_base_waves(path)
        return
    if path.stem in FIRST_PARTY:
        previous = root/(FIRST_PARTY[path.stem]+'.w3x')
        verify(previous)
        assert sha256(path.read_bytes()).hexdigest() == PARTY_SHA[path.stem]
        return check_party(path,previous)
    if path.stem in PARTY_BASE:
        previous = root/(PARTY_BASE[path.stem]+'.w3x')
        verify(previous)
        assert sha256(path.read_bytes()).hexdigest() == VOICE_SHA[path.stem]
        return check_party(path, previous)
    if path.stem == 'ExTD v0.3':
        return verify_waves(path,root/'ExTD v0.2.w3x')
    if path.stem == 'ExTD Next v0.4':
        return verify_waves(path,root/'ExTD Next v0.3.w3x')
    if path.stem == 'ExTD Next v0.3':
        return verify_reports(path)
    line = path.stem.removesuffix(' v0.2')
    previous = root/(line+' v0.1.w3x')
    assert sha256(previous.read_bytes()).hexdigest() == BASES[line]
    old = unpack(previous)
    new = unpack(path)
    altered = {n for n in old.keys() | new.keys()
               if not n.startswith(WINTER) and old.get(n) != new.get(n)}
    is_next = line == 'ExTD Next'
    allowed = ICONS | SHEETS | {JASS, 'war3map.imp', 'war3map.w3i', 'war3map.w3e',r'Units\CampaignUnitStrings.txt'}
    if is_next:allowed.update((r'Units\abilitydata.slk',r'Units\CampaignAbilityStrings.txt'))
    assert altered==allowed,altered^allowed
    terrain(old['war3map.w3e'],new['war3map.w3e'])
    check_units(old,new,is_next)
    header = path.read_bytes()[:512]
    assert header[:4] == b'HM3W' and header[8:].split(b'\0')[0] == path.stem.encode()
    assert header == previous.read_bytes()[:512].replace(previous.stem.encode(),path.stem.encode())
    assert new['war3map.w3i'] == old['war3map.w3i'].replace(previous.stem.encode(),path.stem.encode())
    script = new[JASS].decode().replace('\r\n','\n')
    assert f'call SetMapName("{path.stem}")' in script
    expected = old[JASS].decode().replace('\r\n','\n')
    if is_next:
        guard='elseif NXTime>=NXHeat[laneNx] then'
        assert expected.count(guard)==1
        expected=expected.replace(guard,'elseif NXPhase[laneNx]==2 and NXTime>=NXHeat[laneNx] then')
    assert gameplay(normalize_wave(script)) == gameplay(expected)
    check_scene(new,script,is_next)
    digest = sha256(path.read_bytes()).hexdigest()
    if is_next:
        assert digest == NEXT_WINTER
    else:
        assert digest == "d1980d0ff7aa9a717aee85c9eabe1dc19e7e6b0eab2c624b460d6b3632b548f2"
    print(path.name, len(new), 'members, verified against',previous.name, digest)


if __name__ == '__main__':
    for selected in sys.argv[1:] or [root/(name+'.w3x') for name in GOLD_BASE]:
        verify(Path(selected))
