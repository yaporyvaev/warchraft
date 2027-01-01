from pathlib import Path
import re,struct,collections
s=Path('source'); backups=Path('tools/preopt')
def orig(n):
 p=backups/n
 if not p.exists():
  p.parent.mkdir(parents=True,exist_ok=True)
  p.write_bytes((s/n).read_bytes())
 return p.read_bytes()
def txt(n):return orig(n).decode('utf8')
def output(n,t):(s/n).write_bytes(t.encode('utf8') if isinstance(t,str) else t)
j=txt('war3map.j').splitlines()
def ids(t):
 return set(re.findall("'([a-zA-Z0-9]{4})'",t))|{bytes.fromhex(k).decode('latin1') for k in re.findall(r'\$([0-9A-F]{8})',t)}
def rows(t):return re.split(r'(?m)(?=^\[....\]\s*$)',t)
def slk(t):return re.split(r'(?m)(?=^C;X1;Y\d+;K")',t)
def idof(r):return r.split('"')[1] if r.startswith('C;X1;Y') else ''
def skin(r):return re.search(r'(?im)^Name=.*\[skin\]',r)
unit='Units/CampaignUnitStrings.txt'
us=rows(txt(unit))
skins={r[1:5] for r in us if skin(r)}
personal=ids('\n'.join(j[19737:19857]))
personal|={r[1:5] for r in us if r.startswith('[u') and 'Builds=h996' in r and r[1:5]!='u00T'}
personal|=ids('\n'.join(l for l in j if l.startswith('set OC[') and int(l[7:l.index(']')])>=16))
removed=ids('\n'.join(j[5778:7497]+j[18573:18765]))-ids((s/'scripts/war3map.j').read_text(encoding="utf8"))
removed={k for k in removed if k[0] in 'heu'}|{'e103','e106','e111','e112','e113','e115','h02K','h10K','h11K'}
for l in j:
 if l.startswith('call Change_ALL_Barracks('):
  arg=l.split('(')[1][:-1].split(',')
  removed|=ids(','.join(a for i,a in enumerate(arg) if i not in (0,7,13,19)))
removed|=ids(next(l for l in j if l.startswith('if GetUnitTypeId(GetEnumUnit()) == $68303233 or')))-{'h023'}
removed|={'e114','e110'}
disabled=personal|skins|removed|{'h223','h234','h235','hs34','hg35'}
assert 'u00T' not in disabled and 'h023' not in disabled
print(len(skins),len(personal),len(removed),sorted(removed))
ads={'A02H','A53J','A63J','S132','A40T','A41T','A42T','A43T','A44T','A45T','A46T','A55T','A65T'}
def clearlist(m):
 before=m[1].split(',')
 after=[k for k in before if k not in disabled|ads]
 if not after and 'e003' not in before and set(before)&{'e103','e106','e111','e112','e113','e115'}:after=['e003']
 return ','.join(after)
def prune(r):
 if r[1:5] in personal:
  return '['+r[1:5]+']'+next(x for x in us if x.startswith('[u00T]'))[6:]
 if r[1:5] in disabled:return ''
 return re.sub(r'(?m)^(Upgrade|Trains|Builds|Sellunits|Researches)=([^\r\n]*)',lambda m:m[1]+'='+','.join(v for v in m[2].split(',') if v not in disabled),r)
output(unit,''.join(map(prune,us)))
ab='Units/CampaignAbilityStrings.txt'
output(ab,''.join(r for r in rows(txt(ab)) if r[1:5] not in ads))
a='Units/unitabilities.slk'
def ability(m):return 'K"'+(clearlist(m) or '_')+'"'
output(a,re.sub(r'K"([A-Za-z0-9]{4}(?:,[A-Za-z0-9]{4})*)"',lambda m:ability(m) if set(m[1].split(','))&ads else m[0],txt(a)))
ui='Units/unitui.slk'
u=slk(txt(ui)); index={idof(r):r for r in u}
wave=ids('\n'.join(l for l in j if l.startswith('set WV[EE]=')))
assert not disabled&wave
shadows=0
def fix(r):
 global shadows
 k=idof(r)
 if k in disabled:
  ref='u00T' if k in personal else 'e003' if k.startswith('e') else 'h00K' if k in ('h02K','h10K','h11K') else 'h023'
  model=re.search(r'^C;X3;K".*"',index[ref],re.M)[0]
  r=re.sub(r'^C;X3;K".*"',lambda m:model,r,flags=re.M)
 if k in wave and 'C;X42;' in r:
  shadows+=1
  r=re.sub(r'^C;X42;K".*"', 'C;X42;K"_"',r,flags=re.M)
 return r
output(ui,''.join(map(fix,u)))
print('wave, shadows',len(wave),shadows)
output('war3mapSkin.txt',re.sub(r'(?m)^RESOURCE_UBERTIP_UPKEEP=[^\r\n]*','RESOURCE_UBERTIP_UPKEEP=Legion TD x20',txt('war3mapSkin.txt')))
output('war3map.wts',re.sub(r'(?m)^(Changes and market|Rating -).*\n','',txt('war3map.wts')))
b=orig('war3map.w3i')
fields=b[12:].split(b'\0',4)
fields[2]=b'\n'.join(l.split(b' link:')[0] for l in fields[2].split(b'\n') if not any(x in l for x in (b'discord',b't.me/',b'@G0mez')))
output('war3map.w3i',b[:12]+b'\0'.join(fields))
print('missing',sorted(disabled-index.keys()))
print('active disabled IDs',[(k,l[:55]) for l in (s/unit).read_text(encoding='utf8').splitlines() if l.startswith(('Builds=','Upgrade=','Trains=')) for k in l.split('=')[1].split(',') if k in disabled][:10])
output('war3map.w3i',(s/'war3map.w3i').read_bytes().replace(b'-> for more info, visit https://bit.ly/ltdNextGen',b''))
