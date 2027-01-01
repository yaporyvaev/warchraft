// Allocate and release tags in the same order on every client. Only visibility is local.
// Keys 0..34: five columns per lane, 35..40: kings, 41..47: one card per selector.
function NXTag takes integer keyNx, integer pidNx, real xNx, real yNx, string textNx, boolean privateNx returns nothing
local integer viewerNx=GetPlayerId(GetLocalPlayer())
if NXTags[keyNx]==null then
set NXTags[keyNx]=CreateTextTag()
call SetTextTagPermanent(NXTags[keyNx],true)
endif
call SetTextTagTextBJ(NXTags[keyNx],textNx,8.5)
call SetTextTagPos(NXTags[keyNx],xNx,yNx,0.)
call SetTextTagVisibility(NXTags[keyNx],viewerNx==pidNx or (not privateNx and viewerNx==pidNx+2))
endfunction

function NXDropTag takes integer keyNx returns nothing
if NXTags[keyNx]!=null then
call DestroyTextTag(NXTags[keyNx])
set NXTags[keyNx]=null
endif
endfunction

function NXCloseBoard takes nothing returns nothing
local integer keyNx=0
loop
exitwhen keyNx>47
call NXDropTag(keyNx)
set keyNx=keyNx+1
endloop
set keyNx=0
loop
exitwhen keyNx>6
set NXSelected[keyNx]=null
set keyNx=keyNx+2
endloop
set NXBoard=false
set NXPageTick=0
endfunction

function NXHealthCount takes integer pidNx returns string
return I2S(NXSurvived[pidNx])+"/"+I2S(NXAll[pidNx])
endfunction

function NXHealingText takes real amountNx returns string
if amountNx<=0. then
return "—"
endif
return I2S(R2I(amountNx))
endfunction

function NXLane takes integer pidNx, integer pageNx, integer sizeNx returns nothing
local integer keyNx=5*pidNx
local integer firstNx=pidNx-ModuloInteger(pidNx,4)
local integer posNx=5*pageNx-4
local integer lastNx=IMinBJ(sizeNx,posNx+4)
local integer rowNx
local real xNx=laneInfoX[pidNx]-985.
local real yNx=laneInfoY[pidNx]-1930.
local string namesNx="|cffffcc00Волна "+I2S(NXWave)+"   "+I2S(pageNx)+"/"+I2S((sizeNx+4)/5)+"|r"
local string liveNx="|cff83dfb1Живы|r"
local string outNx="|cffffcc00Урон|r"
local string inNx="|cffff9980Принято|r"
local string healNx="|cff83dfb1Лечение|r"
loop
exitwhen posNx>lastNx
set rowNx=NXOrder[posNx]
set namesNx=namesNx+"|n"+GetObjectName(NXType[rowNx])
set liveNx=liveNx+"|n"+I2S(NXLiving[rowNx])+"/"+I2S(NXCount[rowNx])
set outNx=outNx+"|n"+I2S(R2I(NXDealt[rowNx]))
set inNx=inNx+"|n"+I2S(R2I(NXTaken[rowNx]))
set healNx=healNx+"|n"+NXHealingText(NXRestored[rowNx])
set posNx=posNx+1
endloop
call NXTag(keyNx,firstNx,xNx,yNx,namesNx+"|n|cffffcc00Вся армия|r",false)
call NXTag(keyNx+1,firstNx,xNx+570.,yNx,liveNx+"|n|cff83dfb1"+NXHealthCount(pidNx)+"|r",false)
call NXTag(keyNx+2,firstNx,xNx+755.,yNx,outNx+"|n|cffffcc00"+I2S(R2I(NXOut[pidNx]))+"|r",false)
call NXTag(keyNx+3,firstNx,xNx+970.,yNx,inNx+"|n|cffff9980"+I2S(R2I(NXIn[pidNx]))+"|r",false)
call NXTag(keyNx+4,firstNx,xNx+1200.,yNx,healNx+"|n|cff83dfb1"+NXHealingText(NXHealing[pidNx])+"|r",false)
endfunction

function NXTeamColumn takes integer pidNx returns string
local string worthNx="—"
local string reportNx
if not laneInfoEnabled[pidNx] then
return "—|n—|n—|n—|n—|n—|n—|n—|n "
endif
if NXGold[pidNx]>0 then
set worthNx=I2S(R2I(100.*NXOut[pidNx]/I2R(NXGold[pidNx])))
endif
set reportNx=PV[pidNx+1]+GetPlayerName(Player(pidNx))+"|r|n"+NXHealthCount(pidNx)+"|n"+I2S(NXKills[pidNx])
set reportNx=reportNx+"|n|cffffcc00"+I2S(R2I(NXOut[pidNx]))+"|r|n"+I2S(R2I(NXIn[pidNx]))+"|n|cff83dfb1"+NXHealingText(NXHealing[pidNx])+"|r"
return reportNx+"|n"+worthNx+"|n"+I2S(NXLeaks[pidNx])+"|n "
endfunction

function NXKingBoard takes integer pidNx, integer keyNx, unit kingNx returns nothing
local real xNx=GetUnitX(kingNx)-900.
local real yNx=GetUnitY(kingNx)+1450.
local string totalNx=I2S(NXSurvived[pidNx]+NXSurvived[pidNx+2])+"/"+I2S(NXAll[pidNx]+NXAll[pidNx+2])
local string labelsNx="|cffffcc00Волна "+I2S(NXWave)+"|r|nЖивы  "+totalNx+"|nУбито|nУрон|nПринято|nЛечение|nУрон / 100 зол.|nПрорыв с линии"
call NXTag(keyNx,pidNx,xNx,yNx,labelsNx+"|n|cff7edaffЗасыл против команды   "+I2S(NXLumber[pidNx/4])+" дер.|r",false)
call NXTag(keyNx+1,pidNx,xNx+465.,yNx,NXTeamColumn(pidNx),false)
call NXTag(keyNx+2,pidNx,xNx+1000.,yNx,NXTeamColumn(pidNx+2),false)
endfunction

function NXBoardTick takes nothing returns nothing
local integer pidNx=0
local integer rowNx=1
local integer sizeNx
if AE then
call NXCloseBoard()
return
endif
if NXPageTick==0 then
loop
exitwhen pidNx>6
set NXOut[pidNx]=0.
set NXIn[pidNx]=0.
set NXHealing[pidNx]=0.
set NXGold[pidNx]=0
set NXPage[pidNx]=0
set pidNx=pidNx+2
endloop
loop
exitwhen rowNx>NXRows
set pidNx=NXOwner[rowNx]
set NXOut[pidNx]=NXOut[pidNx]+NXDealt[rowNx]
set NXIn[pidNx]=NXIn[pidNx]+NXTaken[rowNx]
set NXHealing[pidNx]=NXHealing[pidNx]+NXRestored[rowNx]
set NXGold[pidNx]=NXGold[pidNx]+NXCost[rowNx]*NXCount[rowNx]
set rowNx=rowNx+1
endloop
call NXKingBoard(0,35,LKing)
call NXKingBoard(4,38,RKing)
endif
set pidNx=0
loop
exitwhen pidNx>6
if NXTags[41+pidNx]!=null and (NXTime>=NXCardEnd[pidNx] or GetUnitTypeId(NXSelected[pidNx])==0) then
call NXDropTag(41+pidNx)
set NXSelected[pidNx]=null
endif
if ModuloInteger(NXPageTick,6)==0 and laneInfoEnabled[pidNx] and NXAll[pidNx]>0 and (NXPageTick==0 or NXPages[pidNx]>1) then
set sizeNx=NXRank(pidNx,0)
set NXPages[pidNx]=(sizeNx+4)/5
set NXPage[pidNx]=ModuloInteger(NXPage[pidNx],NXPages[pidNx])+1
call NXLane(pidNx,NXPage[pidNx],sizeNx)
endif
set pidNx=pidNx+2
endloop
set NXPageTick=NXPageTick+1
endfunction

function NXCard takes integer pidNx, unit towerNx returns nothing
local integer copyNx=LoadInteger(NXBook,GetHandleId(towerNx),-1)
local integer rowNx=NXRow[copyNx]
local real avgNx
local integer deltaNx
local string textNx
call NXDropTag(41+pidNx)
set NXSelected[pidNx]=null
if not NXBoard or AE or copyNx==0 or NXTower[copyNx]!=towerNx or NXOwner[rowNx]/4!=pidNx/4 or GetPlayerId(GetOwningPlayer(towerNx))!=NXOwner[rowNx] then
return
endif
set avgNx=NXDealt[rowNx]/I2R(NXCount[rowNx])
set textNx="|cffffcc00"+GetObjectName(NXType[rowNx])+"   ·   "+I2S(NXWave)+"|r|nУрон "+I2S(R2I(NXPersonal[copyNx]))+"   Средний "+I2S(R2I(avgNx))
if avgNx>0. and NXCount[rowNx]>1 then
set deltaNx=R2I(100.*NXPersonal[copyNx]/avgNx+.5)-100
if deltaNx>0 then
set textNx=textNx+"   |cff83dfb1+"+I2S(deltaNx)+"%|r"
else
set textNx=textNx+"   "+I2S(deltaNx)+"%"
endif
endif
set textNx=textNx+"|nПринято "+I2S(R2I(NXHurt[copyNx]))
if NXHelp[copyNx]>0. then
set textNx=textNx+"   |cff83dfb1Лечение "+I2S(R2I(NXHelp[copyNx]))+"|r"
endif
set NXSelected[pidNx]=towerNx
set NXCardEnd[pidNx]=NXTime+7.
call NXTag(41+pidNx,pidNx,GetUnitX(towerNx)-250.,GetUnitY(towerNx)+135.,textNx,true)
endfunction

function NXUnpick takes nothing returns nothing
local integer pidNx=GetPlayerId(GetTriggerPlayer())
if NXSelected[pidNx]==GetTriggerUnit() then
call NXDropTag(41+pidNx)
set NXSelected[pidNx]=null
endif
endfunction
