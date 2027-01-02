"""Wave ten, lobby, round lifecycle, damage subscription and report bindings."""
from pathlib import Path
import re
from heroes import Table, write, sections

folder=Path(__file__).parent

def wave_objects(units):
    # Use distinct forms so arena copies of H05I remain byte-for-byte unchanged.
    for name in ['unitbalance','unitweapons','unitui','unitdata','unitabilities']:
        slk=Table(units,name)
        shade={}
        demon={}
        if name=='unitbalance':
            shade.update(HP=3500)
        elif name=='unitweapons':
            shade.update(dmgplus1=164)
            demon.update(weapTp1='missile',rangeN1=550,acquire=700.,dmgplus1=480)
        elif name=='unitui':
            shade.update(name='custom_HXsh')
            demon.update(name='custom_HXdm')
        elif name=='unitabilities':
            shade.update(abilList='_')
            demon.update(abilList='A04Y,AXdm')
        slk.assign('HXsh','HWgr',**shade)
        slk.assign('HXdm','HWgr',**demon)
        slk.commit()
    slk=Table(units,'abilitydata')
    slk.assign('AXdm','AEme',hero=0,reqLevel=1,checkDep=0,Cast1=0.,Cost1=0,Cool1=0.,
               Dur1=.15,HeroDur1=3600.,DataA1='HWgr',DataE1=0.,UnitID1='HXdm')
    slk.commit()
    p=units/'CampaignUnitStrings.txt'
    base=p.read_text(encoding='utf8').replace('Похититель подарков. Десятая волна.', 'Босс десятой волны. Ниже 50% здоровья бросает подарки с дальности 550 и обжигает врагов в радиусе 300 на 45 урона каждую секунду.')
    write(p,base.rstrip()+r"""

[HXsh]
Name=Тень Гринча
Propernames=Тень Гринча
Art=ReplaceableTextures\CommandButtons\BTNGrinch.blp
Ubertip=Ослабленная тень. Не меняет форму.

[HXdm]
Name=Гринч
Propernames=Гринч
Art=ReplaceableTextures\CommandButtons\BTNGrinch.blp
Animprops=alternate
Missileart=Winter\Parcel.mdl
Missilespeed=1500
MissileHoming=1
Ubertip=Гринч в ярости. Дальняя атака подарками и 45 урона заклинанием каждую секунду в радиусе 300.
""")
    p=units/'CampaignAbilityStrings.txt'
    write(p,p.read_text(encoding='utf8').rstrip()+r"""

[AXdm]
Name=Ярость Гринча
Art=ReplaceableTextures\CommandButtons\BTNGrinch.blp
Tip=Ярость Гринча
Ubertip=При здоровье ниже 50% Гринч переходит на дальнюю атаку до конца боя. Жар наносит 45 урона каждую секунду в радиусе 300.
""")

def catalog(units,j):
    # Prices follow the whole construction path, including the altar.
    bal=Table(units,'unitbalance')
    weap=Table(units,'unitweapons')
    objects=sections((units/'CampaignUnitStrings.txt').read_text(encoding='utf8'))
    def field(table,key,col,default=''):
        return table.row(key).get(table.fields[col],default).strip('"')
    def array(key):
        raw=re.findall(r"(?m)^set "+key+r"\[EE\]\s*=\s*(\$\w{8}|'\w{4}'|0)",j)
        return [bytes.fromhex(v[1:]).decode() if v.startswith('$') else v.strip("'") for v in raw]
    result=['function NXCatalog takes nothing returns nothing']
    seen=set()
    def visit(raw,total,hero):
        if not raw or raw=='_' or raw in seen or raw not in bal.rows:return
        seen.add(raw)
        total+=int(field(bal,raw,'goldcost','0'))
        result.append(f"call SaveInteger(NXPrices,-1,'{raw}',{total})")
        if hero:result.append(f"call SaveBoolean(NXPrices,-2,'{raw}',true)")
        for child in objects.get(raw,{}).get('Upgrade','').split(','):
            visit(child,total,hero)
    for k in 'MQSTUW':
        for raw in array(k+'B'):visit(raw,0,False)
    visit('h996',0,True)
    assert 'xF12' in seen and 'h0EO' in seen and len(seen)>=240,len(seen)
    for key in sorted(bal.rows):
        cost=field(bal,key,'lumbercost','0')
        if cost.isdigit() and int(cost)>0 and 'summoned' in field(bal,key,'type'):
            result.append(f"call SaveInteger(NXPrices,-3,'{key}',{cost})")
    attacks=dict(normal='обычная',magic='магическая',siege='осадная',pierce='колющая',hero='герой',chaos='хаос',spells='заклинания')
    defense=dict(small='лёгкая',medium='средняя',large='тяжёлая',fort='укреплённая',hero='герой',divine='божественная',none='без брони',normal='обычная')
    for idx,raw in enumerate(array('WV'),1):
        atk=field(weap,raw,'atkType1')
        armor=field(bal,raw,'defType')
        result.append(f'set NXPreview[{idx}]="Атака {attacks.get(atk,atk)}   Защита {defense.get(armor,armor)}"')
    return '\n'.join(result+['endfunction',''])

def patch(j,units):
    def edit(fn,old,new):
        nonlocal j
        start=j.index('function '+fn+' takes ')
        end=j.index('\nendfunction',start)
        body=j[start:end]
        assert body.count(old)==1,(fn,old)
        j=j[:start]+body.replace(old,new)+j[end:]
    runtime=(folder/'runtime.j').read_text(encoding='utf8')
    runtime=runtime.replace('// Insert reports.j here.',(folder/'reports.j').read_text(encoding='utf8'))
    events=(folder/'events.j').read_text(encoding='utf8')
    state,functions=runtime.split('endglobals\n')
    j=j.replace('\nendglobals\n','\n'+state.split('\nglobals\n')[1]+'endglobals\n',1)
    j=j.replace('function F1E takes ',functions+'\nfunction F1E takes ',1)
    j=j.replace('function main takes ',catalog(units,j)+events+'\nfunction main takes ',1)
    j=j.replace('ExTD v0.8','ExTD Next v0.10')
    edit('main','set HASH = InitHashtable()', '''if GetPlayerSlotState(Player(3))==PLAYER_SLOT_STATE_PLAYING or GetPlayerSlotState(Player(7))==PLAYER_SLOT_STATE_PLAYING then
call TimerStart(CreateTimer(),.5,false,function NXSeats)
return
endif
set HASH = InitHashtable()''')
    edit('main','call AnarchiDispelRing(RKing,900, 24)','call AnarchiDispelRing(RKing,900, 24)\ncall NXBoot()')
    # During preparation B4X1 no longer replaces the old king tags each tick.
    # Drop their handles immediately so a recycled tag cannot be destroyed again.
    for tag in ('TableUnitCount[startIndex]', 'DB[bj_forLoopAIndex]'):
        edit('B5X',f'call DestroyTextTag({tag})',
             f'if {tag}!=null then\ncall DestroyTextTag({tag})\nset {tag}=null\nendif')
    edit('B5X','call B4X1()','''if NXBoard then
call ExecuteFunc("NXBoardTick")
else
call B4X1()
endif''')
    edit('F1E','set RX=true','set RX=true\ncall ExecuteFunc("NXRoundStart")')
    # The final sequence reuses fighters. Start tracking before its first PXE only.
    edit('J_E','call TriggerExecute(UU)','call ExecuteFunc("NXRoundStart")\ncall TriggerExecute(UU)')
    edit('J_E','set Now_Level=Now_Level+1','set Now_Level=Now_Level+1\nset NXWave=Now_Level')
    for fn in ('G2E','JWE'):
        edit(fn,'set RX=false','call ExecuteFunc("NXRoundEnd")\nset RX=false')
    edit('OnFighterSpawning','call SaveReal(HASH_UnitBarahlo, hid, BawenkaHandleID, GetHandleId(bawenka))',
          'call SaveInteger(HASH_UnitBarahlo, hid, BawenkaHandleID, GetHandleId(bawenka))\ncall NXSpawn(spawned,bawenka)')
    edit('NBE','set u_1=CreateUnit(p_1,id_1,x_1,y_1,90.)', '''if Now_Level==10 and XG!=4 then
set id_1='HXsh'
endif
set u_1=CreateUnit(p_1,id_1,x_1,y_1,90.)''')
    edit('NBE','call SetUnitUserData(u_1,NCE)','call SetUnitUserData(u_1,NCE)\ncall NXWaveUnit(u_1,NCE,XG)')
    edit('NYE','if XG>=c then','if Now_Level==10 then\nset c=17\nendif\nif XG>=c then')
    # Champion setup retries the spell order. The direct damage bonus is not an ability.
    edit('Call_Champion_Function','set State = 120.\ncall SetUnitBaseDamage(BHE, R2I(GetUnitBaseDamage(BHE) + State))',
         'if j==0 then\ncall SetUnitBaseDamage(BHE,GetUnitBaseDamage(BHE)+120)\nendif')
    # Keep the original handle and all champion modifiers through the alternate form.
    key="call UnitAddType(BHE, UNIT_TYPE_MECHANICAL)"
    permanent="\n".join(f"call UnitMakeAbilityPermanent(BHE,true,'{code}')" for code in
                       ('A946','A936','A921','A933','A932','A945','A940','A931','A929'))
    edit('Call_Champion_Function',key,key+'\nif Now_Level==10 and j==0 then\n'+permanent+'\nendif')
    edit('Z1E','set State = 750.\ncall SetUnitBaseDamage(uu_1, R2I(GetUnitBaseDamage(uu_1)-State))',
         """if NXBoss(uu_1) and not LoadBoolean(NXData,GetHandleId(uu_1),13) then
call SaveBoolean(NXData,GetHandleId(uu_1),13,true)
call SetUnitBaseDamage(uu_1,IMaxBJ(1,GetUnitBaseDamage(uu_1)-120))
if NXPhase[GetUnitUserData(uu_1)]==1 then
set NXPower[GetUnitUserData(uu_1)]=NXPower[GetUnitUserData(uu_1)]-120
endif
endif""")
    for fn in ('P2E_OLD','PZE_OLD'):
        edit(fn,'call GroupAddUnit(XA,GetEnumUnit())','call SetUnitUserData(GetEnumUnit(),P9+1)\ncall GroupAddUnit(XA,GetEnumUnit())')
    for fn,side in (('PZE',1),('PZE_OLD',1),('P2E',0),('P2E_OLD',0)):
        edit(fn,'call GroupAddUnit(XA,GetEnumUnit())',f'''call GroupAddUnit(XA,GetEnumUnit())
call GroupAddUnit(NXSends,GetEnumUnit())
call NXTrack(GetEnumUnit())
set NXLumber[{side}]=NXLumber[{side}]+LoadInteger(NXPrices,-3,GetUnitTypeId(GetEnumUnit()))''')
    for fn in ('H0E','H2E'):
        edit(fn,'call ShowUnitShow(GetEnumUnit())','local integer lastCopyNx=LoadInteger(NXBook,GetHandleId(GetEnumUnit()),-1)\ncall ShowUnitShow(GetEnumUnit())')
        start=j.index('function '+fn+' takes ')
        end=j.index('\nendfunction',start)
        j=j[:start]+j[start:end].replace('set PE=bj_lastReplacedUnit','set PE=bj_lastReplacedUnit\ncall NXTransfer(lastCopyNx,PE)')+j[end:]
    edit('ExRoundReport','if sumEx>0 then','call NXSummary(recipient)\nif sumEx>0 then')
    # Resolve the optional champion when the fifth unit exists on all active lanes.
    # Otherwise a fast defense could morph the boss before the late type check.
    edit('NYE','set XG=XG+GoldBountyInteger','if Now_Level==10 and XG==4 then\ncall Call_Champion_Function()\nendif\nset XG=XG+GoldBountyInteger')
    edit('F1E','call Call_Champion_Function()','if Now_Level!=10 then\ncall Call_Champion_Function()\nendif')
    for fn in ('XDX','XGX'):
        edit(fn,'GetUnitTypeId(GetEnteringUnit())==WV[Now_Level]',"""(GetUnitTypeId(GetEnteringUnit())==WV[Now_Level] or (Now_Level==10 and (GetUnitTypeId(GetEnteringUnit())=='HXsh' or GetUnitTypeId(GetEnteringUnit())=='HXdm')))""")
    edit('H6E','call A4V(QE)',"""call A4V(QE)
if Now_Level==10 then
set QE=IPE('HXsh')
call ForGroup(QE,ref_function_H5E)
call A4V(QE)
set QE=IPE('HXdm')
call ForGroup(QE,ref_function_H5E)
call A4V(QE)
endif""")
    j=j.replace('call SetWidgetLife(u2,GetUnitStateSwap(UNIT_STATE_LIFE,u2)+35.)','call NXHeal(u2,u2,35.)')
    # Isolate the (large) setup blocks from the map's original main thread.
    for init in ('NFxInit','NHxInit','NCxInit'):
        edit('main','call '+init+'()','')
        j=j.replace('function main takes ',f'function NXRun{init} takes nothing returns nothing\ncall {init}()\nendfunction\nfunction main takes ',1)
    edit('main','call NXBoot()', 'call ExecuteFunc("NXBoot")\ncall ExecuteFunc("NXRunNFxInit")\ncall ExecuteFunc("NXRunNHxInit")\ncall ExecuteFunc("NXRunNCxInit")')
    # Add the adapter after NX functions; consume the existing statistics before cleanup.
    adapter=(folder/'party.j').read_text(encoding='utf8')
    j=j.replace('function main takes ', '// PARTY BEGIN\n'+adapter+'// PARTY END\nfunction main takes ',1)
    edit('main','call ExecuteFunc("FunBoot")','set FunNext=true\ncall ExecuteFunc("FunBoot")')
    return j

def apply(src):
    units=src/'Units'
    wave_objects(units)
    p=src/'scripts/war3map.j'
    write(p,patch(p.read_text(encoding='utf8'),units))
    p=src/'war3map.w3i'
    data=p.read_bytes().replace(b'ExTD v0.8',b'ExTD Next v0.10')
    data=data.replace(b'NEED GAME.DLL 8mb+', '2×2. До старта освободите оба третьих места в командах.'.encode())
    p.write_bytes(data)
