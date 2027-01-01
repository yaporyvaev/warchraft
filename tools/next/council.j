// ExTD Next. Caster owner is a human slot, not the shared combat owner.
function NCxTell takes integer side, string words returns nothing
if side==0 then
call DisplayTimedTextToForce(WestLudi,6.,words)
else
call DisplayTimedTextToForce(EastLudi,6.,words)
endif
endfunction
function NCxReady takes nothing returns boolean
return not RX and not NXBattle and not booleanArenaTrueFalse and not AE and not UI and Now_Level>=0 and Now_Level<20 and TimerGetRemaining(ConstructionTimer)>0.
endfunction
function NCxPrice takes integer waveNo returns integer
return 40+20*waveNo
endfunction
function NCxAllowed takes integer who, integer choice returns boolean
if not NCxReady() or not IsPlayerInForce(Player(who),ZI) then
call DisplayTimedTextToPlayer(Player(who),0.,0.,4.,"Приказы доступны во время подготовки к волнам 1–20.")
return false
endif
if choice<=9 then
if NCxPaid[who] then
call DisplayTimedTextToPlayer(Player(who),0.,0.,4.,"Ваш приказ на эту волну уже принят.")
return false
endif
if NCxChosen[who/4*10+choice] then
call DisplayTimedTextToPlayer(Player(who),0.,0.,4.,"Этот приказ уже куплен напарником.")
return false
endif
endif
return true
endfunction
function NCxConfirm takes nothing returns nothing
local player buyer=GetTriggerPlayer()
local integer who=GetPlayerId(buyer)
local integer choice=NCxPending[who]
local integer waveNo=NCxRound[who]
local integer cost=NCxPrice(waveNo)
local integer wood=GetPlayerState(buyer,PLAYER_STATE_RESOURCE_LUMBER)
set NCxPending[who]=0
if GetClickedButton()==NCxAccept[who] and choice>=1 and choice<=9 and waveNo==Now_Level+1 and NCxAllowed(who,choice) then
if wood<cost then
call DisplayTimedTextToPlayer(buyer,0.,0.,4.,"Не хватает "+I2S(cost-wood)+" дерева. Приказ не потрачен.")
else
// No waits between the last check, lock and debit. Other confirmations see the updated state.
set NCxPaid[who]=true
set NCxChosen[who/4*10+choice]=true
call SetPlayerState(buyer,PLAYER_STATE_RESOURCE_LUMBER,wood-cost)
call NCxTell(who/4,GetPlayerName(buyer)+" |cff64e58b"+NCxName[choice]+"|r • волна "+I2S(waveNo)+" • "+I2S(cost)+" дерева")
endif
endif
set buyer=null
endfunction
function NCxCommand takes nothing returns nothing
local integer choice=1
local integer who=GetPlayerId(GetOwningPlayer(GetTriggerUnit()))
local integer waveNo=Now_Level+1
if GetUnitTypeId(GetTriggerUnit())!='xCC1' or who>7 then
return
endif
loop
exitwhen choice>12 or GetSpellAbilityId()==NCxSpell[choice]
set choice=choice+1
endloop
if choice>12 or not NCxAllowed(who,choice) then
return
endif
if choice>=10 then
set waveNo=waveNo+choice-10
if waveNo>20 then
set waveNo=waveNo+10
endif
if NCxPlan[who/4]!=waveNo then
set NCxPlan[who/4]=waveNo
call NCxTell(who/4,GetPlayerName(Player(who))+" предлагает общий засыл на волну |cffffcc00"+I2S(waveNo)+"|r.")
// For the current preparation the original suggestion is already timely.
if waveNo==Now_Level+1 then
set NCxPlan[who/4]=0
endif
endif
return
endif
set NCxPending[who]=choice
set NCxRound[who]=waveNo
call DialogClear(NCxAsk[who])
call DialogSetMessage(NCxAsk[who],NCxName[choice]+" • волна "+I2S(waveNo))
set NCxAccept[who]=DialogAddButton(NCxAsk[who],"Купить за "+I2S(NCxPrice(waveNo))+" дерева",0)
call DialogAddButton(NCxAsk[who],"Отмена",27)
call DialogDisplay(Player(who),NCxAsk[who],true)
endfunction
function NCxSpawn takes unit fighter, unit building returns nothing
local integer side=GetPlayerId(GetOwningPlayer(building))/4
if not NXBattle or not NXFighter(fighter) or side>1 then
return
endif
if NCxChosen[side*10+1] then
call UnitAddAbility(fighter,'ACY1')
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIam\\AIamTarget.mdl",fighter,"origin"))
endif
if NCxChosen[side*10+5] and GetUnitState(fighter,UNIT_STATE_MAX_MANA)>0. then
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIma\\AImaTarget.mdl",fighter,"origin"))
endif
if NCxChosen[side*10+2] or NCxChosen[side*10+3] or NCxChosen[side*10+5] then
call GroupAddUnit(NCxSide[side],fighter)
endif
endfunction
function NCxCharge takes nothing returns nothing
if NXFighter(GetEnumUnit()) then
call UnitAddAbility(GetEnumUnit(),'ACY2')
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl",GetEnumUnit(),"origin"))
endif
endfunction
function NCxEndCharge takes nothing returns nothing
call UnitRemoveAbility(GetEnumUnit(),'ACY2')
endfunction
function NCxProtect takes integer side, unit king returns nothing
if NCxChosen[side*10+6] and NCxStand[side]==0. then
set NCxStand[side]=NXTime+10.
call UnitAddAbility(king,'ACY6')
call UnitAddAbility(king,'ACY7')
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl",king,"origin"))
call NCxTell(side,"|cffffcc00Последний рубеж|r • король усилен на 10 с.")
endif
endfunction
function NCxRelease takes unit king returns nothing
call UnitRemoveAbility(king,'ACY6')
call UnitRemoveAbility(king,'ACY7')
endfunction
// The engine has no separate event for native healing in 1.26. Add back
// observed post-shield damage and deduct scripted heals already scaled by NXHeal.
function NCxBalance takes unit patient, integer row returns real
return GetWidgetLife(patient)+NXHurt[row]-NXHealed(patient)
endfunction
function NCxPlague takes unit patient returns nothing
local integer row=LoadInteger(NXData,GetHandleId(patient),4)
if row<1 then
return
endif
call NXWound(patient,0.40,5.)
if not IsUnitInGroup(patient,NCxWounded) then
call GroupAddUnit(NCxWounded,patient)
set NCxObserved[row]=NCxBalance(patient,row)
set NCxBaseCap[row]=GetUnitState(patient,UNIT_STATE_MAX_LIFE)
set NCxSpores[row]=AddSpecialEffectTarget("Abilities\\Weapons\\PoisonSting\\PoisonStingTarget.mdl",patient,"chest")
endif
set NCxExpires[row]=NXTime+5.
endfunction
function NCxCheckPlague takes nothing returns nothing
local unit patient=GetEnumUnit()
local integer row=LoadInteger(NXData,GetHandleId(patient),4)
local real hp=GetWidgetLife(patient)
local real gain
local real cap
if row>0 and NXFighter(patient) and not LoadBoolean(NXData,GetHandleId(patient),10) then
set cap=GetUnitState(patient,UNIT_STATE_MAX_LIFE)
set gain=NCxBalance(patient,row)-NCxObserved[row]
if hp>1. and gain>0.001 and cap==NCxBaseCap[row] then
call SetWidgetLife(patient,RMaxBJ(1.,hp-0.60*gain))
endif
set NCxBaseCap[row]=cap
set NCxObserved[row]=NCxBalance(patient,row)
endif
if row==0 or not NXFighter(patient) or NXTime>=NCxExpires[row] then
call GroupRemoveUnit(NCxWounded,patient)
call DestroyEffect(NCxSpores[row])
set NCxSpores[row]=null
endif
set patient=null
endfunction
function NCxHit takes unit src, unit dst, real amount, boolean basic returns real
local integer side
if not NXBattle or amount<=0. then
return amount
endif
if dst==LKing then
call NCxProtect(0,dst)
elseif dst==RKing then
call NCxProtect(1,dst)
endif
if not basic then
return amount
endif
if NXFighter(src) then
set side=(GetUnitUserData(src)-1)/4
if NCxChosen[side*10+2] and NCxRush[side]==0. then
set NCxRush[side]=NXTime+8.
call ForGroup(NCxSide[side],function NCxCharge)
endif
if NCxChosen[side*10+4] and (NXBoss(dst) or NXChamp(dst)) then
set amount=1.2*amount
if not IsUnitInGroup(dst,NCxHighlighted) then
call GroupAddUnit(NCxHighlighted,dst)
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\FaerieFire\\FaerieFireTarget.mdl",dst,"overhead"))
endif
endif
elseif NXSend(src) then
if GetUnitTypeId(src)=='xCP1' and NXFighter(dst) then
call NCxPlague(dst)
endif
if (dst==LKing and NCxChosen[19]) or (dst==RKing and NCxChosen[9]) then
set amount=1.25*amount
if not IsUnitInGroup(dst,NCxHighlighted) then
call GroupAddUnit(NCxHighlighted,dst)
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl",src,"origin"))
endif
endif
endif
return amount
endfunction
function NCxRecovery takes nothing returns nothing
local unit patient=GetEnumUnit()
local integer key=((GetUnitUserData(patient)-1)/4)*10
local real cap
if NXFighter(patient) then
if NCxChosen[key+3] and not IsUnitInGroup(patient,NCxBruised) and GetWidgetLife(patient)<GetUnitState(patient,UNIT_STATE_MAX_LIFE)*0.5 then
call GroupAddUnit(NCxBruised,patient)
call NXHeal(patient,patient,GetUnitState(patient,UNIT_STATE_MAX_LIFE)*0.15)
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl",patient,"origin"))
endif
if NCxChosen[key+5] and NCxSteps==0 then
set cap=GetUnitState(patient,UNIT_STATE_MAX_MANA)
if cap>0. then
call SetUnitState(patient,UNIT_STATE_MANA,RMinBJ(cap,GetUnitState(patient,UNIT_STATE_MANA)+RMinBJ(4.,cap*0.03)))
endif
endif
endif
set patient=null
endfunction
// Reinforcement userdata may identify the sender or the defending lane depending on P3E.
// Use the actual destination groups, never the sender's previous slot.
function NCxLane takes unit creep returns integer
local integer lane=1
loop
exitwhen lane>8
if IsUnitInGroup(creep,IG[lane]) then
return lane
endif
set lane=lane+1
endloop
return 0
endfunction
function NCxDispatch takes nothing returns nothing
local unit creep=GetEnumUnit()
local integer key=0
local integer rest
local integer bit
local real current
if NXSend(creep) and GetUnitTypeId(creep)!='xCB1' then
if IsUnitInGroup(creep,MA[1]) then
set key=10
endif
if NCxChosen[key+7] then
call UnitAddAbility(creep,'ACY8')
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl",creep,"origin"))
endif
if NCxChosen[key+8] then
set current=GetWidgetLife(creep)
set rest=IMinBJ(63,R2I(GetUnitState(creep,UNIT_STATE_MAX_LIFE)*0.015+0.5))
set current=current+I2R(10*rest)
set bit=0
loop
exitwhen rest==0
if ModuloInteger(rest,2)==1 then
call UnitAddAbility(creep,NCxHP[bit])
endif
set rest=rest/2
set bit=bit+1
endloop
call SetWidgetLife(creep,RMinBJ(current,GetUnitState(creep,UNIT_STATE_MAX_LIFE)))
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIam\\AIamTarget.mdl",creep,"origin"))
endif
if GetUnitTypeId(creep)=='xCD1' then
call GroupAddUnit(NCxDrainers,creep)
endif
endif
set creep=null
endfunction
function NCxAfterSend takes nothing returns nothing
local integer slot=0
loop
exitwhen slot>=32
set NCxSaleLock[slot]=false
set slot=slot+1
endloop
if NXBattle then
call ForGroup(XA,function NCxDispatch)
endif
endfunction
function NCxBrood takes nothing returns nothing
local unit mother=NCxMother
local integer lane=NCxLane(mother)
local unit child
local integer n=1
local integer destination=1
local boolean leaked=GetUnitAbilityLevel(mother,'A07D')>0
if NXBattle and IsUnitInGroup(mother,XA) then
if IsUnitInGroup(mother,MA[2]) or GetOwningPlayer(mother)==Player(11) or GetOwningPlayer(mother)==Player(15) then
set destination=2
endif
if lane==0 then
set lane=(destination-1)*4+1
set leaked=true
endif
loop
exitwhen n>3
set child=CreateUnit(GetOwningPlayer(mother),'xCB1',GetUnitX(mother)+32.*I2R(n-2),GetUnitY(mother),270.)
call SetUnitUserData(child,lane)
call GroupAddUnit(XA,child)
call GroupAddUnit(MA[destination],child)
call GroupAddUnit(IG[lane],child)
call NXTrack(child)
if leaked then
call UnitAddAbility(child,'A07D')
if destination==1 then
call IssuePointOrder(child,"attack",GetUnitX(LKing),GetUnitY(LKing))
else
call IssuePointOrder(child,"attack",GetUnitX(RKing),GetUnitY(RKing))
endif
else
call IssuePointOrderByIdLoc(child,851983,CO[lane])
endif
set n=n+1
endloop
endif
set child=null
set mother=null
endfunction
function NCxLeap takes nothing returns nothing
local unit jumper=GetAttacker()
local unit pick=null
local unit aim
local integer lane
local real dx
local real dy
local real dist=-1.
local group candidates
if NXBattle and GetUnitTypeId(jumper)=='xCJ1' and IsUnitInGroup(jumper,XA) and not IsUnitInGroup(jumper,NCxUsed) then
call GroupAddUnit(NCxUsed,jumper)
set lane=NCxLane(jumper)
if lane>0 and GetUnitAbilityLevel(jumper,'A07D')==0 and not IsUnitInRange(jumper,LKing,1200.) and not IsUnitInRange(jumper,RKing,1200.) then
set candidates=CreateGroup()
call GroupEnumUnitsInRange(candidates,GetUnitX(jumper),GetUnitY(jumper),750.,null)
loop
set aim=FirstOfGroup(candidates)
exitwhen aim==null
call GroupRemoveUnit(candidates,aim)
if NXFighter(aim) and GetUnitUserData(aim)==lane and IsUnitType(aim,UNIT_TYPE_RANGED_ATTACKER) and IsUnitEnemy(aim,GetOwningPlayer(jumper)) then
set dx=GetUnitX(aim)-GetUnitX(jumper)
set dy=GetUnitY(aim)-GetUnitY(jumper)
if dx*dx+dy*dy>dist then
set dist=dx*dx+dy*dy
set pick=aim
endif
endif
endloop
call DestroyGroup(candidates)
set candidates=null
if pick!=null then
call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Blink\\BlinkCaster.mdl",GetUnitX(jumper),GetUnitY(jumper)))
call SetUnitPosition(jumper,GetUnitX(pick),GetUnitY(pick)+64.)
call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Blink\\BlinkTarget.mdl",GetUnitX(jumper),GetUnitY(jumper)))
call IssueTargetOrder(jumper,"attack",pick)
endif
endif
endif
set pick=null
set jumper=null
endfunction
function NCxBurn takes nothing returns nothing
local unit eater=GetEnumUnit()
local unit pick=null
local unit aim
local group candidates
local real most=0.
local real fuel
if GetWidgetLife(eater)>0.405 and IsUnitInGroup(eater,XA) and not IsUnitType(eater,UNIT_TYPE_DEAD) then
set candidates=CreateGroup()
call GroupEnumUnitsInRange(candidates,GetUnitX(eater),GetUnitY(eater),550.,null)
loop
set aim=FirstOfGroup(candidates)
exitwhen aim==null
call GroupRemoveUnit(candidates,aim)
if NXFighter(aim) and IsUnitEnemy(aim,GetOwningPlayer(eater)) then
set fuel=GetUnitState(aim,UNIT_STATE_MANA)
if fuel>most then
set most=fuel
set pick=aim
endif
endif
endloop
call DestroyGroup(candidates)
set candidates=null
if pick!=null then
call SetUnitState(pick,UNIT_STATE_MANA,RMaxBJ(0.,most-0.30*GetUnitState(pick,UNIT_STATE_MAX_MANA)))
call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\ManaFlare\\ManaFlareBoltImpact.mdl",pick,"chest"))
call NXDeal(eater,pick,75.)
endif
endif
set pick=null
set eater=null
endfunction
function NCxPulse takes nothing returns nothing
local integer side=0
local integer upcoming=Now_Level+1
if NCxPlan[0]!=0 or NCxPlan[1]!=0 then
if (NCxReady() or (UI and Now_Level>=30 and TimerGetRemaining(ConstructionTimer)>0.)) then
loop
exitwhen side>1
if NCxPlan[side]==upcoming then
call NCxTell(side,"|cffffcc00Совместный засыл|r • готовим волну "+I2S(upcoming)+". Покупайте в казармах.")
set NCxPlan[side]=0
endif
set side=side+1
endloop
endif
endif
if not NXBattle then
return
endif
set side=0
set NCxSteps=ModuloInteger(NCxSteps+1,10)
call ForGroup(NCxWounded,function NCxCheckPlague)
loop
exitwhen side>1
if NCxRush[side]>0. and NXTime>=NCxRush[side] then
call ForGroup(NCxSide[side],function NCxEndCharge)
set NCxRush[side]=-1.
endif
if NCxStand[side]>0. and NXTime>=NCxStand[side] then
if side==0 then
call NCxRelease(LKing)
else
call NCxRelease(RKing)
endif
set NCxStand[side]=-1.
endif
if NCxChosen[side*10+3] or (NCxChosen[side*10+5] and NCxSteps==0) then
call ForGroup(NCxSide[side],function NCxRecovery)
endif
set side=side+1
endloop
if NXTime>=NCxBurnAt and FirstOfGroup(NCxDrainers)!=null then
set NCxBurnAt=NXTime+5.
call ForGroup(NCxDrainers,function NCxBurn)
endif
endfunction
function NCxStart takes nothing returns nothing
local integer who=0
set NCxSteps=0
set NCxBurnAt=NXTime
loop
exitwhen who>6
if NCxPending[who]!=0 then
call DialogDisplay(Player(who),NCxAsk[who],false)
set NCxPending[who]=0
endif
set who=who+2
endloop
endfunction
function NCxEnd takes nothing returns nothing
local integer idx=0
loop
exitwhen idx>19
set NCxChosen[idx]=false
set NCxPaid[idx]=false
set idx=idx+1
endloop
set NCxRush[0]=0.
set NCxRush[1]=0.
set NCxStand[0]=0.
set NCxStand[1]=0.
call NCxRelease(LKing)
call NCxRelease(RKing)
call GroupClear(NCxSide[0])
call GroupClear(NCxSide[1])
call GroupClear(NCxBruised)
call GroupClear(NCxDrainers)
call GroupClear(NCxUsed)
call GroupClear(NCxWounded)
call GroupClear(NCxHighlighted)
set idx=1
loop
exitwhen idx>NXCopies
if NCxSpores[idx]!=null then
call DestroyEffect(NCxSpores[idx])
set NCxSpores[idx]=null
endif
set idx=idx+1
endloop
endfunction
function NCxInit takes nothing returns nothing
local integer who=0
local trigger spells=CreateTrigger()
local trigger confirms=CreateTrigger()
local trigger contact=CreateTrigger()
// NCxCONFIG
set NCxSide[0]=CreateGroup()
set NCxSide[1]=CreateGroup()
set NCxBruised=CreateGroup()
set NCxDrainers=CreateGroup()
set NCxUsed=CreateGroup()
set NCxWounded=CreateGroup()
set NCxHighlighted=CreateGroup()
set NCxBroodTrigger=CreateTrigger()
call TriggerAddAction(NCxBroodTrigger,function NCxBrood)
call TriggerAddAction(RW,function NCxAfterSend)
loop
exitwhen who>6
set NCxAsk[who]=DialogCreate()
call TriggerRegisterDialogEvent(confirms,NCxAsk[who])
call TriggerRegisterPlayerUnitEvent(spells,Player(who),EVENT_PLAYER_UNIT_SPELL_EFFECT,null)
set who=who+2
endloop
call TriggerAddAction(spells,function NCxCommand)
call TriggerAddAction(confirms,function NCxConfirm)
call TriggerRegisterPlayerUnitEvent(contact,Player(8),EVENT_PLAYER_UNIT_ATTACKED,null)
call TriggerRegisterPlayerUnitEvent(contact,Player(9),EVENT_PLAYER_UNIT_ATTACKED,null)
call TriggerAddAction(contact,function NCxLeap)
call TimerStart(CreateTimer(),0.10,true,function NCxPulse)
set spells=null
set confirms=null
set contact=null
endfunction
