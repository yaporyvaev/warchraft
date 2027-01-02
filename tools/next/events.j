// Damage listeners are rebuilt every wave, after the previous results have been read.
function NXDamageEvent takes nothing returns nothing
local unit attackerNx=GetEventDamageSource()
local unit victimNx=GetTriggerUnit()
local integer keyNx=GetHandleId(victimNx)
local integer srcNx=GetHandleId(attackerNx)
local real actualNx=GetEventDamage()
local real totalNx=actualNx
local real guardNx
local real rawNx
local real fromHeroesNx
local real fromFightersNx
local real fromOrdersNx
local integer swingsNx
local boolean basicNx=false
if NXBattle and actualNx>0. and NXAlive(victimNx) then
if NXDepth==0 and attackerNx!=null then
set swingsNx=LoadInteger(NXData,srcNx,keyNx)
set basicNx=swingsNx>0 and LoadReal(NXData,srcNx,keyNx)>=NXTime
if basicNx then
call SaveInteger(NXData,srcNx,keyNx,swingsNx-1)
endif
set fromHeroesNx=NHxHit(attackerNx,victimNx,actualNx,basicNx)
if fromHeroesNx<=0. then
set totalNx=0.
else
set fromOrdersNx=NCxHit(attackerNx,victimNx,actualNx,basicNx)
set rawNx=actualNx
if GetUnitTypeId(victimNx)=='xF26' then
set rawNx=RMaxBJ(0.,fromHeroesNx+fromOrdersNx-actualNx)
endif
set fromFightersNx=NFxHit(attackerNx,victimNx,rawNx,basicNx)
set totalNx=RMaxBJ(0.,fromHeroesNx+fromFightersNx+fromOrdersNx-actualNx-rawNx)
endif
endif
if NXAlive(victimNx) then
set totalNx=totalNx*NFxMarked(victimNx)
set guardNx=NXGuard(victimNx)
if guardNx>0. and totalNx>0. then
set rawNx=RMinBJ(guardNx,totalNx)
set totalNx=totalNx-rawNx
call SaveReal(NXData,keyNx,8,guardNx-rawNx)
if guardNx<=rawNx then
call NXDropGuard(keyNx)
endif
endif
call NXRecord(attackerNx,victimNx,RMinBJ(totalNx,GetWidgetLife(victimNx)))
if basicNx and totalNx>0. then
call NHxActual(attackerNx,victimNx,RMinBJ(totalNx,GetWidgetLife(victimNx)))
endif
if totalNx<actualNx then
call NXRefund(victimNx,actualNx-totalNx)
elseif totalNx>actualNx then
// Pre-subtract the bonus but leave the killing blow to the original damage event.
call SetWidgetLife(victimNx,RMaxBJ(.406,GetWidgetLife(victimNx)-(totalNx-actualNx)))
endif
endif
endif
set attackerNx=null
set victimNx=null
endfunction
function NXDispatchSpawn takes nothing returns nothing
call NHxSpawn(NXNew,NXBase)
call NFxSpawn(NXNew,NXBase)
call NCxSpawn(NXNew,NXBase)
endfunction
function NXRoundStart takes nothing returns nothing
local integer slotNx=0
if NXBattle then
return
endif
call NXCloseBoard()
set NXBattle=true
set NXWave=Now_Level
call FlushParentHashtable(NXBook)
call FlushParentHashtable(NXData)
set NXBook=InitHashtable()
set NXData=InitHashtable()
loop
exitwhen NXCopies<=0
set NXTower[NXCopies]=null
set NXCopies=NXCopies-1
endloop
set NXRows=0
loop
exitwhen slotNx>=8
set NXKills[slotNx]=Most_Kills[slotNx+1]
set NXLeaks[slotNx]=0
set NXAll[slotNx]=0
set NXSurvived[slotNx]=0
set slotNx=slotNx+1
endloop
set NXLumber[0]=0
set NXLumber[1]=0
set NXDamage=CreateTrigger()
call TriggerAddAction(NXDamage,function NXDamageEvent)
call NXTrack(LKing)
call NXTrack(RKing)
call NHxStart()
call NFxStart()
call NCxStart()
endfunction
function NXRoundEnd takes nothing returns nothing
local integer copyNx=1
local integer rowNx
local integer slotNx
if not NXBattle then
return
endif
loop
exitwhen copyNx>NXCopies
set rowNx=NXRow[copyNx]
set slotNx=NXOwner[rowNx]
if NXAlive(NXActor[copyNx]) then
set NXLiving[rowNx]=NXLiving[rowNx]+1
set NXSurvived[slotNx]=NXSurvived[slotNx]+1
endif
call NXDropGuard(GetHandleId(NXActor[copyNx]))
set NXActor[copyNx]=null
set copyNx=copyNx+1
endloop
set slotNx=0
loop
exitwhen slotNx>6
set NXKills[slotNx]=Most_Kills[slotNx+1]-NXKills[slotNx]
set slotNx=slotNx+2
endloop
set NXBattle=false
set NXBoard=NXWave>0 and not AE
call DestroyTrigger(NXDamage)
set NXDamage=null
call NHxEnd()
call NFxEnd()
call NCxEnd()
call GroupClear(NXSends)
call NXClearTen()
endfunction
// Do not extend XIX. That condition also changes the reward for a leaked unit.
function NXLeak takes nothing returns nothing
local unit who=GetEnteringUnit()
local integer seatNx=GetUnitUserData(who)-1
if NXBattle and seatNx>=0 and seatNx<8 and IsUnitInGroup(who,XA) and not LoadBoolean(NXData,GetHandleId(who),11) then
call SaveBoolean(NXData,GetHandleId(who),11,true)
set NXLeaks[seatNx]=NXLeaks[seatNx]+1
endif
set who=null
endfunction
function NXBoot takes nothing returns nothing
local trigger leakNx=CreateTrigger()
local trigger chatNx=CreateTrigger()
local trigger selectNx=CreateTrigger()
local trigger deselectNx=CreateTrigger()
local trigger attackNx=CreateTrigger()
local trigger summonNx=CreateTrigger()
local integer slotNx=0
call TriggerRegisterEnterRectSimple_FIX(leakNx,PL)
call TriggerRegisterEnterRectSimple_FIX(leakNx,LK)
call TriggerAddAction(leakNx,function NXLeak)
set leakNx=null
set NXData=InitHashtable()
set NXBook=InitHashtable()
set NXPrices=InitHashtable()
set NXSends=CreateGroup()
set NXOnSpawn=CreateTrigger()
call TriggerAddAction(NXOnSpawn,function NXDispatchSpawn)
loop
exitwhen slotNx>6
call TriggerRegisterPlayerChatEvent(chatNx,Player(slotNx),"-",false)
call TriggerRegisterPlayerUnitEvent(deselectNx,Player(slotNx),EVENT_PLAYER_UNIT_DESELECTED,null)
call TriggerRegisterPlayerUnitEvent(selectNx,Player(slotNx),EVENT_PLAYER_UNIT_SELECTED,null)
set slotNx=slotNx+2
endloop
call TriggerAddAction(chatNx,function NXChat)
call TriggerAddAction(selectNx,function NXPick)
call TriggerAddAction(deselectNx,function NXUnpick)
call TriggerRegisterAnyUnitEventBJ(attackNx,EVENT_PLAYER_UNIT_ATTACKED)
call TriggerAddAction(attackNx,function NXAttack)
call TriggerRegisterAnyUnitEventBJ(summonNx,EVENT_PLAYER_UNIT_SUMMON)
call TriggerAddAction(summonNx,function NXSummoned)
call TimerStart(CreateTimer(),.10,true,function NXClock)
call ExecuteFunc("NXCatalog")
call CreateQuestBJ(2,"ExTD Next · команды","На подготовке у казарм видны результаты бойцов по урону. Каждые 6 секунд меняется страница. У короля сравните обе армии своей команды. Выберите свою или союзную постройку для личной карточки бойца.\nКоманды показывают только вашу армию.\n"+"-stats — урон, -taken — полученный урон, -heal — учтённое лечение Next, -value — урон на 100 золота. Укажите страницу через пробел, например -stats 2.\nВыберите свою постройку и введите -unit для сравнения со средним.\n-waves — три ближайшие волны. Команда -next сохранена.\nЛечение в отчёте учитывает только зарегистрированные эффекты. Щиты и избыточное лечение исключены.","ReplaceableTextures\\CommandButtons\\BTNScrollOfTownPortal.blp")
call CreateQuestBJ(2,"ExTD Next v0.10 · особенности","Запад освещают золотые фонари, восток — ледяные. На волне 10 жар действует только после превращения Гринча.\nГерои получили специализации. Таурен ускоряет только ближний бой. Доступны шесть альтернативных улучшений и три новые ветки бойцов.\n"+"Военный совет усиливает команду на одну волну за дерево без дохода. У каждого игрока один приказ. Выбирайте разные приказы.\nВ третьей казарме появились четыре тактических подкрепления.\nНа 10-й волне на каждой линии один настоящий Гринч и 16 теней. Ниже половины здоровья босс бросает подарки и обжигает врагов в огненном круге. Вызов чемпиона усиливает только его.","ReplaceableTextures\\CommandButtons\\BTNGrinch.blp")
set chatNx=null
set selectNx=null
set deselectNx=null
set attackNx=null
set summonNx=null
endfunction
