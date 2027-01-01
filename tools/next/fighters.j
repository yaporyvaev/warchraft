hashtable NFxStates = null
group NFxActive = null
integer NFxCount = 0
unit array NFxAffected
integer array NFxKey
effect array NFxEffects
group NFxCripple = null
group NFxTagged = null
integer NFxSeat = 0
boolean array NFxSignalled
integer NFxStep = 0
integer NFxMineCount = 0
unit array NFxMiners
real array NFxMineX
real array NFxMineY
real array NFxMineAt
integer NFxRayCount = 0
lightning array NFxRays
real array NFxRayUntil
//NFx functions
// All state belongs to this wave. Handle IDs are keys, player slots use classic indices 1..8.
function NFxAlive takes unit nfWho returns boolean
return GetUnitTypeId(nfWho)!=0 and GetWidgetLife(nfWho)>.405 and not IsUnitType(nfWho,UNIT_TYPE_DEAD)
endfunction

function NFxEnemy takes unit nfWho, unit nfOther returns boolean
return NFxAlive(nfOther) and IsUnitEnemy(nfOther,GetOwningPlayer(nfWho)) and not IsUnitType(nfOther,UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(nfOther,'Aloc')==0 and GetUnitAbilityLevel(nfOther,'Avul')==0
endfunction

function NFxMarked takes unit nfWho returns real
if LoadReal(NFxStates,GetHandleId(nfWho),10)>NXTime and IsUnitInGroup(nfWho,NFxTagged) then
return 1.12
endif
return 1.
endfunction

function NFxWatch takes unit nfWho,integer nfKey,effect nfEffect returns nothing
if NFxCount<8190 then
set NFxCount=NFxCount+1
set NFxAffected[NFxCount]=nfWho
set NFxKey[NFxCount]=nfKey
set NFxEffects[NFxCount]=nfEffect
else
call DestroyEffect(nfEffect)
endif
endfunction

function NFxMark takes unit nfWho returns nothing
if not IsUnitInGroup(nfWho,NFxTagged) then
call GroupAddUnit(NFxTagged,nfWho)
call NFxWatch(nfWho,10,AddSpecialEffectTarget("Abilities\\Spells\\Other\\TalkToMe\\TalkToMe.mdl",nfWho,"overhead"))
endif
call SaveReal(NFxStates,GetHandleId(nfWho),10,NXTime+4.)
endfunction

function NFxHaste takes nothing returns nothing
local unit nfWho=GetEnumUnit()
if GetUnitUserData(nfWho)==NFxSeat and NXFighter(nfWho) then
call UnitAddAbility(nfWho,'AF14')
call NFxWatch(nfWho,12,AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl",nfWho,"origin"))
call SaveReal(NFxStates,GetHandleId(nfWho),12,NXTime+8.)
endif
set nfWho=null
endfunction

function NFxSlow takes unit nfWho returns nothing
if not IsUnitInGroup(nfWho,NFxCripple) then
call GroupAddUnit(NFxCripple,nfWho)
call UnitAddAbility(nfWho,'AF15')
call NFxWatch(nfWho,14,AddSpecialEffectTarget("Abilities\\Spells\\Human\\Slow\\SlowTarget.mdl",nfWho,"origin"))
endif
call SaveReal(NFxStates,GetHandleId(nfWho),14,NXTime+2.)
endfunction

function NFxSplash takes unit nfWho,unit nfSkip,real nfX,real nfY,real nfRadius,real nfDmg,integer nfLimit,boolean nfMine returns nothing
local group nfPool=CreateGroup()
local unit nfOther
call GroupEnumUnitsInRange(nfPool,nfX,nfY,nfRadius,null)
loop
set nfOther=FirstOfGroup(nfPool)
exitwhen nfOther==null or nfLimit<=0
call GroupRemoveUnit(nfPool,nfOther)
if nfOther!=nfSkip and NFxEnemy(nfWho,nfOther) then
if nfMine then
call NFxSlow(nfOther)
endif
call NXDeal(nfWho,nfOther,nfDmg)
set nfLimit=nfLimit-1
endif
endloop
call DestroyGroup(nfPool)
set nfPool=null
set nfOther=null
endfunction

function NFxExplosion takes unit nfWho,real nfX,real nfY,real nfRadius,real nfDmg,boolean nfMine returns nothing
call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Other\\NeutralBuildingExplosion\\NeutralBuildingExplosion.mdl",nfX,nfY))
call NFxSplash(nfWho,null,nfX,nfY,nfRadius,nfDmg,5,nfMine)
endfunction

function NFxSapling takes unit nfWho,real nfOffset returns nothing
local integer nfSlot=GetUnitUserData(nfWho)
local unit nfSprout=CreateUnit(GetOwningPlayer(nfWho),'xF33',GetUnitX(nfWho)+nfOffset,GetUnitY(nfWho),GetUnitFacing(nfWho))
call SetUnitColor(nfSprout,GetPlayerColor(Player(nfSlot-1)))
call SetUnitUserData(nfSprout,nfSlot)
call GroupAddUnit(ZE,nfSprout)
call GroupAddUnit(RG[nfSlot],nfSprout)
call GroupAddUnit(FG,nfSprout)
call NXCredit(nfWho,nfSprout)
call UnitApplyTimedLife(nfSprout,'BTLF',12.)
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\TargetArtLumber\\TargetArtLumber.mdl",nfSprout,"origin"))
set nfSprout=null
endfunction

function NFxDeath takes nothing returns nothing
local unit nfWho=GetTriggerUnit()
local integer nfCode=GetUnitTypeId(nfWho)
local integer nfId=GetHandleId(nfWho)
local real nfX=GetUnitX(nfWho)
local real nfY=GetUnitY(nfWho)
if NXBattle and LoadBoolean(NFxStates,nfId,1) and not IsUnitIllusion(nfWho) then
// Only original PXE defenders receive this token, which is consumed exactly once.
call RemoveSavedBoolean(NFxStates,nfId,1)
if nfCode=='xF21' then
call NFxSapling(nfWho,-20.)
call NFxSapling(nfWho,20.)
elseif nfCode=='xF27' then
call NFxExplosion(nfWho,nfX,nfY,200.,85.,false)
elseif nfCode=='xF28' then
call NFxExplosion(nfWho,nfX,nfY,230.,240.,false)
if NFxMineCount<8190 then
set NFxMineCount=NFxMineCount+1
set NFxMiners[NFxMineCount]=nfWho
set NFxMineX[NFxMineCount]=nfX
set NFxMineY[NFxMineCount]=nfY
set NFxMineAt[NFxMineCount]=NXTime+1.
endif
endif
endif
set nfWho=null
endfunction

function NFxBeam takes unit nfWho,unit nfOther,boolean nfSun,real nfCharge returns nothing
local integer nfRay=0
local real nfShift
local real nfGlow=.4+nfCharge
loop
exitwhen nfRay>R2I(nfCharge*5.+.01) or NFxRayCount>=8190
set nfShift=I2R(nfRay)*3.-nfCharge*7.5
set NFxRayCount=NFxRayCount+1
set NFxRays[NFxRayCount]=AddLightning("DRAL",true,GetUnitX(nfWho)+nfShift,GetUnitY(nfWho)-nfShift,GetUnitX(nfOther)+nfShift,GetUnitY(nfOther)-nfShift)
if nfSun then
call SetLightningColor(NFxRays[NFxRayCount],1.,.72,.1,nfGlow)
else
call SetLightningColor(NFxRays[NFxRayCount],.22,.72,1.,nfGlow)
endif
set NFxRayUntil[NFxRayCount]=NXTime+.2
set nfRay=nfRay+1
endloop
endfunction

function NFxFocus takes unit nfWho,unit nfOther,boolean nfSun returns real
local integer nfId=GetHandleId(nfWho)
local real nfBonus=LoadReal(NFxStates,nfId,20)
if NXTime>LoadReal(NFxStates,nfId,21) then
set nfBonus=0.
elseif LoadUnitHandle(NFxStates,nfId,22)!=nfOther then
if nfSun then
set nfBonus=nfBonus*.5
else
set nfBonus=0.
endif
endif
call SaveUnitHandle(NFxStates,nfId,22,nfOther)
call SaveReal(NFxStates,nfId,21,NXTime+2.)
call SaveReal(NFxStates,nfId,20,RMinBJ(.6,nfBonus+.12))
call NFxBeam(nfWho,nfOther,nfSun,nfBonus)
if nfSun and nfBonus>=.5999 then
call NFxSplash(nfWho,nfOther,GetUnitX(nfOther),GetUnitY(nfOther),200.,90.,2,false)
endif
return 1.+nfBonus
endfunction

function NFxHit takes unit nfWho,unit nfOther,real nfAmount,boolean nfBasic returns real
local integer nfCode=GetUnitTypeId(nfWho)
local integer nfId=GetHandleId(nfWho)
if not nfBasic or nfAmount<=0. or not NXBattle or not IsUnitEnemy(nfOther,GetOwningPlayer(nfWho)) then
return nfAmount
endif
if GetUnitTypeId(nfOther)=='xF26' and IsUnitType(nfWho,UNIT_TYPE_RANGED_ATTACKER) then
set nfAmount=nfAmount*.55
if NFxAlive(nfWho) then
call NXDeal(nfOther,nfWho,RMinBJ(GetWidgetLife(nfOther),RMaxBJ(0.,nfAmount-NXGuard(nfOther)))*.5)
endif
endif
if IsUnitIllusion(nfWho) then
return nfAmount
endif
if nfCode=='xF22' and (NXChamp(nfOther) or NXBoss(nfOther)) then
return nfAmount*1.6
elseif nfCode=='xF23' then
set NFxSeat=GetUnitUserData(nfWho)
if NFxSeat>=1 and NFxSeat<=8 and not NFxSignalled[NFxSeat] then
set NFxSignalled[NFxSeat]=true
call ForGroup(RG[NFxSeat],function NFxHaste)
endif
elseif nfCode=='xF25' and NXTime>=LoadReal(NFxStates,nfId,30) then
call SaveReal(NFxStates,nfId,30,NXTime+4.)
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl",nfOther,"origin"))
call NFxSplash(nfWho,nfOther,GetUnitX(nfOther),GetUnitY(nfOther),220.,150.,4,false)
call NXDeal(nfWho,nfOther,150.)
elseif (nfCode=='xF29' or nfCode=='xF30') and NXSend(nfOther) then
if nfCode=='xF30' then
call NFxMark(nfOther)
endif
return nfAmount*1.4
elseif nfCode=='xF31' or nfCode=='xF32' then
return nfAmount*NFxFocus(nfWho,nfOther,nfCode=='xF32')
elseif nfCode=='h073' and GetUnitAbilityLevel(nfOther,'B02B')>0 then
call NXStrike(nfWho,nfOther,30.,ATTACK_TYPE_PIERCE)
endif
return nfAmount
endfunction

function NFxProtect takes unit nfWho returns nothing
local integer nfId=GetHandleId(nfWho)
local group nfPool
local unit nfOther
local unit nfBest=null
local real nfHP=.75
local real nfRatio
if NXTime<LoadReal(NFxStates,nfId,30) or GetUnitState(nfWho,UNIT_STATE_MANA)<10. then
return
endif
set nfPool=CreateGroup()
call GroupEnumUnitsInRange(nfPool,GetUnitX(nfWho),GetUnitY(nfWho),700.,null)
loop
set nfOther=FirstOfGroup(nfPool)
exitwhen nfOther==null
call GroupRemoveUnit(nfPool,nfOther)
if GetUnitUserData(nfWho)==GetUnitUserData(nfOther) and NXFighter(nfOther) and NXGuard(nfOther)<=0. then
set nfRatio=GetWidgetLife(nfOther)/GetUnitState(nfOther,UNIT_STATE_MAX_LIFE)
if nfRatio<nfHP then
set nfHP=nfRatio
set nfBest=nfOther
endif
endif
endloop
call DestroyGroup(nfPool)
if nfBest!=null then
call NXShield(nfBest,400.,5.)
call SaveReal(NFxStates,nfId,30,NXTime+6.)
call SetUnitState(nfWho,UNIT_STATE_MANA,GetUnitState(nfWho,UNIT_STATE_MANA)-10.)
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl",nfBest,"origin"))
endif
set nfPool=null
set nfOther=null
set nfBest=null
endfunction

function NFxWindup takes nothing returns nothing
local unit nfWho=GetAttacker()
if IsUnitInGroup(nfWho,NFxActive) then
// The missile damage point is 0.15. Avoid interrupting an ongoing shot.
call SaveReal(NFxStates,GetHandleId(nfWho),32,NXTime+.25)
call SaveUnitHandle(NFxStates,GetHandleId(nfWho),33,GetTriggerUnit())
endif
set nfWho=null
endfunction

function NFxPriority takes integer nfCode,unit nfOther returns integer
if nfCode=='xF22' then
if NXChamp(nfOther) then
return 2
elseif NXBoss(nfOther) then
return 1
endif
elseif NXSend(nfOther) then
return 1
endif
return 0
endfunction

function NFxSelect takes unit nfWho,integer nfCode returns nothing
local integer nfId=GetHandleId(nfWho)
local real nfX=GetUnitX(nfWho)
local real nfY=GetUnitY(nfWho)
local real nfRange=625.
local real nfDx
local real nfDy
local real nfD
local real nfMinD=1000000.
local integer nfRank=0
local integer nfPrio
local unit nfBest=null
local unit nfPrev
local unit nfOther
local group nfPool
if NXTime<LoadReal(NFxStates,nfId,32) then
return
endif
if nfCode=='xF29' then
set nfRange=550.
elseif nfCode=='xF30' then
set nfRange=600.
endif
set nfPool=CreateGroup()
set nfPrev=LoadUnitHandle(NFxStates,nfId,33)
call GroupEnumUnitsInRange(nfPool,nfX,nfY,nfRange,null)
loop
set nfOther=FirstOfGroup(nfPool)
exitwhen nfOther==null
call GroupRemoveUnit(nfPool,nfOther)
if NFxEnemy(nfWho,nfOther) then
set nfPrio=NFxPriority(nfCode,nfOther)
if nfPrio>0 then
set nfDx=GetUnitX(nfOther)-nfX
set nfDy=GetUnitY(nfOther)-nfY
set nfD=nfDx*nfDx+nfDy*nfDy
if nfPrio>nfRank or (nfPrio==nfRank and nfD<nfMinD) then
set nfBest=nfOther
set nfMinD=nfD
set nfRank=nfPrio
endif
endif
endif
endloop
call DestroyGroup(nfPool)
if nfBest!=null and nfBest!=nfPrev then
if IssueTargetOrder(nfWho,"attack",nfBest) then
call SaveUnitHandle(NFxStates,nfId,33,nfBest)
endif
elseif nfBest==null and NFxAlive(nfPrev) and NFxPriority(nfCode,nfPrev)>0 and not IsUnitInRange(nfWho,nfPrev,nfRange) then
call IssueImmediateOrder(nfWho,"stop")
call RemoveSavedHandle(NFxStates,nfId,33)
endif
set nfOther=null
set nfPool=null
set nfPrev=null
set nfBest=null
endfunction

function NFxThink takes nothing returns nothing
local unit nfWho=GetEnumUnit()
local integer nfCode=GetUnitTypeId(nfWho)
if not NFxAlive(nfWho) then
call GroupRemoveUnit(NFxActive,nfWho)
elseif nfCode=='xF24' then
call NFxProtect(nfWho)
else
call NFxSelect(nfWho,nfCode)
endif
set nfWho=null
endfunction

function NFxUpdateFX takes boolean nfClear returns nothing
local integer nfIndex=NFxRayCount
local unit nfWho
local integer nfKey
local integer nfHandle
loop
exitwhen nfIndex<1
if nfClear or NFxRayUntil[nfIndex]<=NXTime then
call DestroyLightning(NFxRays[nfIndex])
set NFxRays[nfIndex]=NFxRays[NFxRayCount]
set NFxRayUntil[nfIndex]=NFxRayUntil[NFxRayCount]
set NFxRays[NFxRayCount]=null
set NFxRayCount=NFxRayCount-1
endif
set nfIndex=nfIndex-1
endloop
set nfIndex=NFxCount
loop
exitwhen nfIndex<1
set nfWho=NFxAffected[nfIndex]
set nfHandle=GetHandleId(nfWho)
set nfKey=NFxKey[nfIndex]
if nfClear or not NFxAlive(nfWho) or LoadReal(NFxStates,nfHandle,nfKey)<=NXTime then
call DestroyEffect(NFxEffects[nfIndex])
if nfKey==10 then
call GroupRemoveUnit(NFxTagged,nfWho)
elseif nfKey==12 then
call UnitRemoveAbility(nfWho,'AF14')
elseif nfKey==14 then
call GroupRemoveUnit(NFxCripple,nfWho)
call UnitRemoveAbility(nfWho,'AF15')
endif
set NFxAffected[nfIndex]=NFxAffected[NFxCount]
set NFxKey[nfIndex]=NFxKey[NFxCount]
set NFxEffects[nfIndex]=NFxEffects[NFxCount]
set NFxAffected[NFxCount]=null
set NFxEffects[NFxCount]=null
set NFxCount=NFxCount-1
endif
set nfIndex=nfIndex-1
endloop
set nfWho=null
endfunction

function NFxMines takes boolean nfClear returns nothing
local integer nfIndex=NFxMineCount
local unit nfWho
local real nfX
local real nfY
loop
exitwhen nfIndex<1
if nfClear or NFxMineAt[nfIndex]<=NXTime then
set nfWho=NFxMiners[nfIndex]
set nfX=NFxMineX[nfIndex]
set nfY=NFxMineY[nfIndex]
if not nfClear and GetUnitTypeId(nfWho)!=0 then
call NFxExplosion(nfWho,nfX+88.,nfY,150.,65.,true)
call NFxExplosion(nfWho,nfX-44.,nfY+76.,150.,65.,true)
call NFxExplosion(nfWho,nfX-44.,nfY-76.,150.,65.,true)
endif
set NFxMiners[nfIndex]=NFxMiners[NFxMineCount]
set NFxMineX[nfIndex]=NFxMineX[NFxMineCount]
set NFxMineY[nfIndex]=NFxMineY[NFxMineCount]
set NFxMineAt[nfIndex]=NFxMineAt[NFxMineCount]
set NFxMiners[NFxMineCount]=null
set NFxMineCount=NFxMineCount-1
endif
set nfIndex=nfIndex-1
endloop
set nfWho=null
endfunction

function NFxTick takes nothing returns nothing
if NXBattle then
call NFxUpdateFX(false)
call NFxMines(false)
set NFxStep=NFxStep+1
if NFxStep>=2 then
set NFxStep=0
call ForGroup(NFxActive,function NFxThink)
endif
endif
endfunction

function NFxSpawn takes unit nfWho,unit nfTower returns nothing
local integer nfCode=GetUnitTypeId(nfWho)
if nfCode=='xF22' or nfCode=='xF24' or nfCode=='xF29' or nfCode=='xF30' then
call GroupAddUnit(NFxActive,nfWho)
elseif nfCode=='xF21' or nfCode=='xF27' or nfCode=='xF28' then
call SaveBoolean(NFxStates,GetHandleId(nfWho),1,true)
endif
endfunction

function NFxEnd takes nothing returns nothing
call NFxUpdateFX(true)
call NFxMines(true)
call GroupClear(NFxActive)
call GroupClear(NFxCripple)
call GroupClear(NFxTagged)
call FlushParentHashtable(NFxStates)
set NFxStates=InitHashtable()
endfunction

function NFxStart takes nothing returns nothing
local integer nfIndex=1
loop
exitwhen nfIndex>8
set NFxSignalled[nfIndex]=false
set nfIndex=nfIndex+1
endloop
set NFxStep=0
endfunction

function NFxInit takes nothing returns nothing
local trigger nfEvent=CreateTrigger()
set NFxStates=InitHashtable()
set NFxActive=CreateGroup()
set NFxTagged=CreateGroup()
set NFxCripple=CreateGroup()
call TriggerRegisterPlayerUnitEvent(nfEvent,Player(8),EVENT_PLAYER_UNIT_DEATH,null)
call TriggerRegisterPlayerUnitEvent(nfEvent,Player(9),EVENT_PLAYER_UNIT_DEATH,null)
call TriggerAddAction(nfEvent,function NFxDeath)
set nfEvent=CreateTrigger()
call TriggerRegisterAnyUnitEventBJ(nfEvent,EVENT_PLAYER_UNIT_ATTACKED)
call TriggerAddAction(nfEvent,function NFxWindup)
call TimerStart(CreateTimer(),.1,true,function NFxTick)
set nfEvent=null
endfunction
