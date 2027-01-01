"""Cross-check the generated Next script, object data and the two public atlases."""
import json
from pathlib import Path
import re
from heroes import AUROS, BRANCHES, Table, sections

ROOT = Path(__file__).resolve().parents[2]


def atlas(base):
    return json.loads((ROOT / base / 'atlas.json').read_text(encoding='utf-8'))


def verify(src):
    prior = atlas('balance/heroes')
    after = atlas('balance/next/heroes')
    units = atlas('balance/next')
    assert after['sha256'] == units['sha256']
    by_id = {entry['tower']['id']: entry for entry in prior['units']}
    next_by_id = {entry['tower']['id']: entry for entry in after['units']}
    assert by_id.keys() == next_by_id.keys() and len(by_id) == 30
    assert prior['altar']['upgrade'] == after['altar']['upgrade']
    assert after['altar']['upgrade'].split(',') == [x[2].split()[0] for x in BRANCHES]
    assert set(next_by_id).isdisjoint(x['tower']['id'] for x in units['units'])
    assert len({x['slot'] for x in after['units'] if x['level']==1}) == 10
    assert len({x['hotkey'] for x in after['units'] if x['level']==1}) == 10
    j = (src / 'scripts/war3map.j').read_text(encoding='utf-8')
    slk = Table(src / 'Units', 'abilitydata')
    buff = Table(src / 'Units', 'abilitybuffdata')
    descriptions = sections((src / 'Units/CommonAbilityStrings.txt').read_text(encoding='utf-8'))
    for i,branch in enumerate(BRANCHES):
        for rank, (we, ye) in enumerate(zip(branch[2].split(),branch[3].split()),1):
            prev=by_id[we]
            obj=next_by_id[we]
            for field in ('hp','armor','low','high','distance','interval','slot','hotkey','step',
                          'gold','wood','heroGold','heroWood','points','upgrade','path','requires'):
                assert prev[field] == obj[field], (we,field)
            assert obj['fighter']['id'] == ye == prev['fighter']['id']
            assert f"SaveInteger(NHxCfg,'kind','{ye}',{i+1})" in j
            assert f"SaveInteger(NHxCfg,'rank','{ye}',{rank})" in j
            assert obj['tower']['abilities'] == obj['fighter']['abilities']
            assert len(obj['fighter']['abilities'])==rank
            assert obj['fighter']['auto']=='_'
            key=f'XH{3*i+rank:02}'
            assert obj['auras']==[key] and after['abilities'][key]['next']==AUROS[key]
            assert AUROS[key]['text'] in obj['tower']['tip']
            assert all(after['abilities'][a]['tip'] for a in obj['fighter']['abilities'])
            assert obj['tower']['tip']==obj['fighter']['tip']
            badge=f'XH{50+3*i+rank:02}'
            status=f'BH{3*i+rank:02}'
            assert status in buff.rows and status in descriptions
            assert slk.row(badge)[33]=='"'+status+'"'
            assert float(slk.row(badge)[23]) == 0.
            assert AUROS[key]['text'] in descriptions[status]['Buffubertip']
    for family,values in {'XHT':[.05,.07,.10], 'XHD':[-3,-5,-7], 'XHK':[1,2,3], 'XHP':[2,3,4], 'XHM':[-.03,-.06,-.09]}.items():
        assert [float(slk.row(family+str(i))[23]) for i in [1,2,3]] == values
    for i,duration in enumerate([2,.5,1,.25]):
        row=slk.row(f'XHS{i}')
        assert row[2]=='"AHtb"' and row[15]=='"air,ground,enemy"'
        assert float(row[17]) == float(row[18]) == duration and float(row[23]) == 0.
    assert [float(slk.row('A2A7')[i]) for i in [23,24]] == [40.,10.]
    assert [float(slk.row('A19E')[i]) for i in [17,19,23,24,25]] == [15.,25.,25.,1000.,200.]
    assert float(slk.row('A28X')[23]) == .5
    for code,threshold in [('h0IN',10),('h0I0',10),('h0GZ',20),('h0J7',6),('h0J8',6)]:
        data=next(x['fighter']['stats'] for x in after['units'] if x['fighter']['id']==code)
        assert int(data['manaN'])>=threshold and float(data['regenMana'])>0
        if code=='h0IN':
            assert int(data['mana0'])==10 and float(data['regenMana'])==1.
    fighters=[x for x in units['units'] if isinstance(x['tier'],int) and x['fighter']]
    deployed={x['fighter']['id'] for x in fighters}
    revives=dict(re.findall(r"SaveInteger\(NHxCfg,'dead','(\w{4})','(\w{4})'\)",j))
    assert set(revives)==deployed, (set(revives)-deployed,deployed-set(revives))
    assert len(deployed)==len(set(revives.values()))
    long=set(re.findall(r"SaveBoolean\(NHxCfg,'long','(\w{4})',true\)",j))
    assert long=={x['fighter']['id'] for x in fighters if x['distance']>=500}
    abilities=Table(src / 'Units','unitabilities')
    economy=Table(src / 'Units','unitdata')
    for revived in revives.values():
        assert abilities.row(revived)[5]=='"_"'
        assert economy.row(revived)[economy.fields['points']]=='0'
        assert f"set YE[EE]='{revived}'" not in j
    for marker in ('NHxHit(', 'NHxActual(', 'NHxStart()', 'NHxEnd()', 'NHxSpawn(', 'NHxInit()'):
        assert marker in j, marker
    print(f'Heroes: 10 branches / 30 levels / 30 status icons. {len(deployed)} revival forms, {len(long)} long-range forms.')


if __name__ == '__main__':
    verify(ROOT / 'build/next/source')
