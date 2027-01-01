// Inputs are snapshots from the common end-of-wave hook. No stakes or payouts.
globals
integer array FBWindow
integer FBPending=0
integer FBTarget=0
integer FBPlayer=0
integer FBOther=0
integer FBLastKills=0
integer FBLastEnd=0
integer FBCandidates=0
boolean array FBUsed
integer array FBPair
integer array FBHalf
string array FBText
string array FBTitle
string array FBComment
integer array FBScore
boolean array FBClaimed
endglobals

// Three independent choices for the prediction, a hit and a miss.
function FBRow takes integer fbId, integer fbPhase, string fbA, string fbB, string fbC returns nothing
local integer fbKey=fbId*9+fbPhase*3
set FBText[fbKey]=fbA
set FBText[fbKey+1]=fbB
set FBText[fbKey+2]=fbC
endfunction

function FBMedal takes integer fbId, string fbLabel, string fbA, string fbB, string fbC, string fbD, string fbE returns nothing
set FBTitle[fbId]=fbLabel
set FBComment[fbId*5]=fbA
set FBComment[fbId*5+1]=fbB
set FBComment[fbId*5+2]=fbC
set FBComment[fbId*5+3]=fbD
set FBComment[fbId*5+4]=fbE
endfunction

function FBInit takes nothing returns nothing
set FBPair[0]=2
set FBPair[2]=0
set FBPair[4]=6
set FBPair[6]=4
call FBRow(1,0,"Снова пропустит. Даже спорить неудобно.","Ещё один прорыв. Коэффициент 1,01.","Калитку опять оставят открытой.")
call FBRow(1,1,"Вы выиграли полгвоздя. Осталось найти сдачу.","Надёжно, как дыра в заборе.","Ставка сыграла. Защита пока учится.")
call FBRow(1,2,"Ни одного! Срочно пересчитать!","Оборона починилась. Кто разрешил?","Линия цела. А вот моя репутация…")
call FBRow(2,0,"На этот раз удержит. Верю в чудеса.","Ставлю последние штаны на чистую линию.","Пропускной пункт наконец закроется.")
call FBRow(2,1,"Чисто! Штаны остаются при мне.","Прорывов ноль. Поставьте дату на табличке.","Чудо засвидетельствовали трое собутыльников.")
call FBRow(2,2,"Опять прошли. Мне бы плащ подлиннее.","Зря я слушал этого пророка в таверне.","Надежда умерла у ворот. Вместе с охраной.")
call FBRow(3,0,"Идеальная серия сегодня прервётся.","В этой стене я вижу трещину.","Сглажу прямо сейчас. Будет прорыв.")
call FBRow(3,1,"Серия кончилась. Приношу свои соболезнования.","Камень поехал, за ним и кладка.","Работает! Надо открывать лавку проклятий.")
call FBRow(3,2,"Серия жива. Я чуть-чуть бездомный.","Да кто вас так строиться научил?!","Сглаз отскочил. У меня теперь дёргается глаз.")
call FBRow(4,0,"Из бойцов до конца не доживёт никто.","К концу волны будет пустой плац.","Всю армию этой линии вынесут вперёд ногами.")
call FBRow(4,1,"Проверил пульс у всех. Даже у камней.","В строю остался лёгкий сквозняк.","Гробовщик просит передать спасибо.")
call FBRow(4,2,"Выжившие, выйдите из кадра! Вы мне мешаете.","Кто там шевелится? Мы так не договаривались.","Похороны отменяются. Депозит сгорел.")
call FBRow(5,0,"По урону обойдёт напарника.","Урона будет больше, чем у соседа по команде.","Перебьёт союзника по урону. На спор.")
call FBRow(5,1,"Напарник просит реванш на кулаках.","Есть перевес! Мериться закончили.","Молоток! Второй молоток был поменьше.")
call FBRow(5,2,"Обойти не вышло. Можно теперь обнять.","Ставка мимо. У напарника другие планы.","Кто дал второму такую большую дубину?")
call FBRow(6,0,"Выдаст вдвое больше урона, чем союзник.","По урону обгонит напарника вдвое или больше.","Ставлю на двойной отрыв от напарника по урону.")
call FBRow(6,1,"Одна спина на двоих. Крепкая.","Ну всё. Второй может открывать пиво.","Урон в двойном размере. Зарплата обычная.")
call FBRow(6,2,"Двойного отрыва нет. Делят смену поровну?","Двухкратный перевес не завезли.","Спина отказалась от сверхурочных.")
call FBRow(7,0,"Запад пропустит больше Востока.","На Западе будет больше прорывов, чем на Востоке.","По числу пропущенных ставлю на Запад. Ничья не в счёт.")
call FBRow(7,1,"Запад лидирует! Неловкая дисциплина, конечно.","Золотые фонари отлично показывают дорогу врагу.","Солнце садится на Западе. Оборона туда же.")
call FBRow(7,2,"Запад не вышел вперёд. Слава Свету!","Надо было ставить на закат.","Карту держал вверх ногами. Бывает.")
call FBRow(8,0,"Хотя бы одному королю сейчас прилетит.","Ставлю на удар по любой из двух корон.","Кто-то из монархов получит в бубен.")
call FBRow(8,1,"Дзынь! Золото настоящее.","Один из ударов официально коронный.","Погнули. Хорошо, что это не моя голова.")
call FBRow(8,2,"Обе короны целы. Бюджет конторы треснул.","Оба за целую волну даже не помялись.","Ноль ударов. Ноль уважения к букмекеру.")
call FBRow(9,0,"Все четверо удержат линии без прорыва.","Ни одна тварь не пройдёт с линии в центр.","На четверых будет ровно ноль пропущенных.")
call FBRow(9,1,"Ноль на четверых. Хорошо поделили.","Красота. Хоть раз не стыдно за знакомых.","А говорили, у вас тут проходной двор.")
call FBRow(9,2,"Кто там прошёл?! Вернитесь немедленно!","В бочке мёда обнаружен живой противник.","Чистая волна смыла мои сбережения.")
call FBRow(10,0,"Хотя бы одна армия поляжет целиком.","Где-нибудь к концу волны не останется ни бойца.","Одна из четырёх армий потеряет всех. Как минимум.")
call FBRow(10,1,"Минуту молчания. Ладно, хватит.","Стройся! А, ну да…","Морг передал привет и вторую накладную.")
call FBRow(10,2,"В каждой армии кто-то дышит. Безобразие.","Все вернулись с кем-то. Кто этих учил выживать?","Штатный могильщик ушёл на полставки.")
call FBRow(11,0,"Удвоит число своих убийств с прошлой волны.","Убьёт минимум вдвое больше, чем в прошлый раз.","Прошлые убийства умножаем на два. Будет не меньше.")
call FBRow(11,1,"Заказ на оптовую партию выполнен.","Теперь понял, зачем ему две руки.","Двойная норма. Перекур заслужен.")
call FBRow(11,2,"Не удвоил. А так красиво считали.","С умножением не сложилось.","План провалился на этапе исполнения.")
call FBRow(12,0,"Уцелеет больше половины армии.","Живых бойцов останется больше, чем павших.","За эту линию спокоен. Большинство бойцов выживет.")
call FBRow(12,1,"Большинство за жизнь. Единогласно среди выживших.","Медик уже режет огурцы.","Полк слегка помят, но идёт в кабак.")
call FBRow(12,2,"Большинства нет. Собрание переносится.","Выжить просил хотя бы половину с хвостиком!","Строевой смотр уместился в прихожей.")
call FBRow(13,0,"На десятой хотя бы один пустит гостей в центр.","На волне с Гринчем кто-нибудь точно пропустит.","Жду хотя бы один прорыв на десятой.")
call FBRow(13,1,"В центр доставлен незваный подарок.","Праздник к нам приходит. Прямо через фронт.","Под ёлкой следы. Кто опять пустил чужих?")
call FBRow(13,2,"Ни одного прорыва. Ну вы и душнилы.","Всем четверым по мандарину. В долг.","Коллеги, а где обещанный пиздец?")
call FBRow(14,0,"Сегодня по лбу получат оба короля.","В этой волне достанется и Западу, и Востоку. По коронам.","Оба монарха вспомнят, зачем им шлемы.")
call FBRow(14,1,"Вот это стереозвук!","Пострадали оба. Дипломатический паритет.","На редкость дружные побои.")
call FBRow(14,2,"Двойного звона не услышал.","На обе короны ударов не хватило.","Кто-то избежал побоев. Завидую.")
call FBRow(15,0,"Снова станет единоличным лидером по убийствам.","Опять убьёт больше каждого из остальных.","Второй раз подряд возглавит счёт убийств без ничьей.")
call FBRow(15,1,"Остальные трое пока считают на пальцах.","Первое место. Табурет можно не отдавать.","Палач месяца продлевает контракт.")
call FBRow(15,2,"Единоличного трона больше нет.","Потеснили чемпиона. Подвиньте табурет.","Единоличное лидерство закончилось. Как и мои деньги.")
call FBMedal(1,"Мясник · убито ","Фартук в стирку.","В фарш.","Очередь за воротами.","Пора точить топор.","Кровь с тебя.")
call FBMedal(2,"Швейцар · пропущено ","Проходите!","Вход свободный.","Дверь с петель снял.","Добро пожаловать!","Лица знакомые.")
call FBMedal(3,"Таран · урон ~","Лбом, что ли?","Берегите стены.","Больно даже мне.","Крепость вздрогнула.","Чей это зуб?")
call FBMedal(4,"Военком · потери ","Призовём ещё.","Каски не выбрасывай.","Сапоги хоть вернули?","Пиши похоронки.","Новеньких полно.")
call FBMedal(5,"Доктор · выжило суммарно ","Пульс есть.","Выписываю пиво.","Жить будут.","Пациент бодр.","Бинтов хватило.")
call FBMedal(6,"Стена · чистых волн ","Щелей нет.","Кладка на совесть.","Стукните трижды.","Приходите завтра.","Здесь тупик.")
call FBMedal(7,"Маньяк · убито за волну ","А с виду тихий.","Алиби есть?","Свидетелей нет.","Без перерыва на обед.","Топор дымится.")
call FBMedal(8,"Камикадзе · армий потеряно ","Зато дружно.","Я план понял.","Обратно пешком?","Посмертно.","Списать на учения.")
call FBMedal(9,"Робинзон · один выживший, волн ","Пятница где?","Сам себе отряд.","Лодка на одного.","Обед на одну персону.","Врёт про свидетелей.")
call FBMedal(10,"Ювелир · волн без потерь ","Ни царапины?","Из витрины не брал?","Тонкая работа.","И мухи целы.","Сдавай по описи.")
call FBMedal(11,"Опора · удержал один ","Вези аккуратно.","Спина-то цела?","За двоих обидно.","Тащи дальше.","Премия за вредность.")
call FBMedal(12,"Турникет · волн с одним прорывом ","По одному!","Билет предъявил?","Очередь соблюдена.","Последний без сдачи.","Второй за борт.")
call FBMedal(13,"Бритва · полармии пало, волн ","Ровно по линейке.","Полцарства твои.","Ни дать ни взять.","Кого округлял?","Братьям поровну.")
call FBMedal(14,"Завхоз · бойцов суммарно ","Всем по каске.","Форма одна на всех.","Пересчитал дважды.","Чем их кормить?","Тесно у вас.")
call FBMedal(15,"Свидетель · волн на посту ","Всё видел.","Явка засчитана.","Подпись поставь.","Тоже молодец.","Присмотрелся?")
endfunction

// Slots 0,2,4,6 use separate blocks of sixteen counters. Reset each five waves.
function FBTally takes integer fbP returns nothing
local integer fbBase=fbP*16
local integer fbSlot=1
local integer fbLost=FunTotal[fbP]-FunAlive[fbP]
if ModuloInteger(FunWave,5)==1 then
loop
exitwhen fbSlot>15
set FBScore[fbBase+fbSlot]=0
set fbSlot=fbSlot+1
endloop
endif
set FBScore[fbBase+1]=FBScore[fbBase+1]+FunKills[fbP]
set FBScore[fbBase+2]=FBScore[fbBase+2]+FunLeaks[fbP]
set FBScore[fbBase+3]=FBScore[fbBase+3]+R2I(FunDamage[fbP])
set FBScore[fbBase+4]=FBScore[fbBase+4]+fbLost
set FBScore[fbBase+5]=FBScore[fbBase+5]+FunAlive[fbP]
if FunLeaks[fbP]==0 then
set FBScore[fbBase+6]=FBScore[fbBase+6]+1
if FunActive[FBPair[fbP]] and FunLeaks[FBPair[fbP]]>0 then
set FBScore[fbBase+11]=FBScore[fbBase+11]+1
endif
elseif FunLeaks[fbP]==1 then
set FBScore[fbBase+12]=FBScore[fbBase+12]+1
endif
if FunKills[fbP]>FBScore[fbBase+7] then
set FBScore[fbBase+7]=FunKills[fbP]
endif
if FunTotal[fbP]>0 then
if FunAlive[fbP]==0 then
set FBScore[fbBase+8]=FBScore[fbBase+8]+1
elseif FunAlive[fbP]==1 then
set FBScore[fbBase+9]=FBScore[fbBase+9]+1
endif
if fbLost==0 then
set FBScore[fbBase+10]=FBScore[fbBase+10]+1
elseif fbLost==FunAlive[fbP] then
set FBScore[fbBase+13]=FBScore[fbBase+13]+1
endif
endif
set FBScore[fbBase+14]=FBScore[fbBase+14]+FunTotal[fbP]
set FBScore[fbBase+15]=FBScore[fbBase+15]+1
endfunction

// Prefer distinct, unusual personal records. Shared leads are allowed.
// A runner-up with a different title beats an exact repeat. No false first places.
function FBDecorate takes integer fbP returns string
local integer fbSlot=1
local integer fbBest=15
local integer fbHigh=-1000
local integer fbRating
local integer fbRival
local integer fbValue
loop
exitwhen fbSlot>15
set fbValue=FBScore[fbP*16+fbSlot]
if fbValue>0 then
set fbRating=FunRand(10)
if fbSlot>=8 and fbSlot<=13 then
set fbRating=fbRating+11
elseif fbSlot==15 then
set fbRating=fbRating-150
endif
if FBClaimed[fbSlot] then
set fbRating=fbRating-300
endif
set fbRival=0
loop
exitwhen fbRival>6
if fbRival!=fbP and FunActive[fbRival] then
if FBScore[fbRival*16+fbSlot]>fbValue then
set fbRating=fbRating-40
elseif FBScore[fbRival*16+fbSlot]==fbValue then
set fbRating=fbRating-6
endif
endif
set fbRival=fbRival+2
endloop
if fbRating>fbHigh then
set fbHigh=fbRating
set fbBest=fbSlot
endif
endif
set fbSlot=fbSlot+1
endloop
set FBClaimed[fbBest]=true
return "|n"+FunName(fbP)+"  |cffffdc80"+FBTitle[fbBest]+I2S(FBScore[fbP*16+fbBest])+"|r  "+FBComment[fbBest*5+FunRand(5)]
endfunction

function FBPrize takes nothing returns nothing
local integer fbIdx=1
local integer fbP=FunRand(4)*2
local string fbReport="|cffffcc00Королевская премия  ·  Волны "+I2S(FunWave-4)+"–"+I2S(FunWave)+"|r"
loop
exitwhen fbIdx>15
set FBClaimed[fbIdx]=false
set fbIdx=fbIdx+1
endloop
set fbIdx=0
loop
exitwhen fbIdx>=4
if FunActive[fbP] then
set fbReport=fbReport+FBDecorate(fbP)
endif
set fbP=ModuloInteger(fbP+2,8)
set fbIdx=fbIdx+1
endloop
call FunAnnounce(fbReport,12)
endfunction

function FBReset takes nothing returns nothing
set FBPending=0
set FBTarget=0
endfunction

function FBLeader takes integer fbP returns boolean
local integer fbOther=0
loop
exitwhen fbOther>6
if fbP!=fbOther and FunKills[fbOther]>=FunKills[fbP] then
return false
endif
set fbOther=fbOther+2
endloop
return true
endfunction

function FBAllHere takes nothing returns boolean
return FunActive[0] and FunActive[2] and FunActive[4] and FunActive[6]
endfunction

function FBClean takes nothing returns boolean
return FunLeaks[0]+FunLeaks[2]+FunLeaks[4]+FunLeaks[6]==0
endfunction

// Reservoir sample over eligible (scenario, player) pairs. -1 denotes a global bet.
function FBOffer takes integer fbId, integer fbP returns nothing
if not FBUsed[fbId] then
set FBCandidates=FBCandidates+1
if FunRand(FBCandidates)==0 then
set FBPending=fbId
set FBPlayer=fbP
endif
endif
endfunction

function FBMessage takes integer fbPhase returns nothing
local string fbHeader="|cffffcc00Букмекер  ·  Волна "+I2S(FBTarget)+"|r"
if fbPhase==1 then
set fbHeader=fbHeader+"   |cff88ed9bУгадал|r"
elseif fbPhase==2 then
set fbHeader=fbHeader+"   |cffff9584Мимо|r"
endif
if FBPlayer>=0 then
set fbHeader=fbHeader+"   "+FunName(FBPlayer)
endif
call FunAnnounce(fbHeader+"|n"+FBText[FBPending*9+fbPhase*3+FunRand(3)],7)
endfunction

function FBForecast takes nothing returns nothing
local integer fbP=0
local integer fbMate
local integer fbNext=FunWave+1
set FBCandidates=0
loop
exitwhen fbP>6
set fbMate=FBPair[fbP]
if FunFails[fbP]>=3 then
call FBOffer(2,fbP)
elseif FunFails[fbP]==2 then
call FBOffer(1,fbP)
endif
if FunStreak[fbP]>=5 then
call FBOffer(3,fbP)
endif
if FunTotal[fbP]>0 and FunAlive[fbP]*4<=FunTotal[fbP] then
call FBOffer(4,fbP)
endif
if FunDamage[fbP]>0. and FunDamage[fbMate]>0. then
if FunDamage[fbP]*1.5>=FunDamage[fbMate] and FunDamage[fbMate]*1.5>=FunDamage[fbP] then
call FBOffer(5,fbP)
elseif FunDamage[fbP]>=2.*FunDamage[fbMate] then
call FBOffer(6,fbP)
endif
endif
if FunKills[fbP]>0 and FunKills[fbP]*4<FunKills[fbMate] then
call FBOffer(11,fbP)
endif
if FBHalf[fbP]>=2 then
call FBOffer(12,fbP)
endif
if FBLeader(fbP) then
call FBOffer(15,fbP)
endif
set fbP=fbP+2
endloop
if FunLeaks[0]+FunLeaks[2]>0 and FunLeaks[4]+FunLeaks[6]>0 then
call FBOffer(7,-1)
endif
if FBClean() then
call FBOffer(9,-1)
endif
if fbNext==10 then
call FBOffer(13,-1)
endif
if FunHits[0]+FunHits[1]>0 then
call FBOffer(14,-1)
endif
call FBOffer(8,-1)
call FBOffer(10,-1)
if FBPending!=0 then
set FBTarget=fbNext
set FBUsed[FBPending]=true
if FBPlayer>=0 then
set FBOther=FBPair[FBPlayer]
set FBLastKills=FunKills[FBPlayer]
endif
call FBMessage(0)
endif
endfunction

function FBWin takes nothing returns boolean
local integer fbP=FBPlayer
if FBPending==1 or FBPending==3 then
return FunLeaks[fbP]>0
elseif FBPending==2 then
return FunLeaks[fbP]==0
elseif FBPending==4 then
return FunTotal[fbP]>0 and FunAlive[fbP]==0
elseif FBPending==5 then
return FunDamage[fbP]>FunDamage[FBOther]
elseif FBPending==6 then
return FunDamage[fbP]>0. and FunDamage[fbP]>=2.*FunDamage[FBOther]
elseif FBPending==7 then
return FunLeaks[0]+FunLeaks[2]>FunLeaks[4]+FunLeaks[6]
elseif FBPending==8 then
return FunHits[0]+FunHits[1]>0
elseif FBPending==9 then
return FBClean()
elseif FBPending==10 then
set fbP=0
loop
exitwhen fbP>6
if FunTotal[fbP]>0 and FunAlive[fbP]==0 then
return true
endif
set fbP=fbP+2
endloop
elseif FBPending==11 then
return FunKills[fbP]>=2*FBLastKills
elseif FBPending==12 then
return FunAlive[fbP]*2>FunTotal[fbP]
elseif FBPending==13 then
return not FBClean()
elseif FBPending==14 then
return FunHits[0]>0 and FunHits[1]>0
elseif FBPending==15 then
return FBLeader(fbP)
endif
return false
endfunction

// Three independent windows. Skip the arena transitions and leave prize waves clear.
function FBStart takes nothing returns nothing
if FBWindow[0]==0 then
set FBWindow[0]=1+FunRand(3)
set FBWindow[1]=6+FunRand(4)
set FBWindow[2]=11+FunRand(3)+5*FunRand(2)
endif
if not FunOn or FBTarget!=FunWave then
call FBReset()
endif
endfunction

function FBEnd takes nothing returns nothing
local integer fbP=0
if FunWave<1 or FunWave>20 or FunWave<=FBLastEnd then
return
endif
set FBLastEnd=FunWave
loop
exitwhen fbP>6
if FunActive[fbP] then
call FBTally(fbP)
if FunAlive[fbP]*2>FunTotal[fbP] then
set FBHalf[fbP]=FBHalf[fbP]+1
else
set FBHalf[fbP]=0
endif
endif
set fbP=fbP+2
endloop
if FunOn and FBPending!=0 and FBTarget==FunWave and FBAllHere() then
if FBWin() then
call FBMessage(1)
else
call FBMessage(2)
endif
endif
call FBReset()
if FunOn then
if FunWave==5 or FunWave==15 then
call FBPrize()
elseif FBAllHere() and (FunWave==FBWindow[0] or FunWave==FBWindow[1] or FunWave==FBWindow[2]) then
call FBForecast()
endif
endif
endfunction
