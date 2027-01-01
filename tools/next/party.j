// Read Next's finished damage and survival counters before NXRoundEnd releases actors.
function FunReadNext takes nothing returns nothing
local integer copyFun=1
local integer seatFun
loop
exitwhen copyFun>NXCopies
set seatFun=NXOwner[NXRow[copyFun]]
set FunTotal[seatFun]=FunTotal[seatFun]+1
set FunDamage[seatFun]=FunDamage[seatFun]+NXPersonal[copyFun]
if NXAlive(NXActor[copyFun]) then
set FunAlive[seatFun]=FunAlive[seatFun]+1
set FunSample[seatFun]=NXActor[copyFun]
endif
set copyFun=copyFun+1
endloop
endfunction
