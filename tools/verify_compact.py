from map import *
from hashlib import sha256
import struct,re,collections
from winter_checks import SHEETS, terrain, unit_sheet, normalize_wave
from verify_kingdoms import check_gold, check_line_breaks, check_party, check_base_waves, WAVE_BASE, PARTY_BASE, VOICE_FILES, WAVE_SHA
base=root/'ExTD v0.1.w3x'
target=Path(sys.argv[1]) if len(sys.argv)>1 else root/'ExTD v0.8.w3x'
assert target.stem in ('ExTD v0.3','ExTD v0.5','ExTD v0.6','ExTD v0.7','ExTD v0.8')
current=target.stem=='ExTD v0.8'
party=current or target.stem=='ExTD v0.7' or target.stem in WAVE_BASE or target.stem in PARTY_BASE
if current:
 check_gold(target)
elif target.stem=='ExTD v0.7':
 check_line_breaks(target)
elif target.stem in WAVE_BASE:
 check_base_waves(target)
elif party:
 check_party(target,root/(PARTY_BASE[target.stem]+'.w3x'))
else:
 assert sha256(target.read_bytes()).hexdigest()==WAVE_SHA[target.stem]
if not src.exists():src=root/'BASE.w3x'
assert sha256(src.read_bytes()).hexdigest()=='41ee26f59724195d3a6b032023afe18f7805e21d2317355a8d0b31ca033ded11'
archive(base)
baseline=read('scripts\\war3map.j').decode('utf8')
fixed=['war3map.w3e','war3map.wpm','war3map.doo','war3mapMap.blp','war3map.mmp','war3map.w3a','Units\\unitbalance.slk','Units\\unitweapons.slk','Units\\unitdata.slk','Units\\abilitydata.slk','Units\\upgradedata.slk']
fixed += [n for n in read('(listfile)').decode().splitlines() if '\\loading\\' in n.lower()]
sheets={n:read(n) for n in SHEETS}
original_tiles=read("war3map.w3e")
fixed=[n for n in fixed if n not in SHEETS and n!="war3map.w3e"]
hashes={n:sha256(read(n)).digest() for n in fixed}
close()
archive(target)
assert read('war3mapMap.blp')==(root/'tools/minimap.blp').read_bytes()==(root/'source/war3mapMap.blp').read_bytes()
markers=read('war3map.mmp')
assert markers==(root/'source/war3map.mmp').read_bytes()
assert struct.unpack_from('<II',markers)==(0,6) and len(markers)==104
for n,b in sheets.items():unit_sheet(n,b,read(n))
terrain(original_tiles,read("war3map.w3e"))
for n,d in hashes.items():assert sha256(read(n)).digest()==d,n
j=read('scripts\\war3map.j').decode('utf8')
def body(script,n):return re.search('(?ms)^function '+n+' takes .*?^endfunction',script)[0]
if current:assert j.encode('utf8')==(root/'source/scripts/war3map.j').read_bytes()
arrays=set(re.findall(r'(?m)^\w+ array (\w+)',j.split('endglobals')[0]))
for fn in ('NBE','NYE','Y9E','CollectPackUnit','ClearPackUnits','ReadPackUnits','CollectWaveBuffs','RefreshWaveOrder','CollectMeridian','DuoInherit'):
 locals_used=set(re.findall(r'(?m)^\s*local\s+\w+\s+(\w+)',body(j,fn)))
 assert not arrays & locals_used,(fn,arrays & locals_used)
auto=body(j,'IPX').split('elseif NF==')[0]
assert 'if NF=="" then' in auto and 'set BE="-prccah"' in auto
assert auto.index('call DisableTrigger(F3)')<auto.index('set BE=')<auto.index('call TriggerExecute(C3)')<auto.index('call StartTimerBJ(StartTimer20,false,1.)')
assert body(j,'CIE').count('call TriggerExecute(G3)')==1
assert 'call TriggerAddAction(C3,ref_function_IJX)' in j
for flag in ('pr','cc','ah'):
 assert 'if FA=="'+flag+'" then' in body(j,'IJX')
for k in ['WV','QX','UV','MX','PX']:
 def definitions(t):return [l for l in t.splitlines() if l.startswith('set '+k+'[')]
 assert definitions(normalize_wave(j))==definitions(baseline),k
old=root/'tools/pre2v2'
previous=(old/'war3map.j').read_text(encoding='utf8')
for n in ('UnitTeleportInArena','K1E','KPE','RefreshWaveOrder'):
 expected=body(previous,n)
 if n=='RefreshWaveOrder':expected=re.sub(r'\bu\b','ltdScanUnit',expected)
 assert body(j,n).splitlines()==expected.splitlines(),n
for n in ('XM','OM','RM','IM','JM','KM','MM','PM'):
 assert next(l for l in previous.splitlines() if l.startswith('set '+n+'=Rect(')) in j
for ext in ('w3i','w3e','wpm','doo'):
 n='war3map.'+ext
 if current or ext!='w3i':assert read(n)==(root/'source'/n).read_bytes()
info=read('war3map.w3i')
assert info[12:].split(b'\0',1)[0]==target.stem.encode()
assert f'call SetMapName("{target.stem}")' in j
assert target.read_bytes()[8:18]==target.stem.encode()+b'\0'
p=info.index(b'Player 1')-20
assert struct.unpack_from('<I',info,p)==(8,)
assert struct.unpack_from('<I',target.read_bytes(),22)==(6,)
assert 'call SetPlayers(8)' in body(j,'config')
p+=4
for idx,k in enumerate((0,2,3,4,6,7,8,9)):
 assert struct.unpack_from('<II',info,p)==(k,1 if k<8 else 2)
 p=info.index(0,p+16)+1
 x,y=struct.unpack_from('<ff',info,p)
 assert f'call SetPlayerStartLocation(Player({k}),{idx})' in j
 assert f'call DefineStartLocation({idx},{int(x)}.,{int(y)}.)' in j
 assert f'call SetPlayerTeam(Player({k}),{int(k in (4,6,7,9))})' in j
 control='USER' if k<8 else 'COMPUTER'
 assert f'call SetPlayerController(Player({k}),MAP_CONTROL_{control})' in j
 if k not in (3,7):assert struct.unpack_from('<III',markers,8+16*(0,2,4,6,8,9).index(k))==(2,int((8192+x)//64),-int((y-10368)//64))
 p+=16
assert struct.unpack_from('<III',info,p)==(2,1,0x10d)
assert struct.unpack_from('<I',info,info.index(b'East Legion',p)-4)==(0x2d0,)
assert body(j,'InitCustomPlayerSlots').count(',MAP_CONTROL_COMPUTER)')==2
assert body(j,'InitCustomPlayerSlots').count(',MAP_CONTROL_USER)')==6
assert re.findall(r'set IsInGameWhenQEXP\[(\d)\]=true',j)==list('0246')
assert 'local integer c=QX[Now_Level]' in body(j,'NYE')
assert body(j,'FWE').count('call DuoReward(')==16
assert 'call ForGroup(PP,function DuoInherit)' in body(j,'B1X')
def cells(blob,y,x,width):
 i=16+(y+6144)*16+(x+8192)//32
 return blob[i:i+width]
w=read('war3map.wpm')
w0=(old/'war3map.wpm').read_bytes()
t=read('war3map.w3e')
t0=(old/'war3map.w3e').read_bytes()
for y in range(-6144,10240,32):
 assert cells(w,y,-1024,64)==cells(w0,y,-1024,64)
title_path=root/'backups/pre-expower/war3map.w3e'
if title_path.exists():
 before_title=title_path.read_bytes()
 for off,(a,b) in enumerate(zip(before_title,original_tiles,strict=True)):
  if a==b:continue
  vertex,field=divmod(off-85,7)
  row,col=divmod(vertex,129)
  assert field==4 and 105<=row<=116 and 18<=col<=110 and {a,b}=={2,8}
 for r in range(129):
  i=85+(r*129+56)*7
  assert before_title[i:i+119]==t0[i:i+119]
for c in (-4544,4544):
 for y in range(2944,5184,32):
  assert cells(w,y,c-1248,78)==bytes([64])*78
 for y in range(2816,6272,32):
  assert not any(v&2 for v in cells(w,y,c-256,16))
for a,b in [('BJ','DJ'),('PJ','SJ'),('CK','DK'),('GK','JK'),('VK','EK'),('XK','OK')]:
 assert re.search('set '+a+'=Rect(.*)',j)[1]==re.search('set '+b+'=Rect(.*)',j)[1]
assert body(j,'NXE').count('CreateUnit(')==24
assert body(j,'PPE').count('CreateUnit(')==4
assert body(j,'NNE').count('$65303033')==4
assert re.findall(r'set laneInfoEnabled\[(\d)\]=true',j)==list('0246')
assert re.findall(r'call NBE\(\w+,id_1,(\d)\)',body(j,'NYE'))==list('1357')
doo=read('war3map.doo')
assert len(doo)==24+50*struct.unpack_from('<I',doo,12)[0]
groves=set()
for i in range(16,len(doo)-8,50):
 x,y=struct.unpack_from('<ff',doo,i+8)
 if doo[i:i+4]==b'LTlt':groves.add((x,y))
 if 2944<=y<=6400:assert abs(abs(x)-4544)>1248
assert len(groves)==32
for c,worker,barrack,tree in [(-6720,'Y6','G6','M7'),(-2368,'P6','V7','Q7'),(2368,'I7','B7','Y7'),(6720,'Z6','L6','K7')]:
 assert {(c+dx,5504+dy) for dx in (-256,0,256) for dy in (-128,0,128) if dx or dy}<=groves
 assert f'set {tree}=CreateDestructable($4C546C74,{c}.,5504.,' in j
 assert f'IssueTargetOrderById({worker},852018,{tree})' in body(j,'BGX')
 assert f'SetUnitRallyDestructable({barrack},{tree})' in body(j,'BGX')
 for y in range(3776,5760,32):
  assert not any(v&2 for v in cells(w,y,c-384,24))
for c in (-4544,4544):
 for y in range(-960,6400,32):
  assert not any(v&2 for v in cells(w,y,c-384,24))
 for y in range(3744,5888,32):
  for x in (c-1312,c+1280):assert cells(w,y,x,1)[0]&2
for y in range(-960,2944,32):
 for x in (-8192,1152):assert all(v&8 for v in cells(w,y,x,220))
assert body(j,'FOX').count('GroupEnumUnitsInRect(')==1
for n in ('KHE','N_E'):
 assert body(j,n).count('call ReadPackUnits()')==1
 assert body(j,n).count('= PackUnits[')==16
assert 'GroupEnumUnitsInRect' not in body(j,'W3E')
assert 'GetUnitLoc(' not in '\n'.join(l for l in body(j,'Unit_Attacked_function').splitlines() if not l.startswith('//'))
assert not re.search(r'(?m)^(?!//).*GetPlayerName.*(?:==|!=)',j)
assert not re.search(r'(?m)^call (?:PlayMusic|PlayThematicMusic|SetMapMusic)',j)
assert not re.search(r"CreateNUnitsAtLoc\( 1, '(?:h223|h234|h235|hs34|hg35)'",j)
names=read('(listfile)').decode().splitlines()
assert {n for n in names if n.lower().endswith('.mp3')}==(set(VOICE_FILES) if party else set())
assert all(read(n) is not None for n in names)
for n in names:
 if n.lower().endswith(('.txt','.j','.slk','.w3i','.wts')):
  assert not re.search(rb'discord\.gg|bit\.ly/|t\.me/|https?://',read(n),re.I),n
imp=read('war3map.imp')
assert len(imp[8:].split(b'\0'))-1==struct.unpack_from('<I',imp,4)[0]
for row in imp[8:].split(b'\0')[:-1]:
 n=row[1:].decode()
 if row[0] in (5,8):n='war3mapimported\\'+n
 assert read(n) is not None,n
close()
print('PASS',len(names),'assets;',len(hashes),'unchanged core files; wave, spawn, bonus, orders and ad checks passed')
print(target.stat().st_size,round(100*(target.stat().st_size/base.stat().st_size-1),2),'% vs v0.1')

