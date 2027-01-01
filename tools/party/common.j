// Public presentation only. All clients allocate handles and consume draws in lockstep.
globals
boolean FunOn=true
boolean FunNext=false
boolean FunBattle=false
integer FunWave=0
integer FunTime=0
integer FunVoiceUntil=0
integer FunSeed=31
integer FunIntroTime=0
integer FunTenTime=0
integer FunHead=0
integer FunTail=0
integer FunNextText=0
string array FunText
integer array FunSeconds
integer array FunDuration
string array FunLine
unit array FunKing
integer array FunHits
integer array FunLow
integer array FunCrowd
integer array FunSaves
integer array FunAtKing
boolean array FunActive
integer array FunLeaks
integer array FunKills
integer array FunTotal
integer array FunAlive
integer array FunSent
integer array FunBought
integer array FunStreak
integer array FunFails
real array FunDamage
unit array FunSample
group FunCrossed=null
group FunReached=null
group FunFighters=null
trigger FunMeter=null
sound FunChime=null
endglobals

// Observe existing synchronized rolls. Never advance the game's random generator.
function FunRand takes integer limitFun returns integer
set FunSeed=ModuloInteger(FunSeed*48271+17,44449)
return ModuloInteger(FunSeed,limitFun)
endfunction

function FunName takes integer pidFun returns string
return PV[pidFun+1]+GetPlayerName(Player(pidFun))+"|r"
endfunction

function FunFloat takes unit whoFun, string textFun returns nothing
local texttag tagFun
if whoFun==null or GetUnitTypeId(whoFun)==0 then
return
endif
set tagFun=CreateTextTag()
call SetTextTagTextBJ(tagFun,textFun,10.)
call SetTextTagPos(tagFun,GetUnitX(whoFun),GetUnitY(whoFun),160.)
call SetTextTagVelocity(tagFun,0.,.025)
call SetTextTagPermanent(tagFun,false)
call SetTextTagLifespan(tagFun,4.)
call SetTextTagFadepoint(tagFun,3.)
call SetTextTagVisibility(tagFun,IsUnitVisible(whoFun,GetLocalPlayer()))
set tagFun=null
endfunction

function FunAnnounce takes string textFun, integer secondsFun returns nothing
if FunOn and FunTail<8191 then
set FunTail=FunTail+1
set FunText[FunTail]=textFun
set FunSeconds[FunTail]=secondsFun
endif
endfunction
