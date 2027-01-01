// One synchronized playback channel. The two sides have independent cooldowns.
// A cue is indexed by the first of its interchangeable subtitle numbers.
globals
integer array FKVariants
integer array FKPriority
boolean array FKUsed
integer array FKLast
integer array FKPending
integer array FKReady
integer array FKSeen
boolean array FKLeaked
boolean array FKHit
integer array FKClean
integer array FKClickCount
integer array FKClickUntil
integer array FKClickSide
integer FKTurn=0
sound FKVoice=null
sound array FKClips
endglobals

function FKCue takes integer cueFK, integer countFK, integer rankFK returns nothing
set FKVariants[cueFK]=countFK
set FKPriority[cueFK]=rankFK
endfunction

// Keep distinct pairs independent. Rotate shared texts across both speakers.
function FKDraw takes integer cueFK, integer sideFK returns integer
local integer sizeFK=FKVariants[cueFK]
local integer pickFK
local integer leftFK=sizeFK
if sideFK==1 and cueFK<=4 then
set cueFK=cueFK+20
endif
set pickFK=cueFK
if sizeFK>1 then
set pickFK=cueFK+FunRand(sizeFK)
loop
exitwhen leftFK==0 or not FKUsed[pickFK]
set leftFK=leftFK-1
set pickFK=cueFK+ModuloInteger(pickFK-cueFK+1,sizeFK)
endloop
if leftFK==0 then
loop
exitwhen leftFK==sizeFK
set FKUsed[cueFK+leftFK]=false
set leftFK=leftFK+1
endloop
if pickFK==FKLast[cueFK] then
set pickFK=cueFK+ModuloInteger(pickFK-cueFK+1,sizeFK)
endif
endif
set FKUsed[pickFK]=true
set FKLast[cueFK]=pickFK
endif
return 1+ModuloInteger(pickFK-1,20)
endfunction

function FKOffer takes integer sideFK, integer cueFK returns nothing
if FunOn and FKPriority[cueFK]>FKPriority[FKPending[sideFK]] and (FunTime>=FKReady[sideFK] or FKPriority[cueFK]>=100) then
set FKPending[sideFK]=cueFK
endif
endfunction

// Repeated damage, re-entry and healing across a threshold count once per wave.
function FKOnce takes integer sideFK, integer cueFK returns nothing
local integer keyFK=sideFK*21+cueFK
if FKSeen[keyFK]!=FunWave and (FunTime>=FKReady[sideFK] or FKPriority[cueFK]>=100) then
set FKSeen[keyFK]=FunWave
call FKOffer(sideFK,cueFK)
endif
endfunction

function FKStop takes nothing returns nothing
if FKVoice!=null then
call StopSound(FKVoice,false,false)
set FKVoice=null
endif
endfunction

function FKPlay takes integer sideFK returns nothing
local integer cueFK=FKPending[sideFK]
local integer fileFK=FKDraw(cueFK,sideFK)+20*sideFK
local integer msFK
local integer secondsFK
local string colorFK="|cffffce52"
local string labelFK="Король Запада"
set msFK=FunDuration[fileFK]
set secondsFK=(msFK+1249)/1000
if sideFK==1 then
set colorFK="|cff7edaff"
set labelFK="Король Востока"
endif
set FKPending[sideFK]=0
set FKTurn=1-sideFK
set FKReady[sideFK]=FunTime+30
// Use encoded durations plus 250 ms of headroom. Local audio state can differ.
set FunVoiceUntil=FunTime+secondsFK
set FKVoice=FKClips[fileFK]
call StartSound(FKVoice)
call DisplayTimedTextToForce(bj_FORCE_ALL_PLAYERS,I2R(IMaxBJ(5,secondsFK)),colorFK+labelFK+"|r  "+FunLine[fileFK])
call FunFloat(FunKing[sideFK],colorFK+FunLine[fileFK]+"|r")
endfunction

function FKObserve takes integer sideFK returns nothing
local integer laneFK=4*sideFK
if FunLeaks[laneFK]+FunLeaks[laneFK+2]>0 and not FKLeaked[sideFK] and FunTime>=FKReady[sideFK] then
set FKLeaked[sideFK]=true
call FKOffer(sideFK,3)
endif
if FunCrowd[sideFK]>=10 then
call FKOnce(sideFK,5)
endif
if FunAtKing[laneFK]>0 and FunAtKing[laneFK+2]>0 then
call FKOnce(sideFK,8)
endif
if FunHits[sideFK]>0 then
if not FKHit[sideFK] and FunTime>=FKReady[sideFK] then
set FKHit[sideFK]=true
call FKOffer(sideFK,12)
endif
if FunLow[sideFK]<=20 then
call FKOnce(sideFK,13)
endif
if FunLow[sideFK]<=10 then
call FKOnce(sideFK,14)
endif
endif
endfunction

function FKSave takes integer sideFK returns nothing
if FunOn and FunBattle then
call FKOnce(sideFK,15)
endif
endfunction

function FKTick takes nothing returns nothing
local integer sideFK=FKTurn
if not FunOn then
return
endif
if FunBattle then
call FKObserve(0)
call FKObserve(1)
endif
if FunTime<FunVoiceUntil then
return
endif
call FKStop()
if FKPriority[FKPending[1-sideFK]]>FKPriority[FKPending[sideFK]] then
set sideFK=1-sideFK
endif
if FKPending[sideFK]!=0 then
call FKPlay(sideFK)
endif
endfunction

function FKStart takes nothing returns nothing
// Drop stale battle comments, never a warning just dispatched for this wave.
local integer sideFK=0
loop
exitwhen sideFK>1
if not (FunWave==10 and FKPending[sideFK]==18) and not (FunWave==1 and FKPending[sideFK]==1) and FKPending[sideFK]!=20 then
set FKPending[sideFK]=0
endif
set sideFK=sideFK+1
endloop
endfunction

function FKEnd takes nothing returns nothing
local integer sideFK=0
local integer laneFK
local unit kingFK
loop
exitwhen sideFK>1
set laneFK=sideFK*4
set kingFK=FunKing[sideFK]
if FunLeaks[laneFK]+FunLeaks[laneFK+2]==0 then
set FKClean[sideFK]=FKClean[sideFK]+1
else
set FKClean[sideFK]=0
endif
if FunOn then
call FKObserve(sideFK)
if FKClean[sideFK]>=5 and ModuloInteger(FKClean[sideFK],5)==0 then
call FKOffer(sideFK,16)
endif
if FunFails[laneFK]>=3 or FunFails[laneFK+2]>=3 then
call FKOffer(sideFK,10)
endif
if FunWave==10 and FunHits[sideFK]==0 and FKClean[sideFK]>0 then
call FKOffer(sideFK,19)
endif
if FunHits[sideFK]>0 and GetWidgetLife(kingFK)>.405 and GetWidgetLife(kingFK)*10.<GetUnitState(kingFK,UNIT_STATE_MAX_LIFE) then
call FKOnce(sideFK,15)
endif
endif
set sideFK=sideFK+1
endloop
set kingFK=null
endfunction

function FKIntro takes nothing returns nothing
set FKTurn=FunRand(2)
call FKOffer(0,1)
call FKOffer(1,1)
endfunction

function FKTen takes nothing returns nothing
// A single shared warning. Let the next free speaker deliver it.
if FunTime>=FKReady[FKTurn] then
call FKOffer(FKTurn,18)
else
call FKOffer(1-FKTurn,18)
endif
endfunction

function FKSelect takes nothing returns nothing
local integer pidFK=GetPlayerId(GetTriggerPlayer())
local integer sideFK=0
if not FunOn then
return
endif
if GetTriggerUnit()==FunKing[1] then
set sideFK=1
elseif GetTriggerUnit()!=FunKing[0] then
return
endif
if FunTime>FKClickUntil[pidFK] or sideFK!=FKClickSide[pidFK] then
set FKClickCount[pidFK]=0
endif
if FKClickCount[pidFK]==0 then
set FKClickUntil[pidFK]=FunTime+6
set FKClickSide[pidFK]=sideFK
endif
set FKClickCount[pidFK]=FKClickCount[pidFK]+1
if FKClickCount[pidFK]>=5 then
set FKClickCount[pidFK]=0
call FKOffer(sideFK,20)
endif
endfunction

function FKReset takes nothing returns nothing
local integer pidFK=0
call FKStop()
set FunVoiceUntil=0
set FKPending[0]=0
set FKPending[1]=0
loop
exitwhen pidFK>6
set FKClickCount[pidFK]=0
set pidFK=pidFK+2
endloop
endfunction

function FKInit takes nothing returns nothing
local trigger pickFK=CreateTrigger()
local integer pidFK=0
local integer fileFK=1
// Create each clip once, before the first tick. Reuse it for the whole match.
loop
exitwhen fileFK>40
if FunDuration[fileFK]>0 then
set FKClips[fileFK]=CreateSound("Party\\"+I2S(fileFK)+".mp3",false,false,false,10,10,"")
call SetSoundDuration(FKClips[fileFK],FunDuration[fileFK])
call SetSoundChannel(FKClips[fileFK],0)
call SetSoundVolume(FKClips[fileFK],127)
endif
set fileFK=fileFK+1
endloop
// Cue, number of alternatives, priority. 100+ bypasses the cooldown.
call FKCue(1,2,10)
call FKCue(3,2,20)
call FKCue(5,3,60)
call FKCue(8,2,65)
call FKCue(10,2,50)
call FKCue(12,1,30)
call FKCue(13,1,100)
call FKCue(14,1,110)
call FKCue(15,1,120)
call FKCue(16,2,40)
call FKCue(18,1,80)
call FKCue(19,1,70)
call FKCue(20,1,90)
loop
exitwhen pidFK>6
call TriggerRegisterPlayerUnitEvent(pickFK,Player(pidFK),EVENT_PLAYER_UNIT_SELECTED,null)
set pidFK=pidFK+2
endloop
call TriggerAddAction(pickFK,function FKSelect)
set pickFK=null
endfunction
