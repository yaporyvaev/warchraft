// ExTD Next: combat state lives for a round. Gold and tower identities are snapshots.
globals
hashtable NXData=null
hashtable NXBook=null
hashtable NXPrices=null
group NXSends=null
trigger NXDamage=null
trigger NXOnSpawn=null
real NXTime=0.
integer NXWave=0
boolean NXBattle=false
integer NXDepth=0
integer NXRows=0
integer NXCopies=0
unit NXNew=null
unit NXBase=null
unit array NXActor
unit array NXTower
unit array NXChoice
integer array NXRow
integer array NXCount
integer array NXLiving
integer array NXOwner
integer array NXType
integer array NXCost
integer array NXAll
integer array NXSurvived
integer array NXLeaks
integer array NXLumber
integer array NXOrder
boolean NXBoard=false
texttag array NXTags
unit array NXSelected
real array NXCardEnd
integer NXPageTick=0
integer array NXPage
integer array NXPages
integer array NXKills
integer array NXGold
real array NXOut
real array NXIn
real array NXHealing
real array NXDealt
real array NXTaken
real array NXRestored
real array NXPersonal
real array NXHurt
real array NXHelp
boolean array NXIsHero
string array NXPreview
unit array NXTen
effect array NXFire
integer array NXPhase
real array NXHeat
real array NXBeforeMorph
real array NXCap
integer array NXPower
endglobals

function NXAlive takes unit who returns boolean
return who!=null and GetUnitTypeId(who)!=0 and GetWidgetLife(who)>.405 and not IsUnitType(who,UNIT_TYPE_DEAD)
endfunction
function NXFighter takes unit who returns boolean
return LoadInteger(NXData,GetHandleId(who),1)==1 and NXAlive(who) and not IsUnitIllusion(who)
endfunction
function NXHero takes unit who returns boolean
return LoadInteger(NXData,GetHandleId(who),1)==2 and NXAlive(who)
endfunction
function NXSend takes unit who returns boolean
return IsUnitInGroup(who,NXSends)
endfunction
function NXChamp takes unit who returns boolean
return GetUnitAbilityLevel(who,'A933')>0 and not LoadBoolean(NXData,GetHandleId(who),13)
endfunction
function NXBoss takes unit who returns boolean
return LoadBoolean(NXData,GetHandleId(who),2)
endfunction
function NXTrack takes unit who returns nothing
local integer keyNx=GetHandleId(who)
if NXBattle and who!=null and not LoadBoolean(NXData,keyNx,3) then
call SaveBoolean(NXData,keyNx,3,true)
call TriggerRegisterUnitEvent(NXDamage,who,EVENT_UNIT_DAMAGED)
endif
endfunction
function NXCredit takes unit parentNx,unit childNx returns nothing
call NXTrack(childNx)
call SaveInteger(NXData,GetHandleId(childNx),4,LoadInteger(NXData,GetHandleId(parentNx),4))
endfunction
function NXSummoned takes nothing returns nothing
if NXBattle then
call NXCredit(GetSummoningUnit(),GetSummonedUnit())
endif
endfunction
function NXAttack takes nothing returns nothing
local integer srcNx=GetHandleId(GetAttacker())
local integer dstNx=GetHandleId(GetTriggerUnit())
if NXBattle then
call SaveReal(NXData,srcNx,dstNx,NXTime+2.5)
call SaveInteger(NXData,srcNx,dstNx,LoadInteger(NXData,srcNx,dstNx)+1)
endif
endfunction
function NXStrike takes unit fromNx, unit toNx, real valueNx,attacktype kindNx returns nothing
if valueNx>0. and NXAlive(toNx) then
set NXDepth=NXDepth+1
call UnitDamageTarget(fromNx,toNx,valueNx,false,false,kindNx,DAMAGE_TYPE_NORMAL,WEAPON_TYPE_WHOKNOWS)
set NXDepth=NXDepth-1
endif
endfunction
function NXDeal takes unit fromNx, unit toNx, real valueNx returns nothing
if valueNx>0. and NXAlive(toNx) then
set NXDepth=NXDepth+1
call UnitDamageTarget(fromNx,toNx,valueNx,false,false,ATTACK_TYPE_NORMAL,DAMAGE_TYPE_MAGIC,WEAPON_TYPE_WHOKNOWS)
set NXDepth=NXDepth-1
endif
endfunction
function NXWound takes unit who,real multiplierNx,real durationNx returns nothing
call SaveReal(NXData,GetHandleId(who),5,NXTime+durationNx)
call SaveReal(NXData,GetHandleId(who),6,multiplierNx)
endfunction
function NXHealed takes unit who returns real
return LoadReal(NXData,GetHandleId(who),12)
endfunction
function NXHeal takes unit fromNx,unit toNx,real valueNx returns nothing
local real beforeNx=GetWidgetLife(toNx)
local integer copyNx=LoadInteger(NXData,GetHandleId(fromNx),4)
if valueNx<=0. or not NXAlive(toNx) then
return
endif
if LoadReal(NXData,GetHandleId(toNx),5)>NXTime then
set valueNx=valueNx*LoadReal(NXData,GetHandleId(toNx),6)
endif
call SetWidgetLife(toNx,beforeNx+valueNx)
set valueNx=RMaxBJ(0.,GetWidgetLife(toNx)-beforeNx)
call SaveReal(NXData,GetHandleId(toNx),12,NXHealed(toNx)+valueNx)
if copyNx>0 and NXBattle then
set NXHelp[copyNx]=NXHelp[copyNx]+valueNx
set NXRestored[NXRow[copyNx]]=NXRestored[NXRow[copyNx]]+valueNx
endif
endfunction
function NXGuard takes unit who returns real
if LoadReal(NXData,GetHandleId(who),7)>NXTime then
return LoadReal(NXData,GetHandleId(who),8)
endif
return 0.
endfunction
function NXGuardEnd takes nothing returns nothing
local timer timerNx=GetExpiredTimer()
local integer tagNx=GetHandleId(timerNx)
local integer keyNx=LoadInteger(NXPrices,tagNx,0)
call DestroyEffect(LoadEffectHandle(NXPrices,tagNx,1))
if LoadInteger(NXData,keyNx,9)==tagNx then
call SaveReal(NXData,keyNx,8,0.)
call RemoveSavedInteger(NXData,keyNx,9)
endif
call FlushChildHashtable(NXPrices,tagNx)
call DestroyTimer(timerNx)
set timerNx=null
endfunction
function NXDropGuard takes integer keyNx returns nothing
local integer tagNx=LoadInteger(NXData,keyNx,9)
if tagNx!=0 then
call DestroyEffect(LoadEffectHandle(NXPrices,tagNx,1))
call RemoveSavedHandle(NXPrices,tagNx,1)
call RemoveSavedInteger(NXData,keyNx,9)
endif
endfunction
function NXShield takes unit who,real valueNx,real durationNx returns nothing
local integer keyNx=GetHandleId(who)
local timer timerNx
local integer tagNx
if valueNx>NXGuard(who) and NXAlive(who) then
call NXDropGuard(keyNx)
set timerNx=CreateTimer()
set tagNx=GetHandleId(timerNx)
call SaveInteger(NXData,keyNx,9,tagNx)
call SaveInteger(NXPrices,tagNx,0,keyNx)
call SaveEffectHandle(NXPrices,tagNx,1,AddSpecialEffectTarget("Abilities\\Spells\\Human\\ManaShield\\ManaShieldCaster.mdl",who,"origin"))
call SaveReal(NXData,keyNx,7,NXTime+durationNx)
call SaveReal(NXData,keyNx,8,valueNx)
call TimerStart(timerNx,durationNx,false,function NXGuardEnd)
set timerNx=null
endif
endfunction
function NXRestoreCap takes nothing returns nothing
local timer timerNx=GetExpiredTimer()
local integer keyNx=GetHandleId(timerNx)
local unit who=LoadUnitHandle(NXPrices,keyNx,0)
local real hpNx=GetWidgetLife(who)
local real capNx=LoadReal(NXPrices,keyNx,1)
if NXAlive(who) then
call SetUnitMaxLife(who,capNx)
call SetWidgetLife(who,RMinBJ(hpNx,capNx))
endif
call RemoveSavedBoolean(NXData,GetHandleId(who),10)
call FlushChildHashtable(NXPrices,keyNx)
call DestroyTimer(timerNx)
set timerNx=null
set who=null
endfunction
// 1.26 fires DAMAGED before life is removed. Offset that hit without healing the victim.
// Temporarily lift the cap when a shield catches damage at full health.
function NXRefund takes unit who, real diffNx returns nothing
local real lifeNx=GetWidgetLife(who)+diffNx
local real maxNx=GetUnitState(who,UNIT_STATE_MAX_LIFE)
local timer timerNx
if lifeNx>maxNx then
if not LoadBoolean(NXData,GetHandleId(who),10) then
call SaveBoolean(NXData,GetHandleId(who),10,true)
set timerNx=CreateTimer()
call SaveUnitHandle(NXPrices,GetHandleId(timerNx),0,who)
call SaveReal(NXPrices,GetHandleId(timerNx),1,maxNx)
call TimerStart(timerNx,0.,false,function NXRestoreCap)
set timerNx=null
endif
call SetUnitMaxLife(who,lifeNx+1.)
endif
call SetWidgetLife(who,lifeNx)
endfunction
function NXRecord takes unit fromNx,unit toNx,real valueNx returns nothing
local integer srcNx=LoadInteger(NXData,GetHandleId(fromNx),4)
local integer dstNx=LoadInteger(NXData,GetHandleId(toNx),4)
if srcNx>0 and IsUnitEnemy(toNx,GetOwningPlayer(fromNx)) then
set NXPersonal[srcNx]=NXPersonal[srcNx]+valueNx
set NXDealt[NXRow[srcNx]]=NXDealt[NXRow[srcNx]]+valueNx
endif
if dstNx>0 and NXActor[dstNx]==toNx then
set NXHurt[dstNx]=NXHurt[dstNx]+valueNx
set NXTaken[NXRow[dstNx]]=NXTaken[NXRow[dstNx]]+valueNx
endif
endfunction
function NXSpawn takes unit actorNx,unit towerNx returns nothing
local integer pidNx=GetPlayerId(GetOwningPlayer(towerNx))
local integer typeNx=GetUnitTypeId(towerNx)
local integer rowNx=LoadInteger(NXBook,typeNx,pidNx)
if not NXBattle or NXCopies>=8190 then
return
endif
if rowNx==0 then
set NXRows=NXRows+1
set rowNx=NXRows
call SaveInteger(NXBook,typeNx,pidNx,rowNx)
set NXCount[rowNx]=0
set NXLiving[rowNx]=0
set NXDealt[rowNx]=0.
set NXTaken[rowNx]=0.
set NXRestored[rowNx]=0.
set NXOwner[rowNx]=pidNx
set NXType[rowNx]=typeNx
set NXCost[rowNx]=LoadInteger(NXPrices,-1,typeNx)
set NXIsHero[rowNx]=LoadBoolean(NXPrices,-2,typeNx)
endif
set NXCopies=NXCopies+1
set NXActor[NXCopies]=actorNx
set NXTower[NXCopies]=towerNx
set NXRow[NXCopies]=rowNx
set NXCount[rowNx]=NXCount[rowNx]+1
set NXAll[pidNx]=NXAll[pidNx]+1
set NXPersonal[NXCopies]=0.
set NXHurt[NXCopies]=0.
set NXHelp[NXCopies]=0.
call SaveInteger(NXBook,GetHandleId(towerNx),-1,NXCopies)
call SaveInteger(NXData,GetHandleId(actorNx),4,NXCopies)
if NXIsHero[rowNx] then
call SaveInteger(NXData,GetHandleId(actorNx),1,2)
else
call SaveInteger(NXData,GetHandleId(actorNx),1,1)
endif
call NXTrack(actorNx)
set NXNew=actorNx
set NXBase=towerNx
call TriggerExecute(NXOnSpawn)
set NXNew=null
set NXBase=null
endfunction

function NXTransfer takes integer copyNx, unit newTowerNx returns nothing
if copyNx>0 and newTowerNx!=null then
call RemoveSavedInteger(NXBook,GetHandleId(NXTower[copyNx]),-1)
set NXTower[copyNx]=newTowerNx
call SaveInteger(NXBook,GetHandleId(newTowerNx),-1,copyNx)
endif
endfunction
function NXSummary takes player who returns nothing
local integer pidNx=GetPlayerId(who)
if NXWave>0 and not NXBattle then
call DisplayTimedTextToPlayer(who,0.,0.,9.,"|cff83dfb1Выжили "+I2S(NXSurvived[pidNx])+"/"+I2S(NXAll[pidNx])+"|r   Прорыв с линии "+I2S(NXLeaks[pidNx])+"   Засыл против команды "+I2S(NXLumber[pidNx/4])+" дер.   |cff7edaff-stats|r")
endif
endfunction
function NXMetric takes integer rowNx,integer modeNx returns real
if modeNx==1 then
return NXTaken[rowNx]
elseif modeNx==2 then
return NXRestored[rowNx]
elseif modeNx==3 then
if NXCost[rowNx]<=0 then
return -1.
endif
return 100.*NXDealt[rowNx]/I2R(NXCost[rowNx]*NXCount[rowNx])
endif
return NXDealt[rowNx]
endfunction
function NXRank takes integer pidNx, integer modeNx returns integer
local integer rowNx=1
local integer sizeNx=0
local integer posNx
local real valueNx
loop
exitwhen rowNx>NXRows
if NXOwner[rowNx]==pidNx then
set valueNx=NXMetric(rowNx,modeNx)
if valueNx>=0. and (modeNx!=2 or valueNx>0.) then
set sizeNx=sizeNx+1
set posNx=sizeNx
loop
exitwhen posNx<=1 or NXMetric(NXOrder[posNx-1],modeNx)>=valueNx
set NXOrder[posNx]=NXOrder[posNx-1]
set posNx=posNx-1
endloop
set NXOrder[posNx]=rowNx
endif
endif
set rowNx=rowNx+1
endloop
return sizeNx
endfunction

// Insert reports.j here.
function NXPick takes nothing returns nothing
local integer pidNx=GetPlayerId(GetTriggerPlayer())
call NXCard(pidNx,GetTriggerUnit())
if GetOwningPlayer(GetTriggerUnit())==GetTriggerPlayer() then
set NXChoice[pidNx]=GetTriggerUnit()
else
set NXChoice[pidNx]=null
endif
endfunction
function NXInspect takes player who returns nothing
local unit towerNx=NXChoice[GetPlayerId(who)]
local integer copyNx=LoadInteger(NXBook,GetHandleId(towerNx),-1)
local integer rowNx=NXRow[copyNx]
local real scaleNx=I2R(NXCount[rowNx])
local string healedNx=""
if copyNx>0 and towerNx==NXTower[copyNx] and NXOwner[rowNx]==GetPlayerId(who) then
if NXRestored[rowNx]>0. then
set healedNx="   Лечение Next "+I2S(R2I(NXHelp[copyNx]))+" / "+I2S(R2I(NXRestored[rowNx]/scaleNx))
endif
call DisplayTimedTextToPlayer(who,0.,0.,12.,GetObjectName(NXType[rowNx])+"   Конкретный боец / среднее\nУрон "+I2S(R2I(NXPersonal[copyNx]))+" / "+I2S(R2I(NXDealt[rowNx]/scaleNx))+"   Получено "+I2S(R2I(NXHurt[copyNx]))+" / "+I2S(R2I(NXTaken[rowNx]/scaleNx))+healedNx)
else
call DisplayTimedTextToPlayer(who,0.,0.,7.,"Выберите свою постройку, которая участвовала в прошлой волне.")
endif
set towerNx=null
endfunction
function NXShow takes player who, integer modeNx, integer pageNx returns nothing
local integer rowNx=1
local integer posNx
local integer sizeNx=0
local integer endNx
local real valueNx
local string labelNx="Урон"
local string lineNx
if NXBattle or NXWave==0 then
call DisplayTimedTextToPlayer(who,0.,0.,6.,"Статистика доступна после боя во время подготовки.")
return
endif
if modeNx==4 then
call NXInspect(who)
return
endif
if modeNx==1 then
set labelNx="Получено"
elseif modeNx==2 then
set labelNx="Лечение Next"
elseif modeNx==3 then
set labelNx="Урон на 100 золота"
endif
set sizeNx=NXRank(GetPlayerId(who),modeNx)
if sizeNx==0 then
call DisplayTimedTextToPlayer(who,0.,0.,6.,"За прошлую волну нет записанных данных для этого отчёта.")
return
endif
set pageNx=IMaxBJ(1,IMinBJ((sizeNx+4)/5,pageNx))
set posNx=5*pageNx-4
set endNx=IMinBJ(sizeNx,posNx+4)
call DisplayTimedTextToPlayer(who,0.,0.,13.,"|cff7edaffВолна "+I2S(NXWave)+"   "+labelNx+"   "+I2S(pageNx)+"/"+I2S((sizeNx+4)/5)+"|r")
loop
exitwhen posNx>endNx
set rowNx=NXOrder[posNx]
set lineNx=GetObjectName(NXType[rowNx])+" ×"+I2S(NXCount[rowNx])
if NXIsHero[rowNx] then
set lineNx="|cffffcc00Герой|r "+lineNx
endif
set valueNx=NXMetric(rowNx,modeNx)
if modeNx==3 then
set lineNx=lineNx+"   "+I2S(NXCost[rowNx]*NXCount[rowNx])+" зол.   "+I2S(R2I(valueNx))
else
set lineNx=lineNx+"   живы "+I2S(NXLiving[rowNx])+"/"+I2S(NXCount[rowNx])+"   всего "+I2S(R2I(valueNx))+"   ср. "+I2S(R2I(valueNx/I2R(NXCount[rowNx])))
endif
call DisplayTimedTextToPlayer(who,0.,0.,13.,lineNx)
set posNx=posNx+1
endloop
call DisplayTimedTextToPlayer(who,0.,0.,13.,"-stats 2   -taken   -heal   -value   -unit   -waves   |cffd59affF9|r")
endfunction
function NXForecast takes player who returns nothing
local integer waveNx=Now_Level
local integer countNx=0
if booleanArenaTrueFalse then
call DisplayTimedTextToPlayer(who,0.,0.,11.,"|cffd59affАрена перед следующей волной|r")
endif
loop
exitwhen countNx==3 or waveNx>=35
if waveNx==20 or waveNx==30 then
set waveNx=31
else
set waveNx=waveNx+1
endif
call DisplayTimedTextToPlayer(who,0.,0.,11.,"|cff7edaff"+I2S(waveNx)+"|r   "+GetObjectName(WV[waveNx])+"   "+NXPreview[waveNx])
if waveNx==10 then
call DisplayTimedTextToPlayer(who,0.,0.,11.,"|cffd59affЗатем арена|r")
endif
set countNx=countNx+1
endloop
endfunction
function NXChat takes nothing returns nothing
local string textNx=StringCase(GetEventPlayerChatString(),false)
local player playerNx=GetTriggerPlayer()
local integer pageNx=S2I(SubString(textNx,7,12))
if textNx=="-waves" then
call NXForecast(playerNx)
elseif textNx=="-unit" then
call NXShow(playerNx,4,1)
elseif textNx=="-heal" or SubString(textNx,0,6)=="-heal " then
call NXShow(playerNx,2,S2I(SubString(textNx,6,11)))
elseif textNx=="-taken" or SubString(textNx,0,7)=="-taken " then
call NXShow(playerNx,1,pageNx)
elseif textNx=="-value" or SubString(textNx,0,7)=="-value " then
call NXShow(playerNx,3,pageNx)
elseif textNx=="-stats" or SubString(textNx,0,7)=="-stats " then
call NXShow(playerNx,0,pageNx)
endif
set playerNx=null
endfunction

function NXClearRing takes integer laneNx returns nothing
local integer indexNx=laneNx*12
loop
exitwhen indexNx>laneNx*12+11
if NXFire[indexNx]!=null then
call DestroyEffect(NXFire[indexNx])
set NXFire[indexNx]=null
endif
set indexNx=indexNx+1
endloop
endfunction
function NXClearTen takes nothing returns nothing
local integer laneNx=1
loop
exitwhen laneNx>7
if NXTen[laneNx]!=null then
call NXClearRing(laneNx)
set NXTen[laneNx]=null
endif
set NXPhase[laneNx]=0
set laneNx=laneNx+2
endloop
endfunction
function NXScorch takes unit bossNx,integer laneNx returns nothing
local integer indexNx=0
local real xNx=GetUnitX(bossNx)
local real yNx=GetUnitY(bossNx)
local real angleNx
local unit enemyNx
local group victimsNx=CreateGroup()
call NXClearRing(laneNx)
loop
exitwhen indexNx>=12
set angleNx=I2R(indexNx)*bj_PI/6.
set NXFire[laneNx*12+indexNx]=AddSpecialEffect("Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeEmbers.mdl",xNx+300.*Cos(angleNx),yNx+300.*Sin(angleNx))
set indexNx=indexNx+1
endloop
call GroupEnumUnitsInRange(victimsNx,xNx,yNx,300.,null)
loop
set enemyNx=FirstOfGroup(victimsNx)
exitwhen enemyNx==null
call GroupRemoveUnit(victimsNx,enemyNx)
if IsUnitEnemy(enemyNx,GetOwningPlayer(bossNx)) and not IsUnitType(enemyNx,UNIT_TYPE_STRUCTURE) and NXAlive(enemyNx) then
call NXDeal(bossNx,enemyNx,45.)
endif
endloop
call DestroyGroup(victimsNx)
set victimsNx=null
endfunction
function NXTenStep takes integer laneNx returns nothing
local unit bossNx=NXTen[laneNx]
local real hpNx
if bossNx==null then
return
endif
if not NXAlive(bossNx) then
call NXClearRing(laneNx)
set NXTen[laneNx]=null
elseif NXPhase[laneNx]==0 and GetWidgetLife(bossNx)<GetUnitState(bossNx,UNIT_STATE_MAX_LIFE)*.5 then
// AEme changes the same unit in place. Retry a refused order after stun.
if NXTime>=NXHeat[laneNx] then
set NXCap[laneNx]=GetUnitState(bossNx,UNIT_STATE_MAX_LIFE)
set NXPower[laneNx]=GetUnitBaseDamage(bossNx)
set NXBeforeMorph[laneNx]=GetWidgetLife(bossNx)
set NXHeat[laneNx]=NXTime+1.
if IssueImmediateOrder(bossNx,"metamorphosis") then
set NXPhase[laneNx]=1
endif
endif
elseif NXPhase[laneNx]==1 then
if GetUnitTypeId(bossNx)=='HXdm' then
set hpNx=NXCap[laneNx]*GetWidgetLife(bossNx)/RMaxBJ(1.,GetUnitState(bossNx,UNIT_STATE_MAX_LIFE))
call SetUnitMaxLife(bossNx,NXCap[laneNx])
call SetWidgetLife(bossNx,RMinBJ(hpNx,NXBeforeMorph[laneNx]))
call SetUnitUserData(bossNx,laneNx)
call SetUnitBaseDamage(bossNx,NXPower[laneNx]+110)
call AddUnitAnimationProperties(bossNx,"alternate",true)
call SetUnitScale(bossNx,2.25,2.25,2.25)
set NXPhase[laneNx]=2
set NXHeat[laneNx]=NXTime
if laneNx<5 then
call IssuePointOrderByIdLoc(bossNx,851983,HI)
else
call IssuePointOrderByIdLoc(bossNx,851983,GO)
endif
elseif NXTime>NXHeat[laneNx]+1. then
set NXPhase[laneNx]=0
endif
elseif NXPhase[laneNx]==2 and NXTime>=NXHeat[laneNx] then
set NXHeat[laneNx]=NXTime+1.
call NXScorch(bossNx,laneNx)
endif
set bossNx=null
endfunction
function NXClock takes nothing returns nothing
local integer laneNx=1
set NXTime=NXTime+.1
if NXBattle and NXWave==10 then
loop
exitwhen laneNx>7
call NXTenStep(laneNx)
set laneNx=laneNx+2
endloop
endif
endfunction
function NXWaveUnit takes unit who,integer laneNx,integer indexNx returns nothing
local real healthNx
call NXTrack(who)
if Now_Level==10 and indexNx==4 then
set NXTen[laneNx]=who
set NXPhase[laneNx]=0
set NXHeat[laneNx]=0.
call SaveBoolean(NXData,GetHandleId(who),2,true)
set healthNx=GetUnitState(who,UNIT_STATE_MAX_LIFE)*4.2
call SetUnitMaxLife(who,healthNx)
call SetWidgetLife(who,healthNx)
call SetUnitBaseDamage(who,GetUnitBaseDamage(who)+190)
call SetUnitScale(who,1.55,1.55,1.55)
call UnitAddAbility(who,'AXdm')
call UnitMakeAbilityPermanent(who,true,'AXdm')
elseif Now_Level==10 then
call SetUnitScale(who,.66,.66,.66)
call SetUnitVertexColor(who,125,105,185,190)
elseif GetUnitAbilityLevel(who,'A04Y')>0 or Now_Level==20 or Now_Level==30 or Now_Level==35 then
call SaveBoolean(NXData,GetHandleId(who),2,true)
endif
endfunction
function NXInvalidRoster takes nothing returns nothing
call DestroyTimer(GetExpiredTimer())
call EndGame(true)
endfunction
function NXSeats takes nothing returns nothing
local integer slotNx=0
loop
exitwhen slotNx>7
call DisplayTimedTextToPlayer(Player(slotNx),0.,0.,120.,"|cffffcc00Занято место для пересадки.|r Вернитесь в лобби и оставьте третье место каждой команды пустым. Игра 2×2 не начата. Выход через 10 секунд.")
set slotNx=slotNx+1
endloop
call TimerStart(GetExpiredTimer(),10.,false,function NXInvalidRoster)
endfunction
