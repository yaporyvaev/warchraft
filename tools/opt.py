from pathlib import Path
import re
old=Path('tools/preopt/war3map.j').read_text(encoding='utf8')
L=['']+old.split('\n')
def put(a,b,s=''):
 L[a:b+1]=[s]+['']*(b-a)
def default(a,b):
 # Retain the ordinary-player else branch for each slot.
 i=a
 while i<=b:
  if L[i].startswith('if ') and 'GetPlayerName' in L[i]:
   depth=1; last=None;j=i
   while depth:
    j+=1;t=L[j].strip().split('//')[0].strip()
    if depth==1 and t=='else':last=j
    if t.startswith('if '):depth+=1
    if t=='endif':depth-=1
   assert j<=b
   put(i,j,'\n'.join(L[last+1:j]) if last else '')
   i=j
  i+=1
default(5779,6059)
default(6073,7497)
default(18574,18765)
default(39781,39843)
for a,b in [(5393,5777),(7939,7941),(9107,9109),(9111,9111),(39853,40018),(19737,19869),(19912,24916),(26403,26842),(26847,27048),(27083,27153),(27189,27252),(27345,27345),(27348,27361),(27363,27365),(27369,27371),(27375,27375),(18166,18270),(18288,18374),(18392,18480),(4649,4833),(4851,4894),(4996,5033),(4484,4493),(39088,39112),(39059,39061),(39021,39044),(29513,29517),(29529,29533),(9189,9193)]:
 put(a,b)
put(19874,19875,'local integer unitId = DEFAULT_BUILDER')
put(4957,4971,'set fileName = "grid.blp"')
put(41948,41948)
put(12621,12623)
for i in [10,84,85,4904,9138,9139,9142,39162,16654,16973,17043,37190]:L[i]=''
L[39199]='call ClearMapMusic()\ncall StopMusic(false)'
# Allocate groups using their actual handle keys. Never destroy outstanding groups.
L[1284]='''hashtable TempSlots=InitHashtable()
integer TempCount=0
group array AuraTargets
group AuraScan
boolexpr AuraFilter
boolean RefreshAttack=false
integer AttackTick=0
integer VBV=0'''
put(4136,4186,'''function GrowTempPool takes nothing returns nothing
set Z8[TempCount]=CreateGroup()
call SaveInteger(TempSlots,GetHandleId(Z8[TempCount]),0,TempCount+1)
set VNV[TempCount]=false
set TempCount=TempCount+1
endfunction
function A9V takes nothing returns nothing
set VCV=0
loop
exitwhen TempCount>=241
call GrowTempPool()
endloop
endfunction
function A5V takes nothing returns group
local integer checked=0
local integer idx
loop
exitwhen checked>=TempCount
set idx=VCV
set VCV=VCV+1
if VCV>=TempCount then
set VCV=0
endif
if not VNV[idx] then
set VNV[idx]=true
return Z8[idx]
endif
set checked=checked+1
endloop
if TempCount>=8191 then
return null
endif
call GrowTempPool()
set VNV[TempCount-1]=true
return Z8[TempCount-1]
endfunction''')
put(8118,8131,'''function A4V takes group g returns nothing
local integer idx
if g==null then
return
endif
set idx=LoadInteger(TempSlots,GetHandleId(g),0)-1
if idx>=0 and Z8[idx]==g and VNV[idx] then
call GroupClear(g)
set VNV[idx]=false
endif
endfunction''')
# Collect enabled buff groups in one pass, retain the original effect order.
aura=[(21,"'B13Q'",'Damage_corruption'),(18,"'B996'",'C61X'),(20,'$42393837','C4X'),(1,'$42303351','C6X')]
a=['function CollectWaveBuffs takes nothing returns boolean','local unit ltdScanUnit=GetFilterUnit()']
for k,raw,cb in aura:
 a+= [f'if RJ[{k}] and GetUnitAbilityLevel(ltdScanUnit,{raw})>0 then',f'call GroupAddUnit(AuraTargets[{k}],ltdScanUnit)','endif']
a+=['set ltdScanUnit=null','return false','endfunction',L[13665],'if RJ[21] or RJ[18] or RJ[20] or RJ[1] then','if AuraScan==null then','set AuraScan=CreateGroup()','set AuraFilter=Filter(function CollectWaveBuffs)']
for k,_,_ in aura:a.append(f'set AuraTargets[{k}]=CreateGroup()')
a+=['endif','call GroupEnumUnitsInRect(AuraScan,bj_mapInitialPlayableArea,AuraFilter)']
for k,_,cb in aura:
 a+=[f'if RJ[{k}] then',f'call ForGroup(AuraTargets[{k}],ref_function_{cb})',f'call GroupClear(AuraTargets[{k}])','endif']
put(13665,13707,'\n'.join(a+['endif']))
put(29143,29146,'''function CollectMeridian takes nothing returns nothing
local unit ltdScanUnit=GetEnumUnit()
if ltdScanUnit!=null and GetUnitAbilityLevel(ltdScanUnit,$42303159)>0 and RectContainsUnit(bj_mapInitialPlayableArea,ltdScanUnit) then
call GroupAddUnit(ON,ltdScanUnit)
endif
set ltdScanUnit=null
endfunction
function W3E takes nothing returns nothing
call GroupClear(ON)
call ForGroup(XA,function CollectMeridian)
endfunction''')
# The first tick after a phase change always redirects. Retry unchanged orders every third tick.
for i in (16012,16380):L[i]='set AttackTick=0\n'+L[i]
put(16415,16420,'''function RefreshWaveOrder takes nothing returns nothing
local unit ltdScanUnit=GetEnumUnit()
if RefreshAttack or GetUnitCurrentOrder(ltdScanUnit)!=851983 then
call IssuePointOrderById(ltdScanUnit,851983,xg,yg)
endif
set ltdScanUnit=null
endfunction
function BeginOrderTick takes nothing returns nothing
set RefreshAttack=AttackTick==0
set AttackTick=ModuloInteger(AttackTick+1,3)
endfunction
function LLE takes nothing returns nothing
call BeginOrderTick()
set xg=GetRectCenterX(IM)
set yg=GetRectCenterY(IM)
call ForGroup(ZD,function RefreshWaveOrder)
call ForGroup(VF,function RefreshWaveOrder)
endfunction''')
L[16626]+='\ncall BeginOrderTick()'
for i in [16629,16632]:L[i]=re.sub('ref_function_L[UT]E','function RefreshWaveOrder',L[i])
for i in range(25316,26233):
 t=L[i]
 if t=='set loc = GetUnitLoc(u1)':t=''
 if t.startswith('call IssuePointOrderLoc('):
  t=re.sub(r'IssuePointOrderLoc\((.*?),\s*(loc|GetUnitLoc\(u1\))\)',r'IssuePointOrder(\1,GetUnitX(u1),GetUnitY(u1))',t)
 L[i]=t
L[25794]='set bj_lastCreatedUnit=CreateUnit(GetOwningPlayer(u2),$75303036,GetUnitX(u2)-300.*Cos(GetUnitFacing(u2)*bj_DEGTORAD),GetUnitY(u2)-300.*Sin(GetUnitFacing(u2)*bj_DEGTORAD),GetUnitFacing(u2))'
for i in [39081]:L[i]=L[i].replace('20., 20.', '24., 24.')
s='\n'.join(x for x in L if x!='')+'\n'
s=s.replace('CountUnitsInGroup(gg)>0','FirstOfGroup(gg)!=null').replace('elseif CountUnitsInGroup(gg)==0 then','else')
s=s.replace('AnarchiDispelRing(LKing,900, 40)','AnarchiDispelRing(LKing,900, 24)').replace('AnarchiDispelRing(RKing,900, 40)','AnarchiDispelRing(RKing,900, 24)')

# Collapse all private builder checks to the ordinary builder path.
def raw(token):
 return bytes.fromhex(token[1:]).decode() if token.startswith('$') else token.strip("'")
def unwrap(line):
 return {raw(x) for x in re.findall(r"'[A-Za-z0-9]{4}'|\$[0-9A-F]{8}",line)}
builders=set()
for line in s.splitlines():
 m=re.match(r'set OC\[(\d+)\]=',line)
 if m and int(m[1])>=16:builders.update(unwrap(line))
def ordinary(m):
 if unwrap(m[0])<=builders:return ''
 return m[0]
s=re.sub(r"(?m)^if GetUnitTypeId\(PE\)==(?:'.{4}'|\$[0-9A-F]{8}) then\n(?:[^\n]*\n){1,6}?endif\n",ordinary,s)
def choices(line):
 if line.startswith(('if OC[EE]==','if GetUnitTypeId(GetTriggerUnit())==','return GetUnitTypeId(GetTriggerUnit())==','if GetUnitTypeId(PE)==')) and ' or ' in line and builders&unwrap(line) and line.count(' or ')>0:
  last=' then' if line.endswith(' then') else ''
  line=' or '.join(v for v in line.removesuffix(' then').split(' or ') if not unwrap(v)&builders)+last
 return line
out=[]
for l in s.split('\n'):
 if l.startswith('set OC[') and unwrap(l)&builders:continue
 if l.startswith('//') and re.search(r'discord|https?://|дискорд|реклам|Telegram|привилег',l,re.I):continue
 if l.startswith('call IssueTrainOrderByIdBJ') and re.search("'e1..'",l):continue
 if l.startswith("call SetPlayerTechMaxAllowedSwap('e1") and re.search("'e1(03|06|11|12|13|14|15)'",l):continue
 if l.startswith('return GetUnitTypeId(GetTrainedUnit())==$65303033 or'):l=l.split(' or ')[0]
 if l.startswith('if GetUnitTypeId(GetEnumUnit()) == $68303233 or'):l='if GetUnitTypeId(GetEnumUnit()) == $68303233 then'
 if l.startswith('function Change_ALL_Barracks takes'):l='function Change_ALL_Barracks takes integer NEW_Barrack1, integer NEW_Barrack3, integer NEW_Barrack4, integer Check_Income returns nothing'
 if l.startswith('call Change_ALL_Barracks('):
  arg=l.split('(')[1][:-1].split(',')
  assert len(arg)==20
  l='call Change_ALL_Barracks('+','.join(arg[i] for i in [0,7,13,19])+')'
 if l.startswith('trigger gg_trg_') and s.count(l.split()[1])==1:continue
 out.append(choices(l))
s='\n'.join(out)
s=s.replace('call ForGroupBJ( GetUnitsInRectAll(GetEntireMapRect()),','call ForGroupBJ( GetUnitsInRectAll(bj_mapInitialPlayableArea),')
s=re.sub(r'call ForGroupBJ\( GetUnitsInRectAll\(RectFromLoc\(Location\(([-.0-9]+), ([-.0-9]+)\), Location\(([-.0-9]+), ([-.0-9]+)\)\)\), function (Trig_KingCheck_\w+) \)',lambda m:'call CheckKingArea('+','.join([str(min(float(m[1]),float(m[3]))),m[4],str(max(float(m[1]),float(m[3]))),m[2]])+',function '+m[5]+')',s)
s=s.replace('function Trig_KingCheck_Actions takes','''function CheckKingArea takes real x1, real y1, real x2, real y2, code action returns nothing
local rect area=Rect(x1,y1,x2,y2)
local group g=CreateGroup()
call GroupEnumUnitsInRect(g,area,null)
call ForGroup(g,action)
call DestroyGroup(g)
call RemoveRect(area)
set area=null
set g=null
endfunction
function Trig_KingCheck_Actions takes''')
# Explicit ownership for groups created outside the pool.
s=s.replace('set g=CreateGroup()\nset g=IJE(250.,FE)','set g=IJE(250.,FE)')
a=s.index("set QE = GetPlayerUnitsOfType('hfEV'")
b=s.index('endfunction',a)
s=s[:a]+s[a:b].replace('call A4V(QE)','call DestroyGroup(QE)\nset QE=null')+s[b:]
for cb in ('Trig_Magazin_Func001A','Trig_AntiMHCheck_Func001A','Trig_MHAnimation_Func001A'):
 a=s.index('call ForGroupBJ( GetUnitsInRectAll(bj_mapInitialPlayableArea), function '+cb+' )')
 header=s.rindex('function ',0,a)
 body=s.index('\n',header)+1
 s=s[:body]+'local group scanned=GetUnitsInRectAll(bj_mapInitialPlayableArea)\n'+s[body:a]+'call ForGroup(scanned,function '+cb+')\ncall DestroyGroup(scanned)\nset scanned=null'+s[s.index('\n',a):]
s=s.replace(' // 40 точек по окружности','')
# One pass per owner for all sixteen pack-bonus types.
kinds=["'h09K'","'h240'","'h039'","'h038'","'h999'","'n00H'","'h075'","'h0HK'","'h02U'",'$68303446',"'h02W'","'h0HH'","'h0GD'","'h0EU'","'n00J'","'h0D3'"]
s=s.replace('group array AuraTargets','group array PackUnits\ngroup PackScratch\nboolexpr PackFilter\ngroup array AuraTargets')
helper='''function CollectPackUnit takes nothing returns boolean
local unit ltdScanUnit=GetFilterUnit()
local integer bucket
if GetUnitUserData(ltdScanUnit)==CheckPlayer_ID+1 and IsUnitAliveBJ(ltdScanUnit) then
set bucket=LoadInteger(TempSlots,-1,GetUnitTypeId(ltdScanUnit))
if bucket>0 then
call GroupAddUnit(PackUnits[bucket],ltdScanUnit)
endif
endif
set ltdScanUnit=null
return false
endfunction
function ClearPackUnits takes nothing returns nothing
local integer ltdPackIndex=1
loop
exitwhen ltdPackIndex>16
call GroupClear(PackUnits[ltdPackIndex])
set ltdPackIndex=ltdPackIndex+1
endloop
endfunction
function ReadPackUnits takes nothing returns nothing
local integer ltdPackIndex=1
if PackScratch==null then
set PackScratch=CreateGroup()
set PackFilter=Filter(function CollectPackUnit)
loop
exitwhen ltdPackIndex>16
set PackUnits[ltdPackIndex]=CreateGroup()
set ltdPackIndex=ltdPackIndex+1
endloop
'''+''.join(f'call SaveInteger(TempSlots,-1,{key},{i})\n' for i,key in enumerate(kinds,1))+'''endif
call GroupEnumUnitsOfPlayer(PackScratch,CA[1+CheckPlayer_ID],PackFilter)
endfunction
'''
for fn in ['N_E','KHE']:
 a=s.index('function '+fn+' takes')
 b=s.index('endfunction',a)
 body=s[a:b]
 assert body.count('GetPlayerUnitGroup(')==16
 body=body.replace('set CheckPlayer_ID=I_1','set CheckPlayer_ID=I_1\ncall ReadPackUnits()')
 for i,key in enumerate(kinds,1):
  body=body.replace('GetPlayerUnitGroup('+key+')','PackUnits['+str(i)+']')
 body,count=re.subn(r'call A4V\(OgreMagiGroup\)\n(?:call A4V\(\w+\)\n){14}','call ClearPackUnits()\n',body)
 assert count==1 and body.count('call ReadPackUnits()')==1
 s=s[:a]+body+s[b:]
s=s.replace('function N_E takes',helper+'function N_E takes')
s=s.replace('call ForGroup(GetPlayerUnitGroupHelper(Player(8),Condition(ref_function_J0E)),ref_function_J2E)','call ForGroup(g1,ref_function_J2E)').replace('call ForGroup(GetPlayerUnitGroupHelper(Player(9),Condition(ref_function_J3E)),ref_function_J4E)','call ForGroup(g2,ref_function_J4E)')
a=s.index('function FilterSearchPlayerUnitInRect takes')
b=s.index('endfunction',a)
s=s[:a]+'''function FilterSearchPlayerUnitInRect takes rect re, player p returns group
set bj_groupEnumOwningPlayer=p
call GroupEnumUnitsInRect(GroupZasil,re,filterGetUnitsInRectOfPlayer)
return GroupZasil
'''+s[b:]
s=s.replace('return CountUnitsInGroup(QE)>0 //','return FirstOfGroup(QE)!=null //')
Path('source/scripts/war3map.j').write_bytes(s.replace('\n','\r\n').encode())
