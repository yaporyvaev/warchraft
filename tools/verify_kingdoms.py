"""Read-only v0.2 regression checks against each line's released v0.1."""
from winter_checks import ICONS, SHEETS, terrain, normalize_wave, check_units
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


def verify(path):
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
    folder = root/('balance/next' if is_next else 'balance')
    for section in ('','heroes','sends'):
        atlas = json.loads((folder/section/'atlas.json').read_text(encoding='utf8'))
        assert atlas['version']==path.stem and atlas['sha256']==digest
    print(path.name, len(new), 'members, verified against',previous.name, digest)


if __name__ == '__main__':
    for selected in sys.argv[1:] or [root/(line+' v0.2.w3x') for line in BASES]:
        verify(Path(selected))
