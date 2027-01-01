"""Generate ExTD Next's orders, joint sends and the second row in barracks III."""
from pathlib import Path
import re

# ID, name, building icon, channel base order, description. The last three
# abilities share the panel but are free messages, independent of order limits.
ORDERS = [
    ('Фортификация', 'Defend', 'defend', 'Обычным бойцам обеих линий +2 брони.'),
    ('Натиск', 'BattleRoar', 'roar', 'Обычным бойцам команды +20% скорости атаки на 8 с с первого попадания союзного бойца.'),
    ('Второе дыхание', 'HealingWave', 'resurrection', 'Каждый обычный боец команды один раз лечится на 15% максимума здоровья, когда остаётся меньше половины HP. Не спасает от смертельного удара.'),
    ('Охота', 'Marksmanship', 'starfall', 'Обычным бойцам команды +20% урона обычных атак против боссов и чемпионов. Одна прибавка на цель.'),
    ('Магический прилив', 'ManaStone', 'tranquility', 'Обычным бойцам команды +3% максимальной маны в секунду, до 4 ед. в секунду.'),
    ('Последний рубеж', 'HumanArmorUpTwo', 'avatar', 'После первого полученного урона король один раз получает +6 брони и +30% скорости атаки на 10 с.'),
    ('Жажда крови', 'BloodLust', 'berserk', 'Засыл команды атакует на 18% быстрее, включая уже купленный. Призывы исключены.'),
    ('Несокрушимость', 'HealthStone', 'stomp', 'Засыл команды получает +15% HP с округлением до десятков, включая уже купленный. Призывы исключены.'),
    ('Цареубийцы', 'OrbOfCorruption', 'thunderclap', 'Засыл команды наносит вражескому королю на 25% больше урона обычными атаками. Призывы исключены.'),
    ('Засыл на ближайшую волну', 'SnazzyScrollGreen', 'windwalk', 'Первую'),
    ('Засыл через одну волну', 'SnazzyScroll', 'mirrorimage', 'Вторую'),
    ('Засыл через две волны', 'SnazzyScrollPurple', 'bladestorm', 'Третью'),
]
BUTTONS = ['ACZ' + k for k in '123456789ABC']
KEYS = 'QWERASDFZXCV'
# Internal passive item-stat abilities do not create extra command buttons.
PASSIVES = {
    'ACY1': ('AId1', 2, 'Фортификация'),
    'ACY2': ('AIsx', 0.20, 'Натиск'),
    'ACY6': ('AId1', 6, 'Последний рубеж · броня'),
    'ACY7': ('AIsx', 0.30, 'Последний рубеж · атака'),
    'ACY8': ('AIsx', 0.18, 'Жажда крови'),
    **{'ACX'+str(i): ('AIl1', 10 << i, 'Несокрушимость') for i in range(6)},
}
# ID, name, UI donor, icon, wood, income, level, HP, average damage,
# attack interval, range, tint, scale, special ability.
SENDS = [
    ('xCP1', 'Чумной стрелок', 'ndtb', 'PlagueCloud', 240, 9, 12, 550, 52, 1.3, 550, (135,230,130), 1.05,
     'Попадания по обычному бойцу уменьшают лечение, вампиризм и восстановление HP на 60% на 5 с. Повторное попадание обновляет срок. Щиты сохраняются.'),
    ('xCM1', 'Матка роя', 'nnwq', 'NerubianQueen', 320, 12, 16, 850, 78, 1.2, 130, (215,174,255), 0.92,
     'При гибели выпускает 3 жуков по 180 HP и 24 урона в секунду. Жуки не делятся и не дают наград.'),
    ('xCJ1', 'Прыгун', 'nfel', 'FelHound', 360, 14, 18, 840, 98, 0.85, 125, (255,178,134), 1.05,
     'В начале первой атаки прыгает к самому дальнему обычному стрелку своей линии в радиусе 750. Без оглушения. Один раз, до прорыва к королю.'),
    ('xCD1', 'Пожиратель маны', 'npfl', 'PurpleFelhound', 400, 15, 20, 1180, 100, 1.0, 150, (192,170,255), 1.15,
     'Каждые 5 с сжигает до 30% максимальной маны одного обычного бойца в 550 и наносит 75 урона заклинанием. Выбирает наибольший текущий запас.'),
]
BUG = ('xCB1', 'Жук роя', 'nspg', 'Spider', 0, 0, 1, 180, 24, 1.0, 90, (245,238,172), 0.62,
       'Призыв Матки роя. Без повторного деления и награды.')
HALL = 'xCC1'
SHOPS = {'h35D':'Ультра · закрыто', 'h45D':'Ультра · 1 + 4 специалиста', 'ha5D':'Ультра · 4 + 4 специалиста'}

def write(path, text):
    style = '\r\n' if b'\r\n' in path.read_bytes() else '\n'
    path.write_bytes(text.replace('\n',style).encode('utf-8'))

class Sheet:
    """Append sparse rows without rewriting legacy cells or changing their types."""
    def __init__(self, path):
        self.path = path
        self.text = path.read_text(encoding='utf-8')
        self.rows, self.fields = {}, {}
        self.last = int(re.search(r'^B;X\d+;Y(\d+)', self.text, re.M)[1])
        self.new = []
        for raw in self.text.splitlines():
            cell = re.fullmatch(r'C;X(\d+)(?:;Y(\d+))?;K(.*)', raw)
            if not cell:
                continue
            x, y, val = cell.groups()
            if y:
                cur = {}
                if y != '1':
                    self.rows[val.strip('"')] = cur
            if not self.rows:
                self.fields[val.strip('"')] = int(x)
            cur[int(x)] = val

    def field(self, ident, key):
        return self.rows[ident][self.fields[key]].strip('"')

    def add(self, ident, donor, **updates):
        assert ident not in self.rows, (self.path, ident)
        row = dict(self.rows[donor])
        row[1] = '"' + ident + '"'
        for key, value in updates.items():
            col = self.fields[key]
            if value is None:
                row.pop(col, None)
            else:
                row[col] = f'"{value}"' if isinstance(value, str) else str(value)
        self.rows[ident] = row
        self.last += 1
        for col, val in sorted(row.items()):
            y = f';Y{self.last}' if col == 1 else ''
            self.new.append(f'C;X{col}{y};K{val}')

    def save(self):
        body, tail = self.text.rsplit('\nE',1)
        body, n = re.subn(r'^(B;X\d+;Y)\d+', lambda m:m[1]+str(self.last), body, flags=re.M)
        assert n == 1
        write(self.path, body + '\n' + '\n'.join(self.new) + '\nE' + tail)

def update_objects(src):
    unitdir = src / 'Units'
    stats, weapons, ui, data, abilities, spells = [
        Sheet(unitdir/(f+'.slk')) for f in ('unitbalance','unitweapons','unitui','unitdata','unitabilities','abilitydata')
    ]
    textpath = unitdir / 'CampaignUnitStrings.txt'
    spellpath = unitdir / 'CampaignAbilityStrings.txt'
    texts, tips = textpath.read_text(encoding='utf-8'), spellpath.read_text(encoding='utf-8')
    # No pathing mask or selection ward on this non-buildable, preplaced service.
    stats.add(HALL, 'h35D', goldcost=0, collision=0.0)
    weapons.add(HALL, 'h35D', castbsw=0.0)
    ui.add(HALL, 'h35D', file=ui.field('ovln','file')+'.mdl', unitSound='VoodooLounge',
           name='custom_'+HALL, modelScale=0.75, scale=2.1)
    data.add(HALL, 'h35D', points=0, targType='structure', pathTex='_')
    abilities.add(HALL, 'h35D', abilList=','.join(['Avul']+BUTTONS))
    texts += r'''
[xCC1]
Art=ReplaceableTextures\CommandButtons\BTNCommand.blp
Name=Военный совет
Tip=Военный совет
Ubertip="Приказы на одну волну для всей команды. Один приказ на игрока. Разные приказы сочетаются. Цена растёт с номером волны. Дохода нет.|nПоследние три кнопки предлагают общий засыл без траты дерева."
'''
    for n, (name, art, order, desc) in enumerate(ORDERS):
        ident, key = BUTTONS[n], KEYS[n]
        spells.add(ident, 'A908', Cool1=0.0, DataF1=order)
        if n < 9:
            detail = desc + '|n|cff64e58bОдна волна. 40 + 20 × номер волны дерева. Без дохода.|r|nОдин приказ на игрока. Повтор запрещён. Цена перед подтверждением.'
        else:
            detail = desc + ' из трёх ближайших волн предложить для засыла. Заменяет прежний план команды. Дерево и приказ не расходуются.'
        tips += f'''
[{ident}]
Art=ReplaceableTextures\\CommandButtons\\BTN{art}.blp
Buttonpos={n%4},{n//4}
Hotkey={key}
Name={name}
Order=channel
Tip="{name} [|cffffcc00{key}|r]"
Ubertip="{detail}"
'''
    for ident,(donor,value,name) in PASSIVES.items():
        spells.add(ident, donor, DataA1=value, item=1)
        tips += f'\n[{ident}]\nName={name}\n'

    for shop,name in SHOPS.items():
        # Leave the top row byte-for-byte identical, including unavailable offers.
        actions = ','.join(s[0][:-1]+'0' if shop=='h35D' else s[0] for s in SENDS)
        pattern = r'(\['+shop+r'\]\n[^\[]*?\nName=)[^\n]*(\nSellunits=)([^\n]+)'
        texts, count = re.subn(pattern,lambda m:m[1]+name+m[2]+m[3]+','+actions,texts)
        assert count==1, shop

    for idx, item in enumerate(SENDS+[BUG]):
        ident,name,model,art,wood,income,level,hp,damage,interval,distance,tint,scale,description=item
        ranged = distance > 200
        donor = 'h051' if ranged else 'h057'
        for suffix in (['1','0'] if wood else ['1']):
            code = ident[:-1]+suffix
            live = wood and suffix=='1'
            stats.add(code, donor, lumbercost=wood, level=level, HP=hp, stockMax=1 if live else None,
                      stockRegen=8 if live else None, goldcost=0)
            data.add(code, donor, points=income)
            weapons.add(code, donor, rangeN1=distance, acquire=max(distance,500), cool1=interval,
                        dmgplus1=damage-5, dice1=1, sides1=9, dmgpt1=0.3)
            ui.add(code, donor, file=ui.field(model,'file')+'.mdl', unitSound=ui.field(model,'unitSound'),
                   name='custom_'+code, modelScale=scale, red=tint[0], green=tint[1], blue=tint[2])
            abilities.add(code, donor, auto='_', abilList='AA63' if wood else '_')
            texts += f'\n[{code}]\nArt=ReplaceableTextures\\CommandButtons\\BTN{art}.blp\nName={name}\n'
            if ranged:
                texts += r'''Missilearc=0.10
Missileart=Abilities\Weapons\Axe\AxeMissile.mdl
MissileHoming=1
Missilespeed=1100
'''
            extra = ''
            button = ''
            if wood:
                key = 'ASDF'[idx]
                texts += f'Buttonpos={idx},1\nHotkey={key}\nRequires=u00D\n'
                button = f' [|cffffcc00{key}|r]'
                extra = f'|n|cff64e58b+{income} дохода при начислении. Лимит 1 на игрока до следующего выхода засыла.|r'
                if not live:
                    extra += '|n|cffffcc00Закрыто. Открытие в III казарме с 360 дохода после её смены на 12-й волне. Перед 20-й продажа закрывается.|r'
            attack,armor = ('колющая','средняя') if ranged else ('обычная','тяжёлая')
            texts += f'Tip="{name}{button}"\nUbertip="{description}|n{hp} HP. Защита {armor}. Атака {attack} {damage-4}–{damage+4} каждые {interval} с, дальность {distance}.{extra}"\n'
    write(textpath, texts)
    write(spellpath, tips)
    for sheet in stats,weapons,ui,data,abilities,spells:
        sheet.save()

GLOBALS = """
integer array NCxSpell
string array NCxName
boolean array NCxChosen
boolean array NCxPaid
boolean array NCxSaleLock
integer array NCxPlan
integer array NCxPending
integer array NCxRound
dialog array NCxAsk
button array NCxAccept
real array NCxRush
real array NCxStand
integer array NCxHP
group array NCxSide
group NCxBruised=null
group NCxDrainers=null
group NCxUsed=null
group NCxWounded=null
group NCxHighlighted=null
real array NCxObserved
real array NCxBaseCap
real array NCxExpires
effect array NCxSpores
trigger NCxBroodTrigger=null
unit NCxMother=null
real NCxBurnAt=0.
integer NCxSteps=0
"""

def sale_function():
    # The lock lives outside the building and survives ReplaceUnitBJ_FIX.
    # This executes before PSE records counters or creates the unit in IK/RK.
    code = '''function NCxSale takes unit bought, player buyer returns boolean
local integer ncKind=GetUnitTypeId(bought)
local integer ncCost=0
local integer ncSlot=4*GetPlayerId(buyer)
'''
    for n,item in enumerate(SENDS):
        code += f"""{"if" if not n else "elseif"} ncKind=='{item[0]}' then
set ncCost={item[4]}
set ncSlot=ncSlot+{n}
"""
    return code+"""else
return true
endif
if NCxSaleLock[ncSlot] then
call SetPlayerState(buyer,PLAYER_STATE_RESOURCE_LUMBER,GetPlayerState(buyer,PLAYER_STATE_RESOURCE_LUMBER)+ncCost)
call DisplayTimedTextToPlayer(buyer,0.,0.,4.,"Этот специалист уже куплен. Дерево возвращено.")
return false
endif
set NCxSaleLock[ncSlot]=true
return true
endfunction
"""

def inject(j):
    def once(old,new):
        nonlocal j
        assert j.count(old)==1, (old,j.count(old))
        j = j.replace(old,new)
    once('\nendglobals\n',GLOBALS+'endglobals\n')
    # Add a fourth structure behind each row of barracks, with no pathing mask.
    for slot,x in zip(('M10','S10','X98','J10'),(-6524,-2176,2576,6949)):
        place=f"set {slot}=CreateUnit(RSE,'h35D',{x}.,4300.,270.)"
        side='West' if x<0 else 'East'
        canopy=f'call AddSpecialEffect("Winter\\\\{side}Wreaths.mdx",{x}.,4724.)'
        once(place, place+f"\ncall CreateUnit(RSE,'{HALL}',{x}.,4840.,270.)\n"+canopy)
    key="elseif id_1=='h15A' then"
    once(key,''.join(f"elseif id_1=='{s[0]}' then\nset result_1={s[4]}\n" for s in SENDS)+key)
    key='function PSE takes nothing returns nothing'
    once(key,sale_function()+key)
    key='call CreateBothIncomeTexttags(u2,RSE)'
    once(key,'''if not NCxSale(u2,RSE) then
call RemoveUnit(u2)
set u2=null
set RSE=null
return
endif
'''+key)
    # FWE also handles gold from leaks, king kills and bonus lumber. Bypass
    # every reward path for broodlings, while releasing all wave memberships.
    early = """if GetUnitTypeId(TriggerUnit)=='xCM1' then
set NCxMother=TriggerUnit
call TriggerExecute(NCxBroodTrigger)
set NCxMother=null
elseif GetUnitTypeId(TriggerUnit)=='xCB1' then
call GroupRemoveUnit(IG[GetUnitUserData(TriggerUnit)],TriggerUnit)
call GroupRemoveUnit(DG[GetUnitUserData(TriggerUnit)],TriggerUnit)
call GroupRemoveUnit(XA,TriggerUnit)
call GroupRemoveUnit(NI,TriggerUnit)
call GroupRemoveUnit(MA[1],TriggerUnit)
call GroupRemoveUnit(MA[2],TriggerUnit)
call RemoveUnit(TriggerUnit)
set TriggerUnit=null
set KillingUnit=null
return
endif
"""
    offset=j.index('local integer Nagrada=0',j.index('function FWE takes'))
    next_stmt=re.search(r'^(?!local |\s*//|\s*$)',j[offset:],re.M)
    offset+=next_stmt.start()
    j=j[:offset]+early+j[offset:]
    actions=Path(__file__).with_name('council.j').read_text(encoding='utf-8')
    setup=''
    for i, (name,*_) in enumerate(ORDERS,1):
        setup+=f"set NCxSpell[{i}]='{BUTTONS[i-1]}'\nset NCxName[{i}]=\"{name}\"\n"
    for i in range(6):
        setup+=f"set NCxHP[{i}]='ACX{i}'\n"
    actions=actions.replace('// NCxCONFIG\n',setup)
    main='function main takes nothing returns nothing'
    once(main,actions.rstrip()+'\n'+main)
    offset=j.index('\nendfunction',j.index(main))
    return j[:offset]+'\ncall NCxInit()'+j[offset:]

def apply(src):
    src=Path(src)
    path=src/'scripts'/'war3map.j'
    j=inject(path.read_text(encoding='utf-8'))
    update_objects(src)
    write(path,j)

def verify(src):
    """Check the rendered tables, independent of atlas parsing and MPQ packing."""
    directory = Path(src)/'Units'
    stats, weapons, data, abilities, spells = [
        Sheet(directory/(f+'.slk')) for f in ('unitbalance','unitweapons','unitdata','unitabilities','abilitydata')
    ]
    script = (Path(src)/'scripts/war3map.j').read_text(encoding='utf-8')
    tables = {}
    for filename in ['CampaignUnitStrings.txt','CampaignAbilityStrings.txt']:
        for line in (directory/filename).read_text(encoding='utf-8').splitlines():
            if line.startswith('['):
                row = tables.setdefault(line.strip('[]'),{})
            elif '=' in line:
                key, value = line.split('=',1)
                row[key.lower()] = value.strip('"')
    assert script.count("CreateUnit(RSE,'xCC1'")==4
    assert len(set(KEYS))==len(BUTTONS)==12
    assert abilities.field(HALL,'abilList').split(',') == ['Avul',*BUTTONS]
    assert len({spells.field(k,'DataF1') for k in BUTTONS})==12
    for i,button in enumerate(BUTTONS):
        row=tables[button]
        assert row['buttonpos']==f'{i%4},{i//4}' and row['hotkey']==KEYS[i]
        assert spells.field(button,'code')=='ANcl' and spells.field(button,'DataC1')=='1'
        assert spells.field(button,'DataF1')==ORDERS[i][2]
        assert f"set NCxSpell[{i+1}]='{button}'" in script
    for code,(donor,value,_) in PASSIVES.items():
        assert spells.field(code,'code')==spells.field(donor,'code')
        assert float(spells.field(code,'DataA1'))==value
    for shop in SHOPS:
        offered=tables[shop]['sellunits'].split(',')
        assert len(set(offered))==len(offered)==8
        assert offered[4:]==[spec[0][:-1]+'0' if shop=='h35D' else spec[0] for spec in SENDS]
    for i,item in enumerate(SENDS):
        code=item[0]
        off=code[:-1]+'0'
        assert stats.fields['stockMax'] not in stats.rows[off]
        assert stats.field(code,'stockMax')=='1'
        assert stats.field(code,'stockRegen')=='8'
        assert stats.field(code,'type')=='sapper,summoned'
        assert abilities.field(code,'abilList')=='AA63'
        assert data.field(code,'points')==str(item[5])
        assert stats.field(code,'level')==str(item[6])
        assert stats.field(code,'lumbercost')==str(item[4])
        assert stats.field(code,'HP')==str(item[7])
        assert int(weapons.field(code,'dmgplus1'))+5==item[8]
        assert float(weapons.field(code,'cool1'))==item[9]
        assert int(weapons.field(code,'rangeN1'))==item[10]
        assert f"id_1=='{code}' then\nset result_1={item[4]}\n" in script
        for button in (code,off):
            assert tables[button]['buttonpos']==f'{i},1'
            assert tables[button]['hotkey']=='ASDF'[i]
            assert tables[button]['requires']=='u00D'
    assert data.field(BUG[0],'points')=='0' and abilities.field(BUG[0],'abilList')=='_'
    assert "if not NCxSale(u2,RSE) then" in script
    assert script.index("if not NCxSale(u2,RSE) then")<script.index("call CreateBothIncomeTexttags(u2,RSE)")
    assert script.count("call NCxInit()")==1
    print('Council verified: four buildings, nine orders, three signals, four reinforcements, four disabled copies.')
