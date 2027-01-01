"""Regression invariants shared by classic and Next archive readers."""
import re
from winter_tiles import paint

ICONS={r'ReplaceableTextures\CommandButtons\BTNGrinch.blp',r'ReplaceableTextures\CommandButtonsDisabled\DISBTNGrinch.blp'}
SHEETS={r'Units\unit'+key+'.slk' for key in ('ui','data','balance','abilities','weapons')}


def terrain(old,new):
    assert new==paint(old) and new!=old
    for i,(a,b) in enumerate(zip(old,new)):
        if a==b:continue
        row,col=divmod((i-85)//7,129)
        assert i>=85 and (i-85)%7==4 and not ((a^b)&240)
        assert -3968<=row*128-6144<=2688 and abs(abs(col*128-8192)-4544)<=832


def rows(raw):
    text=raw.decode('utf8').replace('\r\n','\n')
    pairs=re.findall(r'(?m)^C;X1;Y\d+;K"([^"]+)"\n((?:C;X(?!1;Y)[^\n]*\n)*)',text)
    assert len(pairs)==len(dict(pairs))==len(re.findall('(?m)^C;X1;Y',text))
    return dict(pairs)


def unit_sheet(path,old,new):
    before=rows(old)
    after=rows(new)
    wave=after.pop('HWgr')
    if path==r'Units\unitui.slk':
        assert 'Winter\\Grinch.mdl' in wave and 'custom_HWgr' in wave
        for key in ('HXsh','HXdm'):
            if key in before:
                assert after[key]==wave.replace('custom_HWgr','custom_'+key)
                assert before[key]==before['H05I'].replace('custom_H05I','custom_'+key)
                del before[key],after[key]
        for col in (3,5,7):
            wave=re.sub(f'(?m)^C;X{col};K.*$',lambda _:re.search(f'(?m)^C;X{col};K.*$',before['H05I'])[0],wave)
    assert wave==before['H05I'] and after==before,path


def check_units(old,new,is_next):
    for sheet in SHEETS:unit_sheet(sheet,old[sheet],new[sheet])
    for key in ICONS:
        assert new[key].startswith(b'BLP1')
        assert new['war3map.imp'].count(b'\r'+key.encode()+b'\0')==1
    for key in ('Coat',):
        assert new['Winter\\'+key+'.blp'].startswith(b'BLP1')
    key=r'Units\CampaignUnitStrings.txt'
    def entries(blob):
        return dict(re.findall(r'(?ms)^\[(\w+)\]\n(.*?)(?=^\[|\Z)',blob.decode().replace('\r\n','\n')))
    before,after=entries(old[key]),entries(new[key])
    assert after.keys()-before.keys()=={'HWgr'}
    for code in before:
        if code not in ('HXdm','HXsh'):assert before[code].strip()==after[code].strip(),code
    assert 'Name=Гринч' in after['HWgr']
    if is_next:
        assert 'Name=Тень Гринча' in after['HXsh']
        assert r'Missileart=Winter\Parcel.mdl' in after['HXdm']
        assert 'Animprops=alternate' in after['HXdm']
        key=r'Units\abilitydata.slk'
        assert new[key].replace(b'"HWgr"',b'"H05I"')==old[key]
        assert b'"HWgr"' in new[key]
        key=r'Units\CampaignAbilityStrings.txt'
        before,after=entries(old[key]),entries(new[key])
        assert 'Ярость Гринча' in after.pop('AXdm')
        before.pop('AXdm')
        assert before==after


def normalize_wave(script):
    assert script.count("set WV[EE]='HWgr'")==1
    assert script.count('CreateUnit(Player(9),$48303549')==2
    assert script.count('CreateUnit(Player(8),$48303549')==2
    for k in ('u1','u2'):
        guard=f" and GetUnitTypeId({k}) != 'HWgr'"
        assert script.count(guard)==1
        script=script.replace(guard,'')
    return script.replace("set WV[EE]='HWgr'",'set WV[EE]=$48303549')
