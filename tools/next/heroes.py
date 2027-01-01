"""Generate Next's ten altar branches on a staged copy of the classic map."""
from pathlib import Path
import re

# Branch order matches h996.Upgrade. Source YE identifiers are case-sensitive.
BRANCHES = [
    ('Тёмная лучница', 'Сильные одиночные цели', 'h0DY h0DZ h0E0', 'h0EH h0EG h0EF',
     'Метка тьмы', 'A0CK', 900,
     ['−3 брони', '−5 брони', '−7 брони'],
     'Раз в 4 с на 6 с. Сначала чемпион, затем босс, затем цель с наибольшим HP. До двух меток. Повторная метка на одной цели не складывается. Лучница атакует цель сама.',
     ('Сковывающая стрела', 'A0HO', 'Отмеченный враг наносит обычными атаками на 12% меньше урона (на III уровне на 18%). После гибели последней цели можно сразу поставить новую метку.'),
     ('Тьма', 'A74T', 'В радиусе 400 вокруг метки враги промахиваются с шансом 35% на 5 с, боссы и чемпионы на 2 с. Раз в 12 с.')),
    ('Жрица Луны', 'Стрелки с дальностью от 500', 'h0FK h0EL h0FC', 'h0FM h0FN h0FO',
     'Аура меткости', 'A0DV', 900,
     ['+10% урона', '+16% урона', '+22% урона'],
     'Бойцы с дальностью от 500. Бонус к базовому урону основной цели. Без отскоков, дополнительных стрел, атак по площади и заклинаний.',
     ('Огненная стрела', 'A13L', 'Первое попадание и далее раз в 2 с наносит одной цели ещё 600 урона. Без расхода маны.'),
     ('Звездопад', 'A73T', 'Два импульса с интервалом 1,5 с. За импульс по 200 урона максимум 8 врагам в радиусе 800. Раз в 12 с.')),
    ('Король гор', 'Пехота и стрелки', 'h0EQ h0HO h0HP', 'h0HY h0HZ h0I0',
     'Аура командования', 'A0G1', 900,
     ['+1 брони / +6% урона', '+2 брони / +10% урона', '+3 брони / +15% урона'],
     'Броня бойцам ближнего боя, бонус к базовому урону стрелкам. Каждый получает свой эффект независимо от состава армии.',
     ('Аватар', 'A19E', 'На 15 с +1000 HP, +25 брони, +200 урона. Перезарядка 25 с.'),
     ('Удар грома', 'A80T', '150 урона в радиусе 600, −25% скорости атак и движения на 4 с, боссам и чемпионам на 2 с. Раз в 12 с, 10 маны.')),
    ('Таурен', 'Бойцы ближнего боя', 'h0EO h0I9 h0IA', 'h0IJ h0IM h0IN',
     'Аура выносливости', 'A0GQ', 600,
     ['+5% скорости атак', '+7% скорости атак', '+10% скорости атак'],
     'Только бойцам ближнего боя. Стрелки и герой бонус не получают.',
     ('Смертельный удар', 'A2A7', 'Критический удар с шансом 40% наносит десятикратный урон.'),
     ('Топот', 'A83T', 'При собственной атаке оглушает врагов на земле и в воздухе в радиусе 450 на 2 с, боссов и чемпионов на 0,5 с. Иммунитет к повторному топоту на 6 с с начала оглушения. Раз в 12 с, 10 маны.')),
    ('Повелитель ужаса', 'Атакующие ближники', 'h0GI h0GS h0GJ', 'h0H0 h0GT h0GZ',
     'Аура вампиризма', 'A0F2', 800,
     ['12% вампиризма', '20% вампиризма', '28% вампиризма'],
     'Лечит от фактического урона ближних атак, до 5% максимального HP в секунду. Из личного вампиризма и ауры действует сильнейший.',
     ('Уклонение', 'A28X', 'У героя 50% шанс уклониться от атаки.'),
     ('Инфернал', 'A79T', 'На 15 с раз в 20 с. В радиусе 300 наносит 150 урона, оглушает на 1 с, боссов и чемпионов на 0,25 с. 20 маны.')),
    ('Паладин', 'Дорогие танки', 'h0EK h0IU h0IV', 'h0J6 h0J7 h0J8',
     'Аура преданности', 'A0HG', 800,
     ['+2 брони', '+3 брони', '+4 брони'],
     'Повышает броню обычных бойцов обеих линий.',
     ('Святое исцеление', 'A0H2', 'Самому раненому бойцу в радиусе 600 при HP ниже половины восстанавливает 20% максимума, до 900. Раз в 5 с, 6 маны.'),
     ('Щит праведника', 'A81T', 'Первым трём разным бойцам за волну в радиусе 600 при HP до 35% включительно. До исцеления даёт щит на 20% максимального HP, до 800, на 5 с. Смертельный удар не отменяет. Щиты не суммируются.')),
    ('Рыцарь смерти', 'Призыватели', 'h0DE h0DD h0DA', 'h0DF h0DG h0DC',
     'Аура нечестивости', 'A0C1', 800,
     ['+6 HP/с, призывам +10% урона', '+12 HP/с, призывам +20% урона', '+18 HP/с, призывам +30% урона'],
     'Восстановление HP бойцам и призывам. Дополнительный урон только призывам. Без ускорения движения.',
     ('Смертельный яд', 'A0HI', '200 урона в секунду на 30 с. Повторный удар обновляет время. Замедление на 30%, пока рядом с целью в радиусе 300 есть союзный призыв, и 1 с после ухода.'),
     ('Ходячие мертвецы', 'A65J', 'Раз за волну через 1 с после гибели третьего бойца в радиусе 800 поднимает до 6 бойцов с 50% HP на 8 с. Получают бонус призывов. Без особых умений, дополнительных наград и повторных воскрешений.')),
    ('Хранитель рощи', 'Много бойцов в первом ряду', 'h0EJ h0FB h0F8', 'h0ES h0ET h0ER',
     'Аура шипов', 'A0D6', 800,
     ['Возврат 20% урона', 'Возврат 35% урона', 'Возврат 50% урона'],
     'Возвращает часть полученного урона от ближних атак. Без повторного отражения и вампиризма. Действует на энтов.',
     ('Сила природы', 'AA4T', 'Призывает энта с шипами при первой атаке и далее раз в 15 с. До двух живых энтов на героя.'),
     ('Покой', 'AA2T', 'Если в радиусе 800 у четырёх бойцов меньше 70% HP, до восьми самых раненых бойцов получают по 50 HP/с в течение 8 с. Раз за волну.')),
    ('Архимаг', 'Частые заклинания', 'h0G5 h0G4 h0G3', 'h0GH h0GF h0GE',
     'Аура чародейства', 'A0EA', 800,
     ['+3% маны/с, до 6', '+5% маны/с, до 10', '+7% маны/с, до 14'],
     'Восстанавливает долю максимальной маны в секунду. Предел действует на каждого бойца.',
     ('Элементаль', 'AA3T', 'При первой атаке и раз в 20 с призывает элементаля и даёт до 6 ближайшим бойцам с потраченной маной в радиусе 800 по 15% максимума, до 20 каждому.'),
     ('Снежная буря', 'A68T', 'Раз в 10 с наносит 160 урона в радиусе 600 вокруг цели. Сразу даёт бойцам в радиусе 800 от героя по 10% максимальной маны, до 15 каждому.')),
    ('Медуза', 'Урон по площади', 'h0H6 h0FD h0FE', 'h0HJ h0FP h0FQ',
     'Аура замедления', 'A0FF', 900,
     ['−15% движения, −3% атак', '−25% движения, −6% атак', '−35% движения, −9% атак'],
     'Замедляет врагов. Для движения действует сильнейшее замедление. Боссы и чемпионы теряют до 20% скорости движения.',
     ('Водяной щит', 'A0HP', 'Бойцу на передовой под атакой в радиусе 800 даёт +6 брони на 8 с. Один щит от героя. Перезарядка 8 с.'),
     ('Гроза', 'A75T', 'Три удара по 95 урона в радиусе 400 от первой цели. Замедление движения до 60% на 4 с вместо ауры, боссам и чемпионам до 20%. Раз в 12 с.')),
]

AUROS = {}
for branch, (name, role, towers, fighters, title, art, radius, texts, note, second, third) in enumerate(BRANCHES):
    for rank, text in enumerate(texts, 1):
        AUROS[f'XH{3*branch+rank:02}'] = dict(level=rank, radius=radius, text=text, hero=name, title=title, description=note)


def write(p, data):
    p.write_bytes(data.replace('\n','\r\n').encode('utf-8'))


def raw(value):
    return f'"{value}"' if isinstance(value, str) else str(value)


class Table:
    """Retain unrelated rows byte for byte, including sparse cells."""
    def __init__(self, base, name):
        self.path = base / (name + '.slk')
        self.text = self.path.read_text(encoding='utf-8')
        self.rows = {k: (int(y), tail) for y,k,tail in re.findall(
            r'(?m)^C;X1;Y(\d+);K"([^"]+)"\n((?:C;X(?!1;Y)[^\n]*\n)*)', self.text)}
        self.fields = {v: int(x) for x,v in re.findall(r'(?m)^C;X(\d+);K"([^"\n]+)"', next(iter(self.rows.values()))[1])}
        self.n = max(row for row,_ in self.rows.values())
        self.new = []
        self.replace = {}

    def row(self,key):
        return {int(x):v for x,v in re.findall(r'(?m)^C;X(\d+);K(.*)',self.rows[key][1])}

    def assign(self, key, src, **kw):
        fields = self.row(src)
        for k,v in kw.items():
            col=self.fields[k]
            if v is None:
                fields.pop(col,None)
            else:
                fields[col]=raw(v)
        tail=''.join(f'C;X{x};K{v}\n' for x,v in sorted(fields.items()))
        if key == src:
            self.replace[key]=tail
        else:
            assert key not in self.rows,key
            self.n+=1
            self.new.append(f'C;X1;Y{self.n};K"{key}"\n'+tail)

    def commit(self):
        def patch(m):
            return m[1]+self.replace[m[2]] if m[2] in self.replace else m[0]
        s=re.sub(r'(?m)^(C;X1;Y\d+;K"([^"]+)"\n)(?:C;X(?!1;Y)[^\n]*\n)*',patch,self.text)
        if self.new:
            s=re.sub(r'(?m)^(B;X\d+;Y)\d+',lambda m:m[1]+str(self.n),s)
            assert '\nE' in s
            pos=s.rindex('\nE')+1
            s=s[:pos]+''.join(self.new)+s[pos:]
        write(self.path,s)


def sections(text):
    return {m[1]:dict(line.split('=',1) for line in m[2].splitlines() if '=' in line)
            for m in re.finditer(r'(?m)^\[(\w+)\]\n((?:[^\[\n][^\n]*\n)*)',text)}


def unit_text(text,updates,extra):
    def edit(m):
        key=m[1]
        if key not in updates:
            return m[0]
        changes=updates.pop(key)
        body=m[2]
        for field,value in changes.items():
            line=field+'='+value+'\n'
            if re.search('(?m)^'+field+'=',body):
                body=re.sub('(?m)^'+field+'=.*\n',lambda _:line,body)
            else:
                body+=line
        return '['+key+']\n'+body
    text=re.sub(r'(?m)^\[(\w+)\]\n((?:[^\[\n][^\n]*\n)*)',edit,text)
    assert not updates,updates.keys()
    return text.rstrip()+'\n\n'+'\n'.join(extra)


def patch_classic(j):
    # Disable only replaced handlers. The attack events for skins and native Avatar stay intact.
    for start,end in [
        ('// Trigger: Hero Archmage\n','// Скин Медива'),
        ("if (GetUnitTypeId(u2) == 'h0ET' or GetUnitTypeId(u2) == 'h0ER')", '// Skin'),
        ('// Trigger: Hero Priestess of the Moon\n','// Trigger: Hero Priestess of the Moon skin 1'),
        ('// Trigger: Hero Medusa\n','// Trigger: Hero Medusa Skin'),
        ('// Trigger: Hero Death Knight\n','// Trigger: Hero Death Knight Skin'),
        ('// Trigger: Hero Mountain King\n',"if GetUnitTypeId(u2) == 'h0I0' or GetUnitTypeId(u2) == 'h0HZ'"),
        ('// Trigger: Hero Tauren Chieftain\n','// Trigger: Cavalier')]:
        cut=j.index(start)
        j=j[:cut]+j[j.index(end,cut):]
    a=j.index('function Unit_Attacked_function ')
    b=j.index('\nendfunction',a)
    block=j[a:b]
    for code in ('h0EG','h0EF','h0ER','h0GZ','h0J8'):
        block=block.replace("GetUnitTypeId(u2) == '"+code+"' or ",'')
    j=j[:a]+block+j[b:]
    # Frenzy Ghoul and the pre-existing corpse delay observe Unholy Aura.
    # Use the same live indicator used to show Next aura icons.
    j=j.replace("UnitHasBuffBJ(u1, 'BUa1') == true", "(UnitHasBuffBJ(u1, 'BUa1') == true or GetUnitAbilityLevel(u1,'XH71')>0)")
    return j.replace("UnitHasBuffBJ(GetKillingUnitBJ(), 'BUa1') == true then",
                     "UnitHasBuffBJ(GetKillingUnitBJ(), 'BUa1') == true or GetUnitAbilityLevel(GetKillingUnitBJ(),'XH69')+GetUnitAbilityLevel(GetKillingUnitBJ(),'XH70')+GetUnitAbilityLevel(GetKillingUnitBJ(),'XH71')>0 then")


def roster(j,units,tables,defs):
    # Reanimated units use fresh IDs, so on-attack, death and income triggers
    # keyed to the old type cannot fire. The original units are not edited.
    def decode(s):
        return bytes.fromhex(s[1:]).decode() if s.startswith('$') else s.strip("'")
    pairs={decode(x):decode(y) for y,x in re.findall(
        r"set YE\[EE\]\s*=\s*(\$\w{8}|'\w{4}')[^\n]*\nset WE\[EE\]\s*=\s*(\$\w{8}|'\w{4}')",j)}
    bases={decode(x) for x in re.findall(r"(?m)^set [MQSTUW]B\[EE\]\s*=\s*(\$\w{8}|'\w{4}')",j)}
    pool=set()
    while bases:
        base=bases.pop()
        if base not in pool:
            pool.add(base)
            bases.update(x for x in units.get(base,{}).get('Upgrade','').split(',') if x in pairs)
    for branch in BRANCHES:
        for x,y in zip(branch[2].split(),branch[3].split()):
            assert pairs[x]==y,(x,pairs[x],y)
    forms=sorted({pairs[x] for x in pool if x in pairs})
    assert len(forms)>=210,len(forms)
    alphabet='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    extra=[]
    for number,base in enumerate(forms):
        code='xR'+alphabet[number//36]+alphabet[number%36]
        assert code not in units
        settings={'unitui':dict(name='custom_'+code),'unitabilities':dict(abilList='_',auto='_',heroAbilList='_'),
                  'unitbalance':dict(type='giant,summoned',bountyplus=0,bountydice=0,bountysides=0),
                  'unitdata':dict(points=0,deathType=0)}
        for name,table in tables.items():
            table.assign(code,base,**settings.get(name,{}))
        vals=units[base]
        extra.append(f'[{code}]\nName=Воскрешённый боец\n'+''.join(
            k+'='+v+'\n' for k,v in vals.items() if k.lower() in ('art','specialart') or k.lower().startswith('missile')))
        defs.append(f"call SaveInteger(NHxCfg,'dead','{base}','{code}')")
        weapon=tables['unitweapons']
        if float(weapon.row(base).get(weapon.fields['rangeN1'],'0'))>=500:
            defs.append(f"call SaveBoolean(NHxCfg,'long','{base}',true)")
    return extra


def apply(src):
    unitdir = Path(src) / 'Units'
    jpath = src / 'scripts/war3map.j'
    j = patch_classic(jpath.read_text(encoding='utf-8'))
    tables={x:Table(unitdir,x) for x in ('unitbalance','unitweapons','unitdata','unitui','unitabilities')}
    ab = Table(unitdir,'abilitydata')
    buffs = Table(unitdir,'abilitybuffdata')
    bpath = unitdir/'CommonAbilityStrings.txt'
    labels = []
    names = unitdir/'CampaignUnitStrings.txt'
    tips = unitdir/'CampaignAbilityStrings.txt'
    old_units=names.read_text(encoding='utf-8')
    old_tips=tips.read_text(encoding='utf-8')
    units=sections(old_units)
    abilities=sections(old_tips)
    changes={}
    bodies=[]
    init=[]
    inherited={'A19E','A28X','A2A7'}
    bonus={
        'XHP1':('AId1',2),'XHP2':('AId1',3),'XHP3':('AId1',4),
        'XHK1':('AId1',1),'XHK2':('AId1',2),'XHK3':('AId1',3),
        'XHW1':('AId1',6),
        'XHD1':('AId1',-3),'XHD2':('AId1',-5),'XHD3':('AId1',-7),
        'XHT1':('AIs2',0.05),'XHT2':('AIs2',0.07),'XHT3':('AIs2',0.1),
        'XHM1':('AIs2',-0.03),'XHM2':('AIs2',-0.06),'XHM3':('AIs2',-0.09),
        'XHC1':('AIs2',-0.25),'XHY1':('AIs2',-0.30),
    }
    for key,(parent,value) in bonus.items():
        ab.assign(key,parent,DataA1=value)
    for k,duration in enumerate([2.0,0.5,1.0,0.25]):
        key='XHS'+str(k)
        ab.assign(key,'A22I',targs1='air,ground,enemy',DataA1=0.0,Cost1=0,
                  Rng1=1600.0,Dur1=duration,HeroDur1=duration,Cool1=0.0)
        bodies.append(f'[{key}]\nName=Оглушение\nMissileart=,\nMissilespeed=0\n')

    def icon(code,base,title,description,column):
        ab.assign(code,'A0FF')
        art=abilities[base]['Art']
        if base=='A0FF':
            art=r'ReplaceableTextures\CommandButtons\BTNMonsoon.blp'
        if base=='A75T':
            art=r'ReplaceableTextures\CommandButtons\BTNChainLightning.blp'
        bodies.append(f'[{code}]\nArt={art}\nButtonpos={column},2\nName={title}\nTip=|cffffcc00{title}|r\nUbertip="{description}"\n')
        return code

    for idx,(name,role,towers,fighters,title,art,radius,texts,note,second,third) in enumerate(BRANCHES):
        extras=[]
        for column,(label,base,content) in enumerate((second,third),1):
            extras.append(base if base in inherited else icon(f'XH{30+2*idx+column:02}',base,label,content,column))
        for rank,(we,ye) in enumerate(zip(towers.split(),fighters.split()),1):
            key=f'XH{idx*3+rank:02}'
            short=texts[rank-1]
            detail=short+'. Радиус '+str(radius)+'. '+note
            if idx not in (0,9):
                detail+=' Бойцы обеих линий. Действует сильнейшая одинаковая аура.'
            elif idx==9:
                detail+=' Одинаковые ауры не складываются.'
            icon(key,art,title+' '+('I','II','III')[rank-1],detail,0)
            # A02F is the map's self-only, zero-value icon carrier. It must
            # never grant a second numeric bonus or leak to adjacent units.
            badge=f'XH{50+3*idx+rank:02}'
            buff=f'BH{3*idx+rank:02}'
            ab.assign(badge,'A02F',BuffID1=buff)
            buffs.assign(buff,'B00W')
            init.append(f"set NHxBadge[{(idx+1)*4+rank}]='{badge}'")
            init.append(f"set NHxStatus[{(idx+1)*4+rank}]='{buff}'")
            bodies.append(f'[{badge}]\nArt=,\nName={title}\n')
            artpath=abilities[art]['Art'] if idx!=9 else r'ReplaceableTextures\CommandButtons\BTNMonsoon.blp'
            labels.append(f'[{buff}]\nBuffart={artpath}\nBufftip={title} {rank}\nBuffubertip="{detail}"\n')
            ids=','.join([key]+extras[:rank-1])
            for obj in [we,ye]:
                tables['unitabilities'].assign(obj,obj,auto='_',abilList=ids)
            init.append(f"call SaveInteger(NHxCfg,'kind','{ye}',{idx+1})")
            init.append(f"call SaveInteger(NHxCfg,'rank','{ye}',{rank})")
            w=tables['unitweapons']
            b=tables['unitbalance']
            stats=w.row(ye)
            def value(field):
                return float(stats[w.fields[field]])
            low=int(value('dmgplus1')+value('dice1'))
            high=int(value('dmgplus1')+value('dice1')*value('sides1'))
            health=b.row(ye)[b.fields['HP']]
            ident=name+' - [|cffffcc00'+('I','II','III')[rank-1]+'|r]'
            lines=[role,short+f'. Радиус {radius}.']
            if rank==1:
                lines+=['Далее · '+second[0]+' → '+third[0]]
            elif rank==2:
                lines+=[second[0]+' · Далее '+third[0]]
            else:
                lines+=[second[0]+' · '+third[0]]
            lines += [f"{health} HP · Броня {b.row(ye)[b.fields['def']]} · Дальность {value('rangeN1'):g}",
                      f"Атака {low}–{high} / {value('cool1'):g} с"]
            description='"'+'|n'.join(lines)+'"'
            changes[we]=dict(Name=ident,Tip='|cffffcc00'+units[we]['Hotkey']+'|r · '+ident,Ubertip=description)
            changes[ye]=dict(Name=ident,Ubertip=description)
    summons=roster(j,units,tables,init)
    for table in [ab,buffs,*tables.values()]:
        table.commit()
    write(names,unit_text(old_units,changes,summons))
    write(tips,old_tips.rstrip()+'\n\n'+'\n'.join(bodies))
    write(bpath,bpath.read_text(encoding="utf-8").rstrip()+'\n\n'+'\n'.join(labels))
    script=Path(__file__).with_suffix('.j').read_text(encoding='utf-8')
    globs,functions=script.split('//NHx functions')
    functions=functions.replace('//NHx config','\n'.join(init))
    assert j.count('\nendglobals')==1
    j=j.replace('\nendglobals','\n'+globs+'\nendglobals',1)
    main=j.index('function main takes nothing returns nothing')
    final=j.index('\nendfunction',main)
    j=j[:main]+functions+'\n'+j[main:final]+'\ncall NHxInit()'+j[final:]
    write(jpath,j)
