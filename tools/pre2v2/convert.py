from pathlib import Path
import struct as s,re
src=Path('source')
old=Path('tools/pre2v2')
def read(n):return (old/('war3map.'+n)).read_bytes()
def save(n,b):(src/('war3map.'+n)).write_bytes(b)
slots=[0,2,4,6,8,9]
starts={0:(-5120,4224),2:(-3968,4224),4:(3968,4224),6:(5120,4224),8:(-4545,-3260),9:(4545,-3260)}
b=read('w3i')
i=b.index(b'Player 1')-20
assert s.unpack_from('<I',b,i)==(10,)
out=b[:i]+s.pack('<I',6)
i+=4
for k in range(10):
 j=b.index(0,i+16)+1
 if k in slots:
  out+=b[i:j]+s.pack('<ffII',*starts[k],0,0)
 i=j+16
assert s.unpack_from('<I',b,i)==(2,)
b=bytearray(b[i:])
s.pack_into('<I',b,8,0x105)
s.pack_into('<I',b,b.index(b'East Legion')-4,0x250)
save('w3i',(out+b).replace(b'2v2, 3v3, 4v4',b'2v2').replace(b'LegionTD x20|',b'LegionTD x20 2v2|',1))
# Preserve arena, king roads, and all lower terrain. Carve a straight lane.
t=bytearray(read('w3e'))
w=bytearray(read('wpm'))
for y in range(2816,6528,128):
 for x in range(-7680,7681,128):
  if not 1536<=abs(x)<=7552:continue
  a=abs(x-4544) if x>0 else abs(x+4544)
  if y<3584 and a>1472:continue
  off=85+7*((y+6144)//128*129+(x+8192)//128)
  tile=6 if y<=5184 else 8
  if a>=1344:tile=8
  if a==1216:tile=1
  if a in (1088,960) and y>5184:tile=7
  if a>=2496 and y>=3840:tile=1
  if a==64 and y>=5376:tile=6
  t[off:off+7]=s.pack('<HHBBB',8192,8192,tile,((x//128+y//128)%6),18 if a<=1216 or y<=3584 else 20)
save('w3e',t)
for y in range(2816,6400,32):
 for x in range(-7680,7680,32):
  a=abs(abs(x+16)-4544)
  if a>2944 or (y<3584 and a>1472):continue
  i=16+(y+6144)*16+(x+8192)//32
  w[i]=64 if a<1248 and 2944<=y<5184 else 72
  if y>=3584 and (1248<=a<1344 or a>=2688):w[i]=202
  if a<1248 and 2944<=y<5184:w[i]=64
save('wpm',w)
d=read('doo')
n=s.unpack_from('<I',d,12)[0]
assert len(d)==24+50*n
objects=[]
for i in range(16,16+n*50,50):
 x,y=s.unpack_from('<ff',d,i+8)
 if 1510<abs(x)<7580 and 3500<y<6500 or abs(abs(x)-4544)<1450 and 2750<y<3501:continue
 objects.append(d[i:i+50])
save('doo',d[:12]+s.pack('<I',len(objects))+b''.join(objects)+d[-8:])
L=['']+read('j').decode().splitlines()
def replace(a,b,code):
 L[a]=code
 for i in range(a+1,b+1):L[i]=''
def shift(x):return x+(1024 if abs(x)>4544 else -1024)*(1 if x>0 else -1)
for i,l in enumerate(L):
 m=re.search(r',(-?\d+)\.,(\d+)\.,',l)
 if 'CreateUnit(RSE,' in l and m and 3900<=int(m[2])<=4950 and 3000<abs(int(m[1]))<6100:
  L[i]=l[:m.start(1)]+str(shift(int(m[1])))+l[m.end(1):]
 if 25734<i<25774 and (m:=re.search(r',(-?\d+)\.,(\d+)\.\)',l)) and int(m[2])>3700:
  L[i]=l[:m.start(1)]+str(shift(int(m[1])))+l[m.end(1):]
 if 15830<i<15990 and 'laneInfoX' in l and any('['+str(k)+']' in l for k in slots[:4]) or i in [6681,6685,6689,6693,25661,25663,25665,25667]:
  L[i]=re.sub(r'=(-?\d+)',lambda m:'='+str(shift(int(m[1]))),l)
 if 15830<i<15990 and 'Location(' in l and '5150.00' in l:
  L[i]=re.sub(r'Location\((-?\d+)',lambda m:'Location('+str(shift(int(m[1]))),l)
for k in slots[:4]:
 sign=-1 if k<4 else 1
 c=4544*sign
 def rect(name,r,y,z):
  a=next(i for i,l in enumerate(L) if l.startswith('set '+name+'=Rect('))
  L[a]=f'set {name}=Rect({c-r}.,{y}.,{c+r}.,{z}.)'
 rect('BuildZona['+str(k+1)+']',1248,2944,5184)
 rect('BFDNPQST'[k]+'J',1056,5824,6272)
 rect('CBDFGHJK'[k]+'K',1344,2870,5600)
 rect('MPQSTUWY'[k]+'K',1344,5575,6500)
 rect('DFGHJKLM'[k]+'P',1056,5500,6500)
 rect(['VK','EK','XK','OK'][k//2],1344,2980,3230)
L[15218]='if RectContainsUnit(BuildZona[id_1+1],PE) then'
# One region event per team.
for i in [29867,29880]:
 if 'EnterRect' in L[i]:L[i]=''
for i in range(29865,29912):
 if 'EnterRectSimple_FIX(H0,OK)' in L[i] or 'EnterRectSimple_FIX(M0,EK)' in L[i] or 'EnterRectSimple_FIX(S0,OK)' in L[i]:L[i]=''
# Keep two wave contributions on departure and through overtime.
for k in range(8):
 L[21330+k]=f'set IsInGameWhenQEXP[{k}]='+('true' if k in slots else 'false')
for i in range(13807,13855):
 if L[i].startswith('if not IsPlayerInForce'):L[i]=''
 if L[i]=='else':L[i]=''
 if L[i].startswith('call NBE('):L[i+1]=''
# No cross-team slot fallback when one partner leaves.
for a,b,base in [(14250,14267,0),(14302,14318,4)]:
 start=next(i for i in range(a,b) if L[i].startswith('local integer iter'))
 end=next(i for i in range(a,b+3) if L[i].startswith('if player_id <='))
 replace(start,end-1,f'''set player_id=ModuloInteger(player_id,4)+{base}
if not IsPlayerInForce(Player(player_id),ZI) then
set player_id={2*base+2}-player_id
endif''')
L[118]+='\nboolean array DuoOdd\nplayer DuoHeir=null'
L[5629]='''function DuoInherit takes nothing returns nothing
local unit u=GetEnumUnit()
if IsUnitInGroup(u,SE) or IsUnitType(u,UNIT_TYPE_STRUCTURE) then
call SetUnitOwner(u,DuoHeir,true)
endif
set u=null
endfunction
'''+L[5629]
replace(5643,5645,'''if GetPlayerId(GetTriggerPlayer())<4 then
set DuoHeir=Player(2-GetPlayerId(GetTriggerPlayer()))
else
set DuoHeir=Player(10-GetPlayerId(GetTriggerPlayer()))
endif
if IsPlayerInForce(DuoHeir,ZI) then
set PP=A5V()
call GroupEnumUnitsOfPlayer(PP,GetTriggerPlayer(),null)
call ForGroup(PP,function DuoInherit)
call A4V(PP)
endif
set DuoHeir=null''')
L[10769]='''function DuoCredit takes integer pid,integer amount,unit victim returns nothing
local player p=Player(pid)
if amount>0 then
call SetPlayerState(p,PLAYER_STATE_RESOURCE_GOLD,GetPlayerState(p,PLAYER_STATE_RESOURCE_GOLD)+amount)
call SetPlayerState(p,PLAYER_STATE_GOLD_GATHERED,GetPlayerState(p,PLAYER_STATE_GOLD_GATHERED)+amount)
set FB[pid+1]=FB[pid+1]+amount
call N0E(victim,"+"+I2S(amount),100.,77.,0.,p)
endif
set p=null
endfunction
function DuoReward takes integer team,integer amount,unit victim returns nothing
local integer first=amount/2
if amount<=0 then
return
endif
if IsPlayerInForce(Player(team),ZI) then
if IsPlayerInForce(Player(team+2),ZI) then
if first*2!=amount then
set DuoOdd[team]=not DuoOdd[team]
if DuoOdd[team] then
set first=first+1
endif
endif
call DuoCredit(team,first,victim)
call DuoCredit(team+2,amount-first,victim)
else
call DuoCredit(team,amount,victim)
endif
elseif IsPlayerInForce(Player(team+2),ZI) then
call DuoCredit(team+2,amount,victim)
endif
endfunction
'''+L[10769]
for i in range(10824,10989):
 l=L[i]
 if l.startswith('call SetPlayerState( Player('):
  m=re.search(r'Player\((\d)\).*Nagrada / (\d)',l)
  pid,div=map(int,m.groups())
  L[i]=f'call DuoReward({pid},Nagrada*{4//div},TriggerUnit)' if pid in [0,4] else ''
replace(10994,11001,'''if KillingUnit!=LKing and KillingUnit!=RKing then
if UnitUserData>=1 and UnitUserData<=4 then
call DuoReward(0,Nagrada,TriggerUnit)
elseif UnitUserData>=5 and UnitUserData<=8 then
call DuoReward(4,Nagrada,TriggerUnit)
endif
endif
if modeHG==false then''')
for i in range(30920,31034):
 l=L[i]
 ids=list(map(int,re.findall(r'Player\((\d)\)',l)))
 if any(k not in slots for k in ids):L[i]=''
 elif 'StartLocation(Player' in l:L[i]=re.sub(r',\d\)$',','+str(slots.index(ids[0]))+')',l)
replace(31033,31056,'')
L[31062]='call SetPlayers(6)'
replace(31065,31074,'\n'.join(f'call DefineStartLocation({n},{starts[k][0]}.,{starts[k][1]}.)' for n,k in enumerate(slots)))
L[31077]=''
for i,l in enumerate(L):
 if 'set exampl_' in l and '4950.00' in l:
  L[i]=re.sub(r'id_unit,(-?\d+)',lambda m:'id_unit,'+str(shift(int(m[1]))),l)
 if 'CountUnitsInGroup(IG[' in l:
  L[i]=re.sub(r'CountUnitsInGroup\(IG\[(.*?)\]\)==0',r'DuoLaneClear(\1)',l)
 if 'CountUnitsInGroup(RG[EE])==0' in l:
  L[i]=l.replace('CountUnitsInGroup(RG[EE])==0','DuoDefenseDown(EE)')
 if 'call GroupAddUnit(IG[1+player_id]' in l:
  L[i]='call SetUnitUserData(GetEnumUnit(),1+player_id)\n'+l
 if l.startswith('if UnitUserData==0 or Now_Level>=31'):
  L[i]=l+'\ncall GroupRemoveUnit(IG[GetUnitUserData(TriggerUnit)],TriggerUnit)'
 if l.startswith('if MaxGoldWaveEast <= 800 or MaxGoldWaveWest'):
  L[i]=l.replace('MaxGoldWaveWest','MaxGoldWaveEast')
 if l.startswith('call SetMapName('):L[i]=l.replace('TD x20','TD x20 2v2')
 if l.startswith('set BuildZona[') and l[14] in '2468':
  L[i]=l.split('=')[0]+'=Rect(0.,0.,0.,0.)'
 if l.startswith('set player_id=ModuloInteger(player_id,4)'):
  L[i]=l.replace('ModuloInteger(player_id,4)','ModuloInteger(player_id+4,4)/2*2')
L[5629]='''function DuoLaneClear takes integer lane returns boolean
if lane<=4 then
return FirstOfGroup(IG[1])==null and FirstOfGroup(IG[3])==null
endif
return FirstOfGroup(IG[5])==null and FirstOfGroup(IG[7])==null
endfunction
function DuoDefenseDown takes integer lane returns boolean
if lane<=4 then
return FirstOfGroup(RG[1])==null and FirstOfGroup(RG[3])==null
endif
return FirstOfGroup(RG[5])==null and FirstOfGroup(RG[7])==null
endfunction
'''+L[5629]
(src/'scripts/war3map.j').write_bytes(('\r\n'.join(l for l in L if l)+'\r\n').replace('\n','\r\n').replace('\r\r\n','\r\n').encode())

