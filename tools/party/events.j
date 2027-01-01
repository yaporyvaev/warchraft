// Count each unit once at the middle and once at the throne. Never change its data.
function FunCross takes nothing returns nothing
local unit mobFun=GetEnteringUnit()
local integer seatFun=GetUnitUserData(mobFun)-1
if FunBattle and seatFun>=0 and seatFun<=6 and IsUnitInGroup(mobFun,XA) and not IsUnitInGroup(mobFun,FunCrossed) then
call GroupAddUnit(FunCrossed,mobFun)
set FunLeaks[seatFun]=FunLeaks[seatFun]+1
endif
set mobFun=null
endfunction

function FunReach takes nothing returns nothing
local unit mobFun=GetTriggerUnit()
local integer seatFun=GetUnitUserData(mobFun)-1
local integer sideFun=seatFun/4
if FunBattle and seatFun>=0 and seatFun<=6 and IsUnitInGroup(mobFun,XA) and not IsUnitInGroup(mobFun,FunReached) then
call GroupAddUnit(FunReached,mobFun)
set FunAtKing[seatFun]=FunAtKing[seatFun]+1
set FunCrowd[sideFun]=FunCrowd[sideFun]+1
endif
set mobFun=null
endfunction

function FunHit takes nothing returns nothing
local integer sideFun=0
local unit kingFun=GetTriggerUnit()
local real damageFun=GetEventDamage()
if FunBattle and damageFun>0. then
if kingFun==RKing then
set sideFun=1
endif
set FunHits[sideFun]=FunHits[sideFun]+1
// EVENT_UNIT_DAMAGED runs before HP are subtracted.
set FunLow[sideFun]=IMinBJ(FunLow[sideFun],R2I(100.*RMaxBJ(0.,GetWidgetLife(kingFun)-damageFun)/GetUnitState(kingFun,UNIT_STATE_MAX_LIFE)+.9999))
endif
set kingFun=null
endfunction

function FunSave takes integer sideFun returns nothing
if FunBattle then
set FunSaves[sideFun]=FunSaves[sideFun]+1
call FKSave(sideFun)
endif
endfunction

// In classic, only direct damage from the player's combat copies is credited.
// Next instead reads its existing per-copy counters and summon attribution.
function FunStrike takes nothing returns nothing
local unit sourceFun=GetEventDamageSource()
local integer seatFun=GetUnitUserData(sourceFun)-1
if GetEventDamage()>0. and seatFun>=0 and seatFun<=6 and IsUnitInGroup(sourceFun,FunFighters) then
set FunDamage[seatFun]=FunDamage[seatFun]+RMinBJ(GetEventDamage(),GetWidgetLife(GetTriggerUnit()))
endif
set sourceFun=null
endfunction

function FunEnemy takes unit mobFun returns nothing
if FunMeter!=null then
call TriggerRegisterUnitEvent(FunMeter,mobFun,EVENT_UNIT_DAMAGED)
endif
endfunction

function FunSpawn takes unit actorFun returns nothing
local integer slotFun=GetUnitUserData(actorFun)-1
if FunBattle and not FunNext and slotFun>=0 and slotFun<=6 then
set FunTotal[slotFun]=FunTotal[slotFun]+1
call GroupAddUnit(FunFighters,actorFun)
endif
endfunction

function FunSurvivor takes nothing returns nothing
local unit actorFun=GetEnumUnit()
local integer slotFun=GetUnitUserData(actorFun)-1
if slotFun>=0 and slotFun<=6 and GetWidgetLife(actorFun)>.405 and not IsUnitType(actorFun,UNIT_TYPE_DEAD) then
set FunAlive[slotFun]=FunAlive[slotFun]+1
set FunSample[slotFun]=actorFun
endif
set actorFun=null
endfunction

function FunResetKings takes nothing returns nothing
local integer slotFun=0
set FunWave=Now_Level
set FunBattle=true
loop
exitwhen slotFun>1
set FunHits[slotFun]=0
set FunCrowd[slotFun]=0
set FunSaves[slotFun]=0
set FunLow[slotFun]=100
set slotFun=slotFun+1
endloop
call FKStart()
endfunction

// The final waves run continuously with no per-wave statistics settlement.
function FunFinal takes nothing returns nothing
local integer slotFun=0
call GroupClear(FunCrossed)
call GroupClear(FunReached)
loop
exitwhen slotFun>6
set FunLeaks[slotFun]=0
set FunAtKing[slotFun]=0
set slotFun=slotFun+2
endloop
call FunResetKings()
endfunction

function FunStart takes nothing returns nothing
local integer slotFun=0
if FunBattle or Now_Level<1 or Now_Level>20 then
return
endif
call FunResetKings()
loop
exitwhen slotFun>6
set FunActive[slotFun]=IsPlayerInForce(Player(slotFun),ZI) and GetPlayerSlotState(Player(slotFun))==PLAYER_SLOT_STATE_PLAYING
set FunLeaks[slotFun]=0
set FunAtKing[slotFun]=0
set FunTotal[slotFun]=0
set FunAlive[slotFun]=0
set FunDamage[slotFun]=0.
set FunKills[slotFun]=Most_Kills[slotFun+1]
set FunSample[slotFun]=null
set FunSent[slotFun]=FunBought[slotFun]
set FunBought[slotFun]=0
set slotFun=slotFun+2
endloop
if not FunNext then
set FunMeter=CreateTrigger()
call TriggerAddAction(FunMeter,function FunStrike)
endif
call FBStart()
endfunction

function FunEnd takes nothing returns nothing
local integer slotFun=0
if not FunBattle then
return
endif
if FunNext then
call ExecuteFunc("FunReadNext")
else
call DestroyTrigger(FunMeter)
set FunMeter=null
call ForGroup(FunFighters,function FunSurvivor)
call GroupClear(FunFighters)
endif
call GroupClear(FunCrossed)
call GroupClear(FunReached)
loop
exitwhen slotFun>6
set FunActive[slotFun]=FunActive[slotFun] and GetPlayerSlotState(Player(slotFun))==PLAYER_SLOT_STATE_PLAYING
set FunKills[slotFun]=Most_Kills[slotFun+1]-FunKills[slotFun]
if FunLeaks[slotFun]>0 then
set FunStreak[slotFun]=0
set FunFails[slotFun]=FunFails[slotFun]+1
else
set FunFails[slotFun]=0
set FunStreak[slotFun]=FunStreak[slotFun]+1
endif
set slotFun=slotFun+2
endloop
call FKEnd()
set FunBattle=false
call FBEnd()
if FunOn then
call FAEnd()
endif
set FunNextText=IMaxBJ(FunNextText,FunTime+6)
if FunWave==9 then
set FunTenTime=FunTime+15
endif
endfunction

function FunTick takes nothing returns nothing
local integer slotFun=0
set FunTime=FunTime+1
if FunTime==FunIntroTime then
loop
exitwhen slotFun>41
set FunSeed=ModuloInteger(FunSeed*31+RolledUnits[slotFun],44449)
set slotFun=slotFun+1
endloop
call FKIntro()
endif
if FunTime==FunTenTime and FunWave==9 then
call FKTen()
endif
call FKTick()
if FunOn and FunTime>=FunVoiceUntil and FunTime>=FunNextText and FunHead<FunTail then
set FunHead=FunHead+1
call DisplayTimedTextToForce(bj_FORCE_ALL_PLAYERS,I2R(FunSeconds[FunHead]),FunText[FunHead])
call StartSound(FunChime)
set FunNextText=FunTime+FunSeconds[FunHead]
endif
endfunction

function FunSwitch takes nothing returns nothing
if GetEventPlayerChatString()=="-funoff" then
set FunOn=false
call FKReset()
call FBReset()
set FunHead=FunTail
call StopSound(FunChime,false,false)
call DisplayTimedTextToForce(bj_FORCE_ALL_PLAYERS,4.,"Шутки и голоса королей выключены.")
else
set FunOn=true
call DisplayTimedTextToForce(bj_FORCE_ALL_PLAYERS,4.,"Шутки и голоса королей включены.")
endif
endfunction

function FunBoot takes nothing returns nothing
local trigger crossFun=CreateTrigger()
local trigger reachFun=CreateTrigger()
local trigger hitFun=CreateTrigger()
local trigger chatFun=CreateTrigger()
local integer sideFun=0
set FunKing[0]=LKing
set FunKing[1]=RKing
set FunCrossed=CreateGroup()
set FunReached=CreateGroup()
set FunFighters=CreateGroup()
set FunChime=CreateSound("Sound\\Interface\\GoodJob.wav",false,false,false,10,10,"DefaultEAXON")
call SetSoundVolume(FunChime,80)
call TriggerRegisterEnterRectSimple_FIX(crossFun,PL)
call TriggerRegisterEnterRectSimple_FIX(crossFun,LK)
call TriggerAddAction(crossFun,function FunCross)
loop
exitwhen sideFun>1
call TriggerRegisterUnitInRange(reachFun,FunKing[sideFun],900.,null)
call TriggerRegisterUnitEvent(hitFun,FunKing[sideFun],EVENT_UNIT_DAMAGED)
set sideFun=sideFun+1
endloop
call TriggerAddAction(reachFun,function FunReach)
call TriggerAddAction(hitFun,function FunHit)
call TriggerRegisterPlayerChatEvent(chatFun,Player(0),"-funoff",true)
call TriggerRegisterPlayerChatEvent(chatFun,Player(0),"-funon",true)
call TriggerAddAction(chatFun,function FunSwitch)
call FunClips()
call FKInit()
call FBInit()
call FAInit()
call CreateQuestBJ(2,"Короли и шутки","Оба короля говорят синтезированными голосами. В начале матча шутки включены. Игрок в красном слоте управляет ими для всех. Команды -funoff и -funon выключают и включают голоса и шутки. На бой это не влияет.","ReplaceableTextures\\CommandButtons\\BTNScrollOfTownPortal.blp")
call TimerStart(CreateTimer(),1.,true,function FunTick)
set crossFun=null
set reachFun=null
set hitFun=null
set chatFun=null
endfunction
