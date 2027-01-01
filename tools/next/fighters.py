"""Generate Next towers, battle forms, script hooks and localized tooltips.

Run on a disposable staging directory after copying Classic, before packing.
"""
import re
from pathlib import Path
from typing import NamedTuple


class Unit(NamedTuple):
    i: int
    title: str
    tower: str
    unit: str
    parent: str
    gold: int
    total: int
    hp: int
    armor: int
    defense: str
    attack: str
    low: int
    high: int
    speed: float
    reach: int
    icon: str
    model: str
    scale: float
    ability: str
    tip: str

    @property
    def we(self): return 'xF%02d' % self.i

    @property
    def ye(self): return 'xF%02d' % (20+self.i)

    @property
    def aid(self): return 'AF%02d' % self.i


UNITS = (
    Unit(1,'Древо возрождения','h01D','h02Y','h01C',120,140,1000,3,'large','normal',60,70,1,120,
         'Treant','nightelf/Ent',1.45,'Молодая поросль',
         'При гибели оставляет двух саженцев на 12 с. У каждого 260 HP и 30 урона в секунду. Без корней. Воскрешённые деревья и иллюзии саженцев не создают.'),
    Unit(2,'Снайпер','h09M','h09G','h09W',130,180,550,3,'small','pierce',100,110,.75,625,
         'Rifleman','human/Rifleman',1.12,'Прицельный выстрел',
         'В радиусе 625 выбирает сначала чемпиона, затем босса. По ним +60% базового урона за выстрел. Атакует одну цель.'),
    Unit(3,'Знаменосец','h00Z','h02A','h00P',190,300,1250,3,'medium','normal',95,105,1,240,
         'TheCaptain','human/TheCaptain',1.15,'Сигнал к атаке',
         'Вместо ауры капитана при первом попадании даёт своим обычным бойцам +30% скорости атаки на 8 с. Один сигнал за волну на игрока при любом числе знамён.'),
    Unit(4,'Хранитель печати','h09S','h09Z','h09R',120,220,800,3,'small','magic',100,110,.75,550,
         'DruidOfTheTalon','nightelf/DruidoftheTalon',1.06,'Оберег',
         'Вместо лечения даёт щит на 400 урона на 5 с. Выбирает своего бойца без щита с наименьшей долей HP ниже 75% в радиусе 700. Цена 10 маны, перезарядка 6 с.'),
    Unit(5,'Бомбардир','h0C8','h0C7','h0C5',200,320,1300,3,'medium','pierce',155,175,1,600,
         'FlyingMachine','human/Gyrocopter',1.2,'Огненная бомба',
         'При первом попадании и затем раз в 4 с наносит ещё 150 урона заклинанием максимум пяти врагам в радиусе 220 от цели, включая её. Без яда.'),
    Unit(6,'Зеркальный скарабей','h23O','hA99','h11M',470,820,4100,8,'large','chaos',285,315,1,150,
         'CarrionScarabs','undead/scarab',1.85,'Зеркальный панцирь',
         'Прямые дальние атаки наносят на 45% меньше урона. Возвращает стрелку половину полученного урона. Заклинания, отскоки, периодический и ближний урон не отражает.'),
    Unit(7,'Сапёр','h09W','h02Y','',50,50,245,3,'small','normal',15,21,1,100,
         'GoblinSapper','creeps/GoblinSapper',.84,'Подрыв',
         'При гибели наносит 85 урона заклинанием в радиусе 200 максимум пяти врагам. Улучшение до Минёра добавляет отложенные взрывы.'),
    Unit(8,'Минёр','h09M','h02Y','xF07',130,180,805,3,'medium','normal',56,68,1,100,
         'ClockWerkGoblin','creeps/HeroTinkerRobot',1.22,'Минное поле',
         'При гибели взрыв на 240 урона в радиусе 230. Через 1 с три мины взрываются вокруг него, каждая наносит 65 в радиусе 150 и замедляет движение на 60 ед. на 2 с. До пяти целей на взрыв. Замедление не складывается.'),
    Unit(9,'Следопыт','h08Q','h09Y','',100,100,475,3,'small','pierce',54,66,.85,550,
         'Archer','nightelf/Archer',1.04,'Выслеживание',
         'В радиусе 550 в первую очередь атакует вражеский засыл. По нему +40% базового урона. Охотник за головами также ставит метку.'),
    Unit(10,'Охотник за головами','h08S','h09G','xF09',210,310,1100,3,'small','pierce',145,165,.85,600,
         'GnollArcher','creeps/GnollArcher',1.2,'Метка охотника',
         'В радиусе 600 предпочитает вражеский засыл. По нему +40% базового урона. Попадание отмечает подкрепление на 4 с. Армия наносит отмеченной цели на 12% больше урона. Метки не складываются.'),
    Unit(11,'Лучевой голем','h11M','h09G','',350,350,1580,4,'large','magic',112,128,.6,500,
         'RockGolem','creeps/RockGolem',.86,'Фокусировка луча',
         'Каждое попадание по той же цели добавляет 12% базового урона следующему лучу, до +60%. Смена цели или пауза дольше 2 с обнуляет заряд. Колосс сохраняет половину заряда при смене цели.'),
    Unit(12,'Солнечный колосс','h23O','h09G','xF11',470,820,3150,6,'large','magic',234,270,.6,550,
         'ArmorGolem','creeps/IronGolem',1.18,'Солнечная вспышка',
         'За попадание +12% базового урона следующему лучу, до +60%. При смене цели сохраняет половину заряда. Пауза дольше 2 с обнуляет заряд. Полный луч наносит ещё по 90 урона двум соседям в радиусе 200.'),
)
BASES = {7: ('QB', 2, 'W', '1,0'), 9: ('TB', 4, 'R', '3,0'), 11: ('WB', 6, 'S', '1,1')}
ATTACKS = dict(normal='обычная', pierce='колющая', magic='магическая', chaos='хаос')
ARMOR = dict(small='лёгкая', medium='средняя', large='тяжёлая')
ART = 'ReplaceableTextures\\CommandButtons\\BTN%s.blp'
MISSILES = {
    2:'Rifle/RifleImpact', 4:'PriestMissile/PriestMissile', 5:'Mortar/MortarMissile',
    9:'Arrow/ArrowMissile', 10:'Arrow/ArrowMissile', 11:'FarseerMissile/FarseerMissile',
    12:'PhoenixMissile/Phoenix_Missile'
}
MISTRESS = 'Обычная атака наносит дополнительно 30 колющего урона до брони по цели под «Обольщением». Один бонус за попадание.'
ORACLE = 'В начале боя защищает союзников в радиусе 160 вокруг себя. Они получают на 23% меньше урона от ближних атак. Повторный эффект не складывается.'
CORRECTIONS = {
    'A05B':ORACLE, 'A061':ORACLE,
    'A50T':'За каждое убийство даёт 1 дерево. По окончании волны каждый выживший Гоблин-резак приносит ещё 95 дерева.',
    'A15D':'Топот наносит 75 урона наземным врагам в радиусе 300, замедляет движение на 20% и атаки на 15% на 4 с (героям на 2 с). Цена 15 маны, перезарядка 10 с.',
    'A08W':'Замедляет скорость атаки цели на 25% и скорость передвижения на 50%.',
    'A08S':'Аура в радиусе 800 возвращает противникам 12% нанесённого ими ближнего урона.',
    'A09X':'Аура в радиусе 800 возвращает противникам 12% нанесённого ими ближнего урона.',
    'A08T':'Аура в радиусе 1000 возвращает противникам 16% нанесённого ими ближнего урона.',
    'A0AQ':'Аура в радиусе 1000 возвращает противникам 16% нанесённого ими ближнего урона.',
}


def _write(path, text):
    original=path.read_bytes()
    nl='\r\n' if b'\r\n' in original else '\n'
    path.write_bytes(text.replace('\n',nl).encode('utf-8'))


class Table:
    """Preserve existing sparse rows and delimiters, allocate consecutive Y for new records."""
    def __init__(self, path):
        self.path=path
        self.text=path.read_text(encoding='utf-8')
        matches=list(re.finditer(r'^C;X1;Y(\d+);K"([^"\n]+)"\n',self.text,re.M))
        self.end=self.text.rindex('\nE')+1
        self.last=max(int(m[1]) for m in matches)
        self.rows={}
        self.changes={}
        self.extra=[]
        for i,m in enumerate(matches):
            end=matches[i+1].start() if i+1<len(matches) else self.end
            self.rows[m[2]]=(m.start(),end,int(m[1]))
        self.cols={v.strip('"'):k for k,v in self._data(matches[0][2]).items()}

    def _data(self,key):
        start,end,_=self.rows[key]
        return {int(x):val for x,val in re.findall(r'^C;X(\d+)(?:;Y\d+)?;K(.+)$',self.text[start:end],re.M)}

    def edit(self, key, new=None, **values):
        row=self._data(key)
        for name,value in values.items():
            idx=self.cols[name]
            if value is None: row.pop(idx,None)
            else: row[idx]=f'"{value}"' if isinstance(value,str) else str(value)
        start,end,y=self.rows[key]
        if new:
            assert new not in self.rows and new not in self.changes, new
            y=self.last+len(self.extra)+1
            self.extra.append(new)
            row[1]=f'"{new}"'
        key=new or key
        assert key not in self.changes
        self.changes[key]=(start,end, ''.join(f'C;X{x}'+(f';Y{y}' if x==1 else '')+f';K{v}\n' for x,v in sorted(row.items())))

    def commit(self):
        chunks=[]
        pos=0
        for start,end,chunk in sorted(self.changes[k] for k in self.changes if k not in self.extra):
            chunks.extend([self.text[pos:start],chunk])
            pos=end
        chunks.append(self.text[pos:self.end])
        chunks.extend(self.changes[k][2] for k in self.extra)
        chunks.append(self.text[self.end:])
        text,n=re.subn(r'(?m)^(B;X\d+;Y)\d+',lambda m:m[1]+str(self.last+len(self.extra)),''.join(chunks))
        assert n==1
        _write(self.path,text)


def _records(src):
    tables={n:Table(src/'Units'/(n+'.slk')) for n in ('unitui','unitdata','unitbalance','unitweapons','unitabilities','abilitydata')}
    ab=tables['abilitydata']
    for x in UNITS:
        ab.edit('A05B',x.aid)
        for new,donor,tower in [(x.we,x.tower,True),(x.ye,x.unit,False)]:
            tables['unitui'].edit(donor,new,name='custom_'+new,
                file='units\\'+x.model.replace('/','\\')+'\\'+x.model.split('/')[1]+'.mdl',
                modelScale=x.scale, red=145 if x.i in (1,6) else 255,
                green=210 if x.i==12 else 255, blue=125 if x.i==12 else 255)
            tables['unitdata'].edit(donor,new,**({'points':x.total} if tower else {}))
            money=dict(goldcost=x.gold,lumbercost=0) if tower else dict(spd=270,regenHP=0.0)
            if x.i>=7:
                money['fused']={7:0,8:1,9:0,10:1,11:2,12:3}[x.i]
            mana=10 if x.i==4 else 0
            tables['unitbalance'].edit(donor,new,HP=x.hp,defType=x.defense,**{'def':x.armor},
                manaN=mana,mana0=mana,regenMana=1.0 if mana else 0.0,**money)
            tables['unitabilities'].edit(donor,new,auto='_',abilList=x.aid+(',A008' if tower else ''))
            weapons=dict(weapsOn=1,weapTp1='missile' if x.i in MISSILES else 'normal',
                atkType1=x.attack,dice1=1,sides1=x.high-x.low+1,dmgplus1=x.low-1,
                cool1=float(x.speed),dmgpt1=.15,backSw1=.2,rangeN1=x.reach,
                acquire=float(max(480,x.reach+150)),targs1='enemies')
            tables['unitweapons'].edit(donor,new,**weapons)

    # Additional units and buffs. No towers for temporary Treants.
    ab.edit('A05B','AF13')
    ab.edit('AIsx','AF14',DataA1=.30)
    ab.edit('AIms','AF15',DataA1=-60)
    # Machine Robot still uses its existing one-bounce / 75% tooltip.
    ab.edit('A08B','AF16')
    tables['unitabilities'].edit('h0AB',abilList='A008,AF16')
    tables['unitabilities'].edit('h06R',abilList='A05C,AF13,A008')
    tables['unitabilities'].edit('h073',abilList='A05C,AF13')
    for code in ('h0AY','h0BF'):
        tables['unitweapons'].edit(code,dice1=1,sides1=1,dmgplus1=11)
    for code in ('h08R','h08Q'):
        tables['unitweapons'].edit(code,dice1=1,sides1=7,dmgplus1=46)
    tables['unitui'].edit('h02X','xF33',name='custom_xF33',modelScale=.64)
    tables['unitbalance'].edit('h02X','xF33',HP=260,regenHP=0.,type='summoned',collision=8.,
        bountydice=0,bountysides=0,bountyplus=0,level=1)
    tables['unitdata'].edit('h02X','xF33',points=0)
    tables['unitabilities'].edit('h02X','xF33',auto='_',abilList='_')
    tables['unitweapons'].edit('h02X','xF33',dice1=1,sides1=1,dmgplus1=29,cool1=1.,rangeN1=90)
    for table in tables.values(): table.commit()


def _set(text, code, name, change):
    pattern=r'(?ms)(^\['+code+r'\]\n(?:(?!^\[).)*?^'+name+r'=)([^\n]*)'
    def update(m): return m[1]+(change(m[2]) if callable(change) else change)
    text,n=re.subn(pattern,update,text)
    assert n==1,(code,name,n)
    return text


def _append(text,code,**fields):
    assert f'[{code}]' not in text
    return text.rstrip('\n')+f'\n\n[{code}]\n'+''.join(f'{k}={v}\n' for k,v in fields.items())


def _texts(src):
    up=src/'Units'/'CampaignUnitStrings.txt'
    ap=src/'Units'/'CampaignAbilityStrings.txt'
    us=up.read_text(encoding='utf-8')
    abilities=ap.read_text(encoding='utf-8')
    for code,tip in CORRECTIONS.items():
        abilities=_set(abilities,code,'Ubertip',f'"{tip}"')
    for key,before,after in [('h0BF','10-10','12-12'),('h08Q','41-47','47-53')]:
        us=_set(us,key,'Ubertip',lambda s:s.replace(before,after))
    us=_set(us,'h06R','Ubertip',lambda s:s+'|n|cffffcc00Коварство.|r '+MISTRESS)
    abilities=_append(abilities,'AF13',Name='Коварство',Art=ART%'BlueDemoness',Buttonpos='1,0',
                      Tip='Коварство',Ubertip=f'"{MISTRESS}"')
    abilities=_append(abilities,'AF16',Name='Залп',
                      Art=r'ReplaceableTextures\PassiveButtons\PASBTNFragmentationBombs.blp',
                      Tip='Залп',Ubertip='"Выстрел отскакивает ещё к двум целям. При каждом отскоке урон уменьшается вдвое."')
    us=_set(us,'u00T','Builds',lambda s:s+',xF07,xF09,xF11')
    for x in UNITS:
        art=ART%x.icon
        desc=f'|cffffcc00{x.ability}.|r {x.tip}'
        abilities=_append(abilities,x.aid,Name=x.ability,Art=art,Buttonpos='0,0',
                          Tip=f'|cffffcc00{x.ability}|r',Ubertip=f'"{x.tip}"')
        if x.i in BASES:
            _,_,hot,pos=BASES[x.i]
            button={'Upgrade':UNITS[x.i].we}
            action='Построить'
        elif x.i<=6:
            hot,pos,button,action='G','1,2',{},'Улучшить до'
            us=_set(us,x.parent,'Upgrade',lambda s:s+','+x.we)
        else:
            hot,pos,button,action='F','0,2',{},'Улучшить до'
        tip=(f'|cffffcc00{x.low}–{x.high}|r урона за {str(x.speed).replace(".",",")} с. '
             f'Атака {ATTACKS[x.attack]}, дальность {x.reach}.|n{x.hp} HP, '
             f'{ARMOR[x.defense]} броня {x.armor}.|n{desc}')
        projectile={}
        if x.i in MISSILES:
            projectile.update(Missileart='Abilities\\Weapons\\'+MISSILES[x.i].replace('/','\\')+'.mdl',
                              MissileHoming=1,Missilespeed=3000 if x.i>=11 else 1650)
        us=_append(us,x.we,Art=art,Name=x.title,Requires='u004',Hotkey=hot,Buttonpos=pos,
                   BuildingSoundLabel='BuildingConstructionLoop',Tip=f'|cffffcc00{hot}|r • {action} «{x.title}»',
                   Ubertip=f'"{tip}"',**button,**projectile)
        us=_append(us,x.ye,Art=art,Name=x.title,Ubertip=f'"{desc}"',**projectile)
    us=_append(us,'xF33',Name='Саженец',Art=ART%'Treant',Ubertip='Живёт 12 с. 260 HP, 30 урона в секунду.')
    _write(up,us)
    _write(ap,abilities)


def _script(src):
    path=src/'scripts'/'war3map.j'
    script=path.read_text(encoding='utf-8')
    globs,funcs=Path(__file__).with_suffix('.j').read_text(encoding='utf-8').split('//NFx functions')
    assert script.count('\nendglobals')==1
    script=script.replace('\nendglobals','\n'+globs+'\nendglobals',1)
    # DFE invokes DGE to register more pairs after BX. Keep both passes intact.
    marker='set BX=EE\ncall TriggerExecute(LS)'
    assert script.count(marker)==1
    pairs=''.join(f"set EE=EE+1\nset YE[EE]='{x.ye}'\nset WE[EE]='{x.we}'\n" for x in UNITS)
    script=script.replace(marker,pairs+marker)
    pick='function NFxPickIcon takes integer nfCode returns string\n'
    for x in UNITS:
        if x.i in BASES:
            pool,tier,_,_=BASES[x.i]
            marker=f'set PB[{tier}]=EE'
            assert script.count(marker)==1
            script=script.replace(marker,f"set EE=EE+1\nset {pool}[EE]='{x.we}'\n"+marker)
            icon=(ART%x.icon).replace('\\','\\\\')
            pick+=f"""if nfCode=='{x.we}' then
return "{icon}"
endif
"""
    # Classic dynamically looks up a copy of the icon at war3mapImported/<unit name>.blp.
    pick+=r'''return "war3mapImported\\"+UnitId2String(nfCode)+".blp"
endfunction
'''
    script,n=re.subn(r'"war3mapImported\\\\"\s*\+\s*UnitId2String\(myInteger\)\s*\+\s*"\.blp"',
                     'NFxPickIcon(myInteger)',script)
    assert n==5,n
    marker='function FindPlayerInMultiboardAndUpdateIcon takes'
    assert script.count(marker)==1
    script=script.replace(marker,pick+marker)
    main=script.index('function main takes nothing returns nothing')
    final=script.index('\nendfunction',main)
    script=script[:main]+funcs+'\n'+script[main:final]+'\ncall NFxInit()'+script[final:]
    _write(path,script)


def apply(src):
    _records(src)
    _texts(src)
    _script(src)
    verify(src)


def verify(src):
    """Check the staged graph, text and values via a second read of generated files."""
    names=('unitbalance','unitweapons','unitdata','unitabilities','unitui','abilitydata')
    tables={n:Table(src/'Units'/(n+'.slk')) for n in names}
    def values(n,code):
        tab=tables[n]
        row=tab._data(code)
        return {key:row[idx].strip('"') for key,idx in tab.cols.items() if idx in row}

    for n,tab in tables.items():
        ys=[int(y) for y in re.findall(r'(?m)^C;X1;Y(\d+);K',tab.text)]
        assert len(ys)==len(set(ys)) and max(ys)==tab.last, n
    sections={}
    for file in ('CampaignUnitStrings.txt','CampaignAbilityStrings.txt'):
        s=(src/'Units'/file).read_text(encoding='utf-8')
        for code,fields in re.findall(r'(?ms)^\[(\w+)\]\n(.*?)(?=^\[|\Z)',s):
            sections[code]=dict(re.findall(r'(?m)^(\w+)=(.*)',fields))
    build=sections['u00T']['Builds'].split(',')
    script=(src/'scripts/war3map.j').read_text(encoding='utf-8')
    for x in UNITS:
        assert script.count(f"set YE[EE]='{x.ye}'\nset WE[EE]='{x.we}'")==1,x.title
        in_pool=re.findall(r"(?m)^set ([MQSTUW]B)\[EE\]='"+x.we+r"'",script)
        assert in_pool==([BASES[x.i][0]] if x.i in BASES else []),x.title
        assert build.count(x.we)==int(x.i in BASES),x.title
        if x.parent:
            siblings=sections[x.parent]['Upgrade'].split(',')
            assert x.we in siblings and len(siblings)==(2 if x.i<=6 else 1)
            for attr in ('Hotkey','Buttonpos'):
                cells=[sections[sid][attr] for sid in siblings]
                assert len({'0,2' if key==',2' else key for key in cells})==len(siblings)
        assert sections[x.we]['Requires']=='u004'
        assert sections[x.we]['Name']==sections[x.ye]['Name']==x.title
        assert x.tip in sections[x.aid]['Ubertip'] and x.tip in sections[x.we]['Ubertip']
        assert sections[x.we]['Art']==sections[x.ye]['Art']==ART%x.icon
        assert values('abilitydata',x.aid)['code']=='Aimp'
        assert int(values('unitdata',x.we)['points'])==x.total
        tower=values('unitbalance',x.we)
        assert (int(tower['goldcost']),int(tower['lumbercost']))==(x.gold,0)
        if x.i<=6:
            assert tower.get('fused')==values('unitbalance',x.tower).get('fused')
        for code in (x.we,x.ye):
            balance=values('unitbalance',code)
            assert (int(balance['HP']),int(balance['def']),balance['defType'])==(x.hp,x.armor,x.defense)
            assert int(balance['manaN'])==(10 if x.i==4 else 0)
            weapon=values('unitweapons',code)
            assert (weapon['atkType1'],float(weapon['cool1']),int(weapon['rangeN1']))==(x.attack,x.speed,x.reach)
            assert int(weapon['dmgplus1'])+int(weapon['dice1'])==x.low
            assert int(weapon['dmgplus1'])+int(weapon['dice1'])*int(weapon['sides1'])==x.high
            assert values('unitabilities',code)['abilList']==x.aid+(',A008' if code==x.we else '')
            assert values('unitui',code)['name']=='custom_'+code
    assert values('unitabilities','h0AB')['abilList']=='A008,AF16'
    assert values('unitabilities','h0AA')['abilList']=='A008,A08B'
    assert values('unitbalance','xF33')['type']=='summoned'
    for tower,fighter,base,tip in [('h0BF','h0AY','11','12-12'),('h08Q','h08R','46','47-53')]:
        assert tip in sections[tower]['Ubertip']
        for code in (tower,fighter):
            assert values('unitweapons',code)['dmgplus1']==base
    assert values('unitabilities','h073')['abilList']=='A05C,AF13'
    assert values('abilitydata','AF14')['DataA1']=='0.3'
    assert values('abilitydata','AF15')['DataA1']=='-60'
