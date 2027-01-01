// Hero state belongs to one battle. Configuration is read-only after NHxInit.
hashtable NHxCfg = null
hashtable NHxState = null
group NHxAffected = null
group NHxChildren = null
unit array NHxCaptain
integer array NHxClass
integer array NHxRank
integer array NHxBadge
integer array NHxStatus
integer array NHxCorpses
integer array NHxSoul
real array NHxSoulX
real array NHxSoulY
real array NHxRaiseTime
integer array NHxShields
unit array NHxTarget
real array NHxExpiry
unit array NHxEnt
real array NHxCooldown
real array NHxUltimate
real array NHxEcho
integer array NHxRepeats
real array NHxCenterX
real array NHxCenterY
integer NHxTick = 0
integer NHxCurrentSlot = 0
trigger NHxAuraTask = null

//NHx functions
function NHxAlive takes unit nhUnit returns boolean
return nhUnit!=null and GetUnitTypeId(nhUnit)!=0 and GetWidgetLife(nhUnit)>.405 and not IsUnitType(nhUnit,UNIT_TYPE_DEAD)
endfunction

function NHxEnemy takes unit nhSrc, unit nhDst returns boolean
return NHxAlive(nhDst) and IsUnitEnemy(nhDst,GetOwningPlayer(nhSrc)) and not IsUnitType(nhDst,UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(nhDst,'Avul')==0 and GetUnitAbilityLevel(nhDst,'Aloc')==0
endfunction

function NHxSpecial takes unit nhDst returns boolean
return NXBoss(nhDst) or NXChamp(nhDst)
endfunction

function NHxSummon takes unit nhUnit returns boolean
return not IsUnitIllusion(nhUnit) and (IsUnitInGroup(nhUnit,NHxChildren) or (IsUnitType(nhUnit,UNIT_TYPE_SUMMONED) and not NXSend(nhUnit) and not NXFighter(nhUnit) and not NXHero(nhUnit)))
endfunction

function NHxFx takes unit nhDst, string nhPath returns nothing
call DestroyEffect(AddSpecialEffectTarget(nhPath,nhDst,"origin"))
endfunction

function NHxFlash takes unit nhDst returns nothing
call NHxFx(nhDst,"Abilities\\Spells\\Items\\AIma\\AImaTarget.mdl")
endfunction

function NHxIcon takes unit nhDst, integer nhFamily, integer nhStrength returns nothing
local integer nhId=GetHandleId(nhDst)
local integer nhLast=LoadInteger(NHxState,nhId,20+nhFamily)
if nhLast==nhStrength then
return
endif
if nhLast>0 then
call UnitRemoveAbility(nhDst,NHxBadge[nhFamily*4+nhLast])
call UnitRemoveAbility(nhDst,NHxStatus[nhFamily*4+nhLast])
endif
if nhStrength>0 then
call UnitAddAbility(nhDst,NHxBadge[nhFamily*4+nhStrength])
call NHxFlash(nhDst)
endif
call SaveInteger(NHxState,nhId,20+nhFamily,nhStrength)
endfunction

function NHxMod takes unit nhDst, integer nhFirst, integer nhPower returns nothing
local integer nhId=GetHandleId(nhDst)
local integer nhOld=LoadInteger(NHxState,nhId,nhFirst)
if nhOld!=nhPower then
if nhOld>0 then
call UnitRemoveAbility(nhDst,nhFirst+nhOld)
endif
if nhPower>0 then
call UnitAddAbility(nhDst,nhFirst+nhPower)
endif
if nhFirst=='XHD0' then
call NHxIcon(nhDst,1,nhPower)
elseif nhFirst=='XHM0' then
call NHxIcon(nhDst,10,nhPower)
endif
call SaveInteger(NHxState,nhId,nhFirst,nhPower)
endif
endfunction

function NHxMana takes unit nhDst, real nhPct, real nhLimit returns nothing
local real nhMax=GetUnitState(nhDst,UNIT_STATE_MAX_MANA)
local real nhNow=GetUnitState(nhDst,UNIT_STATE_MANA)
if nhMax>nhNow then
call SetUnitState(nhDst,UNIT_STATE_MANA,RMinBJ(nhMax,nhNow+RMinBJ(nhLimit,nhMax*nhPct)))
endif
endfunction

function NHxChild takes unit nhSource, integer nhType, real nhX, real nhY, real nhTime returns unit
local integer nhOwner=GetUnitUserData(nhSource)
local unit nhNew=CreateUnit(GetOwningPlayer(nhSource),nhType,nhX,nhY,GetUnitFacing(nhSource))
call SetUnitUserData(nhNew,nhOwner)
call SetUnitColor(nhNew,GetPlayerColor(Player(nhOwner-1)))
call UnitAddType(nhNew,UNIT_TYPE_SUMMONED)
call GroupAddUnit(ZE,nhNew)
call GroupAddUnit(RG[nhOwner],nhNew)
call GroupAddUnit(FG,nhNew)
call GroupAddUnit(NHxChildren,nhNew)
call NXCredit(nhSource,nhNew)
call UnitApplyTimedLife(nhNew,'BTLF',nhTime)
call NHxFx(nhNew,"Abilities\\Spells\\Human\\MassTeleport\\MassTeleportTarget.mdl")
return nhNew
endfunction

function NHxStun takes unit nhSrc, unit nhDst, integer nhSpell returns nothing
local unit nhCast=CreateUnit(GetOwningPlayer(nhSrc),'u006',GetUnitX(nhDst),GetUnitY(nhDst),0.)
call SetUnitUserData(nhCast,GetUnitUserData(nhSrc))
call UnitAddAbility(nhCast,nhSpell)
call IssueTargetOrder(nhCast,"thunderbolt",nhDst)
call UnitApplyTimedLife(nhCast,'BTLF',1.)
set nhCast=null
endfunction

// Area selectors: 1 blind, 2 starfall, 3 thunder clap, 4 stomp,
// 5 infernal, 9 blizzard, 10 monsoon (11 on its later pulses).
function NHxArea takes unit nhSrc, real nhX, real nhY, real nhRadius, integer nhMode returns nothing
local group nhList=CreateGroup()
local integer nhCount=0
local integer nhId
local unit nhDst
local boolean nhElite
call GroupEnumUnitsInRange(nhList,nhX,nhY,nhRadius,null)
loop
set nhDst=FirstOfGroup(nhList)
exitwhen nhDst==null or (nhMode==2 and nhCount>=8)
call GroupRemoveUnit(nhList,nhDst)
if NHxEnemy(nhSrc,nhDst) then
set nhElite=NHxSpecial(nhDst)
set nhId=GetHandleId(nhDst)
if nhMode==1 then
call SaveReal(NHxState,nhId,'miss',NXTime+I2R(IntegerTertiaryOp(nhElite,2,5)))
call NHxFx(nhDst,"Abilities\\Spells\\Other\\Silence\\SilenceTarget.mdl")
elseif nhMode==2 then
set nhCount=nhCount+1
call NHxFx(nhDst,"Abilities\\Spells\\NightElf\\Starfall\\StarfallTarget.mdl")
call NXDeal(nhSrc,nhDst,200.)
elseif nhMode==3 then
call SaveReal(NHxState,nhId,'clap',NXTime+I2R(IntegerTertiaryOp(nhElite,2,4)))
call GroupAddUnit(NHxAffected,nhDst)
call NXDeal(nhSrc,nhDst,150.)
elseif nhMode==4 then
if LoadReal(NHxState,nhId,'safe')<=NXTime then
call SaveReal(NHxState,nhId,'safe',NXTime+6.)
call NHxStun(nhSrc,nhDst,IntegerTertiaryOp(nhElite,'XHS1','XHS0'))
endif
elseif nhMode==5 then
call NHxStun(nhSrc,nhDst,IntegerTertiaryOp(nhElite,'XHS3','XHS2'))
call NXDeal(nhSrc,nhDst,150.)
elseif nhMode==9 then
call NHxFx(nhDst,"Abilities\\Spells\\Human\\Blizzard\\BlizzardTarget.mdl")
call NXDeal(nhSrc,nhDst,160.)
elseif nhMode>=10 then
if nhMode==10 then
call GroupAddUnit(NHxAffected,nhDst)
call SaveReal(NHxState,nhId,'rain',NXTime+4.)
endif
call NHxFx(nhDst,"Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl")
call NXDeal(nhSrc,nhDst,95.)
endif
endif
endloop
call DestroyGroup(nhList)
set nhList=null
set nhDst=null
endfunction

// Pick up to eight targets without sorting or changing their attack orders.
// nhMode: 1 low HP, 2 lowest HP with group heal, 3 nearest depleted mana, 4 all mana.
function NHxSupport takes unit nhCaster, integer nhMode returns boolean
local group nhSet=CreateGroup()
local integer nhMax=1
local integer nhCount=0
local integer nhBelow=0
local integer nhIndex
local real nhRange=800.
local real nhWeight
local unit array nhChosen
local real array nhWeights
local unit nhDst
local boolean nhOk
if nhMode==1 then
set nhRange=600.
elseif nhMode==2 then
set nhMax=8
elseif nhMode==3 then
set nhMax=6
endif
call GroupEnumUnitsInRange(nhSet,GetUnitX(nhCaster),GetUnitY(nhCaster),nhRange,null)
loop
set nhDst=FirstOfGroup(nhSet)
exitwhen nhDst==null
call GroupRemoveUnit(nhSet,nhDst)
if GetOwningPlayer(nhDst)==GetOwningPlayer(nhCaster) and NXFighter(nhDst) then
set nhWeight=GetWidgetLife(nhDst)/GetUnitState(nhDst,UNIT_STATE_MAX_LIFE)
if nhMode==2 and nhWeight<.7 then
set nhBelow=nhBelow+1
endif
set nhOk=(nhMode==1 and nhWeight<.5) or (nhMode==2 and nhWeight<1.)
if nhMode==3 and GetUnitState(nhDst,UNIT_STATE_MANA)<GetUnitState(nhDst,UNIT_STATE_MAX_MANA) then
set nhWeight=(GetUnitX(nhCaster)-GetUnitX(nhDst))*(GetUnitX(nhCaster)-GetUnitX(nhDst))+(GetUnitY(nhCaster)-GetUnitY(nhDst))*(GetUnitY(nhCaster)-GetUnitY(nhDst))
set nhOk=true
elseif nhMode==4 then
call NHxMana(nhDst,.10,15.)
endif
if nhOk then
set nhIndex=nhCount
loop
exitwhen nhIndex==0 or nhWeight>=nhWeights[nhIndex]
if nhIndex<nhMax then
set nhChosen[nhIndex+1]=nhChosen[nhIndex]
set nhWeights[nhIndex+1]=nhWeights[nhIndex]
endif
set nhIndex=nhIndex-1
endloop
if nhIndex<nhMax then
set nhChosen[nhIndex+1]=nhDst
set nhWeights[nhIndex+1]=nhWeight
set nhCount=IMinBJ(nhCount+1,nhMax)
endif
endif
endif
endloop
call DestroyGroup(nhSet)
set nhSet=null
set nhOk=nhCount>0 and (nhMode!=2 or nhBelow>=4)
loop
exitwhen nhCount==0
set nhDst=nhChosen[nhCount]
if nhOk then
if nhMode==1 then
call NXHeal(nhCaster,nhDst,RMinBJ(900.,.20*GetUnitState(nhDst,UNIT_STATE_MAX_LIFE)))
call NHxFx(nhDst,"Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl")
elseif nhMode==2 then
call SaveUnitHandle(NHxState,GetHandleId(nhDst),'tree',nhCaster)
call SaveInteger(NHxState,GetHandleId(nhDst),'heal',NHxTick+32)
call NHxFx(nhDst,"Abilities\\Spells\\NightElf\\Rejuvenation\\RejuvenationTarget.mdl")
elseif nhMode==3 then
call NHxMana(nhDst,.15,20.)
call NHxFlash(nhDst)
endif
endif
set nhChosen[nhCount]=null
set nhCount=nhCount-1
endloop
set nhDst=null
return nhOk
endfunction

function NHxAttack takes nothing returns nothing
local unit nhHero=GetAttacker()
local unit nhVictim=GetTriggerUnit()
local integer nhSlot=GetUnitUserData(nhHero)
local integer nhKind
local integer nhRank
local integer nhEntSlot
local unit nhPet=null
local real nhMana
if NXBattle then
if nhSlot<1 or nhSlot>8 then
set nhSlot=0
endif
set nhKind=NHxClass[nhSlot]
set nhRank=NHxRank[nhSlot]
if NXFighter(nhHero) then
call SaveUnitHandle(NHxState,GetHandleId(nhHero),'aims',nhVictim)
endif
if NXFighter(nhVictim) then
call SaveReal(NHxState,GetHandleId(nhVictim),'hitT',NXTime+.75)
endif
if nhHero==NHxCaptain[nhSlot] and nhRank>=2 and NHxEnemy(nhHero,nhVictim) then
set nhMana=GetUnitState(nhHero,UNIT_STATE_MANA)
if nhKind==8 and NHxCooldown[nhSlot]<=NXTime then
set nhEntSlot=2*nhSlot
if NHxAlive(NHxEnt[nhEntSlot]) then
set nhEntSlot=nhEntSlot+1
endif
if not NHxAlive(NHxEnt[nhEntSlot]) then
set NHxCooldown[nhSlot]=NXTime+15.
set nhPet=NHxChild(nhHero,'hA2X',GetUnitX(nhHero),GetUnitY(nhHero),120.)
set NHxEnt[nhEntSlot]=nhPet
call IssueTargetOrder(nhPet,"attack",nhVictim)
endif
elseif nhKind==9 and NHxCooldown[nhSlot]<=NXTime then
set NHxCooldown[nhSlot]=NXTime+20.
set nhPet=NHxChild(nhHero,'hA4E',GetUnitX(nhHero),GetUnitY(nhHero),60.)
call IssueTargetOrder(nhPet,"attack",nhVictim)
call NHxSupport(nhHero,3)
endif
if nhRank==3 and NHxUltimate[nhSlot]<=NXTime then
if nhKind==2 then
set NHxUltimate[nhSlot]=NXTime+12.
set NHxEcho[nhSlot]=NXTime+1.5
set NHxRepeats[nhSlot]=1
call NHxArea(nhHero,GetUnitX(nhHero),GetUnitY(nhHero),800.,2)
elseif nhKind==3 and nhMana>=10. then
set NHxUltimate[nhSlot]=NXTime+12.
call SetUnitState(nhHero,UNIT_STATE_MANA,nhMana-10.)
call NHxFx(nhHero,"Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl")
call NHxArea(nhHero,GetUnitX(nhHero),GetUnitY(nhHero),600.,3)
elseif nhKind==4 and nhMana>=10. then
set NHxUltimate[nhSlot]=NXTime+12.
call SetUnitState(nhHero,UNIT_STATE_MANA,nhMana-10.)
call NHxFx(nhHero,"Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl")
call NHxArea(nhHero,GetUnitX(nhHero),GetUnitY(nhHero),450.,4)
elseif nhKind==5 and nhMana>=20. then
set NHxUltimate[nhSlot]=NXTime+20.
call SetUnitState(nhHero,UNIT_STATE_MANA,nhMana-20.)
set nhPet=NHxChild(nhHero,'n113',GetUnitX(nhVictim),GetUnitY(nhVictim),15.)
call IssueTargetOrder(nhPet,"attack",nhVictim)
call NHxArea(nhHero,GetUnitX(nhVictim),GetUnitY(nhVictim),300.,5)
elseif nhKind==9 then
set NHxUltimate[nhSlot]=NXTime+10.
call NHxSupport(nhHero,4)
call NHxArea(nhHero,GetUnitX(nhVictim),GetUnitY(nhVictim),600.,9)
elseif nhKind==10 then
set NHxUltimate[nhSlot]=NXTime+12.
set NHxEcho[nhSlot]=NXTime+1.
set NHxRepeats[nhSlot]=2
set NHxCenterX[nhSlot]=GetUnitX(nhVictim)
set NHxCenterY[nhSlot]=GetUnitY(nhVictim)
call NHxArea(nhHero,NHxCenterX[nhSlot],NHxCenterY[nhSlot],400.,10)
endif
endif
endif
endif
set nhHero=null
set nhVictim=null
set nhPet=null
endfunction

function NHxDeath takes nothing returns nothing
local unit nhVictim=GetTriggerUnit()
local integer nhSlot=1
local integer nhIndex
local integer nhBody=LoadInteger(NHxState,GetHandleId(nhVictim),'form')
if NXBattle and nhBody!=0 then
loop
exitwhen nhSlot>8
if NHxClass[nhSlot]==7 and NHxRank[nhSlot]==3 and NHxAlive(NHxCaptain[nhSlot]) and GetOwningPlayer(nhVictim)==GetOwningPlayer(NHxCaptain[nhSlot]) and NHxCorpses[nhSlot]<6 and IsUnitInRange(NHxCaptain[nhSlot],nhVictim,800.) then
set NHxCorpses[nhSlot]=NHxCorpses[nhSlot]+1
set nhIndex=nhSlot*8+NHxCorpses[nhSlot]
set NHxSoul[nhIndex]=nhBody
set NHxSoulX[nhIndex]=GetUnitX(nhVictim)
set NHxSoulY[nhIndex]=GetUnitY(nhVictim)
if NHxCorpses[nhSlot]==3 then
set NHxRaiseTime[nhSlot]=NXTime+1.
endif
// A fallen fighter can only answer one Death Knight.
set nhSlot=9
endif
set nhSlot=nhSlot+2
endloop
endif
set nhVictim=null
endfunction

function NHxRaise takes integer nhSlot returns nothing
local integer nhIndex=nhSlot*8
local integer nhLimit=nhIndex+NHxCorpses[nhSlot]
local unit nhPet
set NHxCorpses[nhSlot]=7
loop
exitwhen nhIndex>=nhLimit
set nhIndex=nhIndex+1
set nhPet=NHxChild(NHxCaptain[nhSlot],NHxSoul[nhIndex],NHxSoulX[nhIndex],NHxSoulY[nhIndex],8.)
call SetWidgetLife(nhPet,.50*GetUnitState(nhPet,UNIT_STATE_MAX_LIFE))
endloop
set nhPet=null
endfunction

function NHxMark takes integer nhSlot returns nothing
local unit nhHero=NHxCaptain[nhSlot]
local integer nhIndex=nhSlot*2
local integer nhCount=0
local integer nhFree=0
local integer nhId
local group nhList
local unit nhDst
local unit nhBest=null
local integer nhType
local integer nhWinner=-1
local boolean nhLost=false
loop
exitwhen nhIndex>nhSlot*2+1
set nhDst=NHxTarget[nhIndex]
if nhDst!=null and (not NHxAlive(nhDst) or NHxExpiry[nhIndex]<=NXTime) then
set nhLost=nhLost or not NHxAlive(nhDst)
set nhId=GetHandleId(nhDst)
call NHxMod(nhDst,'XHD0',0)
call DestroyEffect(LoadEffectHandle(NHxState,nhId,'mark'))
call RemoveSavedHandle(NHxState,nhId,'mark')
set NHxTarget[nhIndex]=null
endif
if NHxTarget[nhIndex]==null then
set nhFree=nhIndex
else
set nhCount=nhCount+1
endif
set nhIndex=nhIndex+1
endloop
if nhCount==0 and nhLost and NHxRank[nhSlot]>=2 then
set NHxCooldown[nhSlot]=0.
endif
if NHxAlive(nhHero) and nhFree!=0 and NHxCooldown[nhSlot]<=NXTime then
set nhList=CreateGroup()
call GroupEnumUnitsInRange(nhList,GetUnitX(nhHero),GetUnitY(nhHero),900.,null)
loop
set nhDst=FirstOfGroup(nhList)
exitwhen nhDst==null
call GroupRemoveUnit(nhList,nhDst)
if NHxEnemy(nhHero,nhDst) then
set nhType=0
if NXChamp(nhDst) then
set nhType=2
elseif NXBoss(nhDst) then
set nhType=1
endif
if nhType>nhWinner or (nhType==nhWinner and GetWidgetLife(nhDst)>GetWidgetLife(nhBest)) then
set nhWinner=nhType
set nhBest=nhDst
endif
endif
endloop
call DestroyGroup(nhList)
set nhList=null
if nhBest!=null then
set nhId=GetHandleId(nhBest)
if NHxTarget[nhSlot*2]==nhBest then
set nhFree=nhSlot*2
elseif NHxTarget[nhSlot*2+1]==nhBest then
set nhFree=nhSlot*2+1
endif
set NHxCooldown[nhSlot]=NXTime+4.
if LoadInteger(NHxState,nhId,'XHD0')==0 or NHxTarget[nhFree]==nhBest then
set NHxTarget[nhFree]=nhBest
set NHxExpiry[nhFree]=NXTime+6.
call NHxMod(nhBest,'XHD0',NHxRank[nhSlot])
if not HaveSavedHandle(NHxState,nhId,'mark') then
call SaveEffectHandle(NHxState,nhId,'mark',AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\FaerieFire\\FaerieFireTarget.mdl",nhBest,"overhead"))
endif
endif
if NHxRank[nhSlot]==3 and NHxUltimate[nhSlot]<=NXTime then
set NHxUltimate[nhSlot]=NXTime+12.
call NHxArea(nhHero,GetUnitX(nhBest),GetUnitY(nhBest),400.,1)
endif
call IssueTargetOrder(nhHero,"attack",nhBest)
endif
endif
set nhHero=null
set nhBest=null
set nhDst=null
endfunction

function NHxCover takes unit nhHero returns boolean
local group nhSet=CreateGroup()
local unit nhDst
local unit nhChoice=null
local real nhWhen=NXTime
call GroupEnumUnitsInRange(nhSet,GetUnitX(nhHero),GetUnitY(nhHero),800.,null)
loop
set nhDst=FirstOfGroup(nhSet)
exitwhen nhDst==null
call GroupRemoveUnit(nhSet,nhDst)
if NXFighter(nhDst) and GetOwningPlayer(nhDst)==GetOwningPlayer(nhHero) and LoadReal(NHxState,GetHandleId(nhDst),'hitT')>nhWhen and LoadInteger(NHxState,GetHandleId(nhDst),'XHW0')==0 then
set nhChoice=nhDst
set nhWhen=LoadReal(NHxState,GetHandleId(nhDst),'hitT')
endif
endloop
call DestroyGroup(nhSet)
set nhSet=null
if nhChoice!=null then
call NHxMod(nhChoice,'XHW0',1)
call SaveReal(NHxState,GetHandleId(nhChoice),'ward',NXTime+8.)
call NHxFx(nhChoice,"Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorTarget.mdl")
set nhChoice=null
return true
endif
return false
endfunction

// Separate trigger execution per army keeps the cost of a dense scan off
// the shared periodic callback. There are no waits in the scan.
function NHxAuraScan takes nothing returns nothing
local integer nhSlot=NHxCurrentSlot
local unit nhHero=NHxCaptain[nhSlot]
local group nhList=CreateGroup()
local unit nhDst
local integer nhId
local integer nhKind=NHxClass[nhSlot]
local integer nhPower=NHxRank[nhSlot]
local real nhRadius=800.
if nhKind==4 then
set nhRadius=600.
elseif nhKind==2 or nhKind==3 or nhKind==10 then
set nhRadius=900.
endif
call GroupEnumUnitsInRange(nhList,GetUnitX(nhHero),GetUnitY(nhHero),nhRadius,null)
loop
set nhDst=FirstOfGroup(nhList)
exitwhen nhDst==null
call GroupRemoveUnit(nhList,nhDst)
if (nhKind==10 and NHxEnemy(nhHero,nhDst)) or (nhKind!=10 and GetOwningPlayer(nhDst)==GetOwningPlayer(nhHero) and (NXFighter(nhDst) or (nhKind==7 and NHxSummon(nhDst)) or (nhKind==8 and GetUnitTypeId(nhDst)=='hA2X'))) then
set nhId=GetHandleId(nhDst)
if LoadInteger(NHxState,nhId,nhKind)<nhPower then
call SaveInteger(NHxState,nhId,nhKind,nhPower)
call SaveUnitHandle(NHxState,nhId,nhKind+10,nhHero)
call GroupAddUnit(NHxAffected,nhDst)
endif
endif
endloop
call DestroyGroup(nhList)
set nhList=null
set nhHero=null
endfunction

function NHxNearSummon takes unit nhSrc, unit nhVictim returns boolean
local group nhList=CreateGroup()
local unit nhMember
local boolean nhNear=false
call GroupEnumUnitsInRange(nhList,GetUnitX(nhVictim),GetUnitY(nhVictim),300.,null)
loop
set nhMember=FirstOfGroup(nhList)
exitwhen nhMember==null or nhNear
call GroupRemoveUnit(nhList,nhMember)
set nhNear=NHxAlive(nhMember) and GetOwningPlayer(nhMember)==GetOwningPlayer(nhSrc) and NHxSummon(nhMember)
endloop
call DestroyGroup(nhList)
set nhMember=null
set nhList=null
return nhNear
endfunction

function NHxSlow takes unit nhDst, integer nhId returns nothing
local integer nhPower=LoadInteger(NHxState,nhId,10)
local integer nhSpeedLoss=0
local boolean nhClap=LoadReal(NHxState,nhId,'clap')>NXTime
local boolean nhVenom=LoadReal(NHxState,nhId,'slow')>NXTime
local real nhOriginal=LoadReal(NHxState,nhId,'pace')
if nhPower>0 then
set nhSpeedLoss=nhPower*10+5
endif
if LoadReal(NHxState,nhId,'rain')>NXTime then
set nhSpeedLoss=60
endif
if nhSpeedLoss>20 and NHxSpecial(nhDst) then
set nhSpeedLoss=20
endif
if nhClap then
set nhSpeedLoss=IMaxBJ(nhSpeedLoss,25)
endif
if nhVenom then
set nhSpeedLoss=IMaxBJ(nhSpeedLoss,30)
endif
if nhSpeedLoss!=LoadInteger(NHxState,nhId,'loss') then
if nhSpeedLoss>0 then
if nhOriginal==0. then
set nhOriginal=GetUnitDefaultMoveSpeed(nhDst)
call SaveReal(NHxState,nhId,'pace',nhOriginal)
endif
call SetUnitMoveSpeed(nhDst,nhOriginal*(1.-I2R(nhSpeedLoss)*.01))
else
call SetUnitMoveSpeed(nhDst,nhOriginal)
endif
call SaveInteger(NHxState,nhId,'loss',nhSpeedLoss)
endif
call NHxMod(nhDst,'XHM0',nhPower)
call NHxMod(nhDst,'XHC0',IntegerTertiaryOp(nhClap,1,0))
call NHxMod(nhDst,'XHY0',IntegerTertiaryOp(nhVenom,1,0))
call SaveInteger(NHxState,nhId,10,0)
endfunction

function NHxWard takes unit nhDst returns nothing
local real nhMax=GetUnitState(nhDst,UNIT_STATE_MAX_LIFE)
local integer nhId=GetHandleId(nhDst)
local integer nhSlot=1
if GetWidgetLife(nhDst)>.35*nhMax or HaveSavedBoolean(NHxState,nhId,'prot') then
return
endif
loop
exitwhen nhSlot>8
if NHxClass[nhSlot]==6 and NHxRank[nhSlot]==3 and NHxShields[nhSlot]<3 and NHxAlive(NHxCaptain[nhSlot]) and GetOwningPlayer(nhDst)==GetOwningPlayer(NHxCaptain[nhSlot]) and IsUnitInRange(NHxCaptain[nhSlot],nhDst,600.) then
if NXGuard(nhDst)<RMinBJ(.2*nhMax,800.) then
call NXShield(nhDst,RMinBJ(.2*nhMax,800.),5.)
call SaveBoolean(NHxState,nhId,'prot',true)
set NHxShields[nhSlot]=NHxShields[nhSlot]+1
endif
return
endif
set nhSlot=nhSlot+2
endloop
endfunction

// Per-target accumulation keeps aura cost linear in army size.
// Process thresholds before any healing for that target.
function NHxRefresh takes nothing returns nothing
local unit nhDst=GetEnumUnit()
local integer nhId=GetHandleId(nhDst)
local unit nhMaster
local integer nhStrength
local integer nhNumber
local boolean nhMelee
if not NHxAlive(nhDst) then
call GroupRemoveUnit(NHxAffected,nhDst)
elseif NXFighter(nhDst) or IsUnitInGroup(nhDst,NHxChildren) or LoadInteger(NHxState,nhId,7)>0 or LoadInteger(NHxState,nhId,27)>0 then
set nhMelee=IsUnitType(nhDst,UNIT_TYPE_MELEE_ATTACKER)
if NXFighter(nhDst) then
if LoadInteger(NHxState,nhId,6)==3 then
call NHxWard(nhDst)
endif
call NHxMod(nhDst,'XHP0',LoadInteger(NHxState,nhId,6))
if nhMelee then
call NHxMod(nhDst,'XHK0',LoadInteger(NHxState,nhId,3))
call NHxMod(nhDst,'XHT0',LoadInteger(NHxState,nhId,4))
endif
if LoadReal(NHxState,nhId,'ward')<=NXTime then
call NHxMod(nhDst,'XHW0',0)
endif
set nhStrength=LoadInteger(NHxState,nhId,9)
if nhStrength>0 then
call NHxMana(nhDst,.0025*I2R(nhStrength*2+1),.25*I2R(nhStrength*4+2))
endif
if LoadInteger(NHxState,nhId,'heal')>=NHxTick then
call NXHeal(LoadUnitHandle(NHxState,nhId,'tree'),nhDst,12.5)
endif
endif
set nhStrength=LoadInteger(NHxState,nhId,7)
if nhStrength>0 then
call NXHeal(LoadUnitHandle(NHxState,nhId,17),nhDst,1.5*I2R(nhStrength))
endif
set nhNumber=2
loop
exitwhen nhNumber>9
set nhStrength=LoadInteger(NHxState,nhId,nhNumber)
if nhStrength>0 then
call SaveInteger(NHxState,nhId,nhNumber,0)
if ((nhNumber==4 or nhNumber==5) and not nhMelee) or (nhNumber==2 and not LoadBoolean(NHxCfg,'long',GetUnitTypeId(nhDst))) or (nhNumber==9 and GetUnitState(nhDst,UNIT_STATE_MAX_MANA)<=0.) then
set nhStrength=0
endif
endif
call NHxIcon(nhDst,nhNumber,nhStrength)
set nhNumber=nhNumber+1
endloop
else
if LoadInteger(NHxState,nhId,'acid')>=NHxTick then
set nhMaster=LoadUnitHandle(NHxState,nhId,'toxi')
if NHxNearSummon(nhMaster,nhDst) then
call SaveReal(NHxState,nhId,'slow',NXTime+1.)
endif
if LoadInteger(NHxState,nhId,'tick')<=NHxTick then
call SaveInteger(NHxState,nhId,'tick',NHxTick+4)
call NXDeal(nhMaster,nhDst,200.)
endif
set nhMaster=null
endif
call NHxSlow(nhDst,nhId)
endif
set nhDst=null
endfunction

function NHxPulse takes nothing returns nothing
local integer nhSlot=1
local unit nhHero
local integer nhKind
local integer nhRank
if not NXBattle then
return
endif
set NHxTick=NHxTick+1
loop
exitwhen nhSlot>8
set nhHero=NHxCaptain[nhSlot]
set nhKind=NHxClass[nhSlot]
if nhKind==1 then
call NHxMark(nhSlot)
elseif NHxAlive(nhHero) then
set NHxCurrentSlot=nhSlot
call TriggerExecute(NHxAuraTask)
if NHxRepeats[nhSlot]>0 and NHxEcho[nhSlot]<=NXTime+.05 then
set NHxRepeats[nhSlot]=NHxRepeats[nhSlot]-1
set NHxEcho[nhSlot]=NHxEcho[nhSlot]+1.
if nhKind==2 then
call NHxArea(nhHero,GetUnitX(nhHero),GetUnitY(nhHero),800.,2)
elseif nhKind==10 then
call NHxArea(nhHero,NHxCenterX[nhSlot],NHxCenterY[nhSlot],400.,11)
endif
endif
endif
set nhSlot=nhSlot+2
endloop
call ForGroup(NHxAffected,function NHxRefresh)
set nhSlot=1
loop
exitwhen nhSlot>8
set nhHero=NHxCaptain[nhSlot]
set nhKind=NHxClass[nhSlot]
set nhRank=NHxRank[nhSlot]
if nhRank>=2 and NHxAlive(nhHero) then
if nhKind==6 and NHxCooldown[nhSlot]<=NXTime and GetUnitState(nhHero,UNIT_STATE_MANA)>=6. then
if NHxSupport(nhHero,1) then
set NHxCooldown[nhSlot]=NXTime+5.
call SetUnitState(nhHero,UNIT_STATE_MANA,GetUnitState(nhHero,UNIT_STATE_MANA)-6.)
endif
elseif nhKind==7 and NHxCorpses[nhSlot]>=3 and NHxCorpses[nhSlot]<=6 and NHxRaiseTime[nhSlot]<=NXTime then
call NHxRaise(nhSlot)
elseif nhKind==8 and nhRank==3 and NHxUltimate[nhSlot]==0. then
if NHxSupport(nhHero,2) then
set NHxUltimate[nhSlot]=1.
endif
elseif nhKind==10 and NHxCooldown[nhSlot]<=NXTime then
if NHxCover(nhHero) then
set NHxCooldown[nhSlot]=NXTime+8.
endif
endif
endif
set nhSlot=nhSlot+2
endloop
set nhHero=null
endfunction

function NHxDrain takes unit nhSrc, unit nhDst, integer nhRank, real nhAmount returns nothing
local integer nhId=GetHandleId(nhSrc)
local real nhCap=GetUnitState(nhSrc,UNIT_STATE_MAX_LIFE)*.05
local real nhFactor=.04+.08*I2R(nhRank)
local real nhHeal
if GetUnitAbilityLevel(nhSrc,'A29N')+GetUnitAbilityLevel(nhSrc,'A0AE')+GetUnitAbilityLevel(nhSrc,'A27N')>0 then
return
endif
if GetUnitAbilityLevel(nhSrc,'A01N')+GetUnitAbilityLevel(nhSrc,'A04N')>0 then
set nhFactor=nhFactor-.25
endif
if nhFactor<=0. then
return
endif
if LoadReal(NHxState,nhId,'next')<=NXTime then
call SaveReal(NHxState,nhId,'next',NXTime+1.)
call SaveReal(NHxState,nhId,'used',0.)
endif
set nhHeal=RMinBJ(nhCap-LoadReal(NHxState,nhId,'used'),nhAmount*nhFactor)
set nhHeal=RMinBJ(nhHeal,GetUnitState(nhSrc,UNIT_STATE_MAX_LIFE)-GetWidgetLife(nhSrc))
if nhHeal>0. then
call SaveReal(NHxState,nhId,'used',LoadReal(NHxState,nhId,'used')+nhHeal)
call NXHeal(LoadUnitHandle(NHxState,nhId,15),nhSrc,nhHeal)
endif
endfunction

function NHxHit takes unit nhSrc, unit nhDst, real nhAmount, boolean nhBasic returns real
local integer nhSrcId=GetHandleId(nhSrc)
local integer nhDstId=GetHandleId(nhDst)
local integer nhMark=LoadInteger(NHxState,nhSrcId,'XHD0')
local integer nhRank
local integer nhKind
local real nhFactor=1.
if not NXBattle or not nhBasic or nhAmount<=0. or not IsUnitEnemy(nhDst,GetOwningPlayer(nhSrc)) then
return nhAmount
endif
if LoadReal(NHxState,nhSrcId,'miss')>NXTime and GetRandomInt(1,100)<=35 then
return 0.
endif
if nhMark>=2 then
set nhFactor=1.-.06*I2R(nhMark)
endif
if NXHero(nhSrc) then
set nhKind=LoadInteger(NHxCfg,'kind',GetUnitTypeId(nhSrc))
set nhRank=LoadInteger(NHxCfg,'rank',GetUnitTypeId(nhSrc))
if nhKind==2 and nhRank>=2 and LoadReal(NHxState,nhSrcId,'fire')<=NXTime then
call SaveReal(NHxState,nhSrcId,'fire',NXTime+2.)
call NHxFx(nhDst,"Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl")
call NXDeal(nhSrc,nhDst,600.)
elseif nhKind==7 and nhRank>=2 then
call SaveUnitHandle(NHxState,nhDstId,'toxi',nhSrc)
if LoadInteger(NHxState,nhDstId,'acid')<NHxTick or not HaveSavedInteger(NHxState,nhDstId,'tick') then
call SaveInteger(NHxState,nhDstId,'tick',NHxTick+4)
endif
call SaveInteger(NHxState,nhDstId,'acid',NHxTick+120)
call GroupAddUnit(NHxAffected,nhDst)
call NHxFx(nhDst,"Abilities\\Weapons\\PoisonArrow\\PoisonArrowMissile.mdl")
endif
elseif NXFighter(nhSrc) then
if IsUnitType(nhSrc,UNIT_TYPE_RANGED_ATTACKER) then
set nhRank=LoadInteger(NHxState,nhSrcId,23)
if nhRank>0 then
set nhFactor=nhFactor+.02+.04*I2R(nhRank)+.01*I2R(IntegerTertiaryOp(nhRank==3,1,0))
endif
endif
set nhRank=LoadInteger(NHxState,nhSrcId,22)
if nhRank>0 and LoadBoolean(NHxCfg,'long',GetUnitTypeId(nhSrc)) and LoadUnitHandle(NHxState,nhSrcId,'aims')==nhDst then
set nhFactor=nhFactor+.04+.06*I2R(nhRank)
endif
elseif NHxSummon(nhSrc) then
set nhFactor=nhFactor+.10*I2R(LoadInteger(NHxState,nhSrcId,27))
endif
return nhAmount*nhFactor
endfunction

// The common dispatcher calls this only for landed ordinary hits, after
// damage modifiers, shields and overkill have been accounted for.
function NHxActual takes unit nhSrc, unit nhDst, real nhActual returns nothing
local integer nhRank
if nhActual<=0. or not IsUnitType(nhSrc,UNIT_TYPE_MELEE_ATTACKER) or not IsUnitEnemy(nhDst,GetOwningPlayer(nhSrc)) then
return
endif
if NXFighter(nhSrc) then
set nhRank=LoadInteger(NHxState,GetHandleId(nhSrc),25)
if nhRank>0 then
call NHxDrain(nhSrc,nhDst,nhRank,nhActual)
endif
endif
if NXFighter(nhDst) or GetUnitTypeId(nhDst)=='hA2X' then
set nhRank=LoadInteger(NHxState,GetHandleId(nhDst),28)
if nhRank>0 then
call NXDeal(nhDst,nhSrc,nhActual*(.05+.15*I2R(nhRank)))
endif
endif
endfunction

function NHxSpawn takes unit nhActor, unit nhTower returns nothing
local integer nhType=GetUnitTypeId(nhActor)
local integer nhSlot=GetUnitUserData(nhActor)
local integer nhRole=LoadInteger(NHxCfg,'kind',nhType)
if nhRole!=0 and nhSlot>0 and nhSlot<=8 then
set NHxCaptain[nhSlot]=nhActor
set NHxClass[nhSlot]=nhRole
set NHxRank[nhSlot]=LoadInteger(NHxCfg,'rank',nhType)
else
call SaveInteger(NHxState,GetHandleId(nhActor),'form',LoadInteger(NHxCfg,'dead',nhType))
endif
endfunction

function NHxStart takes nothing returns nothing
set NHxTick=0
endfunction

function NHxRemoveChild takes nothing returns nothing
local unit nhGone=GetEnumUnit()
call GroupRemoveUnit(ZE,nhGone)
call GroupRemoveUnit(RG[GetUnitUserData(nhGone)],nhGone)
call GroupRemoveUnit(FG,nhGone)
call RemoveUnit(nhGone)
set nhGone=null
endfunction

function NHxClean takes nothing returns nothing
local unit nhDst=GetEnumUnit()
local integer nhId=GetHandleId(nhDst)
local integer nhFamily=2
if NHxAlive(nhDst) then
loop
exitwhen nhFamily>10
call NHxIcon(nhDst,nhFamily,0)
set nhFamily=nhFamily+1
endloop
call NHxMod(nhDst,'XHP0',0)
call NHxMod(nhDst,'XHK0',0)
call NHxMod(nhDst,'XHW0',0)
call NHxMod(nhDst,'XHT0',0)
call NHxMod(nhDst,'XHM0',0)
call NHxMod(nhDst,'XHC0',0)
call NHxMod(nhDst,'XHY0',0)
if LoadInteger(NHxState,nhId,'loss')!=0 then
call SetUnitMoveSpeed(nhDst,LoadReal(NHxState,nhId,'pace'))
endif
endif
set nhDst=null
endfunction

function NHxEnd takes nothing returns nothing
local integer nhSlot=1
local integer nhIndex
local unit nhDst
call ForGroup(NHxAffected,function NHxClean)
call GroupClear(NHxAffected)
call ForGroup(NHxChildren,function NHxRemoveChild)
call GroupClear(NHxChildren)
loop
exitwhen nhSlot>8
set nhIndex=2*nhSlot
loop
exitwhen nhIndex>2*nhSlot+1
set nhDst=NHxTarget[nhIndex]
if nhDst!=null then
call NHxMod(nhDst,'XHD0',0)
call DestroyEffect(LoadEffectHandle(NHxState,GetHandleId(nhDst),'mark'))
endif
set NHxTarget[nhIndex]=null
set NHxEnt[nhIndex]=null
set nhIndex=nhIndex+1
endloop
set NHxCaptain[nhSlot]=null
set NHxClass[nhSlot]=0
set NHxRank[nhSlot]=0
set NHxCorpses[nhSlot]=0
set NHxCooldown[nhSlot]=0.
set NHxUltimate[nhSlot]=0.
set NHxShields[nhSlot]=0
set NHxRepeats[nhSlot]=0
set nhSlot=nhSlot+2
endloop
call FlushParentHashtable(NHxState)
set NHxState=InitHashtable()
set nhDst=null
endfunction

function NHxInit takes nothing returns nothing
local trigger nhAttackHook=CreateTrigger()
local trigger nhDeathHook=CreateTrigger()
set NHxCfg=InitHashtable()
set NHxState=InitHashtable()
set NHxAffected=CreateGroup()
set NHxChildren=CreateGroup()
set NHxAuraTask=CreateTrigger()
call TriggerAddAction(NHxAuraTask,function NHxAuraScan)
//NHx config
call TriggerRegisterAnyUnitEventBJ(nhAttackHook,EVENT_PLAYER_UNIT_ATTACKED)
call TriggerAddAction(nhAttackHook,function NHxAttack)
call TriggerRegisterAnyUnitEventBJ(nhDeathHook,EVENT_PLAYER_UNIT_DEATH)
call TriggerAddAction(nhDeathHook,function NHxDeath)
call TimerStart(CreateTimer(),.25,true,function NHxPulse)
set nhAttackHook=null
set nhDeathHook=null
endfunction
