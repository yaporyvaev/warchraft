globals
string array FATitle
string array FAFact
string array FARemark
boolean array FASeen
integer FAWins=0
integer FALastRound=0
integer FAId=0
integer FAOwner=0
integer FARank=0
integer FATies=0
boolean FAHidden=false
integer array FAPrevLeaks
integer array FAPrevFails
integer array FAPrevKills
integer array FAPrevStreak
boolean array FAPrevLost
string array FACaption
boolean array FAShown
integer FAFloatId=0
integer FAFloatPid=0
integer FAFloatTies=0
endglobals

function FACard takes integer keyFa,string titleFa,string factFa,string firstFa,string secondFa returns nothing
set FATitle[keyFa]=titleFa
set FAFact[keyFa]=factFa
set FARemark[2*keyFa]=firstFa
set FARemark[2*keyFa+1]=secondFa
endfunction

function FAInit takes nothing returns nothing
call FACard(1,"На зарплате","Армия выжила в полном составе. Убийств нет.","За выход платят, за результат не договаривались.","Все расписались в журнале и ушли.")
call FACard(2,"Один в поле","Линия чиста. В строю остался один боец.","На перекличке ответили хором.","Ему теперь и знамя нести, и в барабан бить.")
call FACard(3,"Сухая чистка","Все бойцы живы, ни одного прорыва.","После боя даже стирать нечего.","Верните бинты на склад.")
call FACard(4,"Лишний билетик","С линии прошёл ровно один противник.","Сказал, что он с оркестром.","Уверенно шёл. Видимо, свой.")
call FACard(5,"Групповая экскурсия","С линии прорвалось не меньше полусотни врагов.","Слева вы видите короля. Можно потрогать.","У кого синий флажок, за мной!")
call FACard(6,"Тактический слив","Линия пропустила врагов без единого убийства.","Хотели взять живыми. Всех.","Противника заманили. Ждём второй пункт плана.")
call FACard(7,"Последнее слово","Бойцов не осталось, прорывов тоже.","Победителей наградят по месту захоронения.","Линию сдали по акту. Пустую.")
call FACard(8,"До последнего","В бой шло минимум десять. Вернулся один.","На всех одна каска. Угадали, кому выдать.","Сейчас ему всё это хоронить.")
call FACard(9,"За одного битого","За волну больше ста убийств.","Кузнец сменил три точила.","Зарубки на топоре пошли вторым слоем.")
call FACard(10,"Пятилетка","Пять волн подряд без прорыва.","У короля заросла тропинка к аптечке.","Стражу уволили. Поставили табличку.")
call FACard(11,"Гостеприимство","Третья волна с прорывом подряд.","В замке уже держат гостевые тапки.","Дальше они сами. Дорогу знают.")
call FACard(12,"Перезагрузка","Чистая линия после серии прорывов.","Нашли вторую кнопку мыши.","Советник перестал орать. Помогло.")
call FACard(13,"Сглазили","Прорыв после пяти чистых волн или больше.","Ну кто сказал «изи»?","Успели выбить на щите «непобедимый».")
call FACard(14,"Батя в здании","Урона как минимум в пять раз больше, чем у напарника.","Второй игрок нужен был, чтобы создать лобби.","Кого в следующий раз берём на ручки?")
call FACard(15,"Семейный подряд","С напарником поровну убийств, у каждого не меньше десяти.","Маму слушались. Всё пополам.","Делили по-братски. На удивление честно.")
call FACard(16,"Субботник","Хотя бы вдвое больше убийств, чем у напарника, пока тот пропускал.","Подмёл и у соседей.","Сосед передаёт спасибо и ещё одну пачку.")
call FACard(17,"Локальная сеть","Своя линия чиста, у напарника не меньше двадцати прорывов.","Протяни руку. Он рядом сидит.","Проверь, у него монитор включён?")
call FACard(18,"Два сапога","Обе линии пропустили поровну.","И кто из вас у кого списывал?","Вместе тренировались. Видно.")
call FACard(19,"Пополам","Выжила ровно половина армии.","Чётные номера, шаг вперёд. Отлично, идите домой.","Вторую половину запишем в отпуск.")
call FACard(20,"Минус один","Из всей армии погиб ровно один боец.","Он за пивом. Мы его не ждём.","Отошёл на минутку. Минутка оказалась последней.")
call FACard(21,"Метроном","Две волны подряд одно и то же число убийств.","Норма есть норма.","Остальных добивать только за сверхурочные.")
call FACard(22,"День сурка","Вторую волну подряд с линии проходит столько же врагов.","Да это те же самые!","Господа, вы повтор смотрите?")
call FACard(23,"Работа над ошибками","После массового прорыва линия удержана.","На этот раз постройки поставили с нужной стороны.","Поразительный эффект от фразы «соберись, блять».")
call FACard(24,"Экспресс-доставка","Крупный засыл отправлен, своя линия удержана.","Курьер уже у двери. В замке погас свет.","Номер отправления выжжен на воротах.")
call FACard(25,"Размен","Крупный засыл отправлен, своя линия пропустила врагов.","По дороге встретились, поздоровались.","Им от нас, нам от них. С наступающим!")
call FACard(26,"Дружба закончилась","Особо крупная отправка за одну волну.","До игры вас было четверо друзей.","Победитель идёт за пивом. Проигравший меняет пароль от вайфая.")
call FACard(27,"Крепкий орешек","На десятой волне нет прорывов, выжило больше половины армии.","Подарки возвращены отправителю.","Ёлку оставляем до мая.")
call FACard(28,"Гринч, вернись","На десятой волне не осталось ни одного бойца.","Тут ещё гирлянду забыли забрать.","А можно в следующем году опять мандарины?")
call FACard(29,"Ветеран","Десятая чистая волна подряд.","Король забыл, как выглядит меч.","Наследник начал нервничать.")
call FACard(30,"Дедовщина","На поздней волне линия устояла силами пяти бойцов или меньше.","Новичков не брали. И так тесно.","За весь отряд расписался сержант.")
call FACard(31,"Держи моё пиво","Прорыв с линии, король выжил с помощью экстренного лечения.","Кружку держит лекарь.","В следующий раз сначала позови врача.")
call FACard(32,"Охрана отменяется","Прорыв с линии, король получил не меньше двадцати ударов.","Король попросил заменить вас дверью.","За вредность королю выдали молоко.")
call FACard(33,"Тыл работает","С линии ушло не меньше десяти врагов, до удара по королю дело не дошло.","Центр записал вас в должники.","Лекарь спрятал коньяк обратно.")
call FACard(34,"Много нас","Выставлено не меньше двадцати бойцов, линия удержана.","Пока всех пересчитали, бой кончился.","Сержант охрип на перекличке.")
call FACard(35,"Возвращенцы","После полного разгрома выжили все бойцы.","Смерть попросила выходной.","В этот раз сразу ушли с похорон.")
// Hidden encounters share the announcement slot. Only one can appear per match.
call FACard(36,"Костяной кубик","Шестая волна. Шесть убийств. Шесть прорывов.","А вот это уже зря.","Кто поставил алтарь вверх ногами?")
call FACard(37,"Карета подана","На двенадцатой волне уцелело ровно двенадцать бойцов из двенадцати.","Кучер просит вернуть мышей.","Через минуту всё это станет тыквой.")
call FACard(38,"Местный ответ","Семь бойцов на седьмой волне, выжил один, линия устояла.","Шестеро одного не ждали. А зря.","Самый маленький гном дожил до титров.")
call FACard(39,"Последний вагон","У обоих напарников по одному выжившему. Обе линии чисты.","Обнимитесь, мужики.","Сфоткайтесь. Остальные моргнули.")
call FACard(40,"Дыра в заборе","Третий прорыв подряд, с линии снова прошёл ровно один.","Проверьте калитку.","У него проездной, что ли?")
call FACard(41,"Сорок два","Дважды подряд ровно сорок два убийства.","Осталось вспомнить вопрос.","Полотенце выдают у выхода.")
set FACaption[1]="А где все?"
set FACaption[2]="Царапина."
set FACaption[3]="Я просто стоял."
set FACaption[4]="Нас что, весь гарнизон?"
set FACaption[5]="Я его почти догнал!"
set FACaption[6]="Вот это мы наваляли!"
set FACaption[7]="Дайте автограф на щите."
set FACaption[8]="Где мой выходной?"
set FACaption[9]="Носки в подарок, серьёзно?"
set FACaption[10]="На том свете обед."
set FACaption[11]="Закрыто на похороны."
set FACaption[12]="Выходите по одному!"
set FACaption[13]="Кто последний к лекарю?"
set FACaption[14]="Всё, я в домике."
set FACaption[15]="На этот раз повезло."
endfunction

// Reservoir sampling among qualifying player/card pairs of the best rank.
// Distribute ordinary reveals across the game, leaving space for the late waves.
function FAOffer takes integer keyFa,integer pidFa,integer rankFa,boolean matchFa returns nothing
if not matchFa or FASeen[keyFa] or rankFa<FARank then
return
endif
if keyFa>35 then
if FAHidden then
return
endif
elseif FAWins>=6 or FunWave<FAWins*3+1 then
return
endif
if rankFa>FARank then
set FATies=0
set FARank=rankFa
endif
set FATies=FATies+1
if FunRand(FATies)==0 then
set FAId=keyFa
set FAOwner=pidFa
endif
endfunction

function FACheck takes integer pidFa,integer mateFa,integer sideFa,boolean prevFa returns nothing
local integer mobFa=FunLeaks[pidFa]
local integer killsFa=FunKills[pidFa]
local integer liveFa=FunAlive[pidFa]
local integer armyFa=FunTotal[pidFa]
local integer sentFa=FunSent[pidFa]
local boolean cleanFa=mobFa==0
local boolean fullFa=armyFa==liveFa and armyFa>0
call FAOffer(1,pidFa,3,fullFa and killsFa==0)
call FAOffer(2,pidFa,2,armyFa>=3 and liveFa==1 and cleanFa)
call FAOffer(3,pidFa,1,fullFa and armyFa>=4 and cleanFa)
call FAOffer(4,pidFa,2,mobFa==1)
call FAOffer(5,pidFa,2,mobFa>=50)
call FAOffer(6,pidFa,3,killsFa==0 and not cleanFa)
call FAOffer(7,pidFa,3,armyFa>0 and liveFa==0 and cleanFa)
call FAOffer(8,pidFa,3,armyFa>=10 and liveFa==1)
call FAOffer(9,pidFa,1,killsFa>100)
call FAOffer(10,pidFa,2,FunStreak[pidFa]==5)
call FAOffer(11,pidFa,2,FunFails[pidFa]==3)
if prevFa then
call FAOffer(12,pidFa,2,cleanFa and FAPrevFails[pidFa]>=2)
call FAOffer(13,pidFa,3,not cleanFa and FAPrevStreak[pidFa]>=5)
call FAOffer(21,pidFa,2,killsFa>=10 and killsFa==FAPrevKills[pidFa])
call FAOffer(22,pidFa,2,mobFa>0 and mobFa==FAPrevLeaks[pidFa])
call FAOffer(23,pidFa,3,cleanFa and FAPrevLeaks[pidFa]>=20)
call FAOffer(35,pidFa,3,fullFa and FAPrevLost[pidFa])
call FAOffer(40,pidFa,4,FunFails[pidFa]==3 and mobFa==1 and FAPrevLeaks[pidFa]==1)
call FAOffer(41,pidFa,4,killsFa==42 and FAPrevKills[pidFa]==42)
endif
if FunActive[mateFa] then
call FAOffer(14,pidFa,2,FunDamage[mateFa]>0. and FunDamage[pidFa]>=5.*FunDamage[mateFa])
call FAOffer(15,pidFa,2,killsFa>=10 and FunKills[mateFa]==killsFa)
call FAOffer(16,pidFa,1,FunLeaks[mateFa]>0 and FunKills[mateFa]>0 and killsFa>=2*FunKills[mateFa])
call FAOffer(17,pidFa,1,cleanFa and FunLeaks[mateFa]>=20)
call FAOffer(18,pidFa,2,mobFa>0 and mobFa==FunLeaks[mateFa])
call FAOffer(39,pidFa,4,liveFa==1 and armyFa>=3 and cleanFa and FunAlive[mateFa]==1 and FunTotal[mateFa]>=3 and FunLeaks[mateFa]==0)
endif
call FAOffer(19,pidFa,1,armyFa>=4 and 2*liveFa==armyFa)
call FAOffer(20,pidFa,1,armyFa>=5 and liveFa==armyFa-1)
call FAOffer(24,pidFa,1,sentFa>=500 and cleanFa)
call FAOffer(25,pidFa,1,sentFa>=500 and not cleanFa)
call FAOffer(26,pidFa,3,sentFa>=1500)
call FAOffer(27,pidFa,3,FunWave==10 and cleanFa and 2*liveFa>armyFa)
call FAOffer(28,pidFa,3,FunWave==10 and armyFa>0 and liveFa==0)
call FAOffer(29,pidFa,3,FunStreak[pidFa]==10)
call FAOffer(30,pidFa,3,FunWave>=11 and armyFa>0 and armyFa<=5 and cleanFa)
call FAOffer(31,pidFa,3,not cleanFa and FunSaves[sideFa]>0)
call FAOffer(32,pidFa,2,not cleanFa and FunHits[sideFa]>=20)
call FAOffer(33,pidFa,2,mobFa>=10 and FunHits[sideFa]==0)
call FAOffer(34,pidFa,1,cleanFa and armyFa>=20)
call FAOffer(36,pidFa,4,FunWave==6 and killsFa==6 and mobFa==6)
call FAOffer(37,pidFa,4,FunWave==12 and armyFa==12 and fullFa)
call FAOffer(38,pidFa,4,FunWave==7 and armyFa==7 and liveFa==1 and cleanFa)
set FAPrevKills[pidFa]=killsFa
set FAPrevLeaks[pidFa]=mobFa
set FAPrevStreak[pidFa]=FunStreak[pidFa]
set FAPrevFails[pidFa]=FunFails[pidFa]
set FAPrevLost[pidFa]=armyFa>0 and liveFa==0
endfunction

// One 15% roll per lane with an eligible scene. Only one caption wins a tie.
function FAScene takes integer pidFa returns nothing
local integer keyFa=0
local integer liveFa=FunAlive[pidFa]
local integer armyFa=FunTotal[pidFa]
local integer mobFa=FunLeaks[pidFa]
local unit actorFa=FunSample[pidFa]
if armyFa>1 and liveFa==1 then
set keyFa=1
elseif actorFa!=null and GetUnitLifePercent(actorFa)<=5. then
set keyFa=2
elseif armyFa>0 and armyFa==liveFa and FunKills[pidFa]==0 then
set keyFa=3
elseif armyFa>=20 then
set keyFa=4
elseif mobFa==1 then
set keyFa=5
elseif FunKills[pidFa]>100 then
set keyFa=6
elseif FunStreak[pidFa]>=5 then
set keyFa=7
elseif FunFails[pidFa]>=2 then
set keyFa=8
elseif FunWave==10 then
set keyFa=9
elseif armyFa>=8 and liveFa==0 then
set keyFa=10
elseif armyFa>0 and liveFa==0 then
set keyFa=11
elseif mobFa>=10 then
set keyFa=12
elseif 2*liveFa<armyFa then
set keyFa=13
elseif liveFa==armyFa and armyFa>0 then
set keyFa=14
elseif mobFa==0 and liveFa>0 then
set keyFa=15
endif
if keyFa>0 and not FAShown[keyFa] and FunRand(100)<15 then
set FAFloatTies=FAFloatTies+1
if FunRand(FAFloatTies)==0 then
set FAFloatId=keyFa
set FAFloatPid=pidFa
endif
endif
set actorFa=null
endfunction

function FAEnd takes nothing returns nothing
local integer pidFa=0
local integer mateFa
local unit targetFa=null
local string labelFa="Достижение"
if not FunOn or FunWave<=FALastRound then
return
endif
set FAId=0
set FARank=0
set FAFloatId=0
set FAFloatTies=0
loop
exitwhen pidFa>6
if FunActive[pidFa] then
set mateFa=pidFa+2
if ModuloInteger(pidFa,4)==2 then
set mateFa=pidFa-2
endif
call FACheck(pidFa,mateFa,pidFa/4,FALastRound>0 and FunWave==FALastRound+1)
call FAScene(pidFa)
endif
set pidFa=pidFa+2
endloop
set FALastRound=FunWave
if FAFloatId>0 then
set targetFa=FunSample[FAFloatPid]
if targetFa==null or GetUnitTypeId(targetFa)==0 or GetWidgetLife(targetFa)<=.405 then
set targetFa=WC[FAFloatPid+1]
endif
if targetFa!=null and GetUnitTypeId(targetFa)!=0 then
set FAShown[FAFloatId]=true
call FunFloat(targetFa,"|cffb4e8ff"+FACaption[FAFloatId]+"|r")
endif
set targetFa=null
endif
if FAId>0 then
set FASeen[FAId]=true
if FAId>35 then
set FAHidden=true
set labelFa="Секрет раскрыт"
else
set FAWins=FAWins+1
endif
call FunAnnounce("|cffffcc00"+labelFa+"   «"+FATitle[FAId]+"»|r   "+FunName(FAOwner)+"\n"+FAFact[FAId]+"\n|cffbbbbbb"+FARemark[2*FAId+FunRand(2)]+"|r",7)
endif
endfunction
